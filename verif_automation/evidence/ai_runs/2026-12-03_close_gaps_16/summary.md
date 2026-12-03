# Gap closure for `soft_start` - 2026-12-03 - commit 9973be0

Scratch run: `2026-12-03_191909_close_gaps`. Models: claude-opus-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | soft_start.62.CSK.1 | stimulus_added | a_reset_floor, a_ceiling_moves_by_known_path, a_step_waits_whole_window |
| 2 | soft_start.152.AIM.43 | checker_and_stimulus | a_step_waits_whole_window, c_step_waits_whole_window, c_step_lowered_between_ramps |

- group 1: Testbench group 18 puts a whole switching cycle inside a held reset, with ss_active high and cycles_per_step = 3. It drives one fall before the reset, one during it and one after release. The real design holds its step counter and pwm_sync history at reset while rst_n is low, so the fall after release is the first of a fresh window and nothing moves. The mutant skips the reset branch and counts the fall inside the reset, so the fall after release completes its window and the ceiling steps. The checker's own window counter is held at reset, so it sees no completed window: a_ceiling_moves_by_known_path and the new a_step_waits_whole_window both fail. a_reset_floor reads SS_done and the ceiling on every clock of the reset.

- group 2: New checker group 11 keeps its own count of falls since S_SS entry or since the last step it saw land. Unlike falls_in_window, a completed window does not restart it. It saturates. The assertion: every +1 step in S_SS lands on a fall that is at least the cycles_per_step-th in that count, so the ceiling never steps twice within one programmed window. Testbench group 19 starts from do_reset. It runs cycles_per_step = 3 with two falls (count 2), leaves the ramp part-way with go_idle, and lowers cycles_per_step to 2 while idle; that is legal, because a_contract_step_stable binds only while ss_active stays high. It then starts a new ramp and drives one fall. The mutant's >= step test fires on the stale count of 2, at or past the new terminal value of 1. The checker's count is 0, so a_step_waits_whole_window fails, and so does a_ceiling_moves_by_known_path. The group leaves S_SS after that one fall, before the checker's own window of 2 completes, then resets. So the unmodified design cannot fail an assertion there, whether its counter is stale or not.

## Checker additions

```diff
--- a/sva/protect/soft_start_sva.sv
+++ b/sva/protect/soft_start_sva.sv
@@ -610,4 +610,142 @@
 */
 
+// Gap closure: groups 2 of the soft_start gap decisions
+
+// ss_active_q: ss_active at the previous edge, the checker's own copy
+logic ss_active_q;
+// ceiling_q: max_on_counts at the previous edge, the checker's own copy
+logic [ON_TIME_W-1:0] ceiling_q;
+// ceiling_stepped: the ceiling rose by exactly one count on the previous
+//                  edge, which was an S_SS edge - the only way it can rise
+//                  (group 5)
+logic ceiling_stepped;
+// falls_since_step: switching-cycle boundaries since the ramp started or the
+//                   ceiling last stepped. Unlike falls_in_window it is NOT
+//                   restarted by a completed window, only by a step it has
+//                   seen land, so it measures the spacing of the steps
+//                   themselves. Saturates at all ones, which is at or above
+//                   any programmed window.
+logic [pmic_types_pkg::CYC_STEP_W-1:0] falls_since_step;
+
+always_ff @(posedge clk or negedge rst_n) begin
+
+  /*
+  Purpose:
+  ---
+  One-clock copies of ss_active and the ceiling, so a step can be seen in
+  procedural code on the edge after it lands.
+  */
+
+  if (!rst_n) begin
+
+    ss_active_q <= 1'b0;
+    ceiling_q   <= MIN_CNT;
+
+  end
+
+  else begin
+
+    ss_active_q <= ss_active;
+    ceiling_q   <= max_on_counts;
+
+  end
+
+end
+
+always_comb begin
+
+  /*
+  Purpose:
+  ---
+  A step is the ceiling one count higher than it was, after an S_SS edge.
+  */
+
+  ceiling_stepped = ss_active_q && (max_on_counts == ceiling_q + 1'b1);
+
+end
+
+always_ff @(posedge clk or negedge rst_n) begin
+
+  /*
+  Purpose:
+  ---
+  Falls counted from S_SS entry or from the last step seen. A fall can never
+  arrive on the edge after the one it stepped on (pwm_sync must rise again
+  first), so clearing on the edge that sees the step loses no fall.
+  */
+
+  if (!rst_n) begin
+
+    falls_since_step <= '0;
+
+  end
+
+  else if (!ss_active) begin
+
+    falls_since_step <= '0;
+
+  end
+
+  else if (ceiling_stepped) begin
+
+    falls_since_step <= '0;
+
+  end
+
+  else if (fall && (falls_since_step != '1)) begin
+
+    falls_since_step <= falls_since_step + 1'b1;
+
+  end
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 11:
+         A STEP WAITS FOR A WHOLE PROGRAMMED WINDOW. Gap group 2. Every step
+         of the ceiling lands on a fall that is at least the cycles_per_step-th
+         since the ramp started or the previous step, so the ceiling never
+         steps twice within one window. A ramp left part-way, cycles_per_step
+         lowered while off (legal: a_contract_step_stable binds only while
+         ss_active stays high) and a new ramp started is where a DUT whose
+         window count survived the ramp end and whose step test reads "at or
+         past the terminal count" steps on every fall; this sees it on the
+         first such fall, counting from S_SS entry by itself. Group 5 rejects
+         a step with no completed window too, but against the checker's
+         window reference; this one bounds the step spacing directly.
+
+         Two covers: a step at all, and cycles_per_step lowered between two
+         ramps, the situation the gap needs (testbench group 19).
+*/
+
+property p_step_waits_whole_window;
+
+  @(posedge clk) disable iff (!rst_n)
+    (out_of_reset && ceiling_stepped) |->
+      $past(fall && (falls_since_step >= cycles_per_step - 1'b1));
+
+endproperty
+
+a_step_waits_whole_window: assert property (p_step_waits_whole_window)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_step_waits_whole_window: ceiling %0d -> %0d on fall %0d of a %0d-cycle window (fall seen = %b)",
+      ceiling_q, max_on_counts, $past(falls_since_step) + 1'b1,
+      $past(cycles_per_step), $past(fall)));
+
+  end
+
+c_step_waits_whole_window: cover property (@(posedge clk) disable iff (!rst_n)
+    out_of_reset && ceiling_stepped);
+
+c_step_lowered_between_ramps: cover property (@(posedge clk) disable iff (!rst_n)
+    out_of_reset && !ss_active && !run_active
+      && (cycles_per_step < $past(cycles_per_step)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/soft_start_tb.sv
+++ b/tb/protect/soft_start_tb.sv
@@ -674,4 +674,56 @@
     go_idle();
 
+    /*
+    Group 18: a whole switching cycle inside a held reset.
+    ---
+    Gap group 1. Three cycles a step, one fall into the first window, then
+    reset held low across a complete switching cycle with ss_active high,
+    and one fall after release. Reset must hold the step counter and the
+    pwm_sync history at their reset values for as long as it is low, not
+    only on its falling edge: a counter that kept counting the fall inside
+    the reset reaches the window's end on the first fall after release and
+    steps, which a_ceiling_moves_by_known_path and a_step_waits_whole_window
+    see as a step with no completed window. a_reset_floor reads SS_done and
+    the ceiling on every clock of the reset.
+    */
+
+    configure(3, 7);
+    set_state(1'b1, 1'b0);
+    drive_cycle();
+    #(DRIVE_OFFSET_NS) rst_n = 1'b0;
+    drive_cycle();
+    #(DRIVE_OFFSET_NS) rst_n = 1'b1;
+    repeat (RESET_CLKS) @(posedge clk);
+    drive_cycle();
+    go_idle();
+
+    /*
+    Group 19: cycles_per_step lowered below a part-way window count.
+    ---
+    Gap group 2. From a clean reset, three cycles a step and two falls into
+    the first window, then the ramp is left part-way (a hiccup or disable)
+    and, while off, cycles_per_step is lowered to 2 - legal: reg_file
+    accepts it in S_OFF, and a_contract_step_stable binds only while
+    ss_active stays high (lights c_step_lowered_between_ramps). A window
+    count not cleared at the ramp end starts the new ramp at 2, past the new
+    terminal count of 1. One fall into the new ramp is never a whole window
+    of 2, so the ceiling must not move: a step test reading "at or past the
+    terminal count" steps here, which a_step_waits_whole_window and
+    a_ceiling_moves_by_known_path see. The ramp is left after that one fall,
+    before the checker's own window completes, and a reset follows so no
+    stale count reaches anything after this group.
+    */
+
+    do_reset();
+    configure(3, 7);
+    set_state(1'b1, 1'b0);
+    repeat (2) drive_cycle();
+    go_idle();
+    configure(2, 7);
+    set_state(1'b1, 1'b0);
+    drive_cycle();
+    go_idle();
+    do_reset();
+
     finish_run("normal end");
 
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

(none)

Agent's note: Only additions were made. The checker gets a closure section with PAC group 11 just before endmodule. The testbench gets groups 18 and 19, inserted just before finish_run; no existing line was changed.

Group 1: I expect this mutant to be killed already. Testbench groups 15-17 (already in the file, marked Gap group 1) put a reset in the middle of a run, and a_reset_floor and a_ceiling_moves_by_known_path should see the fault there. The gap decision describes a reset only at time zero, so it may have been written before those groups existed. Group 18 is a second way to kill it (a fall counted inside a held reset). If close_mutate shows the mutant already dead without group 18, that group can be dropped.

Group 2, a doubt about whether the situation can occur: in the existing testbench, group 15 leaves a ramp at cycles_per_step = 3 with a counter value of 1. Group 16 then starts a ramp at cycles_per_step = 1 with no reset and no finished ramp in between. If the RTL's window counter really survived going idle and wrapped only on equality, the unmodified design would stall that ramp, and a_window_steps_ceiling would fail on the real design. Since the testbench passes, the RTL seems to clear the count when the ramp is left (or when the next one starts). In that case the mutant cannot be reached through idle, and group 19 will not kill it, though group 19 is safe either way.

If the count really does survive, the unmodified RTL has its own fault: a new ramp with a lowered cycles_per_step stalls for up to 2^CYC_STEP_W falls. The designer may want that as an entry in rtl_change_requests.

If close_mutate does not kill soft_start.152.AIM.43, I recommend reclassifying it as equivalent in reachable behaviour, not forcing a check onto it.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 10 turns, 290333 in / 47119 out, $1.666

Testbench on the real RTL with the new checkers: survived, 22 SVA covers hit.

## Designer edit after the run

The designer added testbench group 20 by hand (pwm_sync held high through a reset and dropped on the release clock) for soft_start.62.CSK.1, which the agent's group 18 did not reach, then re-ran the gate (make close_recheck: passed) and make close_mutate: 62.CSK.1 killed by a_step_waits_whole_window. The edited file is in out_designer_edit/. soft_start.152.AIM.43 was then decided equivalent (no legal path: the window count is cleared in S_OFF and S_HICCUP, the only states where cycles_per_step can change).
