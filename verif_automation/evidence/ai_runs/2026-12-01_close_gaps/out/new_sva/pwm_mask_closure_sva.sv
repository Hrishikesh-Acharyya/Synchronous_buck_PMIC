/*

# Filename:         pwm_mask_closure_sva.sv

# File Description: Gap-closure checker for pwm_mask. Adds claims the first
#                   checker (pwm_mask_sva.sv) does not state: reset values,
#                   the exact realised on-time (max_on_counts + 1 clk) and its
#                   behaviour when the ceiling moves or the input stays high.
#                   Attached with its own bind at the end of the file.

# Global variables: None

*/

`default_nettype none

module pwm_mask_closure_sva #(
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

bind pwm_mask pwm_mask_closure_sva #(
    .ON_TIME_W(ON_TIME_W)
) u_closure_sva (
    .dut_run_counter(run_counter),
    .*
);

`default_nettype wire
