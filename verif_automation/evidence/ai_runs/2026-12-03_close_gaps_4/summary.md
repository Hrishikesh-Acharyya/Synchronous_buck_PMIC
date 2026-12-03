# Gap closure for `pwm_stats` - 2026-12-03 - commit 9f9b53c

Scratch run: `2026-12-03_170605_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pwm_stats.84.CSK.1, pwm_stats.86.CST.1, pwm_stats.86.SDL.1 | checker_written | a_rise_after_reset_release, c_rise_after_reset_release |

- group 1: New PAC group 7 in the closure section. On the first clock after reset release with pwm_sync high, the checker treats that clock as a rise. It requires period_counter to be zero on the next clock. If pwm_sync_d came out of reset high (reset value 1, branch never taken, or the clear deleted), that rise is missed. The counter then reads 1 instead of 0, so the assertion fails. The existing group 7 stimulus already does this: pwm_sync is high when the mid-cycle reset is released. The existing $rose-based checks cannot see it, because their $past(rst_n) guard skips that edge. No testbench change is needed. I have not run the simulation, so I haven't confirmed that the mutants die.

## Checker additions

```diff
--- a/sva/telemetry/pwm_stats_sva.sv
+++ b/sva/telemetry/pwm_stats_sva.sv
@@ -370,4 +370,43 @@
 */
 
+// Gap closure: groups 1 of the pwm_stats gap decisions
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 7 (gap group 1):
+         A reset released while pwm_sync is high makes the first clock after
+         release a rise, because the delayed copy of pwm_sync is cleared by
+         reset. The counter is therefore cleared on that edge and reads zero
+         one clock later. A delayed copy that came out of reset high, or kept
+         its old value, would miss the rise: the counter would already read
+         one at that point and the first period would be one clock off.
+
+         Group 2's rise check cannot see this. $rose reads the previous sample
+         of pwm_sync, which is already high across the release, and its
+         $past(rst_n) guard skips this very edge.
+*/
+
+property p_rise_after_reset_release;
+
+  @(posedge clk) disable iff (!rst_n)
+    ((rst_n && !$past(rst_n)) && pwm_sync) |=> (dut_period_counter == '0);
+
+endproperty
+
+a_rise_after_reset_release: assert property (p_rise_after_reset_release)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_rise_after_reset_release: period_counter=%0d after a release with pwm_sync high (gap group 1)",
+      dut_period_counter));
+
+  end
+
+c_rise_after_reset_release: cover property (@(posedge clk) disable iff (!rst_n)
+                              ((rst_n && !$past(rst_n)) && pwm_sync));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

Agent's note: I only added lines to the checker. The new group sits under the 'Gap closure' comment and is numbered Group 7 in the checker file. The testbench is unchanged. Its group 7 already releases reset while pwm_sync is high, which is the situation the new check needs. I couldn't compile or simulate here, so the lint and cover results are unchecked.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 9 turns, 81426 in / 9082 out, $0.189

Testbench on the real RTL with the new checkers: survived, 8 SVA covers hit.
