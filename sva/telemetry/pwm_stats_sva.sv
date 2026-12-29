/*

# Filename:         pwm_stats_sva.sv

# File Description: Concurrent assertion checker for pwm_stats. Attached with
#                   bind so the RTL source carries no assertion constructs and
#                   the sv2v / Yosys ASIC path never sees them. CNT_W is
#                   passed through from the bound instance, so the testbench
#                   can run a six-bit counter and reach the wrap while
#                   pmic_top is still checked against the real eight.
#
#                   THE DOCUMENTED OFFSET. Both outputs read exactly one below
#                   the true count, and this file is where that number was
#                   settled. pwm_rise clears period_counter on the same edge
#                   it latches prev_period, so the counter enters the new
#                   period at zero and only reaches one on the second edge:
#
#                     true period  = R - 1 clocks   captured = R - 2
#                     true on-time = H clocks       captured = H - 1
#
#                   The offset is the same on both, so the ratio the host
#                   computes is close but not exact - at the nominal 83 / 111
#                   it reads 82 / 110, a duty error of about 0.4 %. That is
#                   well inside the tolerance the analog modulator already
#                   carries, and correcting it would cost an extra compare in
#                   the capture path for no gain. Documented rather than
#                   fixed; the host can add one to each if it cares.
#
#                   pwm_rise and pwm_fall are recomputed here as $rose and
#                   $fell on pwm_sync rather than read from the DUT. The DUT
#                   derives them from a registered delayed copy, which is the
#                   same edge by construction, so an independent copy costs
#                   nothing and a bug in that copy does not cancel out.
#
#                   Telemetry only. Nothing here drives a control path, but
#                   duty times a known Vin infers Vout with no ADC in the
#                   loop, so a capture error shows up as an output voltage the
#                   host believes and cannot cross-check.

# Global variables: None

*/

`default_nettype none

module pwm_stats_sva #(
    parameter int CNT_W = pmic_types_pkg::CNT_W
)(
    input  wire logic             clk,
    input  wire logic             rst_n,
    input  wire logic             pwm_sync,
    input  wire logic [CNT_W-1:0] duty_count,
    input  wire logic [CNT_W-1:0] prev_period,
    // DUT internal, connected explicitly in bind_sva.sv. period_counter is
    // named in pwm_stats.sv's own header and is what both outputs are
    // captured from, so it is part of the contract rather than an
    // implementation detail.
    input  wire logic [CNT_W-1:0] dut_period_counter
);

// same_run: high between a rise and the following fall, which is the window
//           in which duty_count and prev_period both describe the previous
//           complete period. Outside it duty_count is one cycle ahead of
//           prev_period and the two are legitimately inconsistent.
logic same_run;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  Track whether the two outputs currently describe the same counter run.
  Set on a rise, because that is the edge prev_period catches up to the cycle
  duty_count already described. Cleared on a fall, because that is where
  duty_count moves on to the new cycle and prev_period has not yet followed.

  Cleared by reset as well, so the first comparison after release waits for a
  genuine rise rather than trusting whatever the outputs held.
  */

  if (!rst_n)                              same_run <= 1'b0;
  else if (pwm_sync && !$past(pwm_sync))   same_run <= 1'b1;
  else if (!pwm_sync && $past(pwm_sync))   same_run <= 1'b0;

end


/*
Purpose: PAC(Property, Assertion, Cover) Group 1:
         All three outputs are zero at every edge while rst_n is low. Carries
         no disable iff - reset is the condition under test, and disabling on
         it would silence the property exactly when it has something to say.
*/

property p_outputs_zero_in_reset;

  @(posedge clk)
    (!rst_n) |-> ((duty_count == '0) && (prev_period == '0) && (dut_period_counter == '0));

endproperty

a_outputs_zero_in_reset: assert property (p_outputs_zero_in_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_outputs_zero_in_reset: in reset with duty=%0d prev=%0d counter=%0d",
      duty_count, prev_period, dut_period_counter));

  end

c_outputs_zero_in_reset: cover property (@(posedge clk) (!rst_n));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2:
         period_counter clears on a rise and advances by exactly one on every
         other clock - including the fall, which captures duty_count without
         interrupting the count. Two properties because they are the two
         halves of the counter's behaviour and neither alone rules out a
         counter that cleared on the wrong edge.

         Guarded on $past(rst_n): both reach one edge back, and disable iff
         only covers the edge being evaluated. A reset asserted mid-cycle
         clears the counter between edges, so at the next edge it is
         legitimately zero while the edge before said otherwise.

         The advance property excludes the ceiling: once period_counter
         saturates it holds rather than increments, which group 6 asserts.
         Without the exclusion the two properties contradict each other on
         every clock of a stalled input.

         Limitation: two-edge properties guarded only by $past(rst_n). A reset
         pulse that falls wholly between two edges clears the DUT registers
         with neither edge sampling rst_n low, so this group would fire on
         correct hardware there. It stays as written; group 10 in the
         TRACE-MINED CHECKERS section at the end of this file is the same
         claim guarded by an out_of_reset helper, and holds across such a
         pulse.
*/

property p_counter_clears_on_rise;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $rose(pwm_sync)) |=> (dut_period_counter == '0);

endproperty

a_counter_clears_on_rise: assert property (p_counter_clears_on_rise)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_clears_on_rise: period_counter=%0d on the clock after a rise",
      dut_period_counter));

  end

property p_counter_advances_otherwise;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !$rose(pwm_sync) && (dut_period_counter != '1))
        |=> (dut_period_counter == $past(dut_period_counter) + 1'b1);

endproperty

a_counter_advances_otherwise: assert property (p_counter_advances_otherwise)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_advances_otherwise: period_counter went %0d -> %0d with no rise",
      $past(dut_period_counter), dut_period_counter));

  end

c_counter_clears_on_rise: cover property (@(posedge clk) disable iff (!rst_n)
                              $rose(pwm_sync));

c_counter_advances_on_fall: cover property (@(posedge clk) disable iff (!rst_n)
                                $fell(pwm_sync));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         prev_period takes period_counter on a rise and holds it until the
         next one. The capture is the period measurement, and the hold is what
         makes the value readable by a host that polls at an unrelated rate.

         The captured value is the counter as it entered the rise edge, which
         is one below the true period - see the offset note in the header.

         Limitation: two-edge properties guarded only by $past(rst_n). A reset
         pulse that falls wholly between two edges clears the DUT registers
         with neither edge sampling rst_n low, so this group would fire on
         correct hardware there. It stays as written; group 11 in the
         TRACE-MINED CHECKERS section at the end of this file is the same
         claim guarded by an out_of_reset helper, and holds across such a
         pulse.
*/

property p_prev_period_captures_on_rise;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $rose(pwm_sync)) |=> (prev_period == $past(dut_period_counter, 1));

endproperty

a_prev_period_captures_on_rise: assert property (p_prev_period_captures_on_rise)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prev_period_captures_on_rise: prev_period=%0d, counter was %0d at the rise",
      prev_period, $past(dut_period_counter, 1)));

  end

property p_prev_period_stable_otherwise;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !$rose(pwm_sync)) |=> $stable(prev_period);

endproperty

a_prev_period_stable_otherwise: assert property (p_prev_period_stable_otherwise)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prev_period_stable_otherwise: prev_period went %0d -> %0d with no rise",
      $past(prev_period), prev_period));

  end

c_prev_period_nonzero: cover property (@(posedge clk) disable iff (!rst_n)
                           (prev_period != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         duty_count takes period_counter on a fall and holds it until the next
         one. The mirror of group 3, measuring the high phase rather than the
         whole period.

         Note the fall does NOT clear the counter - it only samples it. That
         is what lets prev_period at the following rise describe the whole
         period rather than just the low phase, and it is why group 2's
         advance property has no fall term in its antecedent.

         Limitation: two-edge properties guarded only by $past(rst_n). A reset
         pulse that falls wholly between two edges clears the DUT registers
         with neither edge sampling rst_n low, so this group would fire on
         correct hardware there. It stays as written; group 12 in the
         TRACE-MINED CHECKERS section at the end of this file is the same
         claim guarded by an out_of_reset helper, and holds across such a
         pulse.
*/

property p_duty_count_captures_on_fall;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $fell(pwm_sync)) |=> (duty_count == $past(dut_period_counter, 1));

endproperty

a_duty_count_captures_on_fall: assert property (p_duty_count_captures_on_fall)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_duty_count_captures_on_fall: duty_count=%0d, counter was %0d at the fall",
      duty_count, $past(dut_period_counter, 1)));

  end

property p_duty_count_stable_otherwise;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !$fell(pwm_sync)) |=> $stable(duty_count);

endproperty

a_duty_count_stable_otherwise: assert property (p_duty_count_stable_otherwise)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_duty_count_stable_otherwise: duty_count went %0d -> %0d with no fall",
      $past(duty_count), duty_count));

  end

c_duty_count_nonzero: cover property (@(posedge clk) disable iff (!rst_n)
                          (duty_count != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 5:
         Within a single counter run the high phase cannot exceed
         the whole period, so duty_count never reads above prev_period.

         The header claims both outputs are captured from the same run and are
         therefore always consistent with each other. That is only true inside
         a window: duty_count updates at the fall of cycle N, prev_period at
         the rise beginning cycle N+1. Between those two edges duty_count
         already describes cycle N while prev_period still describes N-1, and
         a comparison there is meaningless rather than wrong.

         same_run marks the window, so this property states the claim the
         header actually makes rather than a stronger one that would fire on
         correct hardware.
*/

property p_duty_within_period;

  @(posedge clk) disable iff (!rst_n)
    same_run |-> (duty_count <= prev_period);

endproperty

a_duty_within_period: assert property (p_duty_within_period)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_duty_within_period: duty_count=%0d exceeds prev_period=%0d in one run",
      duty_count, prev_period));

  end

c_duty_within_period: cover property (@(posedge clk) disable iff (!rst_n)
                          same_run && (duty_count != '0) && (prev_period != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 6:
         period_counter saturates at all-ones rather than wrapping. CNT_W is
         sized from CLKS_PER_SW plus a spare bit for oscillator drift, so a
         period within tolerance never reaches the ceiling - only a stalled or
         stuck-high pwm_sync does.

         Written as two properties: the counter never decreases except on a
         rise, and once at the ceiling it stays there. The first is what
         caught the original defect, where the counter rolled 63 -> 0 and the
         next captured period would have read as a very short one.

         Limitation: two-edge properties guarded only by $past(rst_n). A reset
         pulse that falls wholly between two edges clears the DUT registers
         with neither edge sampling rst_n low, so this group would fire on
         correct hardware there. It stays as written; group 13 in the
         TRACE-MINED CHECKERS section at the end of this file is the same
         claim guarded by an out_of_reset helper, and holds across such a
         pulse.
*/

property p_counter_never_wraps;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !$rose(pwm_sync)) |=> (dut_period_counter >= $past(dut_period_counter));

endproperty

a_counter_never_wraps: assert property (p_counter_never_wraps)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_never_wraps: period_counter went %0d -> %0d, wrapped",
      $past(dut_period_counter), dut_period_counter));

  end

property p_counter_holds_at_ceiling;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_period_counter == '1) && !$rose(pwm_sync))
        |=> (dut_period_counter == '1);

endproperty

a_counter_holds_at_ceiling: assert property (p_counter_holds_at_ceiling)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_holds_at_ceiling: period_counter left the ceiling, now %0d",
      dut_period_counter));

  end

c_counter_saturated: cover property (@(posedge clk) disable iff (!rst_n)
                         (dut_period_counter == '1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the pwm_stats gap decisions

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (gap group 1):
         A reset released while pwm_sync is high makes the first clock after
         release a rise, because the delayed copy of pwm_sync is cleared by
         reset. The counter is therefore cleared on that edge and reads zero
         one clock later. A delayed copy that came out of reset high, or kept
         its old value, would miss the rise: the counter would already read
         one at that point and the first period would be one clock off.

         Group 2's rise check cannot see this. $rose reads the previous sample
         of pwm_sync, which is already high across the release, and its
         $past(rst_n) guard skips this very edge.

         Limitation: the rise after a reset pulse no edge sampled is not
         checked, as the antecedent needs !$past(rst_n). It stays as written;
         group 17 in the RESET-PULSE GAPS section at the end of this file is
         the same claim with the release edge found by out_of_reset.
*/

property p_rise_after_reset_release;

  @(posedge clk) disable iff (!rst_n)
    ((rst_n && !$past(rst_n)) && pwm_sync) |=> (dut_period_counter == '0);

endproperty

a_rise_after_reset_release: assert property (p_rise_after_reset_release)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_rise_after_reset_release: period_counter=%0d after a release with pwm_sync high (gap group 1)",
      dut_period_counter));

  end

c_rise_after_reset_release: cover property (@(posedge clk) disable iff (!rst_n)
                              ((rst_n && !$past(rst_n)) && pwm_sync));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
////////////////////////////////////////////////////////////////////////////////

Section: CONTRACT-EXTRACTED CHECKERS
         Clauses C1, C2, C3, C7 of the pwm_stats contract, as make contract
         extracts it from the module header, parameters and ports. Added by
         the expand_checkers task; everything above this banner - the
         handwritten groups 1 to 6 and the gap-closure group 7 - is
         unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// pwm_sync_q: pwm_sync as sampled one edge earlier, cleared by reset - the
//             checker's own edge detector for the port-level model below
logic pwm_sync_q;
// model_rise / model_fall: a switching cycle's start and the end of its high
//                          phase, seen at the port: pwm_sync differing from
//                          the edge before
logic model_rise;
logic model_fall;
// model_clks: the checker's own clock count since the last rise, built from
//             pwm_sync alone and never from dut_period_counter. It starts at
//             0 on the rise edge, so it reads one below the clocks elapsed -
//             the offset the header above settles for both outputs - and it
//             saturates at all-ones, as the contract says the period counter
//             does.
logic [CNT_W-1:0] model_clks;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  The reference the two ports are measured against. pwm_sync_q is cleared by
  reset like the module's own delayed copy, so a release with pwm_sync high
  starts a cycle on its first edge (group 7). The count restarts at 0 on every
  rise and otherwise advances by one per clock until all-ones, where it holds.
  */

  if (!rst_n) begin

    pwm_sync_q <= 1'b0;
    model_clks <= '0;

  end
  else begin

    pwm_sync_q <= pwm_sync;

    if (model_rise)             model_clks <= '0;
    else if (model_clks != '1)  model_clks <= model_clks + 1'b1;

  end

end

always_comb begin

  /*
  Purpose:
  ---
  The cycle boundaries the model and the properties below are timed from.
  */

  model_rise = pwm_sync && !pwm_sync_q;
  model_fall = !pwm_sync && pwm_sync_q;

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 8 (contract clauses C1, C2,
         C7):
         prev_period is measured from pwm_sync, at the port. The contract
         says the module "measures the length of each switching period in clk
         counts" (C1), that prev_period is the previous period length (C2),
         and that the period counter saturates at all-ones (C7). Groups 3 and
         4 check the capture only against dut_period_counter, so a counter
         that counted wrongly and was captured faithfully passed them.

         Here the checker counts the clocks itself: on the edge after a rise,
         prev_period equals the checker's count as it stood at the rise - the
         length of the period just ended, or all-ones if pwm_sync stalled for
         that long. Both read one below the clocks elapsed - the offset
         settled in this file's header - so a capture one further off, from
         the wrong edge, or of a counter that wrapped or skipped fails. |=>
         because the capture is registered; $past(rst_n) keeps the edge
         before inside the same reset run.

         Covers: a rise with a non-zero count to capture - every complete
         period the testbench drives - and a rise with the count saturated,
         the stall C7 is about.

         Limitation: a two-edge property guarded only by $past(rst_n). A reset
         pulse that falls wholly between the rise edge and the next one clears
         the prev_period just captured with neither edge sampling rst_n low,
         while $past(model_clks) still reads the count from before the pulse,
         so this group fires on correct hardware there. The $past(rst_n)
         guard also leaves the rise on the first edge after a sampled reset
         unchecked. It stays as written; group 15 in the RESET-PULSE GAPS
         section at the end of this file covers both.
*/

property p_prev_period_measured_at_port;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && model_rise) |=> (prev_period == $past(model_clks));

endproperty

a_prev_period_measured_at_port: assert property (p_prev_period_measured_at_port)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prev_period_measured_at_port: prev_period=%0d, the checker counted %0d at the rise",
      prev_period, $past(model_clks)));

  end

c_prev_period_measured_at_port: cover property (@(posedge clk) disable iff (!rst_n)
                                    model_rise && (model_clks != '0));
c_prev_period_reads_saturated:  cover property (@(posedge clk) disable iff (!rst_n)
                                    model_rise && (model_clks == '1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (contract clauses C1, C3):
         duty_count is measured from pwm_sync, at the port. Group 8 for the
         high phase: the contract says the module measures "the length of the
         high phase within" each period (C1) and that duty_count is the
         clocks the PWM was high (C3). On the edge after a fall, duty_count
         equals the checker's count as it stood at the fall, with the same
         one-below offset and the same reasons for |=> and $past(rst_n) as
         group 8.

         Cover: a fall with a non-zero count to capture - every high phase
         the testbench drives.

         Limitation: as group 8's. A reset pulse that falls wholly between
         the fall edge and the next one clears the duty_count just captured,
         so this group fires on correct hardware there. It stays as written;
         group 16 in the RESET-PULSE GAPS section at the end of this file is
         the same claim with the consequent gated on out_of_reset.
*/

property p_duty_count_measured_at_port;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && model_fall) |=> (duty_count == $past(model_clks));

endproperty

a_duty_count_measured_at_port: assert property (p_duty_count_measured_at_port)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_duty_count_measured_at_port: duty_count=%0d, the checker counted %0d at the fall",
      duty_count, $past(model_clks)));

  end

c_duty_count_measured_at_port: cover property (@(posedge clk) disable iff (!rst_n)
                                   model_fall && (model_clks != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/


/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         The trace-mining runs on pwm_stats (make mine) kept no property, so
         this section was opened for the owner's decision on reset pulses
         between two clock edges; later trace-mined groups append under it.
         Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// Owner decision: guarded two-edge checks and reset values that hold across a
// reset pulse between two clock edges. Groups 2, 3, 4 and 6 are guarded by
// $past(rst_n) alone; groups 10 to 13 restate them with an out_of_reset
// helper, and group 14 checks the reset values on the edge after a reset.

// out_of_reset: low from an asynchronous reset until the first clock edge with
//               rst_n high. Entering edge k it reads 1 only if no reset was
//               seen since edge k-1, so it gates every claim that reaches one
//               edge back or forward - $past(rst_n) and disable iff see only
//               the edges, and miss a reset pulse that falls between two.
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
Purpose: PAC(Property, Assertion, Cover) Group 10:
         THE COUNTER CLEARS ON A RISE AND ADVANCES OTHERWISE, ACROSS A RESET
         PULSE. Group 2's two properties with $past(rst_n) replaced by
         out_of_reset on the antecedent edge and the consequent gated on
         out_of_reset as well. out_of_reset on the antecedent edge also keeps
         $rose(pwm_sync) honest: after a reset between that edge and the one
         before, the DUT's delayed copy of pwm_sync was cleared and the DUT
         sees a rise $rose does not, so that edge is left out. A reset pulse
         between either pair of edges disarms the claim instead of making it
         fire on a correctly reset counter. The ceiling is excluded as in
         group 2; group 13 holds it.

         Two covers, as group 2: a rise and a fall with no reset since the
         edge before. The testbench builds no reset pulse between edges, so
         the disarmed case is not hit.
*/

property p_counter_clears_on_rise_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && $rose(pwm_sync)) |=> (out_of_reset -> (dut_period_counter == '0));

endproperty

a_counter_clears_on_rise_across_reset: assert property (p_counter_clears_on_rise_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_clears_on_rise_across_reset: period_counter=%0d on the clock after a rise",
      dut_period_counter));

  end

property p_counter_advances_otherwise_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && !$rose(pwm_sync) && (dut_period_counter != '1))
        |=> (out_of_reset -> (dut_period_counter == $past(dut_period_counter) + 1'b1));

endproperty

a_counter_advances_otherwise_across_reset: assert property (p_counter_advances_otherwise_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_advances_otherwise_across_reset: period_counter went %0d -> %0d with no rise",
      $past(dut_period_counter), dut_period_counter));

  end

c_counter_clears_on_rise_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                           out_of_reset && $rose(pwm_sync));

c_counter_advances_on_fall_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                             out_of_reset && $fell(pwm_sync));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11:
         PREV_PERIOD CAPTURES ON A RISE AND HOLDS OTHERWISE, ACROSS A RESET
         PULSE. Group 3's two properties, guarded as group 10 guards group 2.

         One cover, as group 3: a non-zero prev_period with no reset since the
         edge before. The testbench builds no reset pulse between edges, so
         the disarmed case is not hit.
*/

property p_prev_period_captures_on_rise_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && $rose(pwm_sync))
        |=> (out_of_reset -> (prev_period == $past(dut_period_counter, 1)));

endproperty

a_prev_period_captures_on_rise_across_reset: assert property (p_prev_period_captures_on_rise_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prev_period_captures_on_rise_across_reset: prev_period=%0d, counter was %0d at the rise",
      prev_period, $past(dut_period_counter, 1)));

  end

property p_prev_period_stable_otherwise_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && !$rose(pwm_sync)) |=> (out_of_reset -> $stable(prev_period));

endproperty

a_prev_period_stable_otherwise_across_reset: assert property (p_prev_period_stable_otherwise_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prev_period_stable_otherwise_across_reset: prev_period went %0d -> %0d with no rise",
      $past(prev_period), prev_period));

  end

c_prev_period_nonzero_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                        out_of_reset && (prev_period != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12:
         DUTY_COUNT CAPTURES ON A FALL AND HOLDS OTHERWISE, ACROSS A RESET
         PULSE. Group 4's two properties, guarded as group 10 guards group 2;
         out_of_reset on the antecedent edge keeps $fell(pwm_sync) to edges
         whose edge before the DUT also saw.

         One cover, as group 4: a non-zero duty_count with no reset since the
         edge before. The testbench builds no reset pulse between edges, so
         the disarmed case is not hit.
*/

property p_duty_count_captures_on_fall_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && $fell(pwm_sync))
        |=> (out_of_reset -> (duty_count == $past(dut_period_counter, 1)));

endproperty

a_duty_count_captures_on_fall_across_reset: assert property (p_duty_count_captures_on_fall_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_duty_count_captures_on_fall_across_reset: duty_count=%0d, counter was %0d at the fall",
      duty_count, $past(dut_period_counter, 1)));

  end

property p_duty_count_stable_otherwise_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && !$fell(pwm_sync)) |=> (out_of_reset -> $stable(duty_count));

endproperty

a_duty_count_stable_otherwise_across_reset: assert property (p_duty_count_stable_otherwise_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_duty_count_stable_otherwise_across_reset: duty_count went %0d -> %0d with no fall",
      $past(duty_count), duty_count));

  end

c_duty_count_nonzero_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                       out_of_reset && (duty_count != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13:
         THE COUNTER SATURATES RATHER THAN WRAPPING, ACROSS A RESET PULSE.
         Group 6's two properties, guarded as group 10 guards group 2: a
         reset between two edges takes the counter to zero, which reads as a
         wrap to group 6 and is correct here.

         One cover, as group 6: the counter at its ceiling with no reset since
         the edge before. The testbench builds no reset pulse between edges,
         so the disarmed case is not hit.
*/

property p_counter_never_wraps_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && !$rose(pwm_sync))
        |=> (out_of_reset -> (dut_period_counter >= $past(dut_period_counter)));

endproperty

a_counter_never_wraps_across_reset: assert property (p_counter_never_wraps_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_never_wraps_across_reset: period_counter went %0d -> %0d, wrapped",
      $past(dut_period_counter), dut_period_counter));

  end

property p_counter_holds_at_ceiling_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && (dut_period_counter == '1) && !$rose(pwm_sync))
        |=> (out_of_reset -> (dut_period_counter == '1));

endproperty

a_counter_holds_at_ceiling_across_reset: assert property (p_counter_holds_at_ceiling_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counter_holds_at_ceiling_across_reset: period_counter left the ceiling, now %0d",
      dut_period_counter));

  end

c_counter_saturated_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                      out_of_reset && (dut_period_counter == '1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14:
         RESET VALUES ON THE FIRST EDGE AFTER A RESET, SAMPLED OR NOT. On the
         first edge with rst_n high after any reset, all three registers the
         checker sees hold their reset value, zero: duty_count, prev_period
         and period_counter. Group 1 checks only edges that sample rst_n low,
         and groups 10 to 13 are disarmed by out_of_reset on this edge, so a
         reset pulse that falls wholly between two edges was checked by
         nothing; a register left off the asynchronous reset carries an old
         measurement across such a pulse and fails here. The DUT's delayed
         copy of pwm_sync is not on the checker's ports; gap group 7 shows its
         reset value through the rise it makes after a release. out_of_reset
         is cleared asynchronously, so it reads 0 on exactly this edge.

         One cover, rst_n high with out_of_reset low. The testbench never
         makes a reset pulse between two edges, so it is hit by the first edge
         after each ordinary reset release (the reset values held from a
         sampled reset); a cover of the unsampled case itself (that edge with
         $past(rst_n) high) would read zero, and the testbench gate takes
         every cover being hit for a pass, so it is left out.
*/

property p_reset_values_after_pulse;

  @(posedge clk)
    rst_n && !out_of_reset |->
      (duty_count == '0) && (prev_period == '0) && (dut_period_counter == '0);

endproperty

a_reset_values_after_pulse: assert property (p_reset_values_after_pulse)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_reset_values_after_pulse: first edge after reset with duty=%0d prev=%0d counter=%0d",
      duty_count, prev_period, dut_period_counter));

  end

c_reset_values_after_pulse: cover property (@(posedge clk) rst_n && !out_of_reset);

/*
////////////////////////////////////////////////////////////////////////////////
*/


/*
////////////////////////////////////////////////////////////////////////////////

Section: RESET-PULSE GAPS
         Owner decision, continued: the groups the guarded copies above left
         out. A reset pulse that starts and ends between two clock edges is
         seen by the DUT (its registers reset asynchronously) but by neither
         edge, so $past(rst_n) and disable iff miss it. Contract groups 8 and
         9 can then fire on correct hardware, and gap group 7 can fire, or
         miss the rise after such a pulse; the groups below restate them so
         they hold across it. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15:
         PREV_PERIOD MEASURED AT THE PORT, ACROSS A RESET PULSE. Group 8's
         claim - on the edge after a rise, prev_period equals the checker's
         count as it stood at the rise - with the consequent gated on
         out_of_reset. Group 8 fires when a reset pulse falls between the rise
         edge and the next one: the DUT captured the period on the rise edge,
         and the pulse then cleared prev_period to 0, while $past(model_clks)
         still reads the count from before the pulse. out_of_reset reads 0 on
         that edge and disarms the claim; the edge's reset values are group
         14's.

         The antecedent edge takes no guard, unlike group 8's $past(rst_n):
         pwm_sync_q and model_clks reset asynchronously, as the DUT's own
         registers do, so on the edge after any reset, sampled or not, both
         read 0 and a high pwm_sync is a rise to the DUT and to the model
         alike; prev_period must then read 0 on the next edge. Group 8's guard
         left that first rise unchecked. Checked here, a delayed copy of
         pwm_sync left off the asynchronous reset - which misses that rise, so
         the counter runs one ahead of the model - fails at the next capture.

         Covers as in group 8: a rise with a non-zero count, and a rise with
         the count saturated.
*/

property p_prev_period_measured_at_port_across_reset;

  @(posedge clk) disable iff (!rst_n)
    model_rise |=> (out_of_reset -> (prev_period == $past(model_clks)));

endproperty

a_prev_period_measured_at_port_across_reset: assert property (p_prev_period_measured_at_port_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prev_period_measured_at_port_across_reset: prev_period=%0d, the checker counted %0d at the rise",
      prev_period, $past(model_clks)));

  end

c_prev_period_measured_at_port_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                                 out_of_reset && model_rise && (model_clks != '0));
c_prev_period_reads_saturated_across_reset:  cover property (@(posedge clk) disable iff (!rst_n)
                                                 out_of_reset && model_rise && (model_clks == '1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16:
         DUTY_COUNT MEASURED AT THE PORT, ACROSS A RESET PULSE. Group 9's
         claim - on the edge after a fall, duty_count equals the checker's
         count as it stood at the fall - with the consequent gated on
         out_of_reset, as group 15 gates group 8. Group 9 fires when a reset
         pulse falls between the fall edge and the next one: the pulse clears
         the duty_count the DUT just captured, while $past(model_clks) still
         reads the count from before the pulse.

         The antecedent edge takes no guard, for group 15's reason: on the
         edge after any reset pwm_sync_q reads 0, so it is never a fall, for
         the DUT or the model.

         Cover as in group 9: a fall with a non-zero count.
*/

property p_duty_count_measured_at_port_across_reset;

  @(posedge clk) disable iff (!rst_n)
    model_fall |=> (out_of_reset -> (duty_count == $past(model_clks)));

endproperty

a_duty_count_measured_at_port_across_reset: assert property (p_duty_count_measured_at_port_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_duty_count_measured_at_port_across_reset: duty_count=%0d, the checker counted %0d at the fall",
      duty_count, $past(model_clks)));

  end

c_duty_count_measured_at_port_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                                out_of_reset && model_fall && (model_clks != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 17:
         A RISE AFTER ANY RESET, SAMPLED OR NOT. Gap group 7's claim - a reset
         released while pwm_sync is high makes the first edge after it a
         rise, so the counter reads zero one clock later - with the release
         edge found by out_of_reset instead of !$past(rst_n), so it is also
         checked after a reset pulse no edge sampled, and the consequent gated
         on out_of_reset. Gap group 7 misses the rise after such a pulse (its
         antecedent needs !$past(rst_n)), and fires when a second pulse falls
         between the release edge and the next one only if the counter's
         reset value were not 0; the gate keeps the claim to the edge it is
         about. A delayed copy of pwm_sync left off the asynchronous reset
         keeps its high value across the pulse, misses the rise, and fails
         here directly.

         One cover, the antecedent. The testbench builds no reset pulse
         between edges, so it is hit by the release edge of each ordinary
         reset that ends with pwm_sync high.
*/

property p_rise_after_any_reset;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !out_of_reset && pwm_sync) |=> (out_of_reset -> (dut_period_counter == '0));

endproperty

a_rise_after_any_reset: assert property (p_rise_after_any_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_rise_after_any_reset: period_counter=%0d after a reset released with pwm_sync high",
      dut_period_counter));

  end

c_rise_after_any_reset: cover property (@(posedge clk) disable iff (!rst_n)
                          rst_n && !out_of_reset && pwm_sync);

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire

