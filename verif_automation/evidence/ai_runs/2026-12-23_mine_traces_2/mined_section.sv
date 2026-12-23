/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M2, M24, M25, M315, M321, M402, M403, M421 (judged
         intended) of the spi_slave trace-mining run
         2026-12-23_131251_mine_traces (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12 (trace-mined candidate M2 of
         run 2026-12-23_131251_mine_traces):
         The SCK idle counter restarts at 0 when it reaches the timeout, so it
         never exceeds SCK_IDLE_TIMEOUT_CLKS - the boundary the timeout fires
         at.
*/

// mined: range `idle_counter <= 100`, support 2287773 (tested on testbench
// 1011189, shadow 479957, shadow_r2 479933, testbench_s2 316694 clocks)

property p_idle_counter_never_past_timeout;

  @(posedge clk) disable iff (!rst_n)
    dut_idle_counter <= SCK_IDLE_TIMEOUT_CLKS;

endproperty

a_idle_counter_never_past_timeout: assert property (p_idle_counter_never_past_timeout)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_idle_counter_never_past_timeout: idle_counter above SCK_IDLE_TIMEOUT_CLKS"));

  end

c_idle_counter_never_past_timeout: cover property (@(posedge clk) disable iff (!rst_n)
  dut_idle_counter == SCK_IDLE_TIMEOUT_CLKS);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M24 of
         run 2026-12-23_131251_mine_traces):
         sck_d is sck one clock late, the copy every detected SCK rise and fall
         is compared against.
*/

// mined: past `sck_d == $past(sck)`, support 2287675 (tested on testbench
// 1011189, shadow 479957, shadow_r2 479933, testbench_s2 316694 clocks)

property p_sck_d_is_last_sck;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> (dut_sck_d == $past(sck));

endproperty

a_sck_d_is_last_sck: assert property (p_sck_d_is_last_sck)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_sck_d_is_last_sck: sck_d is not the last clock's sck"));

  end

c_sck_d_is_last_sck: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_sck_d));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14 (trace-mined candidate M25 of
         run 2026-12-23_131251_mine_traces):
         cs_n_d is cs_n one clock late, the copy every detected CS rise and
         fall is compared against.
*/

// mined: past `cs_n_d == $past(cs_n)`, support 2287675 (tested on testbench
// 1011189, shadow 479957, shadow_r2 479933, testbench_s2 316694 clocks)

property p_cs_n_d_is_last_cs_n;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> (dut_cs_n_d == $past(cs_n));

endproperty

a_cs_n_d_is_last_cs_n: assert property (p_cs_n_d_is_last_cs_n)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_cs_n_d_is_last_cs_n: cs_n_d is not the last clock's cs_n"));

  end

c_cs_n_d_is_last_cs_n: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_cs_n_d));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15 (trace-mined candidate M315
         of run 2026-12-23_131251_mine_traces):
         The SCK idle counter only holds, counts up by one or clears to 0, so
         the timeout fires a fixed number of silent clocks after the last edge.
*/

// mined: counter_step `idle_counter steps only by hold, +1, clear to 0`,
// support 1892441 (tested on testbench 1011189, shadow 479957, shadow_r2
// 479933, testbench_s2 316694 clocks)

property p_idle_counter_steps;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> ((dut_idle_counter == $past(dut_idle_counter)) || (dut_idle_counter == $past(dut_idle_counter) + 1'b1) || (dut_idle_counter == '0));

endproperty

a_idle_counter_steps: assert property (p_idle_counter_steps)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_idle_counter_steps: idle_counter moved by something other than a hold, a count of one or a clear"));

  end

c_idle_counter_steps: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && (dut_idle_counter == $past(dut_idle_counter) + 1'b1));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16 (trace-mined candidate M321
         of run 2026-12-23_131251_mine_traces):
         With SCK low and not falling on this clock there was no rise on the
         clock before, so no write strobe is due.
*/

// mined: implies_and `(!sck && !sck_fall) -> !wr_en`, support 1065085 (tested
// on testbench 506626, shadow 201752, shadow_r2 200884, testbench_s2 155823
// clocks); restated: restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall
// defined by its RTL expression, confirmed on every trace)

property p_no_strobe_with_sck_quiet_low;

  @(posedge clk) disable iff (!rst_n)
    (!sck && !((dut_sck_d & ~(sck)))) |-> !wr_en;

endproperty

a_no_strobe_with_sck_quiet_low: assert property (p_no_strobe_with_sck_quiet_low)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_no_strobe_with_sck_quiet_low: wr_en high with SCK low and not just fallen"));

  end

c_no_strobe_with_sck_quiet_low: cover property (@(posedge clk) disable iff (!rst_n)
  (!sck && !((dut_sck_d & ~(sck)))));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 17 (trace-mined candidate M402
         of run 2026-12-23_131251_mine_traces):
         While the slave is deselected the idle counter is held at 0, so a
         frame's silence is measured from its own start.
*/

// mined: cond_const `cs_n_d -> idle_counter == 0`, support 99372 (tested on
// testbench 24140, shadow 36816, shadow_r2 35777, testbench_s2 2639 clocks)

property p_idle_counter_zero_after_cs_high;

  @(posedge clk) disable iff (!rst_n)
    dut_cs_n_d |-> (dut_idle_counter == 0);

endproperty

a_idle_counter_zero_after_cs_high: assert property (p_idle_counter_zero_after_cs_high)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_idle_counter_zero_after_cs_high: idle_counter not zero after a clock with CS high"));

  end

c_idle_counter_zero_after_cs_high: cover property (@(posedge clk) disable iff (!rst_n)
  dut_cs_n_d && $past(rst_n));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 18 (trace-mined candidate M403
         of run 2026-12-23_131251_mine_traces):
         Every detected SCK edge proves the master alive and restarts the idle
         counter at 0.
*/

// mined: cond_const `wr_en -> idle_counter == 0`, support 5286 (tested on
// testbench 202, shadow 2437, shadow_r2 2518, testbench_s2 129 clocks)

property p_sck_edge_clears_idle_counter;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && (sck != dut_sck_d) |=> (dut_idle_counter == 0);

endproperty

a_sck_edge_clears_idle_counter: assert property (p_sck_edge_clears_idle_counter)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_sck_edge_clears_idle_counter: idle_counter not cleared by a detected SCK edge"));

  end

c_sck_edge_clears_idle_counter: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && (sck != dut_sck_d) && !cs_n);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 19 (trace-mined candidate M421
         of run 2026-12-23_131251_mine_traces):
         A write strobe comes only on the clock after a byte's 8th SCK rise -
         the rise that completes the next byte releases the held one.
*/

// mined: change_follows `wr_en changes only 1 clock after a change of
// sck_rise`, support 10571 (tested on testbench 1011189, shadow 479957,
// shadow_r2 479933, testbench_s2 316694 clocks); restated: restated: sck_rise
// as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed
// on every trace)

property p_strobe_follows_byte_done;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && wr_en |-> $past(chk_byte_done);

endproperty

a_strobe_follows_byte_done: assert property (p_strobe_follows_byte_done)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_strobe_follows_byte_done: wr_en high without a byte completing on the clock before"));

  end

c_strobe_follows_byte_done: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && wr_en);

/*
////////////////////////////////////////////////////////////////////////////////
*/

