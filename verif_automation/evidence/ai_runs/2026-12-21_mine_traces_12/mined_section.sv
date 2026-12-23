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

