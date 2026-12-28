/*

# Filename:         fault_LED_sva.sv

# File Description: Concurrent assertion checker for fault_LED. Attached with
#                   bind so the RTL source carries no assertion constructs and
#                   the sv2v / Yosys ASIC path never sees them.
#                   LED_BLINK_HALF_CLKS is passed through from the bound
#                   instance, so the testbench can run a four-clock half period
#                   while pmic_top is still checked against the real 6.25 M.
#
#                   Every output is registered, so every claim relating an
#                   indicator to its inputs reaches exactly one edge back.
#                   There is no latency to discover here the way there was in
#                   pwm_mask - the module is one flop deep throughout.
#
#                   currently_faulted is recomputed here from the four input
#                   conditions rather than read from the DUT. It is a plain OR
#                   of signals already on the port list, so an independent copy
#                   costs nothing and a bug in the DUT's version does not
#                   cancel out in the check.
#
#
#                   Not checked: that the blink timebase free-runs regardless
#                   of fault state. Group 7's antecedent contains no fault
#                   terms, so a timebase that stalled on a fault fails it
#                   already.
#
#                   Status only. Nothing here drives a control path, so a
#                   failure in this file is a wrong indication rather than a
#                   wrong decision - but the indicators are what a person
#                   standing at the bench believes, which is its own kind of
#                   safety claim.

# Global variables: None

*/

`default_nettype none

module fault_LED_sva #(
    parameter int LED_BLINK_HALF_CLKS = pmic_types_pkg::ms_to_clks(125),
    parameter int BLINK_W             = $clog2(LED_BLINK_HALF_CLKS + 1),
    parameter int STRIKE_W            = pmic_types_pkg::STRIKE_W
)(
    input  wire logic                clk,
    input  wire logic                rst_n,
    input  wire logic                otp_state,
    input  wire logic                uvlo_state,
    input  wire logic                latch_state,
    input  wire logic                latch_assert,
    input  wire logic [STRIKE_W-1:0] strike_level,
    input  wire logic                ss_active,
    input  wire logic                run_active,
    input  wire logic                pgood,
    input  wire logic                Green_LED,
    input  wire logic                pgood_LED,
    input  wire logic                Red_LED1,
    input  wire logic                Red_LED2,
    input  wire logic                Red_LED3,
    // DUT internals, connected explicitly in bind_sva.sv. Both are named in
    // fault_LED.sv's own header and the blink pattern is the module's visible
    // contract, so they are part of it rather than implementation detail.
    input  wire logic [BLINK_W-1:0]  dut_blink_counter,
    input  wire logic                dut_blink
);

// BLINK_MAX: the value blink_counter reaches before wrapping. The DUT compares
//            against LED_BLINK_HALF_CLKS-1, so a half period takes the counter
//            through 0 to BLINK_MAX inclusive.
localparam logic [BLINK_W-1:0] BLINK_MAX = BLINK_W'(LED_BLINK_HALF_CLKS - 1);

// fault_live: any fault condition live right now, recomputed from the inputs
//             rather than read from the DUT's currently_faulted
logic fault_live;
assign fault_live = (otp_state || uvlo_state || latch_state || latch_assert);

// latch_live: either path into the protection latch - the SCR readback or the
//             CPLD's own trip. Both mean terminal, so both mean solid.
logic latch_live;
assign latch_live = (latch_state || latch_assert);


/*
Purpose: PAC(Property, Assertion, Cover) Group 1:
         Every indicator is dark at each edge while rst_n is low. Carries no
         disable iff - reset is the condition under test, and disabling on it
         would silence the property exactly when it has something to say.

         Limitation: only a reset an edge samples is checked. After a reset
         pulse that falls wholly between two edges the indicators read their
         reset values on the next edge, but rst_n reads high there, so an LED
         left off the asynchronous reset is not seen here. Group 17 in the
         RESET-PULSE GAPS section at the end of this file checks the reset
         values on the first edge after any reset, sampled or not.
*/

property p_all_leds_dark_in_reset;

  @(posedge clk)
    (!rst_n) |-> (!Green_LED && !pgood_LED && !Red_LED1 && !Red_LED2 && !Red_LED3);

endproperty

a_all_leds_dark_in_reset: assert property (p_all_leds_dark_in_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_all_leds_dark_in_reset: in reset with G=%b PG=%b R1=%b R2=%b R3=%b",
      Green_LED, pgood_LED, Red_LED1, Red_LED2, Red_LED3));

  end

c_all_leds_dark_in_reset: cover property (@(posedge clk) (!rst_n));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2:
         The three direct indicators each carry their input, one clock later.
         Grouped rather than split into three groups because it is one claim
         applied three times - the comparators hold their own outputs for as
         long as the condition lasts, so none of these needs a stretch.

         Red_LED2 and Red_LED3 are independent rather than chained: both
         conditions can be live at once and both must show.

         Guarded on $past(rst_n): these properties reach one edge back, and
         disable iff only covers the edge being evaluated. A reset asserted
         mid-cycle clears the outputs between edges, so at the next edge the
         output is legitimately low while the input one edge back said high.
         The guard skips that single attempt.

         Limitation: the $past(rst_n) guard does not skip a reset pulse that
         falls wholly between the two edges - neither edge samples rst_n low,
         yet the pulse clears the outputs - so the three properties of this
         group fire on correct hardware there. They stay as written; group 11
         in the RESET-PULSE GAPS section at the end of this file is the same
         claim gated on out_of_reset.
*/

property p_red2_follows_otp;

  @(posedge clk) disable iff (!rst_n)
     $past(rst_n) |->(Red_LED2 == $past(otp_state));

endproperty

a_red2_follows_otp: assert property (p_red2_follows_otp)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red2_follows_otp: Red_LED2=%b with otp_state=%b one edge back",
      Red_LED2, $past(otp_state)));

  end

property p_red3_follows_uvlo;

  @(posedge clk) disable iff (!rst_n)
     $past(rst_n) |->(Red_LED3 == $past(uvlo_state));

endproperty

a_red3_follows_uvlo: assert property (p_red3_follows_uvlo)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red3_follows_uvlo: Red_LED3=%b with uvlo_state=%b one edge back",
      Red_LED3, $past(uvlo_state)));

  end

property p_pgood_led_follows_pgood;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> (pgood_LED == $past(pgood));

endproperty

a_pgood_led_follows_pgood: assert property (p_pgood_led_follows_pgood)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_pgood_led_follows_pgood: pgood_LED=%b with pgood=%b one edge back",
      pgood_LED, $past(pgood)));

  end

c_red2_lit: cover property (@(posedge clk) disable iff (!rst_n) Red_LED2);
c_red3_lit: cover property (@(posedge clk) disable iff (!rst_n) Red_LED3);
c_pgood_led_lit: cover property (@(posedge clk) disable iff (!rst_n) pgood_LED);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         Green is lit one clock after the converter is switching with nothing
         live, and dark otherwise. Both directions in one property, because
         the DUT drives it from a single expression and a one-directional
         claim would let a permanently dark LED pass.

         fault_live is recomputed from the inputs here. The window trips are
         deliberately absent from it, matching the DUT: a window trip takes
         the supervisor out of S_RUN on the next edge, so run_active
         extinguishes green anyway.

         Guarded on $past(rst_n): these properties reach one edge back, and
         disable iff only covers the edge being evaluated. A reset asserted
         mid-cycle clears the outputs between edges, so at the next edge the
         output is legitimately low while the input one edge back said high.
         The guard skips that single attempt.

         Limitation: as group 2's. A reset pulse that falls wholly between the
         two edges clears Green_LED with neither edge sampling rst_n low, so
         this group fires on correct hardware there. It stays as written;
         group 12 in the RESET-PULSE GAPS section at the end of this file is
         the same claim gated on out_of_reset.
*/

property p_green_shows_healthy_running;

  @(posedge clk) disable iff (!rst_n)
     $past(rst_n) |-> (Green_LED == $past((ss_active || run_active) && !fault_live));

endproperty

a_green_shows_healthy_running: assert property (p_green_shows_healthy_running)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_green_shows_healthy_running: Green_LED=%b with ss=%b run=%b fault=%b one edge back",
      Green_LED, $past(ss_active), $past(run_active), $past(fault_live)));

  end

c_green_lit: cover property (@(posedge clk) disable iff (!rst_n) Green_LED);

c_green_dark_on_fault: cover property (@(posedge clk) disable iff (!rst_n)
                           (ss_active || run_active) && fault_live);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         PRIORITY. A latched trip shows solid, whatever the strike level says.
         Terminal outranks recoverable, and this is the branch that makes
         solid and blinking mean different things.

         After a latch the clean counter can never advance, because the
         converter never runs again, so strike_level stays non-zero
         indefinitely. Without the priority the indicator would blink forever
         on a board that has permanently given up - which reads as "working
         through a problem" to anyone standing at the bench.

         Limitation: a two-edge property guarded only by $past(rst_n). A reset
         pulse that falls wholly between the antecedent edge and the next one
         clears Red_LED1 with neither edge sampling rst_n low, so this group
         fires on correct hardware there. It stays as written; group 13 in the
         RESET-PULSE GAPS section at the end of this file is the same claim
         with the consequent gated on out_of_reset.
*/

property p_red1_solid_on_latch;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && latch_live) |=> Red_LED1;

endproperty

a_red1_solid_on_latch: assert property (p_red1_solid_on_latch)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red1_solid_on_latch: Red_LED1=%b with latch_state=%b latch_assert=%b one edge back",
      Red_LED1, $past(latch_state), $past(latch_assert)));

  end

c_red1_solid_on_latch: cover property (@(posedge clk) disable iff (!rst_n)
                           latch_live && (strike_level != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 5:
         With strikes outstanding and no latch, Red_LED1 carries the blink
         pattern exactly. Not merely "it changes sometimes" - the indicator
         must be the timebase, so a board recovering from a hiccup shows a
         clean square wave rather than a flicker tied to the fault itself.

         The blink persists through the retry, the soft-start and into S_RUN
         until clean_run_target fault-free cycles clear the strikes, so a
         recovering board blinks for about a second of healthy running. That
         is deliberate: "recently troubled, now proving itself" is real
         information.

         Limitation: as group 4's. A reset pulse between the two edges clears
         Red_LED1 while $past(dut_blink) can read high, so this group fires on
         correct hardware there. It stays as written; group 14 in the
         RESET-PULSE GAPS section at the end of this file is the same claim
         with the consequent gated on out_of_reset.
*/

property p_red1_blinks_on_strikes;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (!latch_live && (strike_level != '0))) |=> (Red_LED1 == $past(dut_blink));

endproperty

a_red1_blinks_on_strikes: assert property (p_red1_blinks_on_strikes)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red1_blinks_on_strikes: Red_LED1=%b with blink=%b strike_level=%0d one edge back",
      Red_LED1, $past(dut_blink), $past(strike_level)));

  end

c_red1_blinks_on_strikes: cover property (@(posedge clk) disable iff (!rst_n)
                              !latch_live && (strike_level != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 6:
         With neither a latch nor strikes, Red_LED1 is dark. The third branch
         of the priority chain. Without it a permanently lit indicator would
         satisfy groups 4 and 5 and report a fault on a healthy board.
*/

property p_red1_dark_when_clean;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (!latch_live && (strike_level == '0))) |=> !Red_LED1;

endproperty

a_red1_dark_when_clean: assert property (p_red1_dark_when_clean)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red1_dark_when_clean: Red_LED1 lit with no latch and strike_level=%0d one edge back",
      $past(strike_level)));

  end

c_red1_dark_when_clean: cover property (@(posedge clk) disable iff (!rst_n)
                            !latch_live && (strike_level == '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 7:
         The blink counter stays in range, advances by exactly one below the
         wrap point, and returns to zero at it. Three properties because they
         are the range bound and the two halves of the period: one says the
         counter advances by one, the other that it wraps, and neither alone
         rules out a counter that skipped values or wrapped early.

         No fault term appears in any antecedent, which is what makes the
         free-running claim hold: a timebase that stalled on a fault would
         fail the advance property.

         Limitation: p_blink_counter_advances is a two-edge property guarded
         only by $past(rst_n). A reset pulse that falls wholly between its two
         edges clears the counter while $past(dut_blink_counter) still reads
         the count before it, so it fires on correct hardware there; the
         guard also leaves the first edge after a sampled reset unchecked. It
         stays as written; group 15 in the RESET-PULSE GAPS section at the end
         of this file covers both. p_blink_counter_wraps is safe as written: a
         pulse leaves the counter at 0, the value it demands.
*/

property p_blink_counter_in_range;

  @(posedge clk) disable iff (!rst_n)
    (dut_blink_counter <= BLINK_MAX);

endproperty

a_blink_counter_in_range: assert property (p_blink_counter_in_range)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_counter_in_range: blink_counter=%0d exceeds max=%0d",
      dut_blink_counter, BLINK_MAX));

  end

property p_blink_counter_advances;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_blink_counter != BLINK_MAX)) |=> (dut_blink_counter == $past(dut_blink_counter) + 1'b1);

endproperty

a_blink_counter_advances: assert property (p_blink_counter_advances)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_counter_advances: blink_counter went %0d -> %0d",
      $past(dut_blink_counter), dut_blink_counter));

  end

property p_blink_counter_wraps;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_blink_counter == BLINK_MAX)) |=> (dut_blink_counter == '0);

endproperty

a_blink_counter_wraps: assert property (p_blink_counter_wraps)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_counter_wraps: blink_counter read %0d on the clock after max=%0d",
      dut_blink_counter, BLINK_MAX));

  end

c_blink_counter_at_max: cover property (@(posedge clk) disable iff (!rst_n)
                            (dut_blink_counter == BLINK_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 8:
         blink inverts on each counter wrap and holds on every other clock.
         Together with group 7 this pins the blink period to exactly
         2 * LED_BLINK_HALF_CLKS - the square wave the indicator claims to be.

         Without the stability half, a blink that toggled every clock would
         satisfy the inversion property on the wrap clocks and still be a
         flicker.

         Limitation: both properties are two-edge properties guarded only by
         $past(rst_n). A reset pulse that falls wholly between their two edges
         clears blink, so the toggle check fires when blink was low and the
         hold check when it was high, on correct hardware. They stay as
         written; group 16 in the RESET-PULSE GAPS section at the end of this
         file restates both with the consequent gated on out_of_reset.
*/

property p_blink_toggles_on_wrap;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_blink_counter == BLINK_MAX)) |=> (dut_blink == !$past(dut_blink));

endproperty

a_blink_toggles_on_wrap: assert property (p_blink_toggles_on_wrap)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_toggles_on_wrap: blink went %b -> %b on a counter wrap",
      $past(dut_blink), dut_blink));

  end

property p_blink_stable_otherwise;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_blink_counter != BLINK_MAX)) |=> $stable(dut_blink);

endproperty

a_blink_stable_otherwise: assert property (p_blink_stable_otherwise)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_stable_otherwise: blink went %b -> %b with blink_counter=%0d",
      $past(dut_blink), dut_blink, $past(dut_blink_counter)));

  end

c_blink_high: cover property (@(posedge clk) disable iff (!rst_n) dut_blink);
c_blink_low:  cover property (@(posedge clk) disable iff (!rst_n) !dut_blink);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1, 2 of the fault_LED gap decisions

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (gap groups 1 and 2):
         The blink timebase is cleared by reset: the counter at zero and blink
         low at every edge while rst_n is low. Group 1 of the gap decisions
         covers a reset that leaves the counter or blink at the value they
         held; group 2 covers blink coming out of reset high, which would make
         Red_LED1 start on a lit half-period instead of a dark one. Carries no
         disable iff, for the same reason as group 1: reset is the condition
         under test.

         The cover asks for a reset with an indicator input live, so the
         property is seen against a timebase that was running with something
         to display rather than a reset at time zero.

         Limitation: as group 1's, only a reset an edge samples is checked;
         group 17 in the RESET-PULSE GAPS section at the end of this file
         checks the timebase on the first edge after any reset, sampled or
         not.
*/

property p_blink_timebase_clear_in_reset;

  @(posedge clk)
    (!rst_n) |-> ((dut_blink_counter == '0) && !dut_blink);

endproperty

a_blink_timebase_clear_in_reset: assert property (p_blink_timebase_clear_in_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_timebase_clear_in_reset: in reset with blink_counter=%0d blink=%b",
      dut_blink_counter, dut_blink));

  end

c_blink_timebase_clear_in_reset: cover property (@(posedge clk)
                                   (!rst_n) && (otp_state || uvlo_state || (strike_level != '0)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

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

         Limitation: the release edge is found by $past(rst_n) && !$past(rst_n,
         2), so the first step after a reset pulse no edge sampled is not
         checked, and a second pulse between the release edge and the next
         one clears the counter and makes this group fire on correct
         hardware. It stays as written; groups 15 and 16 in the RESET-PULSE
         GAPS section at the end of this file take no antecedent guard, so
         they check this step after any reset, with the consequent gated on
         out_of_reset.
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



/*
////////////////////////////////////////////////////////////////////////////////

Section: RESET-PULSE GAPS
         Owner decision: one-edge-back checks and reset values that hold
         across a reset pulse that starts and ends between two clock edges.
         The DUT sees such a pulse (every register resets asynchronously) but
         neither edge does, so $past(rst_n) and disable iff miss it: groups 2,
         3, 4, 5, 7 (the advance) and 8 can then fire on correct hardware,
         groups 1 and 9 never see the reset values that follow it, and group
         10 misses the first step after it. The groups below restate them so
         they hold across it. Safe as written: group 6 and group 7's wrap (a
         pulse leaves Red_LED1 low and the counter at 0, the values they
         demand) and group 7's range check (one edge). Everything above this
         banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// out_of_reset: low from an asynchronous reset until the first clock edge with
//               rst_n high. Entering edge k it reads 1 only if no reset was
//               seen since edge k-1, and rst_n was high at edge k-1, so it
//               gates every claim that reaches one edge back or forward -
//               $past(rst_n) and disable iff see only the edges, and miss a
//               reset pulse that falls between two.
logic out_of_reset;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  The checker's own reset tracker for the groups below. Cleared
  asynchronously, so a reset pulse between two edges still disarms the
  two-edge claims at the second of them.
  */

  if (!rst_n) begin

    out_of_reset <= 1'b0;

  end

  else begin

    out_of_reset <= 1'b1;

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 11:
         THE DIRECT INDICATORS, ACROSS A RESET PULSE. Group 2's three claims -
         Red_LED2, Red_LED3 and pgood_LED each carry their input one clock
         later - gated on out_of_reset instead of $past(rst_n). out_of_reset
         reads 1 at an edge only if rst_n was high at the edge before and no
         reset came between, which is exactly when the DUT registered the
         input; a pulse between the edges reads 0 here and disarms the claim.

         Covers as in group 2: each indicator lit, here with out_of_reset
         high.
*/

property p_red2_follows_otp_across_reset;

  @(posedge clk) disable iff (!rst_n)
    out_of_reset |-> (Red_LED2 == $past(otp_state));

endproperty

a_red2_follows_otp_across_reset: assert property (p_red2_follows_otp_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red2_follows_otp_across_reset: Red_LED2=%b with otp_state=%b one edge back",
      Red_LED2, $past(otp_state)));

  end

property p_red3_follows_uvlo_across_reset;

  @(posedge clk) disable iff (!rst_n)
    out_of_reset |-> (Red_LED3 == $past(uvlo_state));

endproperty

a_red3_follows_uvlo_across_reset: assert property (p_red3_follows_uvlo_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red3_follows_uvlo_across_reset: Red_LED3=%b with uvlo_state=%b one edge back",
      Red_LED3, $past(uvlo_state)));

  end

property p_pgood_led_follows_pgood_across_reset;

  @(posedge clk) disable iff (!rst_n)
    out_of_reset |-> (pgood_LED == $past(pgood));

endproperty

a_pgood_led_follows_pgood_across_reset: assert property (p_pgood_led_follows_pgood_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_pgood_led_follows_pgood_across_reset: pgood_LED=%b with pgood=%b one edge back",
      pgood_LED, $past(pgood)));

  end

c_red2_lit_across_reset:      cover property (@(posedge clk) disable iff (!rst_n) out_of_reset && Red_LED2);
c_red3_lit_across_reset:      cover property (@(posedge clk) disable iff (!rst_n) out_of_reset && Red_LED3);
c_pgood_led_lit_across_reset: cover property (@(posedge clk) disable iff (!rst_n) out_of_reset && pgood_LED);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12:
         GREEN, ACROSS A RESET PULSE. Group 3's claim - Green_LED is lit one
         clock after the converter is switching with nothing live, and dark
         otherwise - gated on out_of_reset, as group 11 gates group 2.

         Covers as in group 3: green lit, and the switching-but-faulted case
         that must keep it dark, here with out_of_reset high.
*/

property p_green_shows_healthy_running_across_reset;

  @(posedge clk) disable iff (!rst_n)
    out_of_reset |-> (Green_LED == $past((ss_active || run_active) && !fault_live));

endproperty

a_green_shows_healthy_running_across_reset: assert property (p_green_shows_healthy_running_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_green_shows_healthy_running_across_reset: Green_LED=%b with ss=%b run=%b fault=%b one edge back",
      Green_LED, $past(ss_active), $past(run_active), $past(fault_live)));

  end

c_green_lit_across_reset:          cover property (@(posedge clk) disable iff (!rst_n) out_of_reset && Green_LED);
c_green_dark_on_fault_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                        out_of_reset && (ss_active || run_active) && fault_live);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13:
         RED1 SOLID ON A LATCH, ACROSS A RESET PULSE. Group 4's claim - a
         latched trip shows solid on the next clock - with the consequent
         gated on out_of_reset. Group 4 fires when a reset pulse falls between
         its two edges and clears Red_LED1. The antecedent edge takes no
         guard: on any edge that samples rst_n high the DUT registers the
         latch, the first edge after a reset included.

         Cover as in group 4: a latch with strikes outstanding, here with
         out_of_reset high.
*/

property p_red1_solid_on_latch_across_reset;

  @(posedge clk) disable iff (!rst_n)
    latch_live |=> (out_of_reset -> Red_LED1);

endproperty

a_red1_solid_on_latch_across_reset: assert property (p_red1_solid_on_latch_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red1_solid_on_latch_across_reset: Red_LED1=%b with latch_state=%b latch_assert=%b one edge back",
      Red_LED1, $past(latch_state), $past(latch_assert)));

  end

c_red1_solid_on_latch_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                        out_of_reset && latch_live && (strike_level != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14:
         RED1 BLINKS ON STRIKES, ACROSS A RESET PULSE. Group 5's claim - with
         strikes outstanding and no latch, Red_LED1 carries the blink one
         clock later - with the consequent gated on out_of_reset, as group 13
         gates group 4.

         Cover as in group 5, here with out_of_reset high.
*/

property p_red1_blinks_on_strikes_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (!latch_live && (strike_level != '0)) |=> (out_of_reset -> (Red_LED1 == $past(dut_blink)));

endproperty

a_red1_blinks_on_strikes_across_reset: assert property (p_red1_blinks_on_strikes_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_red1_blinks_on_strikes_across_reset: Red_LED1=%b with blink=%b strike_level=%0d one edge back",
      Red_LED1, $past(dut_blink), $past(strike_level)));

  end

c_red1_blinks_on_strikes_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                           out_of_reset && !latch_live && (strike_level != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15:
         THE BLINK COUNTER ADVANCES, ACROSS A RESET PULSE. Group 7's advance -
         below BLINK_MAX the counter steps by one per clock - with the
         consequent gated on out_of_reset. Group 7 fires when a reset pulse
         falls between its two edges and clears the counter.

         The antecedent edge takes no guard, unlike group 7's $past(rst_n):
         on the first edge out of any reset the counter reads 0, below
         BLINK_MAX, and must read 1 on the next edge - the first step group
         10 checks only after a reset an edge sampled.

         Cover: the antecedent with out_of_reset high on its edge.
*/

property p_blink_counter_advances_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (dut_blink_counter != BLINK_MAX) |=> (out_of_reset -> (dut_blink_counter == $past(dut_blink_counter) + 1'b1));

endproperty

a_blink_counter_advances_across_reset: assert property (p_blink_counter_advances_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_counter_advances_across_reset: blink_counter went %0d -> %0d",
      $past(dut_blink_counter), dut_blink_counter));

  end

c_blink_counter_advances_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                           out_of_reset && (dut_blink_counter != BLINK_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16:
         BLINK TOGGLES ON THE WRAP AND HOLDS OTHERWISE, ACROSS A RESET PULSE.
         Group 8's two claims with the consequent gated on out_of_reset. Group
         8 fires when a reset pulse falls between its two edges and clears
         blink: the toggle check when blink was low, the hold check when it
         was high.

         The antecedent edge takes no guard: on the first edge out of any
         reset the counter reads 0, so blink must still read low on the next
         edge (for any LED_BLINK_HALF_CLKS above 1), which with group 15 is
         the first step group 10 checks only after a sampled reset.

         Covers: each antecedent with out_of_reset high on its edge.
*/

property p_blink_toggles_on_wrap_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (dut_blink_counter == BLINK_MAX) |=> (out_of_reset -> (dut_blink == !$past(dut_blink)));

endproperty

a_blink_toggles_on_wrap_across_reset: assert property (p_blink_toggles_on_wrap_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_toggles_on_wrap_across_reset: blink=%b on the clock after a wrap, was %b",
      dut_blink, $past(dut_blink)));

  end

property p_blink_stable_otherwise_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (dut_blink_counter != BLINK_MAX) |=> (out_of_reset -> $stable(dut_blink));

endproperty

a_blink_stable_otherwise_across_reset: assert property (p_blink_stable_otherwise_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_blink_stable_otherwise_across_reset: blink went %b -> %b with blink_counter=%0d",
      $past(dut_blink), dut_blink, $past(dut_blink_counter)));

  end

c_blink_toggles_on_wrap_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                          out_of_reset && (dut_blink_counter == BLINK_MAX));
c_blink_holds_otherwise_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                          out_of_reset && (dut_blink_counter != BLINK_MAX) && dut_blink);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 17:
         RESET VALUES ON THE FIRST EDGE AFTER ANY RESET. Groups 1 and 9 check
         the indicators and the blink timebase only while an edge samples
         rst_n low. On the first edge with rst_n high after a reset - sampled,
         or a pulse between two edges that no edge sampled - out_of_reset
         reads 0, and the DUT has not yet moved out of its reset values, so
         every indicator is dark and the timebase clear there. A register left
         off the asynchronous reset keeps its value across such a pulse and
         fails here.

         Cover: that edge. The repository testbench builds no pulse between
         edges, so it is hit by the release edge of each ordinary reset.
*/

property p_all_clear_after_any_reset;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !out_of_reset)
      |-> (!Green_LED && !pgood_LED && !Red_LED1 && !Red_LED2 && !Red_LED3
           && (dut_blink_counter == '0) && !dut_blink);

endproperty

a_all_clear_after_any_reset: assert property (p_all_clear_after_any_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_all_clear_after_any_reset: first edge after a reset with G=%b PG=%b R1=%b R2=%b R3=%b blink_counter=%0d blink=%b",
      Green_LED, pgood_LED, Red_LED1, Red_LED2, Red_LED3, dut_blink_counter, dut_blink));

  end

c_all_clear_after_any_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                 rst_n && !out_of_reset);

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire

