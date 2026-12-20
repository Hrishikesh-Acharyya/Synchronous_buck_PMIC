/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M1, M5, M16, M22 (judged intended) of the
         input_debounce trace-mining run (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 6 (trace-mined candidate M1):
         The disagreement counter never exceeds the longer qualification time
         less one. The count clears on the edge it reaches its window's target
         (the edge flag_out flips on) and a window keeps one target from start
         to end, so a value of CNT_MAX or more means a count that ran past its
         target or was never cleared. Groups 3, 4 and gap 2 time the flips with
         the checker's own hold_count, so a DUT counter that overruns while
         flag_out still flips on time passed them.
*/

// mined: range `disagree_counter <= 7`, support 83481 (tested on testbench
// 123, shadow 11890, shadow_r2 23814, shadow_r3 47654 clocks)

property p_counter_below_cnt_max;

  @(posedge clk) disable iff (!rst_n)
    dut_disagree_counter <= CNT_W'(CNT_MAX - 1);

endproperty

a_counter_below_cnt_max: assert property (p_counter_below_cnt_max)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_counter_below_cnt_max: disagree_counter is above CNT_MAX - 1, past the end of any qualification window"));

  end

c_counter_below_cnt_max: cover property (@(posedge clk) disable iff (!rst_n)
  dut_disagree_counter == CNT_W'(CNT_MAX - 1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (trace-mined candidate M5):
         A disagreement count of RELEASE_CLKS or more can only belong to an
         assert qualification in progress, so flag_out is low. A release window
         clears its count on the edge it reaches RELEASE_CLKS - 1, the edge
         flag_out falls, so a release count that ran on past its target - or a
         count left from an assert window after flag_out rose - shows here on
         the clock it appears, before any flip is mistimed.
*/

// mined: implies `(disagree_counter == RELEASE_CLKS) -> !flag_out`, support
// 2075 (antecedent held on testbench 5, shadow 284, shadow_r2 609, shadow_r3
// 1177 clocks)

property p_long_count_is_assert_window;

  @(posedge clk) disable iff (!rst_n)
    (dut_disagree_counter >= CNT_W'(RELEASE_CLKS)) |-> !flag_out;

endproperty

a_long_count_is_assert_window: assert property (p_long_count_is_assert_window)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_long_count_is_assert_window: disagree_counter is at or above RELEASE_CLKS with flag_out high, a release window that ran past its target"));

  end

c_long_count_is_assert_window: cover property (@(posedge clk) disable iff (!rst_n)
  dut_disagree_counter >= CNT_W'(RELEASE_CLKS));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 8 (trace-mined candidate M16):
         The qualification window that earns a flip is spent by it: the
         disagreement counter clears on the edge flag_out changes, so the next
         window, even one that starts on the very next clock with flag_in
         reversing, has to earn its full qualification time. A count carried
         over shows here on the flip itself, whatever flag_in does next.
*/

// mined: changes_with `flag_out changes only on a clock where
// (disagree_counter == 3'd0)`, support 3200 (tested on testbench 123, shadow
// 11890, shadow_r2 23814, shadow_r3 47654 clocks)

property p_counter_clear_on_flip;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $changed(flag_out)) |-> (dut_disagree_counter == '0);

endproperty

a_counter_clear_on_flip: assert property (p_counter_clear_on_flip)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_counter_clear_on_flip: flag_out flipped but disagree_counter was not cleared on the same edge"));

  end

c_counter_clear_on_flip: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(flag_out));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (trace-mined candidate M22):
         The disagreement counter moves by exactly one of two steps on every
         edge: +1 while flag_in keeps disagreeing below the window's target, or
         back to 0 on agreement or at the target. It never holds a non-zero
         count, never skips and never decrements, so a window's length is the
         count of consecutive disagreeing clocks, which is what the
         qualification time measures.
*/

// mined: counter_step `disagree_counter steps only by hold, +1, clear to 0`,
// support 20692 (tested on testbench 123, shadow 11890, shadow_r2 23814,
// shadow_r3 47654 clocks)

property p_counter_steps_or_clears;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> ((dut_disagree_counter == $past(dut_disagree_counter) + 1'b1) || (dut_disagree_counter == '0));

endproperty

a_counter_steps_or_clears: assert property (p_counter_steps_or_clears)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_counter_steps_or_clears: disagree_counter neither advanced by one nor cleared"));

  end

c_counter_steps_or_clears: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && (dut_disagree_counter == $past(dut_disagree_counter) + 1'b1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

