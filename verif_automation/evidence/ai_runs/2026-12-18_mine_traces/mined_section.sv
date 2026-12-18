/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidate M3 (judged intended) of the pgood_gen trace-mining run
         (make mine), by the mine_traces task, passed by its gate: lint clean,
         the module's testbench passing on the real RTL, every cover hit.
         Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M3):
         pwm_fall, the module's cycle-boundary pulse, is high on exactly the
         clocks where pwm_sync has just fallen - one clock per switching cycle,
         never otherwise - on every clock after the first out of reset. Group 5
         takes the pulse as the witness for a counter step and group 7 checks
         the counter against falling edges seen from outside, so a wrong pulse
         shows only while the counter is counting; a pulse that fires
         spuriously, or not at all, while the counter is cleared or saturated
         passed both. Trace mining found the relation on every counted clock
         pair of five traces (119,958).
*/

// mined: past `pwm_fall == $fell(pwm_sync)`, support 119958 (tested on
// testbench 353, shadow 7986, shadow_r2 15946, shadow_r3 31947, shadow_r4
// 63853 clocks)

property p_pwm_fall_is_pwm_sync_falling_edge;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> (dut_pwm_fall == $fell(pwm_sync));

endproperty

a_pwm_fall_is_pwm_sync_falling_edge: assert property (p_pwm_fall_is_pwm_sync_falling_edge)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pwm_fall_is_pwm_sync_falling_edge: pwm_fall is not the falling edge of pwm_sync"));

  end

c_pwm_fall_is_pwm_sync_falling_edge: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && dut_pwm_fall);

/*
////////////////////////////////////////////////////////////////////////////////
*/

