# Gap closure for `soft_start` - 2026-12-03 - commit e2d263a

Scratch run: `2026-12-03_171327_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | soft_start.62.CSK.1, soft_start.64.SDL.1, soft_start.115.SDL.1, soft_start.117.SDL.1 | stimulus_added | - |
| 2 | soft_start.152.AIM.43 | unclosable | - |

- group 1: Existing checkers already catch these faults once a mid-run reset is driven, so no new checker was written. Group 15 resets after 2 falls of a 3-fall window with ss_active high, then drives one fall. A cycle_counter that kept its count steps the ceiling early, and a_ceiling_moves_by_known_path fires because the checker's own window count says no window completed. Group 16 resets after SS_done has risen. A missing SS_done clear leaves it high inside the reset, and a_reset_floor fires. Group 17 applies reset with pwm_sync high and releases it with pwm_sync low, at one cycle per step. A pwm_sync_d flop that keeps its 1 reads a fall on the first clock and steps the ceiling. The checker's pwm_sync_q is reset to 0, so a_ceiling_moves_by_known_path fires. The `if (1'b0)` mutant never resets anything, so all three catch it as well.

- group 2: The mutant differs from the real design only when cycles_per_step is lowered below the running window count while ss_active is high. That breaks the input contract a_contract_step_stable, because reg_file writes cycles_per_step only in S_OFF and it is stable for a whole ramp. A testbench that drove it would fail the real design, which rule 11 rejects. The existing a_ceiling_moves_by_known_path and a_window_steps_ceiling would already fire on the mutant's early steps if it were driven, so no checker is missing. Under the contract the two step tests are equivalent. This is an equivalent or accepted survivor, not something to close with a checker. The RTL could instead use `==` in the step test, but that is a designer decision.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/soft_start_tb.sv
+++ b/tb/protect/soft_start_tb.sv
@@ -363,4 +363,26 @@
 endtask
 
+task automatic reset_pwm_high();
+
+    /*
+    Purpose:
+    ---
+    reset_pwm_high: a reset applied while pwm_sync is high, with pwm_sync
+    dropped during the reset and still low at release. A pwm_sync history
+    flop that does not clear then holds 1 across the reset, and the first
+    clock after release reads a falling edge that never happened.
+    */
+
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    repeat (2) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b0;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    repeat (2) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b1;
+    repeat (RESET_CLKS) @(posedge clk);
+
+endtask
+
 
 initial begin
@@ -604,4 +626,52 @@
     go_idle();
 
+    /*
+    Group 15: reset mid-window, step counter must clear.
+    ---
+    Gap group 1. Three cycles a step, two falls into the first window, then a
+    reset with ss_active still high. After it the ceiling must still be at
+    the floor: one fall is one fall into a fresh window, not the completing
+    one. A step counter that kept its count across the reset steps at once,
+    which a_ceiling_moves_by_known_path sees as a move with no completed
+    window.
+    */
+
+    configure(3, 7);
+    set_state(1'b1, 1'b0);
+    repeat (2) drive_cycle();
+    do_reset();
+    drive_cycle();
+    go_idle();
+
+    /*
+    Group 16: reset with SS_done high.
+    ---
+    Gap group 1. Ramp to done, then reset with ss_active still high. SS_done
+    must be low for as long as reset is held; a_reset_floor reads it on the
+    clocks inside the reset. Also takes the reset path in a state where it
+    changes something.
+    */
+
+    configure(1, 4);
+    set_state(1'b1, 1'b0);
+    ramp_to_done(20, cycles);
+    do_reset();
+    go_idle();
+
+    /*
+    Group 17: reset with pwm_sync high, released with it low.
+    ---
+    Gap group 1. A ramp at one cycle a step, pwm_sync high when reset hits
+    and low when it ends. No fall happened in the checker's view, so the
+    ceiling must stay at the floor; a pwm_sync history flop that kept its 1
+    through the reset reads a fall on the first clock and steps.
+    */
+
+    configure(1, 7);
+    set_state(1'b1, 1'b0);
+    reset_pwm_high();
+    repeat (2) drive_cycle();
+    go_idle();
+
     finish_run("normal end");
 
```

Agent's note: Only out/tb_additions/soft_start_tb.sv was written. It adds the task reset_pwm_high after ramp_to_done and groups 15 to 17 after group 14. No existing line was changed. No checker file was written because no new check is needed for group 1. I did not run the simulation, so the claim that groups 15 to 17 kill the mutants is untested. It rests on the checker's existing assertions as I read them. It also assumes the RTL's pwm_sync_d, cycle_counter and SS_done flops hold their values while rst_n is low in the mutants. Group 17 relies on pwm_sync_d being frozen at 1 through the reset. The watchdog allows 3000 clocks and the three groups add about 100 clocks to a run of roughly 900, so it still fits. The header comment about the longest stretch is unchanged.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 8 turns, 60147 in / 14310 out, $0.264

Testbench on the real RTL with the new checkers: survived, 20 SVA covers hit.
