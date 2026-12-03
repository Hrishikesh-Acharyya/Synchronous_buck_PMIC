# Gap closure for `timestamp` - 2026-12-03 - commit 06cbe7c

Scratch run: `2026-12-03_170026_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | timestamp.72.SDL.1 | stimulus_added | a_counters_zero_in_reset (existing, unchanged) |

- group 1: The existing a_counters_zero_in_reset already requires dut_prescalar == 0 on every clock edge while rst_n is low, so it kills the mutant once the prescaler is non-zero when reset arrives. The testbench never did that. Group 4's mid-run reset lands on a tick boundary: do_reset leaves 3 clocks of counting after release, and 3 + 20 + 95 + 2 = 120 clocks is a multiple of 5, so the prescaler is already 0 at the reset. I inserted Group 6 and Group 7 before finish_run. Group 6 waits TICK_CLKS+1 clocks after group 5, so 3 + 10 + 6 = 19 clocks since the last release. 19 mod 5 = 4, so the prescaler is 4 when reset hits. Group 6 then calls do_reset(). With the 'prescalar <= 0' line deleted the prescaler holds 4 through the 3 reset clocks, and the assertion fails. Group 7 runs one more tick after release so the recovery is seen. No checker change was needed. The work is insertion-only in the testbench. I couldn't run the simulator here, so this is not yet confirmed by make close_mutate.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/status/timestamp_tb.sv
+++ b/tb/status/timestamp_tb.sv
@@ -300,4 +300,26 @@
     repeat (2 * TICK_CLKS) @(posedge clk);
 
+    /*
+    Group 6: reset with the prescaler provably non-zero.
+    ---
+    Group 4's reset lands on a tick boundary: do_reset leaves RESET_CLKS clocks
+    of counting after release, so the clocks run since the previous release
+    add up to a multiple of TICK_CLKS and the prescaler is already zero when
+    the clear arrives. A prescaler that kept its value through reset would
+    pass unseen. Here the wait is chosen so the clocks since the last release
+    are one short of a tick boundary (RESET_CLKS + 2 * TICK_CLKS + TICK_CLKS
+    + 1 is not a multiple of TICK_CLKS), so the prescaler is mid-count when
+    the clear arrives and a_counters_zero_in_reset must see it return to zero.
+    */
+    repeat (TICK_CLKS + 1) @(posedge clk);
+    do_reset();
+
+    /*
+    Group 7: counting resumes after the non-zero-prescaler reset.
+    ---
+    One more tick, so the prescaler is seen restarting from zero.
+    */
+    repeat (TICK_CLKS) @(posedge clk);
+
     finish_run("normal end");
 
```

Agent's note: I wrote only out/tb_additions/timestamp_tb.sv. It inserts Groups 6 and 7 before finish_run, and every existing line, blank line and the last line are unchanged. I did not write out/sva/timestamp_sva.sv. a_counters_zero_in_reset already checks the prescaler during reset, and the closure rule says to add a checker only if one is missing. Nothing was run, so the kill is unconfirmed until make close_mutate runs. The prescaler value of 4 at reset depends on alignment: the insertion starts 13 clocks after the last release, since do_reset holds 3 clocks and group 5 adds 10. If groups 1 to 5 change, re-check that this count is not a multiple of 5.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 7 turns, 76954 in / 7421 out, $0.198

Testbench on the real RTL with the new checkers: survived, 6 SVA covers hit.
