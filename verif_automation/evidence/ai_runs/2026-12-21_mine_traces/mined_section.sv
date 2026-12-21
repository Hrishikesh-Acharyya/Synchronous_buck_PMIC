/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From anomaly N5 (the property each break shows) of the supervisor
         trace-mining run (make mine), by the mine_traces task, passed by its
         gate: lint clean, the module's testbench passing on the real RTL,
         every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined anomaly N5):
         RESET LANDS IN S_OFF, EVEN UNSEEN. On the first edge after a reset -
         out_of_reset still low, so a reset was seen since the edge before -
         the state is S_OFF, the reset value the RTL header promises. This
         includes a reset pulse that falls entirely between two edges, which
         rst_n sampled at an edge misses: group 1 cannot see it, and groups 6
         to 10 are disarmed on that edge by out_of_reset, so without this group
         a state register the asynchronous reset did not reach would pass every
         check. The cover is the unsampled pulse itself: rst_n high on the edge
         before and out_of_reset low on this one.
*/

// mined: near-rule next `(next_state == 2'd2) |=> (state_out == 2'd2)`,
// support 69739, broken at E1 (testbench clock 165); unchecked property: this
// is the property the break shows, not the mined rule

property p_reset_pulse_lands_off;

  @(posedge clk) disable iff (!rst_n)
    !out_of_reset |-> (state_out == pmic_types_pkg::S_OFF);

endproperty

a_reset_pulse_lands_off: assert property (p_reset_pulse_lands_off)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_reset_pulse_lands_off: state_out not S_OFF on the first edge after a reset, including a reset pulse no edge sampled"));

  end

c_reset_pulse_lands_off: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && !out_of_reset);

/*
////////////////////////////////////////////////////////////////////////////////
*/

