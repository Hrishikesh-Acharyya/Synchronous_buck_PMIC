# Gap closure for `strike_counter` - 2026-12-03 - commit e2d263a

Scratch run: `2026-12-03_171544_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | strike_counter.63.BDL.1, strike_counter.63.CSK.1, strike_counter.65.CST.1, strike_counter.65.SDL.1, strike_counter.66.CST.1, strike_counter.66.SDL.1, strike_counter.165.CSK.1, strike_counter.167.CST.1, strike_counter.167.SDL.1 | checker_and_stimulus | a_entry_after_release, c_entry_after_release |
| 2 | strike_counter.143.AIM.34 | checker_and_stimulus | a_latch_survives_clean_run, c_latch_survives_clean_run |
| 3 | strike_counter.140.AIM.29 | checker_and_stimulus | a_forgiven_despite_trip, c_forgiven_despite_trip |

- group 1: New TB group 14 applies a reset in the middle of a run with run_active high. It keeps clocking switching cycles while reset is held, then releases reset with hiccup_active already high and pwm_sync low. a_entry_after_release requires strike_level to be 1 after that first post-release edge. The checker's own delay copy is cleared by reset, so it sees an entry there. A DUT whose hiccup_active_d is not cleared, or whose reset branch is empty or never taken, keeps hiccup_active_d high and misses the entry, so the count stays 0 and the assertion fires. Group 14 then runs CLEAN_TB-1 clean cycles after the reset. The existing a_clear_earned and a_clean_run_clears would fire if a clean_counter that was not cleared, or was reset to 1, completed the run early. The 66.* pwm_sync_d mutants are probably not observable at the ports. A one-edge-early fall would only land in S_HICCUP, where the clean run is not counted, and after a reset the strike count is 0, so a spurious clean-run completion has nothing to clear. The 165/167 clean_counter mutants are also only observable if the RTL does not zero clean_counter outside S_RUN. These may stay surviving. I cannot see the RTL, so this is not confirmed.

- group 2: New TB group 15 does a reset, then three hiccups with max_strikes 3. The latch trips and the count is 3. A full clean run of CLEAN_TB+1 cycles follows. a_latch_survives_clean_run says that when latch_assert is high in S_RUN with the clean run due, it is still high on the next edge. A mutant that clears latch_assert along with the strikes fails this, and the existing a_latch_held would also fire. The cover requires a non-zero count at the due edge, so it is only hit when forgiveness really clears strikes.

- group 3: New TB group 16 does a reset and one hiccup, then CLEAN_TB-1 clean cycles. It then drives the fifth pwm_sync fall and a one-clock window_trip on the next edge, which is the edge the checker model shows as due. a_forgiven_despite_trip requires strike_level to be 0 after that edge. A mutant where the trip cancels the already-earned forgiveness leaves the count at 1 and fails. The cover requires a non-zero count with run_active, window_trip and the run due on the same edge. The timing follows the checker's clean_run_due model, which group 9 of the existing testbench already uses. If the RTL clears on the fall edge itself, this timing would need rechecking in the simulator.

## Checker additions

```diff
--- a/sva/protect/strike_counter_sva.sv
+++ b/sva/protect/strike_counter_sva.sv
@@ -554,4 +554,101 @@
 */
 
+// Gap closure: groups 1, 2, 3 of the strike_counter gap decisions
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 9 (gap group 1):
+         THE FIRST EDGE AFTER RESET STILL COUNTS AN ENTRY. When reset is
+         released with hiccup_active already high, the first edge sees a
+         hiccup entry (the delayed copy was cleared by reset), so the count
+         is 1 after it. A DUT whose hiccup_active delay flop was not cleared
+         by reset keeps the pre-reset high level, misses the entry and leaves
+         the count at 0. Needs a reset applied while hiccup_active is high.
+*/
+
+property p_entry_after_release;
+
+  @(posedge clk) disable iff (!rst_n)
+    (!out_of_reset && hiccup_active) |=> (out_of_reset -> (strike_level == STRIKE_W'(1)));
+
+endproperty
+
+a_entry_after_release: assert property (p_entry_after_release)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_entry_after_release: hiccup held through reset release, strike_level = %0d, expected 1",
+      strike_level));
+
+  end
+
+c_entry_after_release: cover property (@(posedge clk) disable iff (!rst_n)
+    !out_of_reset && hiccup_active);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 10 (gap group 2):
+         A CLEAN RUN DOES NOT UN-LATCH. On the edge a clean run completes with
+         strikes forgiven, latch_assert, if high, stays high: forgiveness
+         clears the count only, and reset alone clears the latch. Group 6
+         states the same hold in general; this one names the completion edge
+         and needs a clean run after the latch has tripped.
+*/
+
+property p_latch_survives_clean_run;
+
+  @(posedge clk) disable iff (!rst_n)
+    (latch_assert && run_active && clean_run_due) |=> (out_of_reset -> latch_assert);
+
+endproperty
+
+a_latch_survives_clean_run: assert property (p_latch_survives_clean_run)
+  else begin
+
+    sva_pkg::note_failure("a_latch_survives_clean_run: latch_assert fell when a clean run completed");
+
+  end
+
+c_latch_survives_clean_run: cover property (@(posedge clk) disable iff (!rst_n)
+    latch_assert && run_active && clean_run_due && (strike_level != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 11 (gap group 3):
+         A TRIP ON THE COMPLETING CLOCK DOES NOT CANCEL THE FORGIVENESS. The
+         clean run had already reached its target when window_trip arrived on
+         that same clock, so the count still goes to zero after the edge. A
+         trip breaks a streak still in progress, not one already earned.
+*/
+
+property p_forgiven_despite_trip;
+
+  @(posedge clk) disable iff (!rst_n)
+    (run_active && window_trip && clean_run_due && !entry)
+      |=> (out_of_reset -> (strike_level == '0));
+
+endproperty
+
+a_forgiven_despite_trip: assert property (p_forgiven_despite_trip)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_forgiven_despite_trip: window_trip on the completing clock, strike_level still %0d",
+      strike_level));
+
+  end
+
+c_forgiven_despite_trip: cover property (@(posedge clk) disable iff (!rst_n)
+    run_active && window_trip && clean_run_due && !entry && (strike_level != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/strike_counter_tb.sv
+++ b/tb/protect/strike_counter_tb.sv
@@ -534,4 +534,74 @@
     repeat (2) @(posedge clk);
 
+    /*
+    Group 14: reset in the middle of a run, released into a hiccup.
+    ---
+    One strike and three clean cycles, then reset asserted with run_active
+    high and two more switching cycles driven while it is held, so any delay
+    flop or clean-run counter that reset fails to clear keeps counting. Reset
+    is released with pwm_sync low and hiccup_active already high: the first
+    edge must count an entry, so the count reads 1 (a_entry_after_release).
+    Then four clean cycles of a target of five: no clear, which a clean-run
+    counter surviving the reset would give early (a_clear_earned).
+    */
+
+    do_reset();
+    hiccup();
+    run_cycles(3);
+    rst_n = 1'b1;
+    #1;
+    rst_n = 1'b0;
+    repeat (2) drive_cycle();
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS);
+    pwm_sync      = 1'b0;
+    run_active    = 1'b0;
+    hiccup_active = 1'b1;
+    rst_n         = 1'b1;
+    repeat (3) @(posedge clk);
+    set_state(1'b0, 1'b0);
+    @(posedge clk);
+    run_cycles(CLEAN_TB - 1);
+    set_state(1'b0, 1'b0);
+    @(posedge clk);
+
+    /*
+    Group 15: a clean run after the latch has tripped.
+    ---
+    max_strikes 3, three hiccups trip the latch with the count at 3, then a
+    full clean run clears the count. latch_assert must stay high through it
+    and after: forgiveness clears strikes only, reset alone clears the latch.
+    Exercises a_latch_survives_clean_run and a_latch_held.
+    */
+
+    do_reset();
+    set_max(2'd3);
+    repeat (3) hiccup();
+    run_cycles(CLEAN_TB + 1);
+    set_state(1'b0, 1'b0);
+    repeat (2) @(posedge clk);
+
+    /*
+    Group 16: a window_trip on the clock the clean run completes.
+    ---
+    One strike, then a clean run whose fifth fall is followed by a one-clock
+    window_trip on the very edge the run is due. The streak was already
+    earned, so the count must still clear. Exercises a_forgiven_despite_trip.
+    */
+
+    do_reset();
+    hiccup();
+    run_cycles(CLEAN_TB - 1);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS) window_trip = 1'b1;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS) window_trip = 1'b0;
+    set_state(1'b0, 1'b0);
+    repeat (2) @(posedge clk);
+
     finish_run("normal end");
 
```

Agent's note: I could not run anything here, so none of this is simulated. Nothing in the existing checker was changed. The checker file adds three PAC groups (9 to 11) under the "Gap closure" comment. The testbench file inserts groups 14 to 16 before finish_run, with every existing line kept. The new groups also run against dut_pkg, which is harmless because its clean-run target is huge. Group 1 is the least certain. The hiccup_active_d reset mutants (lines 63 and 65) should die. The pwm_sync_d mutants (line 66) and the clean_counter mutants (lines 165 and 167) are likely unobservable at the ports. A reset zeroes the strike count, and strikes can only be re-earned by leaving S_RUN, which clears the clean counter anyway. I made no RTL change request, but the designer may want to review those mutants as equivalent.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 9 turns, 176609 in / 30693 out, $0.544

Testbench on the real RTL with the new checkers: survived, 20 SVA covers hit.
