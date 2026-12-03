# Gap closure for `strike_counter` - 2026-12-03 - commit 7688ab4

Scratch run: `2026-12-03_173200_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | strike_counter.63.BDL.1, strike_counter.63.CSK.1, strike_counter.65.SDL.1, strike_counter.66.CST.1, strike_counter.66.SDL.1, strike_counter.165.CSK.1, strike_counter.167.CST.1, strike_counter.167.SDL.1 | stimulus_added | a_entry_after_release (existing, group 9 of the checker), c_entry_after_release (existing cover) |

- group 1: The checker already has a_entry_after_release, which expects strike_level == 1 on the edge after reset is released with hiccup_active high. The testbench never made that bite. Group 14 only raises hiccup_active at the release, so the hiccup_active delay flop was already 0 before reset. A flop that reset fails to clear (63.BDL.1, 63.CSK.1, 65.SDL.1) looked the same as a good one. I added testbench group 17. It drives hiccup_active high for two clocks so the delay flop reads 1. It then asserts reset with a genuine falling edge while hiccup_active stays high, holds reset for two clocks, and releases with hiccup_active still high. The correct design clears the flop, sees an entry on the first edge and reads 1. A mutant that skips the reset keeps 1, sees no entry and reads 0, so a_entry_after_release fails. I could not run anything, so I have not seen these three mutants die. I wrote no new checker code, since the existing assertion is the right one. Stimulus needed: Survivors needing more than I added: 66.CST.1 and 66.SDL.1 (pwm_sync_d reset), and 165.CSK.1, 167.CST.1 and 167.SDL.1 (clean_counter reset). From the ports alone I could not find a way to see any of these five. A wrong pwm_sync_d or clean_counter after reset can only change a clean-run clear if run_active is high at release and strike_level is non-zero. Reset zeroes strike_level, and a strike needs hiccup_active, which is exclusive with run_active and ends the streak. If the RTL clears clean_counter whenever run_active is low, these five are equivalent at the ports. I cannot see the RTL, so I leave that call to the designer. If the RTL does not clear the counter on leaving S_RUN, a test would have to release reset into S_RUN with a stale pwm_sync_d or counter and then reach a non-zero count. That needs an observable internal signal, which the bound ports do not expose.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/strike_counter_tb.sv
+++ b/tb/protect/strike_counter_tb.sv
@@ -604,4 +604,27 @@
     repeat (2) @(posedge clk);
 
+    /*
+    Group 17: reset while hiccup_active is high, released still high.
+    ---
+    One strike, then S_HICCUP entered and held for two clocks, so the
+    hiccup_active delay flop reads 1. Reset is asserted with a genuine falling
+    edge while hiccup_active stays high, held for two clocks, and released
+    with hiccup_active still high. The reset must have cleared the delay flop,
+    so the first edge after release is an entry and the count reads 1; a delay
+    flop that reset does not clear still holds 1, sees no entry and leaves the
+    count at 0. Exercises a_entry_after_release.
+    */
+
+    set_state(1'b1, 1'b0);
+    repeat (2) @(posedge clk);
+    rst_n = 1'b1;
+    #1;
+    rst_n = 1'b0;
+    repeat (2) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b1;
+    repeat (3) @(posedge clk);
+    set_state(1'b0, 1'b0);
+    repeat (2) @(posedge clk);
+
     finish_run("normal end");
 
```

Agent's note: Only a testbench file is written. out/sva is not written because no checker change is needed. The existing checker already holds a_entry_after_release. It also already contains a closure section headed 'groups 1, 2, 3'. That section has the same name as this run's group 1, so please check the numbering. The testbench copy keeps every existing line and blank line and inserts only group 17 before finish_run. I could not build or simulate, so the group 17 timing is unchecked. Group 17 takes strike_level from 1 to 0 on reset, then to 1 on the entry. It leaves max_strikes at 3, so the latch cannot trip. The pwm_sync_d and clean_counter mutants (66.*, 165.CSK.1, 167.*) look unobservable at the ports unless the RTL does not clear the counter on leaving S_RUN, which I cannot see. I did not write a checker for them, because it could not fire. I suggest classifying them as equivalent or accepted, unless the RTL shows a visible path.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 8 turns, 91922 in / 16757 out, $0.268

Testbench on the real RTL with the new checkers: survived, 20 SVA covers hit.
