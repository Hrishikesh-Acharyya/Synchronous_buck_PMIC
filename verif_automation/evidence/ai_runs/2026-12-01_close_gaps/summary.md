# Gap closure for `pwm_mask` - 2026-12-01 - commit 3b15657

Scratch run: `2026-12-01_064307_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1 | checker_and_stimulus | a_run_counter_zero_in_reset, c_run_counter_zero_in_reset, c_reset_with_counter_running, c_reset_after_cut, a_pulse_passes_after_release, c_pulse_passes_after_release |
| 2 | pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1 | checker_written | a_pulse_passes_whole, c_pulse_passes_whole, a_pulse_cut_exactly, c_pulse_cut_exactly, c_pulse_cut_at_ceiling |
| 3 | pwm_mask.76.AIM.4, pwm_mask.85.AIM.10 | checker_and_stimulus | a_pulse_cut_exactly, c_ceiling_below_count |
| 4 | pwm_mask.84.AIM.1, pwm_mask.84.VNG.1 | checker_and_stimulus | a_pulse_cut_exactly, c_stuck_high_past_range |

- group 1: The testbench task drive_reset_mid_pulse applies reset mid-pulse, both while the output is high and after truncation. It releases reset with pwm_sync high. The checker reads run_counter during reset and requires the pulse to pass from the first edge after release. A mutant that drops a reset value leaves the counter non-zero or the envelope closed, so it fails.

- group 2: The checker keeps its own count of the high clocks of pwm_sync, independent of run_counter. While the ceiling is steady, it requires pwm_out high for the first max_on_counts+1 clocks and low after that. A cut that is one clock early or late, or a wrong counter step, breaks one of the two assertions.

- group 3: The testbench task drive_pulse_ceiling_drop lowers max_on_counts below the elapsed count mid-pulse. The existing truncation assertions in pwm_mask_sva.sv, together with the new cut check, fail if the ceiling test uses equality, because the envelope then stays open. The cover shows the case was reached.

- group 4: The testbench task drive_stuck_high_past_range holds pwm_sync high for more than 2**ON_TIME_W clocks with the ceiling above half the range. The checker requires pwm_out to stay low after truncation. If run_counter wraps or inverts, the envelope re-opens and pwm_out goes high again, so it fails.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/pwm_mask_tb.sv
+++ b/tb/protect/pwm_mask_tb.sv
@@ -215,4 +215,86 @@
 
 
+task automatic drive_reset_mid_pulse(input int pre_clks, input int post_clks);
+
+    /*
+    Purpose:
+    ---
+    drive_reset_mid_pulse: raises pwm_sync, lets it run pre_clks, then applies
+    reset with pwm_sync still high and releases it with pwm_sync still high.
+    The pulse then continues for post_clks. pre_clks below CEILING resets
+    while the output is high; above CEILING, after the pulse was truncated.
+    Reset values only show when the state being reset was not already at
+    its reset value.
+    */
+
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    repeat (pre_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b0;
+    repeat (RESET_CLKS) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b1;
+    repeat (post_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    repeat (4) @(posedge clk);
+
+endtask
+
+
+task automatic drive_pulse_ceiling_drop(input int pre_clks, input int post_clks,
+                                        input logic [ON_TIME_W-1:0] new_ceiling);
+
+    /*
+    Purpose:
+    ---
+    drive_pulse_ceiling_drop: one pulse during which max_on_counts is lowered
+    to new_ceiling after pre_clks, below the count already elapsed - what a
+    MAX_ON write during soft start does. The ceiling is restored to CEILING
+    in the low phase after the pulse.
+    */
+
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    repeat (pre_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) max_on_counts = new_ceiling;
+    repeat (post_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    repeat (4) @(posedge clk);
+    #(DRIVE_OFFSET_NS) max_on_counts = ON_TIME_W'(CEILING);
+    repeat (2) @(posedge clk);
+
+endtask
+
+
+task automatic drive_stuck_high_past_range();
+
+    /*
+    Purpose:
+    ---
+    drive_stuck_high_past_range: holds pwm_sync high for longer than the whole
+    counter range, 2**ON_TIME_W clocks plus a margin, with the ceiling set above
+    half of the range. A counter that wraps or flips instead of saturating
+    then re-opens the envelope inside the pulse. The run is skipped, and
+    says so, if it cannot finish inside the watchdog window.
+    */
+
+    int stuck_clks;
+    stuck_clks = (1 << ON_TIME_W) + 8;
+    if (($realtime + (real'(stuck_clks) + 16.0) * CLK_PERIOD_NS) < WATCHDOG_NS) begin
+
+        #(DRIVE_OFFSET_NS) max_on_counts = ON_TIME_W'((1 << (ON_TIME_W - 1)) + 2);
+        repeat (2) @(posedge clk);
+        drive_pulse(stuck_clks, 4);
+        #(DRIVE_OFFSET_NS) max_on_counts = ON_TIME_W'(CEILING);
+        repeat (2) @(posedge clk);
+
+    end
+    else begin
+
+        $display("%s: stuck-high group skipped, %0d clocks do not fit the watchdog window",
+                 TB_NAME, stuck_clks);
+
+    end
+
+endtask
+
+
 initial begin
 
@@ -317,4 +399,40 @@
     drive_pulse (3*CEILING, 4);
 
+    /*
+     Group 7: reset in the middle of a pulse, released with pwm_sync high.
+     ---
+     First while the output is high and the counter running, then after the
+     pulse was truncated and the envelope closed. Both release with the
+     input still high, so reset values that differ from the state being
+     reset (counter zero, envelope open, output low) decide what the first
+     edge after release does. Exercises a_run_counter_zero_in_reset,
+     a_pwm_out_low_on_reset and a_pulse_passes_after_release.
+     */
+
+    drive_reset_mid_pulse(3, 4);
+    drive_reset_mid_pulse(CEILING + 3, 4);
+
+    /*
+     Group 8: ceiling lowered below the elapsed count mid-pulse.
+     ---
+     Five clocks into a pulse under the CEILING ceiling the ceiling drops
+     to 2, below the count. The envelope must close at once and stay
+     closed. Exercises a_long_pulses_truncated and
+     a_pwm_out_cannot_go_back_up_once_truncated.
+     */
+
+    drive_pulse_ceiling_drop(5, 5, 2);
+
+    /*
+     Group 9: input stuck high past the counter range.
+     ---
+     Longer than 2**ON_TIME_W clocks with the ceiling above half of the
+     range, so a counter that wraps or flips instead of saturating re-opens
+     the envelope. Exercises a_pulse_cut_exactly and
+     a_pwm_out_cannot_go_back_up_once_truncated.
+     */
+
+    drive_stuck_high_past_range();
+
 
     finish_run("normal end");
```

Agent's note: I fixed the two lint warnings that got the last attempt refused. I have not run the build or lint, so the fixes are unchecked. (1) In pwm_mask_tb.sv, the new_ceiling input of drive_pulse_ceiling_drop is now logic [ON_TIME_W-1:0], and the assignment uses it directly. That removes the UNUSEDSIGNAL warning about unused bits. (2) In pwm_mask_closure_sva.sv, rst_n_q no longer has an initial value (PROCASSINIT). It is X until the first clock edge. The reset and release claims do not match on an X value, so no assertion fires early. Nothing else changed. I did not edit the existing checker, and I request no sva_pkg helper.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 11 turns, 160056 in / 30084 out, $0.512; attempt 2: 27 turns, 453545 in / 7035 out, $0.214; attempt 3: 9 turns, 80352 in / 2531 out, $0.083

Testbench on the real RTL with the new checkers: survived, 15 SVA covers hit.
