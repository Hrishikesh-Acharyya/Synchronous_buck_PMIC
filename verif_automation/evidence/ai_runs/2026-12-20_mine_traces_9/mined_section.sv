/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M4, M5, M17, M19 (judged intended) of the
         strike_counter trace-mining run (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M4):
         pwm_sync_d, the stored half of the cycle-boundary detector, holds the
         value pwm_sync had on the previous clock on every clock out of reset,
         in every supervisor state. A copy that froze outside S_RUN, or lagged,
         would start a run comparing against a stale level and add or drop a
         clean cycle; group 12 checks only its reset value. Trace mining found
         the relation on every counted clock pair of eight traces (648,760).
*/

// mined: past `pwm_sync_d == $past(pwm_sync)`, support 648760 (tested on
// testbench 90400, shadow 11911, shadow_r2 23869, shadow_r3 47652, shadow_r4
// 95305, shadow_r5 127074, shadow_r6 127148, shadow_r7 127037 clocks)

property p_pwm_sync_d_is_last_pwm_sync;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && out_of_reset |-> (dut_pwm_sync_d == $past(pwm_sync));

endproperty

a_pwm_sync_d_is_last_pwm_sync: assert property (p_pwm_sync_d_is_last_pwm_sync)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pwm_sync_d_is_last_pwm_sync: pwm_sync_d is not the value pwm_sync had on the previous clock"));

  end

c_pwm_sync_d_is_last_pwm_sync: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && out_of_reset && dut_pwm_sync_d && !pwm_sync);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14 (trace-mined candidate M5):
         The DUT's clean-run count equals the checker's own count of pwm_sync
         falling edges seen in S_RUN with no window_trip, cleared on either
         break and held at clean_run_target, on every clock. This checks the
         cycle-boundary pulse pwm_fall and the counter it drives, which the
         strike groups see only on the clock a clean run completes with strikes
         held: a spurious or missing boundary, a boundary that wins over the
         streak break, or a count that does not hold at its target fails here
         at once. Restated from the trace-mined pwm_fall == $fell(pwm_sync)
         (648,760 clock pairs), which has no checker port.
*/

// mined: past `pwm_fall == $fell(pwm_sync)`, support 648760 (tested on
// testbench 90400, shadow 11911, shadow_r2 23869, shadow_r3 47652, shadow_r4
// 95305, shadow_r5 127074, shadow_r6 127148, shadow_r7 127037 clocks)

property p_clean_counter_matches_model;

  @(posedge clk) disable iff (!rst_n)
    dut_clean_counter == clean_cycles;

endproperty

a_clean_counter_matches_model: assert property (p_clean_counter_matches_model)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_clean_counter_matches_model: clean_counter differs from the checker count of fault-free switching cycles"));

  end

c_clean_counter_matches_model: cover property (@(posedge clk) disable iff (!rst_n)
  run_active && !window_trip && fall && clean_run_due);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15 (trace-mined candidate M17):
         The clean-run count changes only on the clock after a pwm_sync falling
         edge (a counted cycle) or after a streak break (run_active low or
         window_trip high, which clear it). A count that moved with no
         boundary, counted clocks, or stepped on its own would forgive strikes
         on a run that was not clean. Trace mining found every one of 10,395
         changes of the count within a clock of an input change.
*/

// mined: changes_need_input `clean_counter changes only within 1 clock of a
// change of an input`, support 10395 (tested on testbench 90400, shadow 11911,
// shadow_r2 23869, shadow_r3 47652, shadow_r4 95305, shadow_r5 127074,
// shadow_r6 127148, shadow_r7 127037 clocks)

property p_clean_counter_moves_on_cause;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && out_of_reset && $changed(dut_clean_counter)) |-> $past(fall || !run_active || window_trip);

endproperty

a_clean_counter_moves_on_cause: assert property (p_clean_counter_moves_on_cause)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_clean_counter_moves_on_cause: clean_counter changed without a switching-cycle boundary or a streak break"));

  end

c_clean_counter_moves_on_cause: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && out_of_reset && $changed(dut_clean_counter) && (dut_clean_counter != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16 (trace-mined candidate M19):
         The clean-run count only holds, adds one on a counted cycle, or clears
         to zero on a streak break; it never loads, skips or counts down. A
         step of more than one would forgive strikes early. Trace mining found
         8,916 increments and 1,479 clears and no other step over eight traces.
*/

// mined: counter_step `clean_counter steps only by hold, +1, clear to 0`,
// support 8916 (tested on testbench 90400, shadow 11911, shadow_r2 23869,
// shadow_r3 47652, shadow_r4 95305, shadow_r5 127074, shadow_r6 127148,
// shadow_r7 127037 clocks)

property p_clean_counter_steps;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && out_of_reset |-> ((dut_clean_counter == $past(dut_clean_counter)) || (dut_clean_counter == $past(dut_clean_counter) + 1'b1) || (dut_clean_counter == '0));

endproperty

a_clean_counter_steps: assert property (p_clean_counter_steps)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_clean_counter_steps: clean_counter stepped by something other than hold, plus one or a clear"));

  end

c_clean_counter_steps: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && out_of_reset && (dut_clean_counter == $past(dut_clean_counter) + 1'b1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

