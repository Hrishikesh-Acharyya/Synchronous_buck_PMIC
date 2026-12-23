# Trace quality for `pmic_top`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 5228547 | 5228415 | 132 | 5 | TELEMETRY_EN=1 |

Total: 1 traces, 5228547 clocks, 5228415 counted, 5 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 1584 distinct features reached.

## Saturation

Stopped: no shadow stimulus (no stimulus profile tools/shadow/profiles/pmic_top.json: shadow stimulus not captured) and a directed testbench: one trace. 1 trace(s), 5228547 clocks, 1584 features, in 483.3 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 1584 | 1584 | cross max_strikes 3 CP_trig 0; cross max_strikes 3 CP_trig 1; cross max_strikes 3 CS_n 0; cross max_strikes 3 CS_n 1 |

## The cocotb suite's slice

The testbench traces come from the cocotb suite (`make -C sim tb_top_cocotb`), not the whole of it: the whole suite runs millions of clocks more than a trace can be mined over. The first testbench trace ran 5 directed test(s), no random_walk; each later round's testbench trace did not run (no reruns). Checker set: all. Set by capture.py's --cocotb-tests, --cocotb-events, --cocotb-rerun-events and --cocotb-checkers (CAPTURE_OPTS= from make). What the other tests reach is not in these traces: a rule they would break can be listed here.

Directed tests run: `reset_is_safe`, `power_up_to_run_and_pgood`, `pwm_passed_and_capped`, `overcurrent_hiccup_and_retry`, `spi_pause_shorter_than_timeout`.

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `rst_n_pin` | input | 1 | 1 | 1 | 1 | 0 | testbench 0.0 |
| `SCK` | input | 1 | 2 | 0 | 1 | 2048 | testbench 0.00039 |
| `CS_n` | input | 1 | 2 | 0 | 1 | 54 | testbench 1e-05 |
| `MOSI` | input | 1 | 2 | 0 | 1 | 290 | testbench 6e-05 |
| `MISO` | output | 1 | 2 | 0 | 1 | 50 | testbench 1e-05 |
| `Osc_in` | input | 1 | 2 | 0 | 1 | 94207 | testbench 0.01802 |
| `CP_trig` | input | 1 | 2 | 0 | 1 | 24 | testbench 0.0 |
| `OTP_trig` | input | 1 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `UVLO_trig` | input | 1 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `latch_stat` | input | 1 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `PGOOD_comp` | input | 1 | 2 | 0 | 1 | 4 | testbench 0.0 |
| `en_from_switch` | input | 1 | 2 | 0 | 1 | 3 | testbench 0.0 |
| `PWM_out` | output | 1 | 2 | 0 | 1 | 94208 | testbench 0.01802 |
| `En` | output | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `PGOOD` | output | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `latch_out` | output | 1 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `switch_supply` | output | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `Green_LED` | output | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `pgood_LED` | output | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `Red_LED1` | output | 1 | 2 | 0 | 1 | 11 | testbench 0.0 |
| `Red_LED2` | output | 1 | 2 | 0 | 1 | 11 | testbench 0.0 |
| `Red_LED3` | output | 1 | 2 | 0 | 1 | 11 | testbench 0.0 |
| `en_from_switch_sync` | internal | 1 | 2 | 0 | 1 | 3 | testbench 0.0 |
| `Osc_sync` | internal | 1 | 2 | 0 | 1 | 94209 | testbench 0.01802 |
| `CP_sync` | internal | 1 | 2 | 0 | 1 | 30 | testbench 1e-05 |
| `OTP_sync` | internal | 1 | 2 | 0 | 1 | 6 | testbench 0.0 |
| `UVLO_sync` | internal | 1 | 2 | 0 | 1 | 6 | testbench 0.0 |
| `latch_stat_sync` | internal | 1 | 2 | 0 | 1 | 6 | testbench 0.0 |
| `PGOOD_comp_sync` | internal | 1 | 2 | 0 | 1 | 10 | testbench 0.0 |
| `sck_sync` | internal | 1 | 2 | 0 | 1 | 2048 | testbench 0.00039 |
| `cs_n_sync` | internal | 1 | 2 | 0 | 1 | 58 | testbench 1e-05 |
| `mosi_sync` | internal | 1 | 2 | 0 | 1 | 290 | testbench 6e-05 |
| `en_from_switch_sync_db` | internal | 1 | 2 | 0 | 1 | 3 | testbench 0.0 |
| `OTP_sync_db` | internal | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `UVLO_sync_db` | internal | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `latch_stat_sync_db` | internal | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `sck_filt` | internal | 1 | 2 | 0 | 1 | 2048 | testbench 0.00039 |
| `cs_n_filt` | internal | 1 | 2 | 0 | 1 | 58 | testbench 1e-05 |
| `mosi_filt` | internal | 1 | 2 | 0 | 1 | 290 | testbench 6e-05 |
| `ss_active` | internal | 1 | 2 | 0 | 1 | 8 | testbench 0.0 |
| `run_active` | internal | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `hiccup_active` | internal | 1 | 2 | 0 | 1 | 2 | testbench 0.0 |
| `hiccup_done` | internal | 1 | 2 | 0 | 1 | 2 | testbench 0.0 |
| `SS_done` | internal | 1 | 2 | 0 | 1 | 5 | testbench 0.0 |
| `window_trip` | internal | 1 | 2 | 0 | 1 | 2 | testbench 0.0 |
| `window_trip_SS` | internal | 1 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `strike_level` | internal | 2 | 2 | 0 | 1 | 1 | testbench 0.0 |
| `max_on_counts` | internal | 7 | 72 | 12 | 83 | 285 | testbench 5e-05 |
| `duty_count` | internal | 8 | 6 | 0 | 99 | 10 | testbench 0.0 |
| `prev_period` | internal | 8 | 10 | 0 | 110 | 15 | testbench 0.0 |
| `timestamp_ms` | internal | 24 | 54 | 0 | 53 | 103 | testbench 2e-05 |
| `fault_time` | internal | 24 | 2 | 0 | 22 | 1 | testbench 0.0 |
| `sup_state` | internal | 2 | 4 | 0 | 3 | 9 | testbench 0.0 |
| `fault_count_run` | internal | 5 | 13 | 0 | 12 | 13 | testbench 0.0 |
| `fault_count_ss` | internal | 6 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `en_switch_rise` | internal | 1 | 2 | 0 | 1 | 6 | testbench 0.0 |
| `fault_reg` | internal | 5 | 2 | 0 | 1 | 1 | testbench 0.0 |
| `fault_reg_read_done` | internal | 1 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `spi_addr` | internal | 7 | 18 | 0 | 91 | 99 | testbench 2e-05 |
| `spi_wr_en` | internal | 1 | 2 | 0 | 1 | 92 | testbench 2e-05 |
| `spi_wdata` | internal | 8 | 13 | 0 | 200 | 46 | testbench 1e-05 |
| `spi_rdata` | internal | 8 | 21 | 0 | 221 | 93 | testbench 2e-05 |
| `spi_rd_first` | internal | 1 | 2 | 0 | 1 | 48 | testbench 1e-05 |
| `spi_rd_byte_done` | internal | 1 | 2 | 0 | 1 | 48 | testbench 1e-05 |
| `spi_integrity_ok` | internal | 1 | 2 | 0 | 1 | 10 | testbench 0.0 |
| `spi_abort` | internal | 1 | 1 | 0 | 0 | 0 | testbench 0.0 |
| `sdio_out` | internal | 1 | 2 | 0 | 1 | 50 | testbench 1e-05 |
| `sdio_oe` | internal | 1 | 2 | 0 | 1 | 48 | testbench 1e-05 |
| `spi_enable` | internal | 1 | 1 | 1 | 1 | 0 | testbench 0.0 |
| `trip_run` | internal | 6 | 3 | 12 | 14 | 2 | testbench 0.0 |
| `trip_ss` | internal | 6 | 1 | 28 | 28 | 0 | testbench 0.0 |
| `max_strikes` | internal | 2 | 1 | 3 | 3 | 0 | testbench 0.0 |
| `max_on_limit` | internal | 7 | 1 | 83 | 83 | 0 | testbench 0.0 |
| `hiccup_base` | internal | 20 | 2 | 50000 | 250000 | 3 | testbench 0.0 |
| `cycles_per_step` | internal | 7 | 2 | 1 | 16 | 3 | testbench 0.0 |
| `clean_run_target` | internal | 19 | 2 | 45000 | 450000 | 3 | testbench 0.0 |
| `en_from_switch_sync_db_d` | internal | 1 | 2 | 0 | 1 | 3 | testbench 0.0 |

## State registers and small registers

### `strike_level` - a small register (a state or a count)

Reached (clocks in each): 0 5022129, 1 206286.
Steps seen: 0->1 (1).
Reached in the testbench traces: 0, 1.

### `sup_state` - declared with the enum type `state_t`

Reached (clocks in each): pmic_types_pkg::S_OFF 3142921, pmic_types_pkg::S_SS 31372, pmic_types_pkg::S_RUN 1954120, pmic_types_pkg::S_HICCUP 100002.
Steps seen: pmic_types_pkg::S_OFF->pmic_types_pkg::S_SS (3), pmic_types_pkg::S_SS->pmic_types_pkg::S_RUN (4), pmic_types_pkg::S_RUN->pmic_types_pkg::S_HICCUP (1), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_SS (1).
Reached in the testbench traces: pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_RUN, pmic_types_pkg::S_HICCUP.

### `max_strikes` - a small register (a state or a count)

Reached (clocks in each): 3 5228415.
Steps seen: none.
Reached in the testbench traces: 3.

## What the traces cannot speak about

- Never changed on a counted clock, in any trace: `rst_n_pin`, `OTP_trig`, `UVLO_trig`, `latch_stat`, `latch_out`, `window_trip_SS`, `fault_count_ss`, `fault_reg_read_done`, `spi_abort`, `spi_enable`, `trip_ss`, `max_strikes`, `max_on_limit` - no rule about how they move can be mined.
- `strike_level`: bits that never rose [1], never fell [0, 1].
- `duty_count`: bits that never rose [7], never fell [7].
- `prev_period`: bits that never rose [7], never fell [5, 7].
- `timestamp_ms`: bits that never rose [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23], never fell [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23].
- `fault_time`: bits that never rose [0, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23], never fell [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23].
- `fault_count_run`: bits that never rose [4], never fell [4].
- `fault_reg`: bits that never rose [1, 2, 3, 4], never fell [0, 1, 2, 3, 4].
- `spi_addr`: bits that never rose [5], never fell [5].
- `trip_run`: bits that never rose [2, 3, 4, 5], never fell [1, 2, 3, 4, 5].
- `hiccup_base`: bits that never rose [0, 1, 2, 3, 4, 5, 7, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19], never fell [0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 14, 15, 18, 19].
- `cycles_per_step`: bits that never rose [1, 2, 3, 4, 5, 6], never fell [0, 1, 2, 3, 5, 6].
- `clean_run_target`: bits that never rose [0, 1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16, 17, 18], never fell [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 13, 15, 16].
- `CP_trig` never rose while `strike_level` was 1 (it did at other values): a rule that needs it to is untested there.
- `PGOOD_comp` never fell while `strike_level` was 1 (it did at other values): a rule that needs it to is untested there.
- `SCK` never rose while `sup_state` was pmic_types_pkg::S_SS, pmic_types_pkg::S_HICCUP (it did at other values): a rule that needs it to is untested there.
- `CS_n` never fell while `sup_state` was pmic_types_pkg::S_SS, pmic_types_pkg::S_HICCUP (it did at other values): a rule that needs it to is untested there.
- `MOSI` never rose while `sup_state` was pmic_types_pkg::S_SS, pmic_types_pkg::S_HICCUP (it did at other values): a rule that needs it to is untested there.
- `CP_trig` never rose while `sup_state` was pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_HICCUP (it did at other values): a rule that needs it to is untested there.
- `PGOOD_comp` never fell while `sup_state` was pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_HICCUP (it did at other values): a rule that needs it to is untested there.
