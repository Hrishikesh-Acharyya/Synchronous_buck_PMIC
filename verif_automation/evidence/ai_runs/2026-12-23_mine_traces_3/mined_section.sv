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

