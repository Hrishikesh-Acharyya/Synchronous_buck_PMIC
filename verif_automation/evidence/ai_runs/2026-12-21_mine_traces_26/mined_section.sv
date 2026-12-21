// Trace-mined checkers, continued: candidate M6 (judged intended) of the
// pwm_mask trace-mining run 2026-12-21_201743_mine_traces (make mine), passed
// by the mine_traces gate. Every line above is unchanged.

/*
Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M6 of
         run 2026-12-21_201743_mine_traces):
         The on-time count moves only in two ways: it clears in the low phase,
         and it adds one on a high clock below the ceiling. Once a pulse has
         reached the ceiling - or a ceiling lowered mid-pulse has dropped below
         the count - the count holds until pwm_sync goes low; it neither
         restarts from zero nor moves while pwm_sync stays high, so the
         envelope cannot re-open within the pulse. Group 8 accepts a clear from
         the ceiling, which is right for the low phase but not while the pulse
         continues. The cover is the step that reaches the ceiling.
*/

// mined: changes_with `run_counter changes only on a clock where
// pulse_allowed`, support 42256 (tested on testbench 285, shadow 15962,
// shadow_r2 31926, shadow_r3 63856 clocks); restated: restated: pulse_allowed
// as $past((pwm_sync ? ((dut_run_counter < max_on_counts) ? 1 : 0) : 1))
// (pulse_allowed defined by its RTL expression, confirmed on every trace)

property p_run_counter_moves_only_below_ceiling;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && $changed(dut_run_counter) |-> $past(!pwm_sync || (dut_run_counter < max_on_counts));

endproperty

a_run_counter_moves_only_below_ceiling: assert property (p_run_counter_moves_only_below_ceiling)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_run_counter_moves_only_below_ceiling: run_counter changed on the clock after pwm_sync was high with the count at or past the ceiling"));

  end

c_run_counter_moves_only_below_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_run_counter) && $past(pwm_sync) && (dut_run_counter == max_on_counts));

/*
////////////////////////////////////////////////////////////////////////////////
*/

