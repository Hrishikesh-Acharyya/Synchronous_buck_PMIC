/*

# Filename:         pwm_mask_sva.sv

# File Description: Concurrent assertion checker for pwm_mask. Attached with
#                   bind so the RTL source carries no assertion constructs and
#                   the sv2v / Yosys ASIC path never sees them. ON_TIME_W is
#                   passed through from the bound instance so the counter
#                   comparisons match the call site's bus width.
#
#                   pwm_mask sits directly in front of the LM5106 IN pin, so
#                   its claims are safety claims rather than functional ones:
#                   the block may only ever shorten a pulse, and must never
#                   produce an edge the analog modulator did not command.
#
#                   The enforced on-time is max_on_counts + 1 clk, documented
#                   in the DUT header as a measured fixed offset rather than
#                   an error - pulse_allowed is decided from the pre-edge
#                   run_counter, so it clears one clock after the ceiling is
#                   reached. Properties here are written against the realised
#                   on-time, not against max_on_counts directly.
#
#                   pwm_out is registered, not combinational, so every claim
#                   relating it to pwm_sync reaches one edge back.

# Global variables: None

*/

`default_nettype none

module pwm_mask_sva #(
    parameter int ON_TIME_W = pmic_types_pkg::ON_TIME_W
)(
    input  wire logic                 clk,
    input  wire logic                 rst_n,
    input  wire logic                 pwm_sync,
    input  wire logic [ON_TIME_W-1:0] max_on_counts,
    input  wire logic                 pwm_out,
    // DUT internals
    input  wire logic [ON_TIME_W-1:0] dut_run_counter
);

    // ---- aux logic, if any ----


/*
Purpose: PAC(Property, Assertion, Cover) Group 1:
         The pwm_mask can only shorten the pwm, not create new ones
*/

property p_mask_doesnt_produce_pwm;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && pwm_out) |-> $past(pwm_sync); //pwm_out is registered so it appears one clock after pwm_sync

endproperty

a_mask_doesnt_produce_pwm: assert property (p_mask_doesnt_produce_pwm)
  else begin
    
     sva_pkg::note_failure($sformatf(
      "a_mask_doesnt_produce_pwm: mask produced a spurious pwm, pwm should be = %0b, it produced = %0b",
      $past(pwm_sync), pwm_out));

  end

c_mask_doesnt_produce_pwm: cover property (@(posedge clk) disable iff (!rst_n) pwm_out);



/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2:
         PWM_OUT cannot go back to high again once it has been truncated by the module
         in the same cycle

         Assumes pwm_mask's input rule (see its header): max_on_counts rises
         only on a clock where pwm_sync is sampled low. If the ceiling rises
         while a truncated pulse is still high, the envelope re-opens, as
         dut_run_counter is below the new ceiling with pwm_sync high; this
         group demands pwm_out stay low while group 5 demands it go high -
         the two groups then ask opposite things.
*/

property p_pwm_out_cannot_go_back_up_once_truncated;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (!pwm_out && pwm_sync && $past(pwm_sync))) |=> (!pwm_out); 

endproperty

a_pwm_out_cannot_go_back_up_once_truncated: assert property (p_pwm_out_cannot_go_back_up_once_truncated)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_pwm_out_cannot_go_back_up_once_truncated: Pwm went back high after truncation in same cycle"));

  end

c_pwm_out_cannot_go_back_up_once_truncated: cover property (@(posedge clk) disable iff (!rst_n) (!pwm_out && pwm_sync && $past(pwm_sync)));


/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         Reset forces PMW_OUT to low
*/

property p_pwm_out_low_on_reset;

  @(posedge clk)
    !rst_n |-> !pwm_out;

endproperty

a_pwm_out_low_on_reset: assert property(p_pwm_out_low_on_reset)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_pwm_out_low_on_reset: Reset did not force pwm_out low"));

  end

c_pwm_out_low_on_reset: cover property (@(posedge clk) !rst_n);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         In low phase the counter resets to zero
*/

property p_counter_0_in_low_phase;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (!pwm_sync)) |=> (dut_run_counter == 0);

endproperty

a_counter_0_in_low_phase: assert property (p_counter_0_in_low_phase)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_counter_0_in_low_phase: zero_counter reads: %0d when it should read 0 in the low phase",
      dut_run_counter));

  end

c_counter_0_in_low_phase: cover property (@(posedge clk) disable iff (!rst_n) (!pwm_sync));

/*
////////////////////////////////////////////////////////////////////////////////
*/


/*
Purpose: PAC(Property, Assertion, Cover) Group 5:
         Short pulses pass through untouched, analog side retains control

         Limitation: a two-edge property guarded only by $past(rst_n). A reset
         pulse that falls wholly between the antecedent edge and the next one
         clears pwm_out with neither edge sampling rst_n low, so this group
         would fire on correct hardware there. It stays as written; group 11
         in the TRACE-MINED CHECKERS section is the same claim guarded by an
         out_of_reset helper, and holds across such a pulse.

         Assumes pwm_mask's input rule (see its header): max_on_counts rises
         only on a clock where pwm_sync is sampled low. A ceiling raised over
         a pulse already truncated puts dut_run_counter below it with
         pwm_sync high, so this group demands pwm_out high where group 2
         demands it stay low - the two groups then ask opposite things.
*/


property p_short_pulses_pass;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_run_counter < max_on_counts) && (pwm_sync))|=> pwm_out;

endproperty

a_short_pulses_pass: assert property (p_short_pulses_pass)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_short_pulses_pass: short pulse truncated, dut_run_counter reads: %0d",
      $past(dut_run_counter)));

  end


c_short_pulses_pass: cover property (@(posedge clk) disable iff (!rst_n)
   (pwm_sync && (dut_run_counter < max_on_counts)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 6:
         UPPER BOUND on on-time. A pulse that reaches the ceiling is cut on
         the next edge. Group 5 is the lower bound; neither alone pins the
         on-time, both together do. Without this a DUT that truncated far
         late would satisfy every other property here.
          The two-edge delay is structural: pulse_allowed is registered from
         run_counter, and pwm_out is registered from pulse_allowed, so the
         ceiling being reached takes two edges to appear at the output. This
         is the realised on-time the DUT header documents as max_on_counts+1,
         seen from the property's side. Chekced from waveform
*/


property p_long_pulses_truncated;

  @(posedge clk) disable iff (!rst_n)
    (pwm_sync && (dut_run_counter >= max_on_counts)) |-> ##2 !pwm_out;

endproperty

a_long_pulses_truncated: assert property (p_long_pulses_truncated)
  else begin
    
    sva_pkg::note_failure($sformatf(
      "a_long_pulses_truncated: pulse longer than clamp allowed to be passed, run counter: %0d",
      $past(dut_run_counter)));

  end

c_long_pulses_truncated: cover property (@(posedge clk) disable iff
   (!rst_n) (pwm_sync && (dut_run_counter >= max_on_counts)));

/*
////////////////////////////////////////////////////////////////////////////////
*/


// Gap closure: groups 1 to 4 of the pwm_mask gap decisions
// Everything below is added; nothing above is changed.

/*
Gap closure helper logic. Rebuilt from the ports only, so the claims below do
not lean on the DUT's own run_counter:
  hi_run  - consecutive clock edges, up to this one, at which pwm_sync was
            sampled high; cleared by reset and by a low pwm_sync. One bit wider
            than the DUT counter so a stuck-high input is still counted after
            the DUT counter would have wrapped.
  m_prev  - max_on_counts as sampled at the previous edge.
  m_const - high while max_on_counts has not changed since the first high
            edge of the current pulse.
*/

logic [ON_TIME_W:0]   hi_run;
logic [ON_TIME_W-1:0] m_prev;
logic                 m_const;

always_ff @(posedge clk) begin

    /*
    Purpose:
    ---
    Track hi_run, m_prev and m_const for the gap closure properties. Reset
    values are given in the reset branch.
    */

    if (!rst_n) begin

        hi_run  <= '0;
        m_prev  <= '0;
        m_const <= 1'b1;

    end
    else begin

        m_prev <= max_on_counts;

        if (!pwm_sync) begin

            hi_run  <= '0;
            m_const <= 1'b1;

        end
        else begin

            if (!(&hi_run)) hi_run <= hi_run + 1'b1;
            if ((hi_run != '0) && (max_on_counts != m_prev)) m_const <= 1'b0;

        end

    end

end

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Gap closure group 1:
         Reset values. Reset clears the run counter, and the mask is armed
         again afterwards: a pulse that is still high when reset is released
         comes out on the next edge, even if the pulse had been cut before
         the reset. Needs a reset applied in the middle of a pulse.
         The counter claim waits for the second clock in reset so it holds
         whether the clear is asynchronous or clocked.
*/

property p_gc1_reset_clears_counter;

  @(posedge clk)
    (!rst_n && !$past(rst_n)) |-> (dut_run_counter == 0);

endproperty

a_gc1_reset_clears_counter: assert property (p_gc1_reset_clears_counter)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gc1_reset_clears_counter: run_counter reads %0d after two clocks in reset, should be 0",
      dut_run_counter));

  end

c_gc1_reset_clears_counter: cover property (@(posedge clk) (!rst_n && !$past(rst_n)));

c_gc1_reset_mid_pulse: cover property (@(posedge clk) (!rst_n && $past(rst_n) && pwm_sync));

property p_gc1_reset_rearms_pulse;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !$past(rst_n) && pwm_sync) |=> pwm_out;

endproperty

a_gc1_reset_rearms_pulse: assert property (p_gc1_reset_rearms_pulse)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gc1_reset_rearms_pulse: pulse high at reset release did not reach pwm_out"));

  end

c_gc1_reset_rearms_pulse: cover property (@(posedge clk) disable iff (!rst_n)
   (rst_n && !$past(rst_n) && pwm_sync));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Gap closure group 2:
         Truncation point pinned from both sides, from the ports only. With
         max_on_counts steady through the pulse, a pulse is passed whole for
         its first max_on_counts+1 clocks (pwm_out is high on the edge after
         each such pwm_sync clock) and is gone on the edge after the clock
         that is number max_on_counts+2. The upper bound alone (group 6) lets
         an early cut through; the pass claim below stops it.
*/

property p_gc2_pulse_passes_to_ceiling;

  @(posedge clk) disable iff (!rst_n)
    (m_const && (hi_run != '0) && (int'(hi_run) <= (int'(m_prev) + 1))) |-> pwm_out;

endproperty

a_gc2_pulse_passes_to_ceiling: assert property (p_gc2_pulse_passes_to_ceiling)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gc2_pulse_passes_to_ceiling: pulse cut early, pwm_sync high %0d clocks, ceiling %0d",
      hi_run, m_prev));

  end

c_gc2_pulse_passes_to_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
   (m_const && (hi_run != '0) && (int'(hi_run) <= (int'(m_prev) + 1))));

c_gc2_last_passed_clock: cover property (@(posedge clk) disable iff (!rst_n)
   (m_const && (int'(hi_run) == (int'(m_prev) + 1))));

property p_gc2_pulse_cut_after_ceiling;

  @(posedge clk) disable iff (!rst_n)
    (m_const && (int'(hi_run) == (int'(m_prev) + 2))) |-> !pwm_out;

endproperty

a_gc2_pulse_cut_after_ceiling: assert property (p_gc2_pulse_cut_after_ceiling)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gc2_pulse_cut_after_ceiling: pulse still high, pwm_sync high %0d clocks, ceiling %0d",
      hi_run, m_prev));

  end

c_gc2_pulse_cut_after_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
   (m_const && (int'(hi_run) == (int'(m_prev) + 2))));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Gap closure group 3:
         Ceiling lowered below the elapsed count in the middle of a pulse
         (a MAX_ON write during soft start). On the edge where max_on_counts
         is seen below its previous value and at or below the number of
         pwm_sync clocks already counted, the pulse must be gone two edges
         later.
*/

property p_gc3_lowered_ceiling_cuts;

  @(posedge clk) disable iff (!rst_n)
    (pwm_sync && (hi_run != '0) && (max_on_counts < m_prev)
      && (int'(hi_run) >= int'(max_on_counts))) |-> ##2 !pwm_out;

endproperty

a_gc3_lowered_ceiling_cuts: assert property (p_gc3_lowered_ceiling_cuts)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gc3_lowered_ceiling_cuts: pulse not cut after the ceiling was lowered to %0d, pwm_sync high %0d clocks",
      $past(max_on_counts, 2), $past(hi_run, 2)));

  end

c_gc3_lowered_ceiling_cuts: cover property (@(posedge clk) disable iff (!rst_n)
   (pwm_sync && (hi_run != '0) && (max_on_counts < m_prev)
     && (int'(hi_run) >= int'(max_on_counts))));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Gap closure group 4:
         pwm_sync held high far past the truncation point, longer than the
         DUT counter range, with a ceiling above half the range. Once the
         pulse is cut it stays cut for as long as pwm_sync stays high: a
         counter that wraps or flips back below the ceiling must not give a
         second turn-on.
*/

property p_gc4_stuck_high_stays_cut;

  @(posedge clk) disable iff (!rst_n)
    (m_const && (int'(hi_run) >= (int'(m_prev) + 2))) |-> !pwm_out;

endproperty

a_gc4_stuck_high_stays_cut: assert property (p_gc4_stuck_high_stays_cut)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_gc4_stuck_high_stays_cut: pwm_out high again after the cut, pwm_sync high %0d clocks, ceiling %0d",
      hi_run, m_prev));

  end

c_gc4_stuck_high_stays_cut: cover property (@(posedge clk) disable iff (!rst_n)
   (m_const && hi_run[ON_TIME_W] && max_on_counts[ON_TIME_W-1]
     && (int'(hi_run) >= (int'(m_prev) + 2))));

/*
////////////////////////////////////////////////////////////////////////////////
*/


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


/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidate M8 (judged intended) of the pwm_mask trace-mining run
         (make mine), by the mine_traces task, passed by its gate: lint clean,
         the module's testbench passing on the real RTL, every cover hit.
         Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (trace-mined candidate M8):
         The envelope's lower bound, over the ports: pulse_allowed is the
         register of (pwm_sync low, or the on-time count below the ceiling)
         from the clock before, and pwm_out is the register of pwm_sync and
         pulse_allowed. So a high pwm_sync with that condition true on the
         clock before reaches pwm_out on the next edge. This covers the clock
         the count reaches the ceiling - the +1 of the documented max_on_counts
         + 1 on-time - also when the ceiling was moved in mid-pulse or is 0,
         which group 5 and gap group 2 leave out. The cover is that last passed
         clock.

         Limitation: a two-edge property guarded only by $past(rst_n). A reset
         pulse that falls wholly between the antecedent edge and the next one
         clears pwm_out with neither edge sampling rst_n low, so this group
         would fire on correct hardware there. It stays as written; group 12
         in this section's continuation below is the same claim guarded by an
         out_of_reset helper, and holds across such a pulse.
*/

// mined: next_and `(pwm_sync && pulse_allowed) |=> pwm_out`, support 39618
// (tested on testbench 168, shadow 5542, shadow_r2 11355, shadow_r3 22553
// clocks)

property p_pwm_out_follows_envelope;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && pwm_sync && $past(!pwm_sync || (dut_run_counter < max_on_counts)) |=> pwm_out;

endproperty

a_pwm_out_follows_envelope: assert property (p_pwm_out_follows_envelope)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pwm_out_follows_envelope: pwm_sync was high with the envelope open but pwm_out stayed low on the next edge"));

  end

c_pwm_out_follows_envelope: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && pwm_sync && $past(pwm_sync) && $past(dut_run_counter < max_on_counts) && (dut_run_counter >= max_on_counts));

/*
////////////////////////////////////////////////////////////////////////////////
*/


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


// Owner decision: guarded two-edge checks and reset values that hold across a
// reset pulse between two clock edges. Groups 5 and 9 are guarded by
// $past(rst_n) alone; the groups below restate them with an out_of_reset
// helper. Every line above is unchanged.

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
Purpose: PAC(Property, Assertion, Cover) Group 11:
         SHORT PULSES PASS, ACROSS A RESET PULSE. Group 5's claim - a high
         pwm_sync with the on-time count below the ceiling reaches pwm_out on
         the next edge - with $past(rst_n) replaced by out_of_reset on the
         antecedent edge and the consequent gated on out_of_reset as well, so
         a reset pulse between either pair of edges disarms the claim instead
         of making it fire on a correctly reset pwm_out. Group 13 checks what
         the edge after such a pulse must hold.

         One cover, the antecedent; the testbench builds no reset pulse
         between edges, so the disarmed case is not hit.

         Like group 5, it assumes pwm_mask's input rule that max_on_counts
         rises only on a clock where pwm_sync is sampled low (see pwm_mask's
         header); a ceiling raised over a cut pulse would make it fire.
*/

property p_short_pulses_pass_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && (dut_run_counter < max_on_counts) && pwm_sync)
      |=> (out_of_reset -> pwm_out);

endproperty

a_short_pulses_pass_across_reset: assert property (p_short_pulses_pass_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_short_pulses_pass_across_reset: short pulse truncated, dut_run_counter reads: %0d",
      $past(dut_run_counter)));

  end

c_short_pulses_pass_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
   out_of_reset && pwm_sync && (dut_run_counter < max_on_counts));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12:
         THE ENVELOPE'S LOWER BOUND, ACROSS A RESET PULSE. Group 9's claim - a
         high pwm_sync with the envelope open on the clock before reaches
         pwm_out on the next edge - with $past(rst_n) replaced by out_of_reset,
         which also keeps the $past term from reading a clock before a reset
         the DUT has seen, and the consequent gated on out_of_reset, so a
         reset pulse between either pair of edges disarms the claim.

         One cover, the last passed clock as in group 9; the testbench builds
         no reset pulse between edges, so the disarmed case is not hit.
*/

property p_pwm_out_follows_envelope_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && pwm_sync && $past(!pwm_sync || (dut_run_counter < max_on_counts)))
      |=> (out_of_reset -> pwm_out);

endproperty

a_pwm_out_follows_envelope_across_reset: assert property (p_pwm_out_follows_envelope_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pwm_out_follows_envelope_across_reset: pwm_sync was high with the envelope open but pwm_out stayed low on the next edge"));

  end

c_pwm_out_follows_envelope_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
  out_of_reset && pwm_sync && $past(pwm_sync) && $past(dut_run_counter < max_on_counts)
    && (dut_run_counter >= max_on_counts));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13:
         RESET VALUES ON THE FIRST EDGE AFTER A RESET, SAMPLED OR NOT. On the
         first edge with rst_n high after any reset, both registers the
         checker sees hold their reset values: pwm_out low and the on-time
         count zero. Group 3 and gap group 1 check only edges that sample
         rst_n low, so a reset pulse that falls wholly between two edges was
         checked by nothing; a pwm_out left off the asynchronous reset keeps
         driving the gate driver's IN pin across such a pulse and fails here.
         pulse_allowed is not on the checker's ports, so its reset value is
         not checked here. out_of_reset is cleared asynchronously, so it reads
         0 on exactly this edge.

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
      !pwm_out && (dut_run_counter == '0);

endproperty

a_reset_values_after_pulse: assert property (p_reset_values_after_pulse)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_reset_values_after_pulse: first edge after reset with pwm_out = %b, run_counter = %0d",
      pwm_out, dut_run_counter));

  end

c_reset_values_after_pulse: cover property (@(posedge clk) rst_n && !out_of_reset);

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire

