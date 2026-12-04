# Gap closure for `reg_file` - 2026-12-04 - commit 790746b

Scratch run: `2026-12-04_020529_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | unclosable | - |
| 2 | reg_file.1006.AIM.137, reg_file.1006.AIM.158, reg_file.1006.AIM.159, reg_file.1006.AIM.241, reg_file.1006.AIM.247 | checker_and_stimulus | a_wd_release_keeps_pending_state, c_wd_release_en_pending, c_wd_release_scratch_pending, c_wd_release_disable_armed, c_wd_release_unlock_armed, a_wd_release_keeps_arm_timer, c_wd_release_timer_running |

- group 1: Nothing new written. WRITE_KEY (0x4F) reads {7'b0, unlock_armed}. AIM.269 only differs when disable_armed is high with the address on 0x4F and unlock_armed low. A host cannot reach that state: disable_armed is armed by a strobe at 0x40, and every later byte passes 0x41, whose CONTROL write releases it. The other four mutants (CID.1, SDL.1, STK.1, CCS.1) break the 0x40 readback, which differs from the right value only while disable_armed is high with the address still on 0x40. The earlier rounds already added a_key_readbacks plus the test key_registers_read_in_short_key_frames. That test frames the disable key as the last or only data byte and with a CONTROL byte after it, to hold the address on 0x40 with the key armed. It only logs the hit count and does not assert it. These mutants have survived three rounds of that stimulus, so 0x40 with the disable key armed is probably never on rdata either, and all five are probably equivalent. I could not run anything, so I did not add a cover or an assertion on that state. If the state is never reached, the cover would be unhit and the gate would reject the whole run, including group 2.

- group 2: Checker (groups 2j and 2k, added to the closure section). On a clock where the watchdog expiry fires and the host does nothing else (no wr_en, integrity_OK, txn_abort or arm-timer saturation), the next clock must keep en_pending (and en_pending_val while pending), scratch_pending, disable_armed and unlock_armed unchanged. AIM.137, .158, .159 and .241 each clear one of these on release. AIM.137 for a pending enable cannot be seen by the scoreboard at all, because spi_enable is already high, so only this check sees it. A second property says that with a key armed and the arm timer running (non-zero, not saturated), the timer is still non-zero on the next clock, so a restart on release (AIM.247) fails it. Each assertion has an antecedent cover. The en_pending, disable_armed, unlock_armed and timer covers are driven by the existing watchdog_expires_with_* tests, which stop mid-CRC with that state set. Stimulus: new test watchdog_expires_with_scratch_pending reuses ai_expire_inside_frame with a [0x5A, 0x00] write to SCRATCH. scratch_pending is set when the veto runs out, and the finished frame must commit 0x5A, which the scoreboard compares with the model. The existing tests never held scratch_pending at expiry, so AIM.241 was undriven.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1600,4 +1600,103 @@
 */
 
+// Gap closure: groups 2 of the reg_file gap decisions (watchdog release leaves the transaction's pending state and the arm timer alone)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2j (gap group 2, the release
+         touches nothing else):
+         The watchdog's release takes the veto off (spi_enable, wd_restored)
+         and nothing more. On a clock where it fires and the host does nothing
+         else - no write strobe, no valid-write or abort pulse, no arm-timer
+         saturation - the transaction in progress is untouched on the next
+         clock: a pending CONTROL change (and its value), a pending SCRATCH
+         write, the host disable key and the threshold write key all keep the
+         level they had. A release that also discards one of them loses the
+         write the host is in the middle of; for a pending enable that loss
+         cannot be seen at the end of the frame (spi_enable is already high),
+         so only this check sees it. One cover per kind of state, each needing
+         that state present on the expiry clock.
+*/
+
+property p_wd_release_keeps_pending_state;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
+                  && !(&dut_arm_timer))
+        |=> ((dut_en_pending    == $past(dut_en_pending))
+          && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val)))
+          && (dut_scratch_pending == $past(dut_scratch_pending))
+          && (dut_disable_armed   == $past(dut_disable_armed))
+          && (dut_unlock_armed    == $past(dut_unlock_armed)));
+
+endproperty
+
+a_wd_release_keeps_pending_state: assert property (p_wd_release_keeps_pending_state)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_wd_release_keeps_pending_state: watchdog release changed pending state (en_pending %0b->%0b, scratch_pending %0b->%0b, armed %0b/%0b -> %0b/%0b)",
+      $past(dut_en_pending), dut_en_pending, $past(dut_scratch_pending), dut_scratch_pending,
+      $past(dut_disable_armed), $past(dut_unlock_armed), dut_disable_armed, dut_unlock_armed));
+
+  end
+
+c_wd_release_en_pending:      cover property (@(posedge clk) disable iff (!rst_n)
+                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
+                                && !(&dut_arm_timer) && dut_en_pending);
+c_wd_release_scratch_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
+                                && !(&dut_arm_timer) && dut_scratch_pending);
+c_wd_release_disable_armed:   cover property (@(posedge clk) disable iff (!rst_n)
+                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
+                                && !(&dut_arm_timer) && dut_disable_armed);
+c_wd_release_unlock_armed:    cover property (@(posedge clk) disable iff (!rst_n)
+                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
+                                && !(&dut_arm_timer) && dut_unlock_armed);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2k (gap group 2, the release
+         does not restart the arm timer):
+         While a key is armed the shared arm timer has been counting since the
+         key was taken; the watchdog's release is no reason to start it over.
+         On a clock where the release fires with a key armed, the timer
+         running (non-zero), no write strobe, no end pulse and no saturation,
+         the timer is still non-zero on the next clock (it counts on or holds;
+         only a restart takes it back to zero). A restart would let a key
+         outlive its timeout, which nothing else sees within the testbench's
+         runtime.
+*/
+
+property p_wd_release_keeps_arm_timer;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
+                  && (dut_disable_armed || dut_unlock_armed)
+                  && (dut_arm_timer != '0) && !(&dut_arm_timer))
+        |=> (dut_arm_timer != '0);
+
+endproperty
+
+a_wd_release_keeps_arm_timer: assert property (p_wd_release_keeps_arm_timer)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_wd_release_keeps_arm_timer: arm timer went from %0d to %0d at the watchdog release",
+      $past(dut_arm_timer), dut_arm_timer));
+
+  end
+
+c_wd_release_timer_running: cover property (@(posedge clk) disable iff (!rst_n)
+                              chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
+                              && (dut_disable_armed || dut_unlock_armed)
+                              && (dut_arm_timer != '0) && !(&dut_arm_timer));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -2835,2 +2835,38 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
+# watchdog, third round (added to the section above; the tests above this
+# line are unchanged):
+#                     group 2 - watchdog_expires_with_scratch_pending: the
+#                               veto runs out while a SCRATCH write waits for
+#                               its CRC
+# ==============================================================================
+
+
+@cocotb.test()
+async def watchdog_expires_with_scratch_pending(dut):
+
+    """
+    Purpose: Closes gap group 2 (release also discards a pending SCRATCH
+             write). Under a keyed disable, a write [SCRATCH = 0x5A, one more
+             byte] is clocked up to three bits into its CRC byte: the SCRATCH
+             byte has reached reg_file (scratch_pending set) while the veto is
+             still held. timestamp_ms is moved to the timeout after the keyed
+             disable: the watchdog must release the veto and set wd_restored
+             at once and leave the SCRATCH write alone. The frame is then
+             finished; it commits, so SCRATCH must read 0x5A, which the
+             scoreboard compares with the model. A release that also drops the
+             pending write leaves SCRATCH at 0x00. a_wd_release_keeps_pending_state
+             sees the clock after the move.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # the second byte goes to 0x04, an unmapped address: written and ignored
+    await ai_expire_inside_frame(dut, model, ADDR_SCRATCH, [0x5A, 0x00],
+                                 ["scratch_pending"], "SCRATCH write pending", 40000)
+
+    await check_sva(dut, failures_before)
```

Agent's note: I could not simulate anything, so none of this has been run. The hit-or-miss risk is in the new covers, which the gate requires to be hit. c_wd_release_timer_running needs the arm timer to be non-zero while a key is armed, mid-CRC. The existing key-armed tests should give that, since the key is armed several SCK periods earlier. c_wd_release_scratch_pending needs scratch_pending set when the new test moves the timestamp. The test asserts this itself through the `held` check in ai_expire_inside_frame. No existing line was changed; the checker and testbench changes are pure additions. The RTL was not touched. In group 1, the 571.* mutants may be killable if the address does stay on 0x40 while the disable key is armed. The designer should check the "key register samples with a key armed" log line from key_registers_read_in_short_key_frames. If disable_at_0x40 is above 0 there, a_key_readbacks already sees it and these mutants should be re-run. If it is 0, all five group 1 mutants are equivalent.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 18 turns, 668905 in / 22245 out, $0.699

Testbench on the real RTL with the new checkers: survived, 109 SVA covers hit.
