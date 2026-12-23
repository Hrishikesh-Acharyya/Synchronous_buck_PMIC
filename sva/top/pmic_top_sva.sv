/*

# Filename:         pmic_top_sva.sv

# File Description: Bound checker for pmic_top. Holds the claims that only the
#                   top level can make: how the blocks are WIRED to each other
#                   and to the pins. Every block below has its own checker for
#                   its own behaviour; nothing here repeats one of them. What
#                   is left is what a miswired top would break while every
#                   block still passed its own checker:
#                     - reset: every power-stage output is safe while the
#                       synchronised reset is low
#                     - the LM5106 enable: high only in S_SS or S_RUN, and only
#                       while every enable is given and every hard fault is
#                       clear, as the supervisor actually sees them
#                     - the gate PWM: only ever a pulse the modulator asked for
#                     - PGOOD: only while regulating; switch_supply is PGOOD
#                     - MISO: silent in a build without telemetry
#
#                   Claim tags: every claim here
#                   is I - it holds on every edge and the bound checker is the
#                   whole check. The M claims - which state, which LEDs and
#                   which strike level a given sequence of board events leads
#                   to - need a model, and live in the cocotb testbench
#                   (tb/top/pmic_top, supervisor_model.py).
#
#                   Bound into pmic_top's scope with (.*), so the inputs are
#                   pmic_top's own internal nets: the debounced flags the
#                   supervisor sees, its state decode and spi_enable. Those
#                   names exist in the sv2v output too, so the same bind
#                   works on the converted Verilog.

# Global variables: None

*/

`default_nettype none

module pmic_top_sva #(
    parameter bit TELEMETRY_EN = 1'b1
)(
    input  wire logic       clk,
    input  wire logic       rst_n,                   // synchronised reset
    input  wire logic       Osc_sync,                // modulator PWM, synchronised
    input  wire logic       en_from_switch_sync_db,  // enable switch, debounced
    input  wire logic       spi_enable,              // host enable (tied 1 without telemetry)
    input  wire logic       OTP_sync_db,             // over-temperature, debounced
    input  wire logic       UVLO_sync_db,            // undervoltage, debounced
    input  wire logic       latch_stat_sync_db,      // SCR latch read-back, debounced
    input  wire logic       ss_active,               // supervisor in S_SS
    input  wire logic       run_active,              // supervisor in S_RUN
    input  wire logic       hiccup_active,           // supervisor in S_HICCUP
    input  wire logic       En,                      // DUT pin
    input  wire logic       PWM_out,                 // DUT pin
    input  wire logic       PGOOD,                   // DUT pin
    input  wire logic       switch_supply,           // DUT pin
    input  wire logic       latch_out,               // DUT pin
    input  wire logic       MISO                     // DUT pin
);

// out_of_reset: low from an asynchronous reset until the first clock edge
//               with rst_n high, so a claim that reaches back one edge is
//               never judged across a reset.
logic out_of_reset;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  Post-reset gate for the one claim that reads $past.
  */

  if (!rst_n) out_of_reset <= 1'b0;
  else        out_of_reset <= 1'b1;

end

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1:
         RESET IS SAFE. While the synchronised reset is low the gate driver is
         disabled, no gate pulse is issued, the latch is not tripped and PGOOD
         is low. A property about reset, so it carries no disable iff.
         Cover: reset seen at least once.
*/

property p_reset_safe;

  @(posedge clk)
    !rst_n |-> (!En && !PWM_out && !latch_out && !PGOOD);

endproperty

a_reset_safe: assert property (p_reset_safe)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_reset_safe: in reset with En=%b PWM_out=%b latch_out=%b PGOOD=%b",
      En, PWM_out, latch_out, PGOOD));

  end

c_reset: cover property (@(posedge clk) !rst_n);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2:
         THE GATE-DRIVER ENABLE. En is high only in S_SS or S_RUN, and only
         while the switch and the host both enable the converter and no hard
         fault is live - the debounced OTP, UVLO and latch read-back, and the
         strike counter's own latch trip. These are the nets pmic_top feeds
         the supervisor, so a fault wired to the wrong port, or not at all,
         fails here even though the supervisor passes its own checker.
         Same edge: En is combinational on all of them.
         Covers: En in each of its two states, and each gating input seen
         taking En down - so every term of the claim has been tested low.
*/

property p_en_only_switching_states;

  @(posedge clk) disable iff (!rst_n)
    En |-> (ss_active || run_active);

endproperty

a_en_only_switching_states: assert property (p_en_only_switching_states)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_en_only_switching_states: En high with ss=%b run=%b hiccup=%b",
      ss_active, run_active, hiccup_active));

  end


property p_en_gated_by_faults;

  @(posedge clk) disable iff (!rst_n)
    En |-> (en_from_switch_sync_db && spi_enable && !OTP_sync_db && !UVLO_sync_db &&
            !latch_stat_sync_db && !latch_out);

endproperty

a_en_gated_by_faults: assert property (p_en_gated_by_faults)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_en_gated_by_faults: En high with switch=%b host=%b OTP=%b UVLO=%b latch_stat=%b latch_out=%b",
      en_from_switch_sync_db, spi_enable, OTP_sync_db, UVLO_sync_db,
      latch_stat_sync_db, latch_out));

  end

c_en_in_ss:          cover property (@(posedge clk) disable iff (!rst_n) En && ss_active);
c_en_in_run:         cover property (@(posedge clk) disable iff (!rst_n) En && run_active);
c_switch_off_stops:  cover property (@(posedge clk) disable iff (!rst_n)
                       $fell(en_from_switch_sync_db) && $past(En));
c_host_off_stops:    cover property (@(posedge clk) disable iff (!rst_n)
                       $fell(spi_enable) && $past(En));
c_otp_stops:         cover property (@(posedge clk) disable iff (!rst_n)
                       $rose(OTP_sync_db) && $past(En));
c_uvlo_stops:        cover property (@(posedge clk) disable iff (!rst_n)
                       $rose(UVLO_sync_db) && $past(En));
c_latch_stat_stops:  cover property (@(posedge clk) disable iff (!rst_n)
                       $rose(latch_stat_sync_db) && !latch_out && $past(ss_active || run_active));
c_latch_out_rises:   cover property (@(posedge clk) disable iff (!rst_n) $rose(latch_out));
c_hiccup:            cover property (@(posedge clk) disable iff (!rst_n) $rose(hiccup_active));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         THE GATE PWM. PWM_out is a registered copy of the synchronised
         modulator PWM, cut short by pwm_mask but never extended, so a gate
         pulse on this edge means the modulator was high on the previous one.
         A PWM_out wired to anything but the masked modulator fails here.
         One edge back, so gated by out_of_reset.
         Covers: a pulse passed through, and a pulse cut short by the ceiling
         (modulator still high, gate already low) while switching.
*/

property p_pwm_only_when_modulator;

  @(posedge clk) disable iff (!rst_n)
    PWM_out |-> (!out_of_reset || $past(Osc_sync));

endproperty

a_pwm_only_when_modulator: assert property (p_pwm_only_when_modulator)
  else begin

    sva_pkg::note_failure("a_pwm_only_when_modulator: PWM_out high with the modulator low on the previous edge");

  end

c_pwm_passed:    cover property (@(posedge clk) disable iff (!rst_n) PWM_out && run_active);
c_pwm_truncated: cover property (@(posedge clk) disable iff (!rst_n)
                   run_active && $past(Osc_sync) && Osc_sync && $fell(PWM_out));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         POWER-GOOD AND THE SUPPLY CHANGEOVER. PGOOD is high only in S_RUN,
         and switch_supply carries PGOOD exactly - the two pins differ only
         electrically. Same edge.
         Covers: PGOOD high; PGOOD dropped by leaving S_RUN.
*/

property p_pgood_only_running;

  @(posedge clk) disable iff (!rst_n)
    PGOOD |-> run_active;

endproperty

a_pgood_only_running: assert property (p_pgood_only_running)
  else begin

    sva_pkg::note_failure("a_pgood_only_running: PGOOD high outside S_RUN");

  end


property p_switch_supply_is_pgood;

  @(posedge clk) disable iff (!rst_n)
    switch_supply == PGOOD;

endproperty

a_switch_supply_is_pgood: assert property (p_switch_supply_is_pgood)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_switch_supply_is_pgood: switch_supply=%b, PGOOD=%b", switch_supply, PGOOD));

  end

c_pgood:           cover property (@(posedge clk) disable iff (!rst_n) PGOOD);
c_pgood_left_run:  cover property (@(posedge clk) disable iff (!rst_n)
                     $fell(PGOOD) && $fell(run_active));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 5:
         NO TELEMETRY, NO MISO. In a build without telemetry there is no SPI
         slave, and MISO is tied low. Considered and subsumed for the full
         build: MISO there is spi_slave's business (its checker).
         No cover: the claim holds trivially in the full build and cannot be
         shown to fire there.
*/

property p_miso_silent_without_telemetry;

  @(posedge clk) disable iff (!rst_n)
    (TELEMETRY_EN == 1'b0) |-> !MISO;

endproperty

a_miso_silent_without_telemetry: assert property (p_miso_silent_without_telemetry)
  else begin

    sva_pkg::note_failure("a_miso_silent_without_telemetry: MISO high in a build without telemetry");

  end

/*
////////////////////////////////////////////////////////////////////////////////
*/


/*
////////////////////////////////////////////////////////////////////////////////

Section: CONTRACT-EXTRACTED CHECKERS
         Clause C12 of the pmic_top contract, as make contract extracts it
         from the module header, parameters and ports. Added by the
         expand_checkers task; everything above this banner - the handwritten
         groups 1 to 5 - is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// model_pwm_on_clks: edges in a row, up to the one before, on which PWM_out
//                    was high - the checker's own measure of the gate pulse
//                    at the pin. ON_TIME_W bits hold MAX_ON_COUNTS_DEFAULT;
//                    it saturates rather than wraps.
logic [pmic_types_pkg::ON_TIME_W-1:0] model_pwm_on_clks;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  Counts the clocks the gate pulse has been high at the pin, from PWM_out
  alone, and restarts at every low clock.
  */

  if (!rst_n) begin

    model_pwm_on_clks <= '0;

  end
  else if (!PWM_out) begin

    model_pwm_on_clks <= '0;

  end
  else if (model_pwm_on_clks != '1) begin

    model_pwm_on_clks <= model_pwm_on_clks + 1'b1;

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 6 (contract clause C12):
         THE GATE PULSE AT THE PIN IS MASKED. The contract calls PWM_out the
         "masked PWM to the LM5106 IN pin". Group 3 holds only that the pin
         never extends the modulator's pulse; a PWM_out wired to the
         synchronised modulator itself, around pwm_mask, passes it, and a
         modulator stuck high would then hold the gate on for as long as it
         stays high.

         The ceiling the mask enforces is at most the package's
         MAX_ON_COUNTS_DEFAULT: soft_start's ramp ends at max_on_limit, which
         reg_file only ever clamps downward from that value (and a build
         without telemetry ties to it), and pwm_mask cuts a pulse one clock
         after its count reaches the ceiling. So no gate pulse at the pin is
         high for more than MAX_ON_COUNTS_DEFAULT + 1 clocks: once the
         checker's own count shows MAX_ON_COUNTS_DEFAULT high edges behind a
         pulse that is still high, that is its last allowed clock, and PWM_out
         must be low on the next edge. The count rises one per high clock
         from zero, so every longer pulse passes through that clock. A pin
         that bypasses the mask, or a mask fed a ceiling above the package
         maximum, fails here when the modulator asks for more. One edge
         forward, so gated by out_of_reset, as group 3 is.

         Cover: the antecedent, a gate pulse on its last allowed clock - the
         ceiling reached at the pin, not only approached.
*/

property p_pwm_on_time_capped;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && PWM_out &&
     (model_pwm_on_clks == pmic_types_pkg::ON_TIME_W'(pmic_types_pkg::MAX_ON_COUNTS_DEFAULT)))
      |=> !PWM_out;

endproperty

a_pwm_on_time_capped: assert property (p_pwm_on_time_capped)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_pwm_on_time_capped: PWM_out still high after %0d + 1 high clocks, the package ceiling",
      pmic_types_pkg::MAX_ON_COUNTS_DEFAULT));

  end

c_pwm_on_time_capped: cover property (@(posedge clk) disable iff (!rst_n)
                        out_of_reset && PWM_out &&
                        (model_pwm_on_clks == pmic_types_pkg::ON_TIME_W'(pmic_types_pkg::MAX_ON_COUNTS_DEFAULT)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M170, M198, M203, M369, M518, M549, M1058 (judged
         intended) of the pmic_top trace-mining run
         2026-12-23_163725_mine_traces (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (trace-mined candidate M170 of
         run 2026-12-23_163725_mine_traces):
         The gate-driver enable is high only after the debounced switch has
         been on for at least one clock: a switch-off reaches the supervisor's
         state on the next clock, and S_OFF holds En low.
*/

// mined: implies `En -> en_from_switch_sync_db_d`, support 1985492 (antecedent
// held on testbench 1985492 clocks); restated: restated:
// en_from_switch_sync_db_d as $past(en_from_switch_sync_db)
// (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every
// trace)

property p_en_needs_switch_last_clock;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && out_of_reset && En |-> $past(en_from_switch_sync_db);

endproperty

a_en_needs_switch_last_clock: assert property (p_en_needs_switch_last_clock)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_en_needs_switch_last_clock: En high with the switch off on the previous clock"));

  end

c_en_needs_switch_last_clock: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && out_of_reset && En);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 8 (trace-mined candidate M198 of
         run 2026-12-23_163725_mine_traces):
         The supervisor is in one state at a time: in S_RUN the S_SS and
         S_HICCUP decodes are low.
*/

// mined: implies `run_active -> (sup_state == 2'd2)`, support 1954120
// (antecedent held on testbench 1954120 clocks); restated: restated: sup_state
// as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3
// : 2'd0) (sup_state defined on the value combinations the traces reached)

property p_run_decode_exclusive;

  @(posedge clk) disable iff (!rst_n)
    run_active |-> (!ss_active && !hiccup_active);

endproperty

a_run_decode_exclusive: assert property (p_run_decode_exclusive)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_run_decode_exclusive: run_active high together with ss_active or hiccup_active"));

  end

c_run_decode_exclusive: cover property (@(posedge clk) disable iff (!rst_n)
  run_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (trace-mined candidate M203 of
         run 2026-12-23_163725_mine_traces):
         In S_HICCUP the S_SS and S_RUN decodes are low.
*/

// mined: implies `hiccup_active -> (sup_state == 2'd3)`, support 100002
// (antecedent held on testbench 100002 clocks); restated: restated: sup_state
// as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3
// : 2'd0) (sup_state defined on the value combinations the traces reached)

property p_hiccup_decode_exclusive;

  @(posedge clk) disable iff (!rst_n)
    hiccup_active |-> (!ss_active && !run_active);

endproperty

a_hiccup_decode_exclusive: assert property (p_hiccup_decode_exclusive)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_hiccup_decode_exclusive: hiccup_active high together with ss_active or run_active"));

  end

c_hiccup_decode_exclusive: cover property (@(posedge clk) disable iff (!rst_n)
  hiccup_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M369
         of run 2026-12-23_163725_mine_traces):
         One clock after the debounced enable switch reads off, the supervisor
         is in S_OFF: S_OFF is left only with the switch on, and every other
         state goes to S_OFF when it is lost.
*/

// mined: implies `!en_from_switch_sync_db_d -> (sup_state == 2'd0)`, support
// 3142921 (antecedent held on testbench 3142921 clocks); restated: restated:
// sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 :
// (hiccup_active) ? 2'd3 : 2'd0), en_from_switch_sync_db_d as
// $past(en_from_switch_sync_db) (sup_state defined on the value combinations
// the traces reached) (en_from_switch_sync_db_d defined by its RTL expression,
// confirmed on every trace)

property p_switch_off_means_off;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && out_of_reset && !$past(en_from_switch_sync_db) |-> (!ss_active && !run_active && !hiccup_active);

endproperty

a_switch_off_means_off: assert property (p_switch_off_means_off)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_switch_off_means_off: a supervisor state other than S_OFF on the clock after the switch was off"));

  end

c_switch_off_means_off: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && out_of_reset && !$past(en_from_switch_sync_db));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M518
         of run 2026-12-23_163725_mine_traces):
         Losing the switch or the host enable, or any live hard fault (OTP,
         UVLO, the latch read-back, the strike latch), puts the supervisor in
         S_OFF on the next clock, whatever state it was in: none of the three
         state decodes may be high then.
*/

// mined: next `!en_from_switch_sync_db |=> (sup_state == 2'd0)`, support
// 3142915 (antecedent held on testbench 3142915 clocks); restated: restated:
// sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 :
// (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations
// the traces reached)

property p_shutdown_forces_off;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && (!en_from_switch_sync_db || !spi_enable || OTP_sync_db || UVLO_sync_db || latch_stat_sync_db || latch_out) |=> (!ss_active && !run_active && !hiccup_active);

endproperty

a_shutdown_forces_off: assert property (p_shutdown_forces_off)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_shutdown_forces_off: the supervisor left S_OFF, or stayed out of it, the clock after an enable was lost or a hard fault was live"));

  end

c_shutdown_forces_off: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && (!en_from_switch_sync_db || !spi_enable || OTP_sync_db || UVLO_sync_db || latch_stat_sync_db || latch_out) && (ss_active || run_active || hiccup_active));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12 (trace-mined candidate M549
         of run 2026-12-23_163725_mine_traces):
         PGOOD never rises on the first clock of S_RUN, nor on any clock after
         the supervisor was outside S_RUN: pgood_gen's qualification restarts
         whenever run_active is low.
*/

// mined: next `!run_active |=> !PGOOD`, support 3274292 (antecedent held on
// testbench 3274292 clocks)

property p_pgood_waits_for_run;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !run_active |=> !PGOOD;

endproperty

a_pgood_waits_for_run: assert property (p_pgood_waits_for_run)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pgood_waits_for_run: PGOOD high on the clock after a clock outside S_RUN"));

  end

c_pgood_waits_for_run: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && !run_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M1058
         of run 2026-12-23_163725_mine_traces):
         While the converter is enabled in S_RUN, the previous clock was in
         S_SS or S_RUN with every hard fault clear - the condition fault_LED
         lights Green_LED on, so the green LED is lit whenever the converter
         regulates.
*/

// mined: implies_and `(En && !ss_active) -> Green_LED`, support 1954120
// (tested on testbench 1954120 clocks); restated: restated: Green_LED as
// $past(En)

property p_run_enable_means_clean_last_clock;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && out_of_reset && En && !ss_active |-> $past((ss_active || run_active) && !OTP_sync_db && !UVLO_sync_db && !latch_stat_sync_db && !latch_out);

endproperty

a_run_enable_means_clean_last_clock: assert property (p_run_enable_means_clean_last_clock)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_run_enable_means_clean_last_clock: En high in S_RUN with no fault-free S_SS or S_RUN on the previous clock"));

  end

c_run_enable_means_clean_last_clock: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && out_of_reset && En && !ss_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/


endmodule

`default_nettype wire
