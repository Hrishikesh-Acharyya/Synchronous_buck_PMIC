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



//=======================================================================
// Gap closure: pwm_mask gap groups 1 to 4 (hand-assembled test of the flow)
//=======================================================================


// rst_n_q:       rst_n as seen on the previous edge, so release is visible
// released_now:  first edge on which rst_n reads high after a reset
// sync_n:        clocks pwm_sync has been high up to and including the
//                previous edge, saturating; the checker's own pulse-width
//                measure, one bit wider than the ceiling so ceiling + 1 fits
// max_q:         max_on_counts as seen on the previous edge
// ceil_steady:   max_on_counts has not changed since the pulse began
// ceil_ok:       the ceiling held still for the whole pulse so far
// max_plus1:     the realised on-time documented in the DUT header
logic                 rst_n_q;
logic                 released_now;
logic [ON_TIME_W:0]   sync_n;
logic [ON_TIME_W-1:0] max_q;
logic                 ceil_steady;
logic                 ceil_ok;
logic [ON_TIME_W:0]   max_plus1;

assign released_now = rst_n && !rst_n_q;
assign ceil_ok      = ceil_steady && (max_on_counts == max_q);
assign max_plus1    = {1'b0, max_on_counts} + (ON_TIME_W+1)'(1);

always_ff @(posedge clk) begin

    /*
    Purpose:
    ---
    The checker's own measure of the input pulse: how long pwm_sync has been
    high, whether the ceiling stayed put meanwhile, and the reset history.
    Independent of the DUT's run_counter.
    */

    rst_n_q <= rst_n;
    max_q   <= max_on_counts;

    if (!rst_n || !pwm_sync) begin

        sync_n      <= '0;
        ceil_steady <= 1'b1;

    end
    else begin

        if (sync_n != '1) sync_n <= sync_n + (ON_TIME_W+1)'(1);
        ceil_steady <= ceil_ok;

    end

end


/*
Purpose: PAC(Property, Assertion, Cover) Group 1 (gap group 1):
         Reset values. While reset is held the run counter reads zero, and
         a pulse that is high when reset is released is passed from its first
         edge (the envelope re-arms to open, not left closed by an earlier
         truncation).

         Reset itself is the subject of the counter claim, so it carries no
         disable iff. The release claim sits behind released_now. pwm_out low
         in reset is already a_pwm_out_low_on_reset; the testbench stimulus
         (reset mid-pulse, released with pwm_sync high) is what exposes it.
*/

property p_run_counter_zero_in_reset;

  @(posedge clk)
    (!rst_n && !rst_n_q) |-> (dut_run_counter == '0);

endproperty

a_run_counter_zero_in_reset: assert property (p_run_counter_zero_in_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_run_counter_zero_in_reset: run counter reads %0d during reset",
      dut_run_counter));

  end

c_run_counter_zero_in_reset: cover property (@(posedge clk) (!rst_n && !rst_n_q));

c_reset_with_counter_running: cover property (@(posedge clk)
   (!rst_n && rst_n_q && $past(dut_run_counter != '0)));

c_reset_after_cut: cover property (@(posedge clk)
   (!rst_n && rst_n_q && $past(pwm_sync && !pwm_out)));

property p_pulse_passes_after_release;

  @(posedge clk) disable iff (!rst_n)
    (released_now && pwm_sync && (max_on_counts != '0)) |=> pwm_out;

endproperty

a_pulse_passes_after_release: assert property (p_pulse_passes_after_release)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_pulse_passes_after_release: pulse high at reset release did not reach pwm_out"));

  end

c_pulse_passes_after_release: cover property (@(posedge clk) disable iff (!rst_n)
   (released_now && pwm_sync && (max_on_counts != '0)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2 (gap group 2):
         The truncation point is exact. With the ceiling steady, pwm_out is
         high on every one of the first max_on_counts + 1 clocks after the
         input rises and low on every clock after that. sync_n is the number
         of high input clocks up to the previous edge (pwm_out is registered).

         Pass and cut are separate assertions because a fault moves the cut
         either way: early cuts break the pass claim, late cuts the cut claim.
*/

property p_pulse_passes_whole;

  @(posedge clk) disable iff (!rst_n)
    (ceil_ok && (sync_n != '0) && (sync_n <= max_plus1)) |-> pwm_out;

endproperty

a_pulse_passes_whole: assert property (p_pulse_passes_whole)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_pulse_passes_whole: pulse cut early, after %0d high clocks with ceiling %0d",
      sync_n, max_on_counts));

  end

c_pulse_passes_whole: cover property (@(posedge clk) disable iff (!rst_n)
   (ceil_ok && (sync_n != '0) && (sync_n <= max_plus1)));

property p_pulse_cut_exactly;

  @(posedge clk) disable iff (!rst_n)
    (ceil_ok && (sync_n > max_plus1)) |-> !pwm_out;

endproperty

a_pulse_cut_exactly: assert property (p_pulse_cut_exactly)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_pulse_cut_exactly: pulse still high after %0d clocks with ceiling %0d",
      sync_n, max_on_counts));

  end

c_pulse_cut_exactly: cover property (@(posedge clk) disable iff (!rst_n)
   (ceil_ok && (sync_n > max_plus1)));

c_pulse_cut_at_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
   (ceil_ok && (sync_n == max_plus1) && pwm_out));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: Directed-scenario covers (gap groups 3 and 4). No assertion of their
         own: a_long_pulses_truncated and a_pwm_out_cannot_go_back_up_once_truncated
         in pwm_mask_sva.sv, and a_pulse_cut_exactly above, state what must hold.
         These show the testbench built the cases.

         c_ceiling_below_count: the ceiling was lowered below the elapsed
                                count while the input was high (group 3).
         c_stuck_high_past_range: the input stayed high longer than the
                                counter range with a ceiling above half of it
                                (group 4).
*/

c_ceiling_below_count: cover property (@(posedge clk) disable iff (!rst_n)
   (pwm_sync && (dut_run_counter > max_on_counts) && !ceil_steady));

c_stuck_high_past_range: cover property (@(posedge clk) disable iff (!rst_n)
   (ceil_ok && max_on_counts[ON_TIME_W-1] && sync_n[ON_TIME_W]));

/*
////////////////////////////////////////////////////////////////////////////////
*/


endmodule

`default_nettype wire

