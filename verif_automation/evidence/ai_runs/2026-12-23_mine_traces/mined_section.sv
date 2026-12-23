/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M178, M182, M346, M529, M540, M542, M571, M572, M976
         (judged intended) of the reg_file trace-mining run
         2026-12-23_123417_mine_traces (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (trace-mined candidate M178 of
         run 2026-12-23_123417_mine_traces):
         A pending enable or disable value exists only with its pending flag: a
         CONTROL write sets en_pending and en_pending_val on the same edge, and
         every frame end clears both, so en_pending_val is never high alone.
*/

// mined: implies `en_pending_val -> en_pending`, support 158828 (antecedent
// held on testbench 1654, shadow 61233, shadow_r2 95841, testbench_s2 100
// clocks)

property p_pending_value_needs_pending;

  @(posedge clk) disable iff (!rst_n)
    dut_en_pending_val |-> dut_en_pending;

endproperty

a_pending_value_needs_pending: assert property (p_pending_value_needs_pending)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pending_value_needs_pending: en_pending_val high with no change pending"));

  end

c_pending_value_needs_pending: cover property (@(posedge clk) disable iff (!rst_n)
  dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M182
         of run 2026-12-23_123417_mine_traces):
         CONTROL bit 3 says the watchdog re-enabled the converter: wd_restored
         rises only with spi_enable on an expiry, and the committed disable
         that takes spi_enable down clears it on the same edge, so wd_restored
         is never high while spi_enable is low.
*/

// mined: implies `wd_restored -> spi_enable`, support 88097 (antecedent held
// on testbench 78879, shadow 5389, shadow_r2 3829, testbench_s2 0 clocks)

property p_restored_means_enabled;

  @(posedge clk) disable iff (!rst_n)
    dut_wd_restored |-> spi_enable;

endproperty

a_restored_means_enabled: assert property (p_restored_means_enabled)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_restored_means_enabled: wd_restored high while the host veto holds spi_enable low"));

  end

c_restored_means_enabled: cover property (@(posedge clk) disable iff (!rst_n)
  dut_wd_restored);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M346
         of run 2026-12-23_123417_mine_traces):
         Whenever the bus-silence watchdog expires the converter is re-enabled
         on the next clock, whatever else happens on that clock - a committed
         keyed disable included, which the watchdog overrides by the header's
         order of precedence (pending value, then watchdog, then switch).
*/

// mined: next `wd_expired |=> spi_enable`, support 11 (antecedent held on
// testbench 7, shadow 2, shadow_r2 2, testbench_s2 0 clocks)

property p_watchdog_always_enables;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && chk_wd_expired |=> spi_enable;

endproperty

a_watchdog_always_enables: assert property (p_watchdog_always_enables)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_watchdog_always_enables: the watchdog expired and spi_enable is still low on the next clock"));

  end

c_watchdog_always_enables: cover property (@(posedge clk) disable iff (!rst_n)
  chk_wd_expired && integrity_OK && dut_en_pending && !dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12 (trace-mined candidate M529
         of run 2026-12-23_123417_mine_traces):
         The staged CYC_PER_STEP byte is written only by a data strobe: with
         wr_en low it holds on the next clock, so what commits is what the host
         wrote.
*/

// mined: changes_only_when `temp_cyc_step changes only on the clock after
// wr_en`, support 891 (tested on testbench 1011189, shadow 159879, shadow_r2
// 255776, testbench_s2 316694 clocks)

property p_staged_cyc_step_moves_only_on_strobe;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en |=> $stable(dut_temp_cyc_step);

endproperty

a_staged_cyc_step_moves_only_on_strobe: assert property (p_staged_cyc_step_moves_only_on_strobe)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_cyc_step_moves_only_on_strobe: temp_cyc_step changed with no data strobe on the clock before"));

  end

c_staged_cyc_step_moves_only_on_strobe: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_cyc_step));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M540
         of run 2026-12-23_123417_mine_traces):
         The three staged HICCUP bytes are written only by data strobes: with
         wr_en low they hold on the next clock, so the commit clamps what the
         host wrote.
*/

// mined: changes_only_when `temp_hiccup_full changes only on the clock after
// wr_en`, support 1033 (tested on testbench 1011189, shadow 159879, shadow_r2
// 255776, testbench_s2 316694 clocks)

property p_staged_hiccup_moves_only_on_strobe;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en |=> $stable(dut_temp_hiccup_full);

endproperty

a_staged_hiccup_moves_only_on_strobe: assert property (p_staged_hiccup_moves_only_on_strobe)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_hiccup_moves_only_on_strobe: the staged HICCUP bytes changed with no data strobe on the clock before"));

  end

c_staged_hiccup_moves_only_on_strobe: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_hiccup_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14 (trace-mined candidate M542
         of run 2026-12-23_123417_mine_traces):
         The three staged CLEAN_RUN bytes are written only by data strobes:
         with wr_en low they hold on the next clock, so the commit clamps what
         the host wrote.
*/

// mined: changes_only_when `temp_clean_full changes only on the clock after
// wr_en`, support 1002 (tested on testbench 1011189, shadow 159879, shadow_r2
// 255776, testbench_s2 316694 clocks)

property p_staged_clean_run_moves_only_on_strobe;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en |=> $stable(dut_temp_clean_full);

endproperty

a_staged_clean_run_moves_only_on_strobe: assert property (p_staged_clean_run_moves_only_on_strobe)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_clean_run_moves_only_on_strobe: the staged CLEAN_RUN bytes changed with no data strobe on the clock before"));

  end

c_staged_clean_run_moves_only_on_strobe: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_clean_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15 (trace-mined candidate M571
         of run 2026-12-23_123417_mine_traces):
         A change of the staged HICCUP bytes always comes with a HICCUP dirty
         bit, set by the same strobe, so the all-three-bytes rule and the
         commit see every staged byte.
*/

// mined: changes_with `temp_hiccup_full changes only on a clock where
// hiccup_any`, support 1033 (tested on testbench 1011189, shadow 159879,
// shadow_r2 255776, testbench_s2 316694 clocks); restated: restated:
// hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL
// expression, confirmed on every trace)

property p_staged_hiccup_change_is_marked;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $changed(dut_temp_hiccup_full)) |-> (|(dut_temp_dirty[6:4]));

endproperty

a_staged_hiccup_change_is_marked: assert property (p_staged_hiccup_change_is_marked)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_hiccup_change_is_marked: the staged HICCUP bytes changed with no HICCUP dirty bit set"));

  end

c_staged_hiccup_change_is_marked: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_hiccup_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16 (trace-mined candidate M572
         of run 2026-12-23_123417_mine_traces):
         A change of the staged CLEAN_RUN bytes always comes with a CLEAN_RUN
         dirty bit, set by the same strobe, so the all-three-bytes rule and the
         commit see every staged byte.
*/

// mined: changes_with `temp_clean_full changes only on a clock where
// clean_any`, support 1002 (tested on testbench 1011189, shadow 159879,
// shadow_r2 255776, testbench_s2 316694 clocks); restated: restated: clean_any
// as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression,
// confirmed on every trace)

property p_staged_clean_run_change_is_marked;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $changed(dut_temp_clean_full)) |-> (|(dut_temp_dirty[10:8]));

endproperty

a_staged_clean_run_change_is_marked: assert property (p_staged_clean_run_change_is_marked)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_clean_run_change_is_marked: the staged CLEAN_RUN bytes changed with no CLEAN_RUN dirty bit set"));

  end

c_staged_clean_run_change_is_marked: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_clean_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 17 (trace-mined candidate M976
         of run 2026-12-23_123417_mine_traces):
         While the converter is enabled the watchdog mark follows the
         millisecond counter on every clock, so a veto's 5000 ms timeout is
         measured from the moment the veto is applied.
*/

// mined: cond_load `spi_enable |=> wd_mark == $past(timestamp_ms)`, support
// 1529968 (tested on testbench 799029, shadow 159713, shadow_r2 254533,
// testbench_s2 316693 clocks)

property p_mark_follows_time_while_enabled;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && spi_enable |=> (dut_wd_mark == $past(timestamp_ms));

endproperty

a_mark_follows_time_while_enabled: assert property (p_mark_follows_time_while_enabled)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_mark_follows_time_while_enabled: wd_mark did not take timestamp_ms while spi_enable was high"));

  end

c_mark_follows_time_while_enabled: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && spi_enable && $changed(timestamp_ms));

/*
////////////////////////////////////////////////////////////////////////////////
*/

