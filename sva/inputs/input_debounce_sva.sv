/*

# Filename:         input_debounce_sva.sv

# File Description: Concurrent assertion checker for input_debounce. Attached
#                   with bind so the RTL source carries no assertion
#                   constructs and the sv2v / Yosys ASIC path never sees them.
#                   All three parameters are passed through from the bound
#                   instance, so each of the seven call sites in pmic_top is
#                   checked against its own qualification times and reset
#                   level - the four asymmetric fault debouncers and the three
#                   symmetric SPI filters alike.
#
#                   Qualification latency is ASSERT_CLKS or RELEASE_CLKS
#                   edges of continuous disagreement, counted from the first
#                   disagreeing edge. Groups 3 and 4 are the lower and upper
#                   bounds on that latency and only pin it exactly when taken
#                   together.
#
#                   hold_count is computed here from flag_in alone, rather
#                   than mirroring the DUT's disagree_counter, so that a bug
#                   in that counter does not appear identically in the checker
#                   and cancel out. It reads one below the number of edges
#                   held - see its own comment - so every property adds one
#                   before comparing against a target.
#
#                   Group 5 deliberately reads the DUT's own disagree_counter.
#                   The restart is unobservable at the ports, since flag_out
#                   does not move during a glitch, and the counter is named in
#                   input_debounce's header, so it is part of the contract
#                   rather than an implementation detail. Asserting against
#                   this checker's hold_count instead would only test the
#                   checker.


# Global variables: None

*/

`default_nettype none

module input_debounce_sva #(
    
    parameter int ASSERT_CLKS  = pmic_types_pkg::DEBOUNCE_ASSERT_CLKS,
    parameter int RELEASE_CLKS = pmic_types_pkg::DEBOUNCE_RELEASE_CLKS,
    parameter bit RESET_VALUE  = 1'b1
    
)(
    input  wire logic clk,
    input  wire logic rst_n,
    input  wire logic flag_in,     // synchronised comparator flag
    input  wire logic flag_out,     // debounced flag to the supervisor
    input  wire logic [CNT_W-1:0] dut_disagree_counter   // DUT internal, see header
);

localparam int CNT_MAX = (ASSERT_CLKS > RELEASE_CLKS) ? ASSERT_CLKS : RELEASE_CLKS;
localparam int CNT_W   = $clog2(CNT_MAX + 1);

// hold_count: edges flag_in has continuously disagreed with flag_out,
//             restarting on agreement and after every flip
logic [CNT_W-1:0] hold_count;
// flag_out_q: flag_out at the previous edge, so the edge after a flip is
//             seen as the first edge of a new window
logic flag_out_q;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  Measures the qualification window independently of the DUT's own
  disagree_counter, so a fencepost bug in that counter does not appear
  identically here and cancel out in the check. The restart condition is the
  same - it has to be, since the claim is about the disagreement window - but
  this one saturates at CNT_MAX and the properties compare against
  qual_target, where the DUT saturates one below its target and compares
  there. An off-by-one on either side therefore still shows.

  Entering edge k of a window this reads k-1, because the write lands after
  the edge while the properties sample before it. Every property adds one
  before comparing against a target.

  A flip spends the window that earned it. An edge that sees flag_out
  changed since the edge before is the first edge of a new window, so if
  flag_in already disagrees with the new level the count restarts at one -
  the count never carries over from one transition into the next.
  */

  if (!rst_n) begin

    hold_count <= '0;
    flag_out_q <= RESET_VALUE;

  end

  else begin

    flag_out_q <= flag_out;
    if (flag_in == flag_out)                hold_count <= '0;
    else if (flag_out != flag_out_q)        hold_count <= CNT_W'(1);
    else if (hold_count != CNT_W'(CNT_MAX)) hold_count <= hold_count + 1'b1;
    // else: saturated and still disagreeing - hold

  end
  
end

// clks_since_release:    edges since rst_n was released, saturating at 1.
//                     $changed(flag_out) at the first edge after release
//                     compares against an edge inside reset, where the
//                     value was driven by the async clear rather than by a
//                     qualified transition. disable iff does not cover that
//                     edge, since rst_n is already high there.
logic clks_since_release;

always_ff @(posedge clk or negedge rst_n) begin

    /*
    Purpose:
    ---
    Blanks the single edge after reset release. Properties using $changed or
    $stable reach one edge back, and at the first edge after release that
    reaches into reset, where flag_out was driven by the async clear rather
    than by a qualified transition - so the antecedent can fire with no
    window behind it. disable iff does not cover that edge, because rst_n is
    already high there. One bit is enough: the gate is needed once per
    release, not for a span of edges.
    */

    if (!rst_n)  clks_since_release <= 1'b0;
    else         clks_since_release <= 1'b1;

end



/*
Purpose: PAC(Property, Assertion, Cover) Group 1: 
         Flag out never changes on a clock flag in still agrees with it
         

         Limitation: clks_since_release guards only the antecedent edge. A
         reset pulse that falls wholly between that edge and the next one
         returns flag_out to RESET_VALUE with neither edge sampling rst_n
         low, so this group fires on correct hardware there whenever flag_out
         stood at the other level. It stays as written; group 16 in the
         RESET-PULSE GAPS section at the end of this file is the same claim
         with the consequent gated on clks_since_release as well.
*/

property p_flag_out_faithful;

  @(posedge clk) disable iff (!rst_n)
    (clks_since_release && (flag_out == flag_in)) |=> $stable(flag_out);

endproperty

a_flag_out_faithful: assert property (p_flag_out_faithful)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_flag_out_faithful: flag_out changed to %b while flag_in agreed at %b",flag_out, $past(flag_in)));

  end

c_flag_out_faithful: cover property (@(posedge clk) disable iff (!rst_n) flag_out == flag_in);

/*
////////////////////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2: 
         flag Out takes Reset value on reset assertion
         

         Limitation: only a reset an edge samples is checked. After a reset
         pulse that falls wholly between two edges flag_out reads RESET_VALUE
         on the next edge, but rst_n reads high there, so a flag_out left off
         the asynchronous reset is not seen here. Group 18 in the RESET-PULSE
         GAPS section at the end of this file checks the reset values on the
         first edge after any reset, sampled or not.
*/

property p_flag_out_takes_RESET;

  @(posedge clk) 
    (!rst_n) |-> (flag_out == RESET_VALUE);

endproperty

a_flag_out_takes_RESET: assert property (p_flag_out_takes_RESET)

  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_flag_out_takes_RESET: flag_out took value = %b while it should have taken %b",flag_out, RESET_VALUE));

  end

c_flag_out_takes_RESET: cover property (@(posedge clk) !rst_n);

/*
//////////////////////////////////////////////////////////////////////////////////////////////
*/


/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         LOWER BOUND. flag_out never changes unless flag_in had disagreed with
         it for at least the qualification time - no transition without an
         earned window. Gated on clks_since_release because $changed reaches
         one edge back, and at the first edge after release that reaches into
         reset, where flag_out was driven by the async clear rather than by a
         qualified transition.
*/

// qual_target: qualification time of the window in progress. While flag_in
//              disagrees with flag_out, flag_in names the transition being
//              earned. Not for a flip that has just happened: flag_in may
//              already have reversed, so p_flag_out_qualified uses
//              flip_target instead.
logic [CNT_W-1:0] qual_target;
assign qual_target = flag_in ? CNT_W'(ASSERT_CLKS) : CNT_W'(RELEASE_CLKS);
// flip_target: qualification time of the flip that has just happened,
//              selected from the level flag_out has taken
logic [CNT_W-1:0] flip_target;
assign flip_target = flag_out ? CNT_W'(ASSERT_CLKS) : CNT_W'(RELEASE_CLKS);

property p_flag_out_qualified;

  @(posedge clk) disable iff (!rst_n)
    (clks_since_release && $changed(flag_out))
      |-> ((hold_count + 1'b1) >= flip_target);

endproperty

a_flag_out_qualified: assert property (p_flag_out_qualified)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_flag_out_qualified: flag_out changed to %b with hold_count=%0d, target=%0d",
       flag_out, hold_count + 1'b1, flip_target));

  end

c_flag_out_qualified: cover property (@(posedge clk) disable iff (!rst_n)
                          clks_since_release && $changed(flag_out));

/*
//////////////////////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         UPPER BOUND. A window that completes DOES produce the transition, on
         the next edge - the complement of group 3. Without it a DUT whose
         output never moved at all would satisfy every other property here.
         Equality on the target rather than >=, so the check fires at the one
         edge the transition is owed; hold_count saturates, so >= would demand
         a change on every later edge too.


         Limitation: as group 1's. A reset pulse that falls wholly between the
         window's last edge and the next one returns flag_out to RESET_VALUE,
         so this group fires on correct hardware there whenever flag_in is at
         the other level. It stays as written; group 17 in the RESET-PULSE
         GAPS section at the end of this file is the same claim with the
         consequent gated on clks_since_release as well.
*/
property p_ASSERT_and_RELEASE_work;

  @(posedge clk) disable iff (!rst_n)
    (flag_out != flag_in) && clks_since_release && ((hold_count + 1'b1) == qual_target)
    |=> ($stable(flag_in) -> (flag_out == flag_in));
    
endproperty

a_ASSERT_and_RELEASE_work: assert property (p_ASSERT_and_RELEASE_work)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_ASSERT_and_RELEASE_work: window completed at hold_count=%0d target=%0d, but flag_out=%b did not follow flag_in=%b",
       $past(hold_count) + 1'b1, $past(qual_target), flag_out, flag_in));

  end

c_ASSERT_works:  cover property (@(posedge clk) disable iff (!rst_n)
                      clks_since_release && flag_in && (flag_in != flag_out)
                      && ((hold_count + 1'b1) == qual_target));

c_RELEASE_works: cover property (@(posedge clk) disable iff (!rst_n)
                      clks_since_release && !flag_in && (flag_in != flag_out)
                      && ((hold_count + 1'b1) == qual_target));




/*
/////////////////////////////////////////////////////////////////////////////////////////////////
*/


/*
Purpose: PAC(Property, Assertion, Cover) Group 5:
         A glitch part-way through a window restarts the count from zero
         rather than pausing it. A DUT that froze its counter on agreement
         would pass groups 1 to 4 - windows would still complete at the right
         count, just occasionally stretched - so this is the only property
         that catches it. hold_count > 1 restricts the match to windows with
         something to lose; a single disagreeing edge that reverses never
         started one.

         c_window_abandoned is the evidence the directed glitch scenario
         actually landed. 
*/

sequence s_window_abandoned;

    (flag_in != flag_out) && (hold_count > 1) ##1 (flag_in == flag_out);

endsequence

property p_window_abandoned;

  //disagree counter is the internal signal of the DUT, checking against this module's counter
  // is akin to not writing this PAC group at all
  @(posedge clk) disable iff (!rst_n)
    s_window_abandoned |=> (clks_since_release -> (dut_disagree_counter == 0)); 

endproperty

a_window_abandoned: assert property (p_window_abandoned)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_window_abandoned: a glitch did not clear the counter - disagree_counter=%0d flag_in=%b, flag_out=%b",
       dut_disagree_counter, flag_in, flag_out));

  end

c_window_abandoned: cover property (@(posedge clk) disable iff (!rst_n)
                                        s_window_abandoned);

/*
//////////////////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1, 2 of the input_debounce gap decisions

/*
Purpose: PAC(Property, Assertion, Cover) Gap group 1:
         The DUT's disagree_counter is zero whenever reset is asserted. A
         counter that is not cleared by reset, or is cleared to a non-zero
         value, keeps a stale partial window across a mid-window reset, so
         the first window after release qualifies early. The reset is read
         on the clock edge, after the asynchronous clear has landed. The
         early qualification itself is caught by gap group 2's strict lower
         bound once the testbench resets in the middle of a window.

         Limitation: as group 2's, only a reset an edge samples is checked;
         group 18 in the RESET-PULSE GAPS section at the end of this file
         checks the counter on the first edge after any reset, sampled or
         not.
*/

property p_gap1_counter_clear_in_reset;

  @(posedge clk)
    (!rst_n) |-> (dut_disagree_counter == '0);

endproperty

a_gap1_counter_clear_in_reset: assert property (p_gap1_counter_clear_in_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gap1_counter_clear_in_reset: disagree_counter=%0d while rst_n is low",
       dut_disagree_counter));

  end

c_gap1_counter_clear_in_reset: cover property (@(posedge clk) !rst_n);

/*
//////////////////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Gap group 2 (also closes the timing
         half of gap group 1):
         STRICT LOWER BOUND. A flip seen on this edge happened on the edge
         before, when hold_count already held every disagreeing edge up to
         and including that one. So the count read now, without the +1 that
         a_flag_out_qualified adds, must already reach the target of the
         level flag_out took. The +1 makes group 3 one clock loose: a flip
         one clock early still satisfies it. The strict form also covers
         the window that starts on the clock after a flip, where flag_in has
         reversed at once and the restart value of the DUT's counter is
         decisive, and the first window after a reset, where a stale or
         wrongly preset counter shortens it. Group 4 gives the other bound
         at the same edge, so together the flip is pinned to one clock.
*/

property p_gap2_flag_out_qualified_strict;

  @(posedge clk) disable iff (!rst_n)
    (clks_since_release && $changed(flag_out))
      |-> (hold_count >= flip_target);

endproperty

a_gap2_flag_out_qualified_strict: assert property (p_gap2_flag_out_qualified_strict)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gap2_flag_out_qualified_strict: flag_out changed to %b with hold_count=%0d, target=%0d",
       flag_out, hold_count, flip_target));

  end

c_gap2_flag_out_qualified_strict: cover property (@(posedge clk) disable iff (!rst_n)
                                      clks_since_release && $changed(flag_out)
                                      && (hold_count >= flip_target));

/*
//////////////////////////////////////////////////////////////////////////////////////////////
*/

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

         The cover is elaborated only where ASSERT_CLKS is above RELEASE_CLKS.
         In a symmetric instance (the SPI line filters) every window's count
         clears at RELEASE_CLKS - 1, so no legal count reaches the antecedent;
         the assertion stays in every instance.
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

generate if (ASSERT_CLKS > RELEASE_CLKS) begin : g_long_count_cover

  c_long_count_is_assert_window: cover property (@(posedge clk) disable iff (!rst_n)
    dut_disagree_counter >= CNT_W'(RELEASE_CLKS));

end endgenerate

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

         The cover is elaborated only where ASSERT_CLKS is above RELEASE_CLKS,
         as group 7's: a symmetric instance has no such count to abandon.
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

generate if (ASSERT_CLKS > RELEASE_CLKS) begin : g_abandoned_assert_cover

  c_abandoned_assert_count_cleared: cover property (@(posedge clk) disable iff (!rst_n)
    !flag_in && (dut_disagree_counter >= CNT_W'(RELEASE_CLKS)));

end endgenerate

/*
////////////////////////////////////////////////////////////////////////////////
*/



/*
////////////////////////////////////////////////////////////////////////////////

Section: RESET-PULSE GAPS
         Owner decision: two-edge checks and reset values that hold across a
         reset pulse that starts and ends between two clock edges. The DUT
         sees such a pulse (flag_out returns to RESET_VALUE and the counter
         to zero, asynchronously) but neither edge does. clks_since_release
         and the model (hold_count, flag_out_q) already reset asynchronously,
         so the groups gated on clks_since_release at the edge they judge are
         safe; groups 1 and 4 read it only on the antecedent edge and can
         fire on correct hardware, and groups 2 and gap 1 never see the reset
         values that follow such a pulse. The groups below restate them so
         they hold across it. Safe as written: group 3, gap group 2 and
         groups 10, 11 and 13 (gated on clks_since_release at the edge they
         judge), group 5 (its consequent holds whatever the pulse did: the
         counter clears on agreement), groups 6 and 7 (one edge), and groups
         8, 9, 12, 14 and 15 (a pulse leaves the counter at zero, which each
         of them accepts). Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16:
         FLAG OUT FAITHFUL, ACROSS A RESET PULSE. Group 1's claim - flag_out
         never changes on a clock flag_in still agrees with it - with the
         consequent gated on clks_since_release too. clks_since_release is
         cleared asynchronously, so a pulse between the two edges reads 0 on
         the second and disarms the claim; the edge's reset values are group
         18's.

         Cover as in group 1, with clks_since_release high on both edges.
*/

property p_flag_out_faithful_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (clks_since_release && (flag_out == flag_in)) |=> (clks_since_release -> $stable(flag_out));

endproperty

a_flag_out_faithful_across_reset: assert property (p_flag_out_faithful_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_flag_out_faithful_across_reset: flag_out changed to %b while flag_in agreed at %b",
      flag_out, $past(flag_in)));

  end

c_flag_out_faithful_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                      clks_since_release && (flag_out == flag_in) ##1 clks_since_release);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 17:
         A COMPLETED WINDOW FLIPS, ACROSS A RESET PULSE. Group 4's claim - a
         window that completes produces the transition on the next edge -
         with the consequent gated on clks_since_release too, as group 16
         gates group 1.

         Covers as in group 4: an assert window and a release window
         completing, here with clks_since_release high on the edge after.
*/

property p_ASSERT_and_RELEASE_work_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (flag_out != flag_in) && clks_since_release && ((hold_count + 1'b1) == qual_target)
    |=> (clks_since_release -> ($stable(flag_in) -> (flag_out == flag_in)));

endproperty

a_ASSERT_and_RELEASE_work_across_reset: assert property (p_ASSERT_and_RELEASE_work_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_ASSERT_and_RELEASE_work_across_reset: window completed at hold_count=%0d target=%0d, but flag_out=%b did not follow flag_in=%b",
       $past(hold_count) + 1'b1, $past(qual_target), flag_out, flag_in));

  end

c_ASSERT_works_across_reset:  cover property (@(posedge clk) disable iff (!rst_n)
                                  (clks_since_release && flag_in && (flag_in != flag_out)
                                   && ((hold_count + 1'b1) == qual_target)) ##1 clks_since_release);
c_RELEASE_works_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                  (clks_since_release && !flag_in && (flag_in != flag_out)
                                   && ((hold_count + 1'b1) == qual_target)) ##1 clks_since_release);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 18:
         RESET VALUES ON THE FIRST EDGE AFTER ANY RESET. Group 2 and gap group
         1 check flag_out and the counter only while an edge samples rst_n
         low. On the first edge with rst_n high after a reset - sampled, or a
         pulse between two edges that no edge sampled - clks_since_release
         reads 0, and the DUT has not yet moved out of its reset values, so
         flag_out reads RESET_VALUE and the counter zero there. A flag_out or
         counter left off the asynchronous reset keeps its value across such
         a pulse and fails here.

         Cover: that edge. The repository testbench builds no pulse between
         edges, so it is hit by the release edge of each ordinary reset.
*/

property p_reset_values_after_any_reset;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !clks_since_release) |-> ((flag_out == RESET_VALUE) && (dut_disagree_counter == '0));

endproperty

a_reset_values_after_any_reset: assert property (p_reset_values_after_any_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_reset_values_after_any_reset: first edge after a reset with flag_out=%b disagree_counter=%0d",
      flag_out, dut_disagree_counter));

  end

c_reset_values_after_any_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                    rst_n && !clks_since_release);

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire

