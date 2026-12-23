/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M13, M14, M15, M16, M18, M20 (judged intended) of the
         input_debounce trace-mining run (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M13):
         A release window whose own disagreement counter has reached
         RELEASE_CLKS - 1, with flag_in still low against flag_out high,
         releases flag_out on the next edge. This ties the DUT's counter, which
         the header names, to the flip it times: the flip-timing groups use the
         checker's own hold_count, so a counter whose terminal count stopped
         producing the flip, or a flip compare that read some other count,
         showed only where the two models disagreed.
*/

// mined: next_and `(!flag_in && (disagree_counter == 3)) |=> !flag_out`,
// support 1829 (tested on testbench 0, shadow 261, shadow_r2 538, shadow_r3
// 1030 clocks)

property p_release_terminal_count_flips;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && flag_out && !flag_in && (dut_disagree_counter == CNT_W'(RELEASE_CLKS - 1)) |=> (clks_since_release -> !flag_out);

endproperty

a_release_terminal_count_flips: assert property (p_release_terminal_count_flips)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_release_terminal_count_flips: disagree_counter reached RELEASE_CLKS - 1 with flag_in low against flag_out high, but flag_out did not release on the next edge"));

  end

c_release_terminal_count_flips: cover property (@(posedge clk) disable iff (!rst_n)
  flag_out && !flag_in && (dut_disagree_counter == CNT_W'(RELEASE_CLKS - 1)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M14):
         An assert window whose own disagreement counter has reached
         ASSERT_CLKS - 1, with flag_in still high against flag_out low, asserts
         flag_out on the next edge - the counter's terminal count is the
         qualification the header describes. Complements the release form and
         a_counter_clear_on_flip, which reads the counter after a flip but not
         the flip a terminal count owes.
*/

// mined: next_and `(flag_in && (disagree_counter == 7)) |=> flag_out`, support
// 1518 (tested on testbench 0, shadow 203, shadow_r2 450, shadow_r3 865
// clocks)

property p_assert_terminal_count_flips;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !flag_out && flag_in && (dut_disagree_counter == CNT_W'(ASSERT_CLKS - 1)) |=> (clks_since_release -> flag_out);

endproperty

a_assert_terminal_count_flips: assert property (p_assert_terminal_count_flips)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_assert_terminal_count_flips: disagree_counter reached ASSERT_CLKS - 1 with flag_in high against flag_out low, but flag_out did not assert on the next edge"));

  end

c_assert_terminal_count_flips: cover property (@(posedge clk) disable iff (!rst_n)
  !flag_out && flag_in && (dut_disagree_counter == CNT_W'(ASSERT_CLKS - 1)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12 (trace-mined candidate M15):
         With flag_in and flag_out both low there is no transition pending, and
         the disagreement counter is cleared on the next edge whatever it held,
         so a later assert must earn its whole ASSERT_CLKS from zero. A counter
         that kept or advanced a count through agreement would let separated
         glitches add up into a false assert - the false shutdown the header
         guards against.
*/

// mined: next_and `(!flag_in && !flag_out) |=> (disagree_counter == 0)`,
// support 33412 (tested on testbench 39, shadow 4625, shadow_r2 9316,
// shadow_r3 19432 clocks)

property p_agree_low_clears_counter;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && (!flag_in && !flag_out) |=> (dut_disagree_counter == '0);

endproperty

a_agree_low_clears_counter: assert property (p_agree_low_clears_counter)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_agree_low_clears_counter: flag_in agreed with flag_out low, but disagree_counter was not cleared on the next edge"));

  end

c_agree_low_clears_counter: cover property (@(posedge clk) disable iff (!rst_n)
  !flag_in && !flag_out && (dut_disagree_counter != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M16):
         While a transition is pending - flag_in differing from flag_out - and
         the count is still below the pending direction's target less one, the
         disagreement counter advances by exactly one each edge. Together with
         the clear on agreement and the flip at the terminal count, this pins
         the DUT's counter to the number of consecutive disagreeing clocks,
         which is what the qualification time measures.
*/

// mined: next_and `(flag_in && (disagree_counter == 5)) |=> (disagree_counter
// == 6)`, support 1807 (tested on testbench 0, shadow 243, shadow_r2 533,
// shadow_r3 1031 clocks)

property p_counter_counts_disagreement;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && (flag_in != flag_out) && (dut_disagree_counter < (flag_in ? CNT_W'(ASSERT_CLKS - 1) : CNT_W'(RELEASE_CLKS - 1))) |=> (clks_since_release -> (dut_disagree_counter == $past(dut_disagree_counter) + 1'b1));

endproperty

a_counter_counts_disagreement: assert property (p_counter_counts_disagreement)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_counter_counts_disagreement: flag_in disagreed with flag_out below the window target, but disagree_counter did not advance by one on the next edge"));

  end

c_counter_counts_disagreement: cover property (@(posedge clk) disable iff (!rst_n)
  (flag_in != flag_out) && (dut_disagree_counter < (flag_in ? CNT_W'(ASSERT_CLKS - 1) : CNT_W'(RELEASE_CLKS - 1))) && (dut_disagree_counter != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14 (trace-mined candidate M18):
         With flag_in and flag_out both high there is no transition pending,
         and the disagreement counter is cleared on the next edge, so a later
         release must earn its whole RELEASE_CLKS from zero and short low
         glitches on a faulted flag cannot add up into a false release.
*/

// mined: next_and `(flag_in && flag_out) |=> (disagree_counter == 0)`, support
// 25900 (tested on testbench 36, shadow 3911, shadow_r2 7377, shadow_r3 14576
// clocks)

property p_agree_high_clears_counter;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && (flag_in && flag_out) |=> (dut_disagree_counter == '0);

endproperty

a_agree_high_clears_counter: assert property (p_agree_high_clears_counter)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_agree_high_clears_counter: flag_in agreed with flag_out high, but disagree_counter was not cleared on the next edge"));

  end

c_agree_high_clears_counter: cover property (@(posedge clk) disable iff (!rst_n)
  flag_in && flag_out && (dut_disagree_counter != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15 (trace-mined candidate M20):
         An assert window abandoned past RELEASE_CLKS clocks - flag_in falling
         back while the count is already at or above the release target -
         clears the count on the next edge. A count carried over would already
         meet the release target and could flip flag_out with no release window
         behind it, which is the sharpest form of the glitch-accumulation the
         clear on agreement exists to stop.
*/

// mined: next_and `(!flag_in && (disagree_counter == RELEASE_CLKS)) |=>
// (disagree_counter == 0)`, support 142 (tested on testbench 0, shadow 18,
// shadow_r2 47, shadow_r3 77 clocks)

property p_abandoned_assert_count_cleared;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !flag_in && (dut_disagree_counter >= CNT_W'(RELEASE_CLKS)) |=> (dut_disagree_counter == '0);

endproperty

a_abandoned_assert_count_cleared: assert property (p_abandoned_assert_count_cleared)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_abandoned_assert_count_cleared: an assert window was abandoned with disagree_counter at or above RELEASE_CLKS, but the count was not cleared on the next edge"));

  end

c_abandoned_assert_count_cleared: cover property (@(posedge clk) disable iff (!rst_n)
  !flag_in && (dut_disagree_counter >= CNT_W'(RELEASE_CLKS)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

