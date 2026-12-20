/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M9, M10 (judged intended) of the pwm_mask trace-mining
         run (make mine), by the mine_traces task, passed by its gate: lint
         clean, the module's testbench passing on the real RTL, every cover
         hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (trace-mined candidate M9):
         The on-time count only holds, adds one on a high clock below the
         ceiling, or clears to zero in the low phase; it never loads, jumps or
         counts down. A count that skipped ahead would cut a pulse early and
         one pulled back would let it run late. Trace mining found 37,567
         increments and 4,689 clears and no other step over four traces.
*/

// mined: counter_step `run_counter steps only by hold, +1, clear to 0`,
// support 37567 (tested on testbench 285, shadow 15962, shadow_r2 31926,
// shadow_r3 63856 clocks)

property p_run_counter_steps;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> ((dut_run_counter == $past(dut_run_counter)) || (dut_run_counter == $past(dut_run_counter) + 1'b1) || (dut_run_counter == '0));

endproperty

a_run_counter_steps: assert property (p_run_counter_steps)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_run_counter_steps: run_counter stepped by something other than hold, plus one or a clear"));

  end

c_run_counter_steps: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && (dut_run_counter == $past(dut_run_counter) + 1'b1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 8 (trace-mined candidate M10):
         Once the on-time count has reached the ceiling - or a ceiling lowered
         mid-pulse has dropped below it - it holds until the low phase clears
         it: it neither counts on (and wraps, which could re-open the envelope
         on a stuck-high input) nor is pulled to the new ceiling. Restated from
         the trace-mined saturation of run_counter at 96, the testbench's
         largest ceiling, over max_on_counts. The cover is the lowered-ceiling
         case.
*/

// mined: counter_bound `run_counter saturates at 96: from there it only holds
// or clears`, support 48 (tested on testbench 285, shadow 15962, shadow_r2
// 31926, shadow_r3 63856 clocks)

property p_run_counter_holds_at_ceiling;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && ($past(dut_run_counter) >= $past(max_on_counts))) |-> ((dut_run_counter == $past(dut_run_counter)) || (dut_run_counter == '0));

endproperty

a_run_counter_holds_at_ceiling: assert property (p_run_counter_holds_at_ceiling)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_run_counter_holds_at_ceiling: run_counter moved from at or past the ceiling other than by holding or clearing"));

  end

c_run_counter_holds_at_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $past(pwm_sync) && ($past(dut_run_counter) > $past(max_on_counts)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

