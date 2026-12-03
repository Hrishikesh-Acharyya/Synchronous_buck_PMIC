# Gap closure for `soft_start` - 2026-12-03 - commit 7688ab4

Scratch run: `2026-12-03_172903_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | soft_start.62.CSK.1 | stimulus_added | a_reset_floor (existing, now exercised by group 18) |

- group 1: Inserted testbench group 18 only. It sets max_on_limit to the floor and ss_active high, so SS_done is high. It then applies do_reset() with ss_active still high. If the reset branch of the pwm_sync_d / cycle_counter / SS_done block never ran, SS_done would be recomputed on each clock inside the reset from ss_active and the ceiling, which is already at the floor, so SS_done would stay high. The existing a_reset_floor requires !SS_done while rst_n is low, so it should fail. Groups 15-17 already reset mid-run, but each leaves the ceiling below the limit, so SS_done clears under reset whatever the reset branch does. No new checker was needed.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/soft_start_tb.sv
+++ b/tb/protect/soft_start_tb.sv
@@ -674,4 +674,22 @@
     go_idle();
 
+    /*
+    Group 18: reset with SS_done high and nothing to climb.
+    ---
+    Gap group 1. max_on_limit at the floor and ss_active high, so SS_done is
+    high before the reset and the ceiling already meets the limit. If the
+    reset branch of the SS_done / step-counter flops never ran, the clocks
+    inside the reset would see the ceiling (cleared by its own reset) meet
+    the limit and keep SS_done high. a_reset_floor reads SS_done on every
+    clock of the reset and fails then. Group 16 cannot see this: there the
+    ceiling drops below its limit and SS_done clears on its own.
+    */
+
+    configure(2, W_TB'(MIN_TB));
+    set_state(1'b1, 1'b0);
+    repeat (2) @(posedge clk);
+    do_reset();
+    go_idle();
+
     finish_run("normal end");
 
```

Agent's note: I wrote only out/tb_additions/soft_start_tb.sv, a full copy of the testbench with group 18 inserted before finish_run. No existing line was changed. I could not run anything, so nothing is verified. Whether this kills the mutant depends on how the RTL computes SS_done, which I can't see. If the mutant still survives, the likely cause is that SS_done is held low by something other than that reset branch. The designer should then decide whether to raise it as an RTL change request.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 6 turns, 60338 in / 3129 out, $0.153; attempt 2: 7 turns, 102308 in / 12234 out, $0.282

Testbench on the real RTL with the new checkers: survived, 20 SVA covers hit.
