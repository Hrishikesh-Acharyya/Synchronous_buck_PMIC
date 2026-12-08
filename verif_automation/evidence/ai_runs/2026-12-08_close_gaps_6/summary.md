# Gap closure for `reg_file` - 2026-12-08 - commit 9117a71

Scratch run: `2026-12-08_080447_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.922.AIM.520 | checker_written | a_rearm_at_saturation_fresh_timer, c_rearm_at_saturation_disable_key, c_rearm_at_saturation_write_key |

- group 1: The new assertion looks at the clock after a key is re-armed on the clock the arm timer is at all ones. The trigger is a write strobe of DISABLE_KEY_ID to 0x40 or of WRITE_ACCESS_KEY_ID to 0x4F, with a key already armed, the timer saturated, and no integrity_OK or txn_abort. The assertion requires the timer to be below all ones on the next clock. The real design wraps or restarts the timer there. A timer that saturates holds at 0xFFFF, so the assertion fires. In that mutant the key is still armed on the next clock, which is why a_disable_key_wins_at_saturation and a_write_key_wins_at_saturation could not see it. The key only lapses one clock later, as already expired. The existing tests write_key_on_saturating_clock and disable_key_on_saturating_clock already put the key strobe exactly on the saturating clock, so the new assertion is exercised without new stimulus. Each key has its own cover on the trigger.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -3390,4 +3390,52 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (reg_file.922.AIM.520: the arm timer wraps, so a key re-armed on the saturating clock starts a fresh timeout)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1z (gap group 1, a key re-armed
+         on the clock the arm timer saturates gets a fresh timer):
+         A write strobe of DISABLE_KEY_ID to 0x40 or of WRITE_ACCESS_KEY_ID to
+         0x4F on a clock with a key armed and the timer at all ones, with no
+         end pulse, leaves the timer short of all ones on the next clock. The
+         timer wraps (or restarts) there; a timer that holds at all ones would
+         show the re-armed key as already expired and lapse it one clock later.
+         Existing group 1x/1y only look at the key on the very next clock, where
+         the key still stands either way. The covers need each key written on
+         the saturating clock.
+*/
+
+property p_rearm_at_saturation_fresh_timer;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && chk_arm_armed && (&dut_arm_timer)
+                  && (((addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID))
+                   || ((addr == ADDR_WRITE_KEY)   && (wdata == WRITE_ACCESS_KEY_ID)))
+                  && !integrity_OK && !txn_abort)
+        |=> !(&dut_arm_timer);
+
+endproperty
+
+a_rearm_at_saturation_fresh_timer: assert property (p_rearm_at_saturation_fresh_timer)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_rearm_at_saturation_fresh_timer: key re-armed on the saturating clock but the arm timer is still %0h (armed=%0b/%0b)",
+      dut_arm_timer, dut_disable_armed, dut_unlock_armed));
+
+  end
+
+c_rearm_at_saturation_disable_key: cover property (@(posedge clk) disable iff (!rst_n)
+                                     wr_en && chk_arm_armed && (&dut_arm_timer)
+                                     && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
+                                     && !integrity_OK && !txn_abort);
+c_rearm_at_saturation_write_key:   cover property (@(posedge clk) disable iff (!rst_n)
+                                     wr_en && chk_arm_armed && (&dut_arm_timer)
+                                     && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                                     && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

Agent's note: Nothing was compiled or simulated, so none of this is verified. I added one closure section just above endmodule in out/sva/reg_file_sva.sv, headed by the required line "// Gap closure: groups 1 of the reg_file gap decisions (...)". No existing line was changed. out/tb_additions/test_host_if.py is left as the untouched copy, because the two existing tests named above already drive the situation. I assume the real design wraps or restarts the timer to a non-saturated value on the key-write clock, as the gap description says. If the real design holds the timer at all ones there, the new assertion would fail on the real RTL, and the designer should check that against the RTL. The assertion uses chk_arm_armed, which an earlier closure section of the same file already declares.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 15 turns, 452311 in / 7016 out, $0.34

Testbench on the real RTL with the new checkers: survived, 210 SVA covers hit.
