/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidate M13 (judged intended) of the fault_LED trace-mining run
         2026-12-21_194605_mine_traces (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M13 of
         run 2026-12-21_194605_mine_traces):
         BLINK TIMEBASE, FIRST STEP OUT OF RESET. On the edge after the first
         edge that samples rst_n high, the counter and blink have moved exactly
         as groups 7 and 8 require of every other step: the counter by one
         below BLINK_MAX and to zero at it, blink held below BLINK_MAX and
         inverted at it. Groups 7 and 8 start their antecedents with
         $past(rst_n), so the attempt on the first edge after a release never
         fires and this one step was checked by nothing. With group 9 (counter
         and blink clear in reset) it gives the header's promise that the blink
         starts low and rises on the (LED_BLINK_HALF_CLKS+1)-th edge that
         samples rst_n high, for any LED_BLINK_HALF_CLKS.
*/

// mined: after_reset `!blink holds on the first 4 clocks after every reset
// release`, support 132 (tested on testbench 220, shadow 7992, shadow_r2
// 15993, shadow_r3 31993 clocks)

property p_blink_first_step_after_release;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !$past(rst_n, 2) |-> (dut_blink_counter == (($past(dut_blink_counter) == BLINK_MAX) ? BLINK_W'(0) : ($past(dut_blink_counter) + 1'b1))) && (dut_blink == (($past(dut_blink_counter) == BLINK_MAX) ? !$past(dut_blink) : $past(dut_blink)));

endproperty

a_blink_first_step_after_release: assert property (p_blink_first_step_after_release)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_blink_first_step_after_release: the blink timebase took a wrong first step out of reset"));

  end

c_blink_first_step_after_release: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && !$past(rst_n, 2));

/*
////////////////////////////////////////////////////////////////////////////////
*/

