# Trace-mined candidates for `pmic_top` - 2026-12-23 - commit e6843be

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 5228547 | 5228415 | 132 | TELEMETRY_EN=1 |

Not captured: shadow - no stimulus profile tools/shadow/profiles/pmic_top.json: shadow stimulus not captured

Capture: no shadow stimulus (no stimulus profile tools/shadow/profiles/pmic_top.json: shadow stimulus not captured) and a directed testbench: one trace. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `rst_n_pin` (input, 1 bit), `SCK` (input, 1 bit), `CS_n` (input, 1 bit), `MOSI` (input, 1 bit), `MISO` (output, 1 bit), `Osc_in` (input, 1 bit), `CP_trig` (input, 1 bit), `OTP_trig` (input, 1 bit), `UVLO_trig` (input, 1 bit), `latch_stat` (input, 1 bit), `PGOOD_comp` (input, 1 bit), `en_from_switch` (input, 1 bit), `PWM_out` (output, 1 bit), `En` (output, 1 bit), `PGOOD` (output, 1 bit), `latch_out` (output, 1 bit), `switch_supply` (output, 1 bit), `Green_LED` (output, 1 bit), `pgood_LED` (output, 1 bit), `Red_LED1` (output, 1 bit), `Red_LED2` (output, 1 bit), `Red_LED3` (output, 1 bit), `en_from_switch_sync` (internal, 1 bit), `Osc_sync` (internal, 1 bit), `CP_sync` (internal, 1 bit), `OTP_sync` (internal, 1 bit), `UVLO_sync` (internal, 1 bit), `latch_stat_sync` (internal, 1 bit), `PGOOD_comp_sync` (internal, 1 bit), `sck_sync` (internal, 1 bit), `cs_n_sync` (internal, 1 bit), `mosi_sync` (internal, 1 bit), `en_from_switch_sync_db` (internal, 1 bit), `OTP_sync_db` (internal, 1 bit), `UVLO_sync_db` (internal, 1 bit), `latch_stat_sync_db` (internal, 1 bit), `sck_filt` (internal, 1 bit), `cs_n_filt` (internal, 1 bit), `mosi_filt` (internal, 1 bit), `ss_active` (internal, 1 bit), `run_active` (internal, 1 bit), `hiccup_active` (internal, 1 bit), `hiccup_done` (internal, 1 bit), `SS_done` (internal, 1 bit), `window_trip` (internal, 1 bit), `window_trip_SS` (internal, 1 bit), `strike_level` (internal, 2 bit), `max_on_counts` (internal, 7 bit), `duty_count` (internal, 8 bit), `prev_period` (internal, 8 bit), `timestamp_ms` (internal, 24 bit), `fault_time` (internal, 24 bit), `sup_state` (internal, 2 bit), `fault_count_run` (internal, 5 bit), `fault_count_ss` (internal, 6 bit), `en_switch_rise` (internal, 1 bit), `fault_reg` (internal, 5 bit), `fault_reg_read_done` (internal, 1 bit), `spi_addr` (internal, 7 bit), `spi_wr_en` (internal, 1 bit), `spi_wdata` (internal, 8 bit), `spi_rdata` (internal, 8 bit), `spi_rd_first` (internal, 1 bit), `spi_rd_byte_done` (internal, 1 bit), `spi_integrity_ok` (internal, 1 bit), `spi_abort` (internal, 1 bit), `sdio_out` (internal, 1 bit), `sdio_oe` (internal, 1 bit), `spi_enable` (internal, 1 bit), `trip_run` (internal, 6 bit), `trip_ss` (internal, 6 bit), `max_strikes` (internal, 2 bit), `max_on_limit` (internal, 7 bit), `hiccup_base` (internal, 20 bit), `cycles_per_step` (internal, 7 bit), `clean_run_target` (internal, 19 bit), `en_from_switch_sync_db_d` (internal, 1 bit).

State registers: `sup_state` (enum).

Left out as another name of the same value: `sdio_out` = `MISO`, `switch_supply` = `PGOOD`, `Red_LED2` = `Red_LED1`, `Red_LED3` = `Red_LED1`, `UVLO_sync` = `OTP_sync`, `latch_stat_sync` = `OTP_sync`, `UVLO_sync_db` = `OTP_sync_db`, `latch_stat_sync_db` = `OTP_sync_db`.

| Template | Candidates | Anomalies |
|---|---:|---:|
| constant | 9 | 3 |
| range | 11 | 0 |
| onehot_group | 49 | 0 |
| eq | 7 | 0 |
| neq | 1 | 0 |
| le | 64 | 0 |
| past | 16 | 8 |
| implies | 213 | 10 |
| mutex | 50 | 0 |
| next | 255 | 16 |
| bounded_response | 3 | 14 |
| eventually | 266 | 0 |
| sticky | 12 | 1 |
| holds_until | 12 | 1 |
| changes_only_when | 31 | 2 |
| changes_with | 31 | 2 |
| changes_need_input | 4 | 0 |
| pulse_width | 3 | 0 |
| min_gap | 1 | 0 |
| counter_step | 2 | 1 |
| counter_bound | 2 | 1 |
| implies_and | 39 | 0 |
| next_and | 39 | 0 |
| cond_const | 14 | 0 |
| cond_eq | 10 | 0 |
| cond_load | 15 | 0 |
| change_follows | 12 | 1 |
| cond_step | 3 | 0 |
| **total** | 1174 | 60 |

Not listed: 141 a cause past max_causes; 258 a contrapositive twin; 108 a mutex inside a listed one-hot group; 183 a next or bounded rule whose consequent is an input; 213 a next rule implied by a same-clock rule and a sticky one; 22 a next-clock near-rule whose same-clock twin shows the same breaks; 394 a response whose consequent recurs within the bound on its own (the antecedent plays no part); 10 a three-signal rule merged into one over a set of values; 965 a three-signal rule past max_triples (implies_and); 1250 a three-signal rule past max_triples (next_and); 161 a weaker cause of a listed stability rule; 13 a weaker startup rule than a listed one; 43 an anomaly past max_anomalies; 61 an anomaly past near_per_event on its events; 25 an eventually rule from a configuration input's level; 494 below the support threshold; 14 follows from a past relation over an input and the stimulus; 1249 implied through another listed implication; 18 over inputs alone (stimulus, not design); 52 the contrapositive of a listed implication.

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `en_from_switch_sync_db_d == $past(en_from_switch_sync_db)` (since: its RTL expression, confirmed on every counted clock); `sup_state == ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0)` (4 combinations seen).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | constant | `latch_out is always 0` | 5228415 | `latch_out == 1'd0` |
| M2 | constant | `window_trip_SS is always 0` | 5228415 | not expressible: the checker has no window_trip_SS |
| M3 | constant | `fault_count_ss is always 0` | 5228415 | not expressible: the checker has no fault_count_ss |
| M4 | constant | `fault_reg_read_done is always 0` | 5228415 | not expressible: the checker has no fault_reg_read_done |
| M5 | constant | `spi_abort is always 0` | 5228415 | not expressible: the checker has no spi_abort |
| M6 | constant | `spi_enable is always 1` | 5228415 (broken inside reset on 1 of 132 in-reset clocks) | `spi_enable == 1'd1` |
| M7 | constant | `trip_ss is always 28` | 5228415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no trip_ss |
| M8 | constant | `max_strikes is always 3` | 5228415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no max_strikes |
| M9 | constant | `max_on_limit is always 83` | 5228415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no max_on_limit |
| M10 | range | `max_on_counts <= 83` | 5228415 (distinct 72) | not expressible: the checker has no max_on_counts |
| M11 | range | `max_on_counts >= 12` | 5228415 (distinct 72) | not expressible: the checker has no max_on_counts |
| M12 | range | `duty_count <= 99` | 5228415 (distinct 6) | not expressible: the checker has no duty_count |
| M13 | range | `prev_period <= 110` | 5228415 (distinct 10) | not expressible: the checker has no prev_period |
| M14 | range | `timestamp_ms <= 53` | 5228415 (distinct 54) | not expressible: the checker has no timestamp_ms |
| M15 | range | `fault_count_run <= 12` | 5228415 (distinct 13) | not expressible: the checker has no fault_count_run |
| M16 | range | `spi_addr <= 91` | 5228415 (distinct 18) | not expressible: the checker has no spi_addr |
| M17 | range | `spi_wdata <= 200` | 5228415 (distinct 13) | not expressible: the checker has no spi_wdata |
| M18 | range | `spi_rdata <= 221` | 5228415 (distinct 21) | not expressible: the checker has no spi_rdata |
| M19 | range | `trip_run <= 14` | 5228415 (distinct 3) | not expressible: the checker has no trip_run |
| M20 | range | `trip_run >= 12` | 5228415 (distinct 3) | not expressible: the checker has no trip_run |
| M21 | onehot_group | `$onehot0({CP_sync, MISO, mosi_filt, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, mosi_filt, spi_rd_first |
| M22 | onehot_group | `$onehot0({CP_sync, MISO, mosi_sync, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, mosi_sync, spi_rd_first |
| M23 | onehot_group | `$onehot0({CP_sync, MISO, spi_rd_first, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, spi_rd_first, spi_wr_en |
| M24 | onehot_group | `$onehot0({CP_sync, PGOOD, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, spi_wr_en |
| M25 | onehot_group | `$onehot0({CP_sync, mosi_filt, sdio_oe, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, mosi_filt, sdio_oe, spi_rd_first |
| M26 | onehot_group | `$onehot0({CP_sync, mosi_filt, spi_rd_byte_done, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, mosi_filt, spi_rd_byte_done, spi_rd_first |
| M27 | onehot_group | `$onehot0({CP_sync, mosi_sync, sdio_oe, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, mosi_sync, sdio_oe, spi_rd_first |
| M28 | onehot_group | `$onehot0({CP_sync, mosi_sync, spi_rd_byte_done, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, mosi_sync, spi_rd_byte_done, spi_rd_first |
| M29 | onehot_group | `$onehot0({CP_sync, pgood_LED, spi_wr_en, ss_active})` | 5228415 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no CP_sync, spi_wr_en |
| M30 | onehot_group | `$onehot0({CP_sync, sck_filt, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, sck_filt, spi_rd_first |
| M31 | onehot_group | `$onehot0({CP_sync, sck_sync, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, sck_sync, spi_rd_first |
| M32 | onehot_group | `$onehot0({CP_sync, sdio_oe, spi_rd_first, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, sdio_oe, spi_rd_first, spi_wr_en |
| M33 | onehot_group | `$onehot0({CP_sync, spi_rd_byte_done, spi_rd_first, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no CP_sync, spi_rd_byte_done, spi_rd_first, spi_wr_en |
| M34 | onehot_group | `$onehot0({En, OTP_sync, hiccup_active, spi_wr_en})` | 5228415 | not expressible: the checker has no OTP_sync, spi_wr_en |
| M35 | onehot_group | `$onehot0({En, OTP_sync_db, hiccup_active})` | 5228415 | `$onehot0({En, OTP_sync_db, hiccup_active})` |
| M36 | onehot_group | `$onehot0({En, Red_LED1, hiccup_active})` | 5228415 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) |-> ($onehot0({En, $past(latch_stat_sync_db), hiccup_active}))` |
| M37 | onehot_group | `$onehot0({Green_LED, OTP_sync, spi_wr_en})` | 5228415 (restated: Green_LED as $past(En)) | not expressible: the checker has no OTP_sync, spi_wr_en |
| M38 | onehot_group | `$onehot0({MISO, OTP_sync, hiccup_active, mosi_filt, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, mosi_filt, spi_rd_first |
| M39 | onehot_group | `$onehot0({MISO, OTP_sync, hiccup_active, mosi_sync, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, mosi_sync, spi_rd_first |
| M40 | onehot_group | `$onehot0({MISO, OTP_sync, hiccup_active, spi_rd_first, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, spi_rd_first, spi_wr_en |
| M41 | onehot_group | `$onehot0({MISO, cs_n_filt, spi_rd_first, spi_wr_en})` | 5228415 | not expressible: the checker has no cs_n_filt, spi_rd_first, spi_wr_en |
| M42 | onehot_group | `$onehot0({MISO, cs_n_sync, spi_rd_first, spi_wr_en})` | 5228415 | not expressible: the checker has no cs_n_sync, spi_rd_first, spi_wr_en |
| M43 | onehot_group | `$onehot0({OTP_sync, PGOOD, hiccup_active, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, spi_wr_en |
| M44 | onehot_group | `$onehot0({OTP_sync, SS_done, spi_wr_en})` | 5228415 | not expressible: the checker has no OTP_sync, SS_done, spi_wr_en |
| M45 | onehot_group | `$onehot0({OTP_sync, en_from_switch_sync, spi_wr_en})` | 5228415 | not expressible: the checker has no OTP_sync, en_from_switch_sync, spi_wr_en |
| M46 | onehot_group | `$onehot0({OTP_sync, en_from_switch_sync_db, spi_wr_en})` | 5228415 | not expressible: the checker has no OTP_sync, spi_wr_en |
| M47 | onehot_group | `$onehot0({OTP_sync, en_from_switch_sync_db_d, spi_wr_en})` | 5228415 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no OTP_sync, spi_wr_en |
| M48 | onehot_group | `$onehot0({OTP_sync, hiccup_active, mosi_filt, sdio_oe, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, mosi_filt, sdio_oe, spi_rd_first |
| M49 | onehot_group | `$onehot0({OTP_sync, hiccup_active, mosi_filt, spi_rd_byte_done, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, mosi_filt, spi_rd_byte_done, spi_rd_first |
| M50 | onehot_group | `$onehot0({OTP_sync, hiccup_active, mosi_sync, sdio_oe, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, mosi_sync, sdio_oe, spi_rd_first |
| M51 | onehot_group | `$onehot0({OTP_sync, hiccup_active, mosi_sync, spi_rd_byte_done, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, mosi_sync, spi_rd_byte_done, spi_rd_first |
| M52 | onehot_group | `$onehot0({OTP_sync, hiccup_active, pgood_LED, spi_wr_en, ss_active})` | 5228415 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no OTP_sync, spi_wr_en |
| M53 | onehot_group | `$onehot0({OTP_sync, hiccup_active, run_active, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, spi_wr_en |
| M54 | onehot_group | `$onehot0({OTP_sync, hiccup_active, sck_filt, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, sck_filt, spi_rd_first |
| M55 | onehot_group | `$onehot0({OTP_sync, hiccup_active, sck_sync, spi_rd_first, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, sck_sync, spi_rd_first |
| M56 | onehot_group | `$onehot0({OTP_sync, hiccup_active, sdio_oe, spi_rd_first, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, sdio_oe, spi_rd_first, spi_wr_en |
| M57 | onehot_group | `$onehot0({OTP_sync, hiccup_active, spi_rd_byte_done, spi_rd_first, spi_wr_en, ss_active})` | 5228415 | not expressible: the checker has no OTP_sync, spi_rd_byte_done, spi_rd_first, spi_wr_en |
| M58 | onehot_group | `$onehot0({OTP_sync_db, PGOOD, hiccup_active, ss_active})` | 5228415 | `$onehot0({OTP_sync_db, PGOOD, hiccup_active, ss_active})` |
| M59 | onehot_group | `$onehot0({OTP_sync_db, hiccup_active, pgood_LED, ss_active})` | 5228415 (restated: pgood_LED as $past(switch_supply)) | `$past(rst_n) |-> ($onehot0({OTP_sync_db, hiccup_active, $past(switch_supply), ss_active}))` |
| M60 | onehot_group | `$onehot0({OTP_sync_db, hiccup_active, run_active, ss_active})` | 5228415 | `$onehot0({OTP_sync_db, hiccup_active, run_active, ss_active})` |
| M61 | onehot_group | `$onehot0({PGOOD, Red_LED1, hiccup_active, ss_active})` | 5228415 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) |-> ($onehot0({PGOOD, $past(latch_stat_sync_db), hiccup_active, ss_active}))` |
| M62 | onehot_group | `$onehot0({Red_LED1, hiccup_active, pgood_LED, ss_active})` | 5228415 (restated: pgood_LED as $past(switch_supply), Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) |-> ($onehot0({$past(latch_stat_sync_db), hiccup_active, $past(switch_supply), ss_active}))` |
| M63 | onehot_group | `$onehot0({Red_LED1, hiccup_active, run_active, ss_active})` | 5228415 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) |-> ($onehot0({$past(latch_stat_sync_db), hiccup_active, run_active, ss_active}))` |
| M64 | onehot_group | `$onehot0({cs_n_filt, sck_filt, spi_rd_first})` | 5228415 | not expressible: the checker has no cs_n_filt, sck_filt, spi_rd_first |
| M65 | onehot_group | `$onehot0({cs_n_filt, sck_sync, spi_rd_first})` | 5228415 | not expressible: the checker has no cs_n_filt, sck_sync, spi_rd_first |
| M66 | onehot_group | `$onehot0({cs_n_filt, spi_rd_byte_done, spi_rd_first, spi_wr_en})` | 5228415 | not expressible: the checker has no cs_n_filt, spi_rd_byte_done, spi_rd_first, spi_wr_en |
| M67 | onehot_group | `$onehot0({cs_n_sync, sck_filt, spi_rd_first})` | 5228415 | not expressible: the checker has no cs_n_sync, sck_filt, spi_rd_first |
| M68 | onehot_group | `$onehot0({cs_n_sync, sck_sync, spi_rd_first})` | 5228415 | not expressible: the checker has no cs_n_sync, sck_sync, spi_rd_first |
| M69 | onehot_group | `$onehot0({cs_n_sync, spi_rd_byte_done, spi_rd_first, spi_wr_en})` | 5228415 | not expressible: the checker has no cs_n_sync, spi_rd_byte_done, spi_rd_first, spi_wr_en |
| M70 | eq | `MISO == sdio_out` | 5228415 | not expressible: the checker has no sdio_out |
| M71 | eq | `Red_LED1 == Red_LED2` | 5228415 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no Red_LED2 |
| M72 | eq | `Red_LED1 == Red_LED3` | 5228415 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no Red_LED3 |
| M73 | eq | `OTP_sync == UVLO_sync` | 5228415 | not expressible: the checker has no OTP_sync, UVLO_sync |
| M74 | eq | `OTP_sync == latch_stat_sync` | 5228415 | not expressible: the checker has no OTP_sync, latch_stat_sync |
| M75 | eq | `OTP_sync_db == UVLO_sync_db` | 5228415 | `OTP_sync_db == UVLO_sync_db` |
| M76 | eq | `OTP_sync_db == latch_stat_sync_db` | 5228415 | `OTP_sync_db == latch_stat_sync_db` |
| M77 | neq | `prev_period != spi_rdata` | 5228415 | not expressible: the checker has no prev_period, spi_rdata |
| M78 | le | `strike_level <= max_on_counts` | 5228415 (strict 5228415) | not expressible: the checker has no max_on_counts, strike_level |
| M79 | le | `strike_level <= duty_count` | 5228415 (strict 5228000) | not expressible: the checker has no duty_count, strike_level |
| M80 | le | `strike_level <= prev_period` | 5228415 (strict 5228258) | not expressible: the checker has no prev_period, strike_level |
| M81 | le | `strike_level <= timestamp_ms` | 5228415 (strict 4978397) | not expressible: the checker has no strike_level, timestamp_ms |
| M82 | le | `strike_level <= fault_time` | 5228415 (strict 206287) | not expressible: the checker has no fault_time, strike_level |
| M83 | le | `strike_level <= sup_state` | 5228415 (strict 2077665; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no strike_level |
| M84 | le | `strike_level <= spi_addr` | 5228415 (strict 5171423) | not expressible: the checker has no spi_addr, strike_level |
| M85 | le | `strike_level <= trip_run` | 5228415 (strict 5228415) | not expressible: the checker has no strike_level, trip_run |
| M86 | le | `strike_level <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, strike_level |
| M87 | le | `strike_level <= cycles_per_step` | 5228415 (strict 5022129) | not expressible: the checker has no cycles_per_step, strike_level |
| M88 | le | `strike_level <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, strike_level |
| M89 | le | `sup_state <= max_on_counts` | 5228415 (strict 5228415; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no max_on_counts |
| M90 | le | `fault_count_run <= max_on_counts` | 5228415 (strict 5228415) | not expressible: the checker has no fault_count_run, max_on_counts |
| M91 | le | `fault_reg <= max_on_counts` | 5228415 (strict 5228415) | not expressible: the checker has no fault_reg, max_on_counts |
| M92 | le | `max_on_counts <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, max_on_counts |
| M93 | le | `max_on_counts <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, max_on_counts |
| M94 | le | `fault_time <= duty_count` | 5228415 (strict 5228000) | not expressible: the checker has no duty_count, fault_time |
| M95 | le | `sup_state <= duty_count` | 5228415 (strict 5228000; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M96 | le | `fault_count_run <= duty_count` | 5228415 (strict 5228000) | not expressible: the checker has no duty_count, fault_count_run |
| M97 | le | `fault_reg <= duty_count` | 5228415 (strict 5228000) | not expressible: the checker has no duty_count, fault_reg |
| M98 | le | `duty_count <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no duty_count, hiccup_base |
| M99 | le | `duty_count <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, duty_count |
| M100 | le | `timestamp_ms <= prev_period` | 5228415 (strict 5228258) | not expressible: the checker has no prev_period, timestamp_ms |
| M101 | le | `fault_time <= prev_period` | 5228415 (strict 5228258) | not expressible: the checker has no fault_time, prev_period |
| M102 | le | `sup_state <= prev_period` | 5228415 (strict 5228258; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no prev_period |
| M103 | le | `fault_count_run <= prev_period` | 5228415 (strict 5228258) | not expressible: the checker has no fault_count_run, prev_period |
| M104 | le | `fault_reg <= prev_period` | 5228415 (strict 5228258) | not expressible: the checker has no fault_reg, prev_period |
| M105 | le | `spi_addr <= prev_period` | 5228415 (strict 5228258) | not expressible: the checker has no prev_period, spi_addr |
| M106 | le | `prev_period <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, prev_period |
| M107 | le | `prev_period <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, prev_period |
| M108 | le | `fault_time <= timestamp_ms` | 5228415 (strict 4937859) | not expressible: the checker has no fault_time, timestamp_ms |
| M109 | le | `sup_state <= timestamp_ms` | 5228415 (strict 4978397; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no timestamp_ms |
| M110 | le | `fault_count_run <= timestamp_ms` | 5228415 (strict 4978397) | not expressible: the checker has no fault_count_run, timestamp_ms |
| M111 | le | `fault_reg <= timestamp_ms` | 5228415 (strict 4978397) | not expressible: the checker has no fault_reg, timestamp_ms |
| M112 | le | `timestamp_ms <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, timestamp_ms |
| M113 | le | `timestamp_ms <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, timestamp_ms |
| M114 | le | `fault_reg <= fault_time` | 5228415 (strict 206287) | not expressible: the checker has no fault_reg, fault_time |
| M115 | le | `fault_time <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no fault_time, hiccup_base |
| M116 | le | `fault_time <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, fault_time |
| M117 | le | `fault_reg <= sup_state` | 5228415 (strict 2077665; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no fault_reg |
| M118 | le | `sup_state <= spi_addr` | 5228415 (strict 5171423; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no spi_addr |
| M119 | le | `sup_state <= trip_run` | 5228415 (strict 5228415; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no trip_run |
| M120 | le | `sup_state <= hiccup_base` | 5228415 (strict 5228415; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no hiccup_base |
| M121 | le | `sup_state <= clean_run_target` | 5228415 (strict 5228415; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no clean_run_target |
| M122 | le | `fault_count_run <= spi_addr` | 5228415 (strict 5171423) | not expressible: the checker has no fault_count_run, spi_addr |
| M123 | le | `fault_count_run <= spi_rdata` | 5228415 (strict 1910113) | not expressible: the checker has no fault_count_run, spi_rdata |
| M124 | le | `fault_count_run <= trip_run` | 5228415 (strict 5228413) | not expressible: the checker has no fault_count_run, trip_run |
| M125 | le | `fault_count_run <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no fault_count_run, hiccup_base |
| M126 | le | `fault_count_run <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, fault_count_run |
| M127 | le | `fault_reg <= spi_addr` | 5228415 (strict 5171423) | not expressible: the checker has no fault_reg, spi_addr |
| M128 | le | `fault_reg <= trip_run` | 5228415 (strict 5228415) | not expressible: the checker has no fault_reg, trip_run |
| M129 | le | `fault_reg <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no fault_reg, hiccup_base |
| M130 | le | `fault_reg <= cycles_per_step` | 5228415 (strict 5022128) | not expressible: the checker has no cycles_per_step, fault_reg |
| M131 | le | `fault_reg <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, fault_reg |
| M132 | le | `spi_addr <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, spi_addr |
| M133 | le | `spi_addr <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, spi_addr |
| M134 | le | `spi_wdata <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, spi_wdata |
| M135 | le | `spi_wdata <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, spi_wdata |
| M136 | le | `spi_rdata <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, spi_rdata |
| M137 | le | `spi_rdata <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, spi_rdata |
| M138 | le | `trip_run <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no hiccup_base, trip_run |
| M139 | le | `trip_run <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, trip_run |
| M140 | le | `cycles_per_step <= hiccup_base` | 5228415 (strict 5228415) | not expressible: the checker has no cycles_per_step, hiccup_base |
| M141 | le | `cycles_per_step <= clean_run_target` | 5228415 (strict 5228415) | not expressible: the checker has no clean_run_target, cycles_per_step |
| M142 | past | `Green_LED == $past(En)` | 5228409 | not expressible: the checker has no Green_LED |
| M143 | past | `pgood_LED == $past(PGOOD)` | 5228409 | not expressible: the checker has no pgood_LED |
| M144 | past | `pgood_LED == $past(switch_supply)` | 5228409 | not expressible: the checker has no pgood_LED |
| M145 | past | `Red_LED1 == $past(OTP_sync_db)` | 5228409 | not expressible: the checker has no Red_LED1 |
| M146 | past | `Red_LED1 == $past(UVLO_sync_db)` | 5228409 | not expressible: the checker has no Red_LED1 |
| M147 | past | `Red_LED1 == $past(latch_stat_sync_db)` | 5228409 | not expressible: the checker has no Red_LED1 |
| M148 | past | `Osc_sync == $past(Osc_in, 2)` | 5228403 | not expressible: the checker has no Osc_in |
| M149 | past | `CP_sync == $past(CP_trig, 2)` | 5228403 | not expressible: the checker has no CP_sync, CP_trig |
| M150 | past | `OTP_sync == $rose(Red_LED1)` | 5228409 | not expressible: the checker has no OTP_sync, Red_LED1 |
| M151 | past | `OTP_sync == $rose(Red_LED2)` | 5228409 | not expressible: the checker has no OTP_sync, Red_LED2 |
| M152 | past | `OTP_sync == $rose(Red_LED3)` | 5228409 | not expressible: the checker has no OTP_sync, Red_LED3 |
| M153 | past | `PGOOD_comp_sync == $past(PGOOD_comp, 2)` | 5228403 | not expressible: the checker has no PGOOD_comp, PGOOD_comp_sync |
| M154 | past | `sck_sync == $past(SCK, 2)` | 5228403 | not expressible: the checker has no SCK, sck_sync |
| M155 | past | `cs_n_sync == $past(CS_n, 2)` | 5228403 | not expressible: the checker has no CS_n, cs_n_sync |
| M156 | past | `mosi_sync == $past(MOSI, 2)` | 5228403 | not expressible: the checker has no MOSI, mosi_sync |
| M157 | past | `en_switch_rise == $rose(en_from_switch_sync_db)` | 5228409 | not expressible: the checker has no en_switch_rise |
| M158 | implies | `MISO -> sdio_oe` | 2050 | not expressible: the checker has no sdio_oe |
| M159 | implies | `CP_trig -> PGOOD_comp_sync` | 732 | not expressible: the checker has no CP_trig, PGOOD_comp_sync |
| M160 | implies | `CP_trig -> cs_n_sync` | 732 | not expressible: the checker has no CP_trig, cs_n_sync |
| M161 | implies | `CP_trig -> cs_n_filt` | 732 | not expressible: the checker has no CP_trig, cs_n_filt |
| M162 | implies | `CP_trig -> run_active` | 732 | not expressible: the checker has no CP_trig |
| M163 | implies | `CP_trig -> (duty_count == 8'd49)` | 732 | not expressible: the checker has no CP_trig, duty_count |
| M164 | implies | `CP_trig -> (fault_time == 24'd0)` | 732 | not expressible: the checker has no CP_trig, fault_time |
| M165 | implies | `CP_trig -> (sup_state == 2'd2)` | 732 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no CP_trig |
| M166 | implies | `CP_trig -> (fault_reg == 5'd0)` | 732 | not expressible: the checker has no CP_trig, fault_reg |
| M167 | implies | `en_from_switch -> (hiccup_base == 20'd50000)` | 5085503 | not expressible: the checker has no en_from_switch, hiccup_base |
| M168 | implies | `en_from_switch -> (cycles_per_step == 7'd1)` | 5085503 | not expressible: the checker has no cycles_per_step, en_from_switch |
| M169 | implies | `en_from_switch -> (clean_run_target == 19'd45000)` | 5085503 | not expressible: the checker has no clean_run_target, en_from_switch |
| M170 | implies | `En -> en_from_switch_sync_db_d` | 1985492 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && out_of_reset && En |-> $past(en_from_switch_sync_db)` |
| M171 | implies | `PGOOD -> PGOOD_comp_sync` | 308295 | not expressible: the checker has no PGOOD_comp_sync |
| M172 | implies | `PGOOD -> (duty_count == 8'd49)` | 308295 | not expressible: the checker has no duty_count |
| M173 | implies | `PGOOD -> (fault_time == 24'd0)` | 308295 | not expressible: the checker has no fault_time |
| M174 | implies | `PGOOD -> (sup_state == 2'd2)` | 308295 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `PGOOD |-> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd2)` |
| M175 | implies | `PGOOD -> (fault_reg == 5'd0)` | 308295 | not expressible: the checker has no fault_reg |
| M176 | implies | `pgood_LED -> run_active` | 308294 (restated: pgood_LED as $past(switch_supply)) | `$past(rst_n) && $past(switch_supply) |-> run_active` |
| M177 | implies | `pgood_LED -> (duty_count == 8'd49)` | 308294 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no duty_count |
| M178 | implies | `pgood_LED -> (fault_time == 24'd0)` | 308294 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no fault_time |
| M179 | implies | `pgood_LED -> (sup_state == 2'd2)` | 308294 (restated: pgood_LED as $past(switch_supply), sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `$past(rst_n) && $past(switch_supply) |-> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd2)` |
| M180 | implies | `pgood_LED -> (fault_reg == 5'd0)` | 308294 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no fault_reg |
| M181 | implies | `en_from_switch_sync -> en_from_switch` | 5085497 | not expressible: the checker has no en_from_switch, en_from_switch_sync |
| M182 | implies | `CP_sync -> PGOOD_comp` | 744 | not expressible: the checker has no CP_sync, PGOOD_comp |
| M183 | implies | `CP_sync -> cs_n_sync` | 744 | not expressible: the checker has no CP_sync, cs_n_sync |
| M184 | implies | `CP_sync -> cs_n_filt` | 744 | not expressible: the checker has no CP_sync, cs_n_filt |
| M185 | implies | `CP_sync -> (strike_level == 2'd0)` | 744 | not expressible: the checker has no CP_sync, strike_level |
| M186 | implies | `CP_sync -> (trip_run == 6'd12)` | 744 | not expressible: the checker has no CP_sync, trip_run |
| M187 | implies | `OTP_sync -> CP_sync` | 12 | not expressible: the checker has no CP_sync, OTP_sync |
| M188 | implies | `OTP_sync -> (duty_count == 8'd0)` | 12 | not expressible: the checker has no OTP_sync, duty_count |
| M189 | implies | `en_from_switch_sync_db -> en_from_switch_sync` | 2085497 | not expressible: the checker has no en_from_switch_sync |
| M190 | implies | `ss_active -> CS_n` | 31372 | not expressible: the checker has no CS_n |
| M191 | implies | `ss_active -> En` | 31372 | `ss_active |-> En` |
| M192 | implies | `ss_active -> PGOOD_comp_sync` | 31372 | not expressible: the checker has no PGOOD_comp_sync |
| M193 | implies | `ss_active -> cs_n_sync` | 31372 | not expressible: the checker has no cs_n_sync |
| M194 | implies | `ss_active -> cs_n_filt` | 31372 | not expressible: the checker has no cs_n_filt |
| M195 | implies | `ss_active -> (duty_count == 8'd49)` | 31372 | not expressible: the checker has no duty_count |
| M196 | implies | `run_active -> En` | 1954120 | `run_active |-> En` |
| M197 | implies | `run_active -> SS_done` | 1954120 | not expressible: the checker has no SS_done |
| M198 | implies | `run_active -> (sup_state == 2'd2)` | 1954120 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `run_active |-> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd2)` |
| M199 | implies | `hiccup_active -> CS_n` | 100002 | not expressible: the checker has no CS_n |
| M200 | implies | `hiccup_active -> cs_n_sync` | 100002 | not expressible: the checker has no cs_n_sync |
| M201 | implies | `hiccup_active -> cs_n_filt` | 100002 | not expressible: the checker has no cs_n_filt |
| M202 | implies | `hiccup_active -> (fault_time == 24'd22)` | 100002 | not expressible: the checker has no fault_time |
| M203 | implies | `hiccup_active -> (sup_state == 2'd3)` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `hiccup_active |-> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd3)` |
| M204 | implies | `hiccup_active -> (fault_reg == 5'd1)` | 100002 | not expressible: the checker has no fault_reg |
| M205 | implies | `SS_done -> Green_LED` | 1954125 (restated: Green_LED as $past(En)) | not expressible: the checker has no SS_done |
| M206 | implies | `(strike_level == 2'd0) -> !hiccup_done` | 5022129 | not expressible: the checker has no hiccup_done, strike_level |
| M207 | implies | `(strike_level == 2'd1) -> (fault_time == 24'd22)` | 206286 | not expressible: the checker has no fault_time, strike_level |
| M208 | implies | `(strike_level == 2'd1) -> (fault_reg == 5'd1)` | 206286 | not expressible: the checker has no fault_reg, strike_level |
| M209 | implies | `(duty_count == 8'd0) -> OTP_sync_db` | 415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no duty_count |
| M210 | implies | `(duty_count == 8'd0) -> !spi_integrity_ok` | 415 | not expressible: the checker has no duty_count, spi_integrity_ok |
| M211 | implies | `(duty_count == 8'd0) -> (trip_run == 6'd12)` | 415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no duty_count, trip_run |
| M212 | implies | `(duty_count == 8'd0) -> (hiccup_base == 20'd250000)` | 415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no duty_count, hiccup_base |
| M213 | implies | `(duty_count == 8'd0) -> (cycles_per_step == 7'd16)` | 415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no cycles_per_step, duty_count |
| M214 | implies | `(duty_count == 8'd0) -> (clean_run_target == 19'd450000)` | 415 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no clean_run_target, duty_count |
| M215 | implies | `(duty_count == 8'd42) -> !CS_n` | 111 | not expressible: the checker has no CS_n, duty_count |
| M216 | implies | `(duty_count == 8'd42) -> Red_LED1` | 111 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no duty_count |
| M217 | implies | `(duty_count == 8'd42) -> PGOOD_comp_sync` | 111 | not expressible: the checker has no PGOOD_comp_sync, duty_count |
| M218 | implies | `(duty_count == 8'd42) -> !cs_n_sync` | 111 | not expressible: the checker has no cs_n_sync, duty_count |
| M219 | implies | `(duty_count == 8'd42) -> OTP_sync_db` | 111 | not expressible: the checker has no duty_count |
| M220 | implies | `(duty_count == 8'd42) -> !cs_n_filt` | 111 | not expressible: the checker has no cs_n_filt, duty_count |
| M221 | implies | `(duty_count == 8'd42) -> (trip_run == 6'd12)` | 111 | not expressible: the checker has no duty_count, trip_run |
| M222 | implies | `(duty_count == 8'd42) -> (hiccup_base == 20'd250000)` | 111 | not expressible: the checker has no duty_count, hiccup_base |
| M223 | implies | `(duty_count == 8'd42) -> (cycles_per_step == 7'd16)` | 111 | not expressible: the checker has no cycles_per_step, duty_count |
| M224 | implies | `(duty_count == 8'd42) -> (clean_run_target == 19'd450000)` | 111 | not expressible: the checker has no clean_run_target, duty_count |
| M225 | implies | `(duty_count == 8'd46) -> CS_n` | 111 | not expressible: the checker has no CS_n, duty_count |
| M226 | implies | `(duty_count == 8'd46) -> !MOSI` | 111 | not expressible: the checker has no MOSI, duty_count |
| M227 | implies | `(duty_count == 8'd46) -> !CP_sync` | 111 | not expressible: the checker has no CP_sync, duty_count |
| M228 | implies | `(duty_count == 8'd46) -> PGOOD_comp_sync` | 111 | not expressible: the checker has no PGOOD_comp_sync, duty_count |
| M229 | implies | `(duty_count == 8'd46) -> cs_n_sync` | 111 | not expressible: the checker has no cs_n_sync, duty_count |
| M230 | implies | `(duty_count == 8'd46) -> !mosi_sync` | 111 | not expressible: the checker has no duty_count, mosi_sync |
| M231 | implies | `(duty_count == 8'd46) -> cs_n_filt` | 111 | not expressible: the checker has no cs_n_filt, duty_count |
| M232 | implies | `(duty_count == 8'd46) -> !mosi_filt` | 111 | not expressible: the checker has no duty_count, mosi_filt |
| M233 | implies | `(duty_count == 8'd46) -> run_active` | 111 | not expressible: the checker has no duty_count |
| M234 | implies | `(duty_count == 8'd46) -> (fault_time == 24'd0)` | 111 | not expressible: the checker has no duty_count, fault_time |
| M235 | implies | `(duty_count == 8'd46) -> (sup_state == 2'd2)` | 111 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M236 | implies | `(duty_count == 8'd46) -> (fault_reg == 5'd0)` | 111 | not expressible: the checker has no duty_count, fault_reg |
| M237 | implies | `(duty_count == 8'd86) -> CS_n` | 74 | not expressible: the checker has no CS_n, duty_count |
| M238 | implies | `(duty_count == 8'd86) -> !MOSI` | 74 | not expressible: the checker has no MOSI, duty_count |
| M239 | implies | `(duty_count == 8'd86) -> !CP_sync` | 74 | not expressible: the checker has no CP_sync, duty_count |
| M240 | implies | `(duty_count == 8'd86) -> PGOOD_comp_sync` | 74 | not expressible: the checker has no PGOOD_comp_sync, duty_count |
| M241 | implies | `(duty_count == 8'd86) -> cs_n_sync` | 74 | not expressible: the checker has no cs_n_sync, duty_count |
| M242 | implies | `(duty_count == 8'd86) -> !mosi_sync` | 74 | not expressible: the checker has no duty_count, mosi_sync |
| M243 | implies | `(duty_count == 8'd86) -> cs_n_filt` | 74 | not expressible: the checker has no cs_n_filt, duty_count |
| M244 | implies | `(duty_count == 8'd86) -> !mosi_filt` | 74 | not expressible: the checker has no duty_count, mosi_filt |
| M245 | implies | `(duty_count == 8'd86) -> run_active` | 74 | not expressible: the checker has no duty_count |
| M246 | implies | `(duty_count == 8'd86) -> (fault_time == 24'd0)` | 74 | not expressible: the checker has no duty_count, fault_time |
| M247 | implies | `(duty_count == 8'd86) -> (sup_state == 2'd2)` | 74 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M248 | implies | `(duty_count == 8'd86) -> (fault_reg == 5'd0)` | 74 | not expressible: the checker has no duty_count, fault_reg |
| M249 | implies | `(duty_count == 8'd99) -> CS_n` | 320 | not expressible: the checker has no CS_n, duty_count |
| M250 | implies | `(duty_count == 8'd99) -> !MOSI` | 320 | not expressible: the checker has no MOSI, duty_count |
| M251 | implies | `(duty_count == 8'd99) -> !CP_sync` | 320 | not expressible: the checker has no CP_sync, duty_count |
| M252 | implies | `(duty_count == 8'd99) -> PGOOD_comp_sync` | 320 | not expressible: the checker has no PGOOD_comp_sync, duty_count |
| M253 | implies | `(duty_count == 8'd99) -> cs_n_sync` | 320 | not expressible: the checker has no cs_n_sync, duty_count |
| M254 | implies | `(duty_count == 8'd99) -> !mosi_sync` | 320 | not expressible: the checker has no duty_count, mosi_sync |
| M255 | implies | `(duty_count == 8'd99) -> cs_n_filt` | 320 | not expressible: the checker has no cs_n_filt, duty_count |
| M256 | implies | `(duty_count == 8'd99) -> !mosi_filt` | 320 | not expressible: the checker has no duty_count, mosi_filt |
| M257 | implies | `(duty_count == 8'd99) -> run_active` | 320 | not expressible: the checker has no duty_count |
| M258 | implies | `(duty_count == 8'd99) -> (fault_time == 24'd0)` | 320 | not expressible: the checker has no duty_count, fault_time |
| M259 | implies | `(duty_count == 8'd99) -> (sup_state == 2'd2)` | 320 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M260 | implies | `(duty_count == 8'd99) -> (fault_reg == 5'd0)` | 320 | not expressible: the checker has no duty_count, fault_reg |
| M261 | implies | `(fault_time == 24'd0) -> (strike_level == 2'd0)` | 5022128 | not expressible: the checker has no fault_time, strike_level |
| M262 | implies | `(fault_time == 24'd0) -> (fault_reg == 5'd0)` | 5022128 | not expressible: the checker has no fault_reg, fault_time |
| M263 | implies | `(fault_time == 24'd22) -> !window_trip` | 206287 | not expressible: the checker has no fault_time, window_trip |
| M264 | implies | `(fault_time == 24'd22) -> (duty_count == 8'd49)` | 206287 | not expressible: the checker has no duty_count, fault_time |
| M265 | implies | `(fault_time == 24'd22) -> (fault_reg == 5'd1)` | 206287 | not expressible: the checker has no fault_reg, fault_time |
| M266 | implies | `(sup_state == 2'd0) -> !Green_LED` | 3142921 (restated: Green_LED as $past(En), sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `$past(rst_n) && (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd0) |-> !$past(En)` |
| M267 | implies | `(sup_state == 2'd0) -> (fault_time == 24'd0)` | 3142921 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no fault_time |
| M268 | implies | `(sup_state == 2'd0) -> (fault_reg == 5'd0)` | 3142921 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no fault_reg |
| M269 | implies | `(sup_state == 2'd0) -> !en_from_switch_sync_db_d` | 3142921 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0), en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (sup_state defined on the value combinations the traces reached) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && out_of_reset && (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd0) |-> !$past(en_from_switch_sync_db)` |
| M270 | implies | `(sup_state == 2'd1) -> CS_n` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no CS_n |
| M271 | implies | `(sup_state == 2'd1) -> !MOSI` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no MOSI |
| M272 | implies | `(sup_state == 2'd1) -> En` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `(((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd1) |-> En` |
| M273 | implies | `(sup_state == 2'd1) -> !CP_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no CP_sync |
| M274 | implies | `(sup_state == 2'd1) -> PGOOD_comp_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no PGOOD_comp_sync |
| M275 | implies | `(sup_state == 2'd1) -> cs_n_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_sync |
| M276 | implies | `(sup_state == 2'd1) -> !mosi_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_sync |
| M277 | implies | `(sup_state == 2'd1) -> cs_n_filt` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_filt |
| M278 | implies | `(sup_state == 2'd1) -> !mosi_filt` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_filt |
| M279 | implies | `(sup_state == 2'd1) -> (duty_count == 8'd49)` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M280 | implies | `(sup_state == 2'd1) -> !sdio_oe` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no sdio_oe |
| M281 | implies | `(sup_state == 2'd2) -> SS_done` | 1954120 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no SS_done |
| M282 | implies | `(sup_state == 2'd3) -> CS_n` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no CS_n |
| M283 | implies | `(sup_state == 2'd3) -> !MOSI` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no MOSI |
| M284 | implies | `(sup_state == 2'd3) -> cs_n_sync` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_sync |
| M285 | implies | `(sup_state == 2'd3) -> !mosi_sync` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_sync |
| M286 | implies | `(sup_state == 2'd3) -> cs_n_filt` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_filt |
| M287 | implies | `(sup_state == 2'd3) -> !mosi_filt` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_filt |
| M288 | implies | `(sup_state == 2'd3) -> (fault_time == 24'd22)` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no fault_time |
| M289 | implies | `(sup_state == 2'd3) -> (fault_reg == 5'd1)` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no fault_reg |
| M290 | implies | `(sup_state == 2'd3) -> !sdio_oe` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no sdio_oe |
| M291 | implies | `(fault_reg == 5'd0) -> (strike_level == 2'd0)` | 5022128 | not expressible: the checker has no fault_reg, strike_level |
| M292 | implies | `(fault_reg == 5'd0) -> (fault_time == 24'd0)` | 5022128 | not expressible: the checker has no fault_reg, fault_time |
| M293 | implies | `(fault_reg == 5'd1) -> !window_trip` | 206287 | not expressible: the checker has no fault_reg, window_trip |
| M294 | implies | `(fault_reg == 5'd1) -> (duty_count == 8'd49)` | 206287 | not expressible: the checker has no duty_count, fault_reg |
| M295 | implies | `(fault_reg == 5'd1) -> (fault_time == 24'd22)` | 206287 | not expressible: the checker has no fault_reg, fault_time |
| M296 | implies | `spi_wr_en -> SCK` | 46 | not expressible: the checker has no SCK, spi_wr_en |
| M297 | implies | `spi_wr_en -> PGOOD_comp_sync` | 46 | not expressible: the checker has no PGOOD_comp_sync, spi_wr_en |
| M298 | implies | `spi_wr_en -> sck_sync` | 46 | not expressible: the checker has no sck_sync, spi_wr_en |
| M299 | implies | `spi_wr_en -> sck_filt` | 46 | not expressible: the checker has no sck_filt, spi_wr_en |
| M300 | implies | `spi_wr_en -> (duty_count == 8'd49)` | 46 | not expressible: the checker has no duty_count, spi_wr_en |
| M301 | implies | `spi_wr_en -> (hiccup_base == 20'd250000)` | 46 | not expressible: the checker has no hiccup_base, spi_wr_en |
| M302 | implies | `spi_wr_en -> (cycles_per_step == 7'd16)` | 46 | not expressible: the checker has no cycles_per_step, spi_wr_en |
| M303 | implies | `spi_wr_en -> (clean_run_target == 19'd450000)` | 46 | not expressible: the checker has no clean_run_target, spi_wr_en |
| M304 | implies | `spi_rd_first -> (duty_count == 8'd49)` | 24 | not expressible: the checker has no duty_count, spi_rd_first |
| M305 | implies | `spi_rd_byte_done -> SCK` | 24 | not expressible: the checker has no SCK, spi_rd_byte_done |
| M306 | implies | `spi_rd_byte_done -> sck_sync` | 24 | not expressible: the checker has no sck_sync, spi_rd_byte_done |
| M307 | implies | `spi_rd_byte_done -> sck_filt` | 24 | not expressible: the checker has no sck_filt, spi_rd_byte_done |
| M308 | implies | `spi_rd_byte_done -> sdio_oe` | 24 | not expressible: the checker has no sdio_oe, spi_rd_byte_done |
| M309 | implies | `sdio_oe -> (duty_count == 8'd49)` | 10800 | not expressible: the checker has no duty_count, sdio_oe |
| M310 | implies | `(trip_run == 6'd13) -> (duty_count == 8'd49)` | 64100 | not expressible: the checker has no duty_count, trip_run |
| M311 | implies | `(trip_run == 6'd13) -> (hiccup_base == 20'd250000)` | 64100 | not expressible: the checker has no hiccup_base, trip_run |
| M312 | implies | `(trip_run == 6'd13) -> (cycles_per_step == 7'd16)` | 64100 | not expressible: the checker has no cycles_per_step, trip_run |
| M313 | implies | `(trip_run == 6'd13) -> (clean_run_target == 19'd450000)` | 64100 | not expressible: the checker has no clean_run_target, trip_run |
| M314 | implies | `(trip_run == 6'd14) -> !Red_LED1` | 1363 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no trip_run |
| M315 | implies | `(trip_run == 6'd14) -> !OTP_sync_db` | 1363 | not expressible: the checker has no trip_run |
| M316 | implies | `(trip_run == 6'd14) -> (duty_count == 8'd49)` | 1363 | not expressible: the checker has no duty_count, trip_run |
| M317 | implies | `(trip_run == 6'd14) -> !spi_wr_en` | 1363 | not expressible: the checker has no spi_wr_en, trip_run |
| M318 | implies | `(trip_run == 6'd14) -> !spi_integrity_ok` | 1363 | not expressible: the checker has no spi_integrity_ok, trip_run |
| M319 | implies | `(trip_run == 6'd14) -> (hiccup_base == 20'd250000)` | 1363 | not expressible: the checker has no hiccup_base, trip_run |
| M320 | implies | `(trip_run == 6'd14) -> (cycles_per_step == 7'd16)` | 1363 | not expressible: the checker has no cycles_per_step, trip_run |
| M321 | implies | `(trip_run == 6'd14) -> (clean_run_target == 19'd450000)` | 1363 | not expressible: the checker has no clean_run_target, trip_run |
| M322 | implies | `(hiccup_base == 20'd50000) -> !spi_integrity_ok` | 5085542 | not expressible: the checker has no hiccup_base, spi_integrity_ok |
| M323 | implies | `(hiccup_base == 20'd50000) -> (trip_run == 6'd12)` | 5085542 | not expressible: the checker has no hiccup_base, trip_run |
| M324 | implies | `(hiccup_base == 20'd50000) -> (cycles_per_step == 7'd1)` | 5085542 | not expressible: the checker has no cycles_per_step, hiccup_base |
| M325 | implies | `(hiccup_base == 20'd50000) -> (clean_run_target == 19'd45000)` | 5085542 | not expressible: the checker has no clean_run_target, hiccup_base |
| M326 | implies | `(hiccup_base == 20'd250000) -> (cycles_per_step == 7'd16)` | 142873 | not expressible: the checker has no cycles_per_step, hiccup_base |
| M327 | implies | `(hiccup_base == 20'd250000) -> (clean_run_target == 19'd450000)` | 142873 | not expressible: the checker has no clean_run_target, hiccup_base |
| M328 | implies | `(cycles_per_step == 7'd1) -> !spi_integrity_ok` | 5085542 | not expressible: the checker has no cycles_per_step, spi_integrity_ok |
| M329 | implies | `(cycles_per_step == 7'd1) -> (trip_run == 6'd12)` | 5085542 | not expressible: the checker has no cycles_per_step, trip_run |
| M330 | implies | `(cycles_per_step == 7'd1) -> (hiccup_base == 20'd50000)` | 5085542 | not expressible: the checker has no cycles_per_step, hiccup_base |
| M331 | implies | `(cycles_per_step == 7'd1) -> (clean_run_target == 19'd45000)` | 5085542 | not expressible: the checker has no clean_run_target, cycles_per_step |
| M332 | implies | `(cycles_per_step == 7'd16) -> (hiccup_base == 20'd250000)` | 142873 | not expressible: the checker has no cycles_per_step, hiccup_base |
| M333 | implies | `(cycles_per_step == 7'd16) -> (clean_run_target == 19'd450000)` | 142873 | not expressible: the checker has no clean_run_target, cycles_per_step |
| M334 | implies | `(clean_run_target == 19'd45000) -> !spi_integrity_ok` | 5085542 | not expressible: the checker has no clean_run_target, spi_integrity_ok |
| M335 | implies | `(clean_run_target == 19'd45000) -> (trip_run == 6'd12)` | 5085542 | not expressible: the checker has no clean_run_target, trip_run |
| M336 | implies | `(clean_run_target == 19'd45000) -> (hiccup_base == 20'd50000)` | 5085542 | not expressible: the checker has no clean_run_target, hiccup_base |
| M337 | implies | `(clean_run_target == 19'd45000) -> (cycles_per_step == 7'd1)` | 5085542 | not expressible: the checker has no clean_run_target, cycles_per_step |
| M338 | implies | `(clean_run_target == 19'd450000) -> (hiccup_base == 20'd250000)` | 142873 | not expressible: the checker has no clean_run_target, hiccup_base |
| M339 | implies | `(clean_run_target == 19'd450000) -> (cycles_per_step == 7'd16)` | 142873 | not expressible: the checker has no clean_run_target, cycles_per_step |
| M340 | implies | `en_from_switch_sync_db_d -> en_from_switch_sync_db` | 2085494 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && out_of_reset && $past(en_from_switch_sync_db) |-> en_from_switch_sync_db` |
| M341 | implies | `!CS_n -> !hiccup_done` | 116921 | not expressible: the checker has no CS_n, hiccup_done |
| M342 | implies | `!CS_n -> !window_trip` | 116921 | not expressible: the checker has no CS_n, window_trip |
| M343 | implies | `!CS_n -> !en_switch_rise` | 116921 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no CS_n |
| M344 | implies | `!CS_n -> !spi_integrity_ok` | 116921 | not expressible: the checker has no CS_n, spi_integrity_ok |
| M345 | implies | `!Osc_in -> !window_trip` | 2873019 | not expressible: the checker has no Osc_in, window_trip |
| M346 | implies | `!PGOOD_comp -> run_active` | 7501 | not expressible: the checker has no PGOOD_comp |
| M347 | implies | `!PGOOD_comp -> (duty_count == 8'd49)` | 7501 | not expressible: the checker has no PGOOD_comp, duty_count |
| M348 | implies | `!PGOOD_comp -> (fault_time == 24'd0)` | 7501 | not expressible: the checker has no PGOOD_comp, fault_time |
| M349 | implies | `!PGOOD_comp -> (sup_state == 2'd2)` | 7501 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no PGOOD_comp |
| M350 | implies | `!PGOOD_comp -> (fault_reg == 5'd0)` | 7501 | not expressible: the checker has no PGOOD_comp, fault_reg |
| M351 | implies | `!PWM_out -> !window_trip` | 3956841 | not expressible: the checker has no window_trip |
| M352 | implies | `!Osc_sync -> !window_trip` | 2873025 | not expressible: the checker has no window_trip |
| M353 | implies | `!CP_sync -> !window_trip` | 5227671 | not expressible: the checker has no CP_sync, window_trip |
| M354 | implies | `!PGOOD_comp_sync -> !window_trip` | 7513 | not expressible: the checker has no PGOOD_comp_sync, window_trip |
| M355 | implies | `!PGOOD_comp_sync -> (fault_time == 24'd0)` | 7513 | not expressible: the checker has no PGOOD_comp_sync, fault_time |
| M356 | implies | `!PGOOD_comp_sync -> !en_switch_rise` | 7513 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no PGOOD_comp_sync |
| M357 | implies | `!PGOOD_comp_sync -> (fault_reg == 5'd0)` | 7513 | not expressible: the checker has no PGOOD_comp_sync, fault_reg |
| M358 | implies | `!PGOOD_comp_sync -> !spi_integrity_ok` | 7513 | not expressible: the checker has no PGOOD_comp_sync, spi_integrity_ok |
| M359 | implies | `!PGOOD_comp_sync -> (trip_run == 6'd12)` | 7513 (broken inside reset on 1 of 132 in-reset clocks) | not expressible: the checker has no PGOOD_comp_sync, trip_run |
| M360 | implies | `!cs_n_sync -> !hiccup_done` | 116921 | not expressible: the checker has no cs_n_sync, hiccup_done |
| M361 | implies | `!cs_n_sync -> !en_switch_rise` | 116921 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no cs_n_sync |
| M362 | implies | `!cs_n_sync -> !spi_integrity_ok` | 116921 | not expressible: the checker has no cs_n_sync, spi_integrity_ok |
| M363 | implies | `!en_from_switch_sync_db -> (sup_state == 2'd0)` | 3142918 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `!en_from_switch_sync_db |-> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd0)` |
| M364 | implies | `!cs_n_filt -> !hiccup_done` | 116921 | not expressible: the checker has no cs_n_filt, hiccup_done |
| M365 | implies | `!cs_n_filt -> !en_switch_rise` | 116921 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no cs_n_filt |
| M366 | implies | `!cs_n_filt -> !spi_integrity_ok` | 116921 | not expressible: the checker has no cs_n_filt, spi_integrity_ok |
| M367 | implies | `!run_active -> !window_trip` | 3274295 | not expressible: the checker has no window_trip |
| M368 | implies | `!en_from_switch_sync_db_d -> (fault_time == 24'd0)` | 3142921 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no fault_time |
| M369 | implies | `!en_from_switch_sync_db_d -> (sup_state == 2'd0)` | 3142921 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0), en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (sup_state defined on the value combinations the traces reached) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && out_of_reset && !$past(en_from_switch_sync_db) |-> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd0)` |
| M370 | implies | `!en_from_switch_sync_db_d -> (fault_reg == 5'd0)` | 3142921 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no fault_reg |
| M371 | mutex | `never CP_sync and SCK together` | 744 | not expressible: the checker has no CP_sync, SCK |
| M372 | mutex | `never OTP_sync and SCK together` | 12 | not expressible: the checker has no OTP_sync, SCK |
| M373 | mutex | `never SCK and cs_n_sync together` | 25600 | not expressible: the checker has no SCK, cs_n_sync |
| M374 | mutex | `never SCK and cs_n_filt together` | 25600 | not expressible: the checker has no SCK, cs_n_filt |
| M375 | mutex | `never SCK and ss_active together` | 25600 | not expressible: the checker has no SCK |
| M376 | mutex | `never SCK and hiccup_active together` | 25600 | not expressible: the checker has no SCK |
| M377 | mutex | `never SCK and spi_rd_first together` | 24 | not expressible: the checker has no SCK, spi_rd_first |
| M378 | mutex | `never CS_n and MISO together` | 2050 | not expressible: the checker has no CS_n |
| M379 | mutex | `never CS_n and sck_sync together` | 25600 | not expressible: the checker has no CS_n, sck_sync |
| M380 | mutex | `never CS_n and sck_filt together` | 25600 | not expressible: the checker has no CS_n, sck_filt |
| M381 | mutex | `never CS_n and spi_wr_en together` | 46 | not expressible: the checker has no CS_n, spi_wr_en |
| M382 | mutex | `never CS_n and spi_rd_first together` | 24 | not expressible: the checker has no CS_n, spi_rd_first |
| M383 | mutex | `never CS_n and spi_rd_byte_done together` | 24 | not expressible: the checker has no CS_n, spi_rd_byte_done |
| M384 | mutex | `never MISO and MOSI together` | 2050 | not expressible: the checker has no MOSI |
| M385 | mutex | `never CP_sync and MOSI together` | 744 | not expressible: the checker has no CP_sync, MOSI |
| M386 | mutex | `never MOSI and OTP_sync together` | 12 | not expressible: the checker has no MOSI, OTP_sync |
| M387 | mutex | `never MOSI and ss_active together` | 11650 | not expressible: the checker has no MOSI |
| M388 | mutex | `never MOSI and hiccup_active together` | 11650 | not expressible: the checker has no MOSI |
| M389 | mutex | `never MOSI and spi_rd_first together` | 24 | not expressible: the checker has no MOSI, spi_rd_first |
| M390 | mutex | `never MOSI and spi_rd_byte_done together` | 24 | not expressible: the checker has no MOSI, spi_rd_byte_done |
| M391 | mutex | `never MOSI and sdio_oe together` | 10800 | not expressible: the checker has no MOSI, sdio_oe |
| M392 | mutex | `never CP_trig and MISO together` | 732 | not expressible: the checker has no CP_trig |
| M393 | mutex | `never CP_trig and PWM_out together` | 732 | not expressible: the checker has no CP_trig |
| M394 | mutex | `never CP_trig and PGOOD together` | 732 | not expressible: the checker has no CP_trig |
| M395 | mutex | `never CP_trig and pgood_LED together` | 732 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no CP_trig |
| M396 | mutex | `never CP_trig and Red_LED1 together` | 732 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no CP_trig |
| M397 | mutex | `never CP_trig and OTP_sync together` | 12 | not expressible: the checker has no CP_trig, OTP_sync |
| M398 | mutex | `never CP_trig and sck_sync together` | 732 | not expressible: the checker has no CP_trig, sck_sync |
| M399 | mutex | `never CP_trig and mosi_sync together` | 732 | not expressible: the checker has no CP_trig, mosi_sync |
| M400 | mutex | `never CP_trig and OTP_sync_db together` | 732 | not expressible: the checker has no CP_trig |
| M401 | mutex | `never CP_trig and sck_filt together` | 732 | not expressible: the checker has no CP_trig, sck_filt |
| M402 | mutex | `never CP_trig and mosi_filt together` | 732 | not expressible: the checker has no CP_trig, mosi_filt |
| M403 | mutex | `never CP_trig and ss_active together` | 732 | not expressible: the checker has no CP_trig |
| M404 | mutex | `never CP_trig and hiccup_active together` | 732 | not expressible: the checker has no CP_trig |
| M405 | mutex | `never CP_trig and spi_wr_en together` | 46 | not expressible: the checker has no CP_trig, spi_wr_en |
| M406 | mutex | `never CP_trig and spi_rd_first together` | 24 | not expressible: the checker has no CP_trig, spi_rd_first |
| M407 | mutex | `never CP_trig and spi_rd_byte_done together` | 24 | not expressible: the checker has no CP_trig, spi_rd_byte_done |
| M408 | mutex | `never CP_trig and sdio_oe together` | 732 | not expressible: the checker has no CP_trig, sdio_oe |
| M409 | mutex | `never OTP_sync and en_from_switch together` | 12 | not expressible: the checker has no OTP_sync, en_from_switch |
| M410 | mutex | `never en_from_switch and spi_wr_en together` | 46 | not expressible: the checker has no en_from_switch, spi_wr_en |
| M411 | mutex | `never OTP_sync and PWM_out together` | 12 | not expressible: the checker has no OTP_sync |
| M412 | mutex | `never Green_LED and OTP_sync_db together` | 50028 (restated: Green_LED as $past(En)) | `$past(rst_n) |-> (!($past(En) && OTP_sync_db))` |
| M413 | mutex | `never Red_LED1 and en_from_switch_sync_db together` | 50027 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) |-> (!($past(latch_stat_sync_db) && en_from_switch_sync_db))` |
| M414 | mutex | `never Red_LED1 and SS_done together` | 50027 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no SS_done |
| M415 | mutex | `never Red_LED1 and en_from_switch_sync_db_d together` | 50027 (restated: Red_LED1 as $past(latch_stat_sync_db), en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && out_of_reset |-> (!($past(latch_stat_sync_db) && $past(en_from_switch_sync_db)))` |
| M416 | mutex | `never OTP_sync and Osc_sync together` | 12 | not expressible: the checker has no OTP_sync |
| M417 | mutex | `never OTP_sync and PGOOD_comp_sync together` | 12 | not expressible: the checker has no OTP_sync, PGOOD_comp_sync |
| M418 | mutex | `never OTP_sync_db and en_from_switch_sync_db together` | 50028 | `!(OTP_sync_db && en_from_switch_sync_db)` |
| M419 | mutex | `never OTP_sync_db and SS_done together` | 50028 | not expressible: the checker has no SS_done |
| M420 | mutex | `never OTP_sync_db and en_from_switch_sync_db_d together` | 50028 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && out_of_reset |-> (!(OTP_sync_db && $past(en_from_switch_sync_db)))` |
| M421 | next | `SCK |=> !cs_n_sync` | 25600 | not expressible: the checker has no SCK, cs_n_sync |
| M422 | next | `SCK |=> !cs_n_filt` | 25600 | not expressible: the checker has no SCK, cs_n_filt |
| M423 | next | `SCK |=> !spi_rd_first` | 25600 | not expressible: the checker has no SCK, spi_rd_first |
| M424 | next | `!SCK |=> !spi_wr_en` | 5202809 | not expressible: the checker has no SCK, spi_wr_en |
| M425 | next | `!SCK |=> !spi_rd_byte_done` | 5202809 | not expressible: the checker has no SCK, spi_rd_byte_done |
| M426 | next | `CS_n |=> !MISO` | 5111488 | not expressible: the checker has no CS_n |
| M427 | next | `CS_n |=> !sck_sync` | 5111488 | not expressible: the checker has no CS_n, sck_sync |
| M428 | next | `CS_n |=> !sck_filt` | 5111488 | not expressible: the checker has no CS_n, sck_filt |
| M429 | next | `!CS_n |=> !ss_active` | 116921 | not expressible: the checker has no CS_n |
| M430 | next | `!CS_n |=> !hiccup_active` | 116921 | not expressible: the checker has no CS_n |
| M431 | next | `!CS_n |=> !en_switch_rise` | 116921 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no CS_n |
| M432 | next | `!CS_n |=> !spi_integrity_ok` | 116921 | not expressible: the checker has no CS_n, spi_integrity_ok |
| M433 | next | `MOSI |=> !CP_sync` | 11650 | not expressible: the checker has no CP_sync, MOSI |
| M434 | next | `MOSI |=> !ss_active` | 11650 | not expressible: the checker has no MOSI |
| M435 | next | `MOSI |=> !hiccup_active` | 11650 | not expressible: the checker has no MOSI |
| M436 | next | `MOSI |=> !en_switch_rise` | 11650 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no MOSI |
| M437 | next | `MOSI |=> !spi_rd_first` | 11650 | not expressible: the checker has no MOSI, spi_rd_first |
| M438 | next | `MOSI |=> !sdio_oe` | 11650 | not expressible: the checker has no MOSI, sdio_oe |
| M439 | next | `MISO |=> !cs_n_sync` | 2050 | not expressible: the checker has no cs_n_sync |
| M440 | next | `MISO |=> !cs_n_filt` | 2050 | not expressible: the checker has no cs_n_filt |
| M441 | next | `MISO |=> sdio_oe` | 2050 | not expressible: the checker has no sdio_oe |
| M442 | next | `Osc_in |=> !hiccup_done` | 2355393 | not expressible: the checker has no Osc_in, hiccup_done |
| M443 | next | `Osc_in |=> !en_switch_rise` | 2355393 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no Osc_in |
| M444 | next | `!Osc_in |=> !window_trip` | 2873016 | not expressible: the checker has no Osc_in, window_trip |
| M445 | next | `CP_trig |=> !PGOOD` | 732 | not expressible: the checker has no CP_trig |
| M446 | next | `CP_trig |=> PGOOD_comp_sync` | 732 | not expressible: the checker has no CP_trig, PGOOD_comp_sync |
| M447 | next | `CP_trig |=> cs_n_sync` | 732 | not expressible: the checker has no CP_trig, cs_n_sync |
| M448 | next | `CP_trig |=> !mosi_sync` | 732 | not expressible: the checker has no CP_trig, mosi_sync |
| M449 | next | `CP_trig |=> cs_n_filt` | 732 | not expressible: the checker has no CP_trig, cs_n_filt |
| M450 | next | `CP_trig |=> !mosi_filt` | 732 | not expressible: the checker has no CP_trig, mosi_filt |
| M451 | next | `CP_trig |=> run_active` | 732 | not expressible: the checker has no CP_trig |
| M452 | next | `CP_trig |=> (duty_count == 8'd49)` | 732 | not expressible: the checker has no CP_trig, duty_count |
| M453 | next | `CP_trig |=> (fault_time == 24'd0)` | 732 | not expressible: the checker has no CP_trig, fault_time |
| M454 | next | `CP_trig |=> (sup_state == 2'd2)` | 732 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no CP_trig |
| M455 | next | `CP_trig |=> (fault_reg == 5'd0)` | 732 | not expressible: the checker has no CP_trig, fault_reg |
| M456 | next | `!CP_trig |=> !window_trip` | 5227677 | not expressible: the checker has no CP_trig, window_trip |
| M457 | next | `!PGOOD_comp |=> !CP_sync` | 7501 | not expressible: the checker has no CP_sync, PGOOD_comp |
| M458 | next | `!PGOOD_comp |=> run_active` | 7501 | not expressible: the checker has no PGOOD_comp |
| M459 | next | `!PGOOD_comp |=> (duty_count == 8'd49)` | 7501 | not expressible: the checker has no PGOOD_comp, duty_count |
| M460 | next | `!PGOOD_comp |=> (fault_time == 24'd0)` | 7501 | not expressible: the checker has no PGOOD_comp, fault_time |
| M461 | next | `!PGOOD_comp |=> (sup_state == 2'd2)` | 7501 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no PGOOD_comp |
| M462 | next | `!PGOOD_comp |=> (fault_reg == 5'd0)` | 7501 | not expressible: the checker has no PGOOD_comp, fault_reg |
| M463 | next | `!en_from_switch |=> !en_from_switch_sync` | 142909 | not expressible: the checker has no en_from_switch, en_from_switch_sync |
| M464 | next | `PWM_out |=> !hiccup_done` | 1271572 | not expressible: the checker has no hiccup_done |
| M465 | next | `PWM_out |=> !en_switch_rise` | 1271572 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | `out_of_reset && $past(out_of_reset) && $past(rst_n) && PWM_out |=> (!(out_of_reset) || (!$rose(en_from_switch_sync_db)))` |
| M466 | next | `PWM_out |=> !spi_integrity_ok` | 1271572 | not expressible: the checker has no spi_integrity_ok |
| M467 | next | `Green_LED |=> !hiccup_done` | 1985486 (restated: Green_LED as $past(En)) | not expressible: the checker has no hiccup_done |
| M468 | next | `!Green_LED |=> !SS_done` | 3242923 (restated: Green_LED as $past(En)) | not expressible: the checker has no SS_done |
| M469 | next | `pgood_LED |=> !CP_sync` | 308293 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no CP_sync |
| M470 | next | `pgood_LED |=> run_active` | 308293 (restated: pgood_LED as $past(switch_supply)) | `$past(rst_n) && $past(switch_supply) |=> run_active` |
| M471 | next | `pgood_LED |=> (duty_count == 8'd49)` | 308293 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no duty_count |
| M472 | next | `pgood_LED |=> (fault_time == 24'd0)` | 308293 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no fault_time |
| M473 | next | `pgood_LED |=> (sup_state == 2'd2)` | 308293 (restated: pgood_LED as $past(switch_supply), sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `$past(rst_n) && $past(switch_supply) |=> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd2)` |
| M474 | next | `pgood_LED |=> (fault_reg == 5'd0)` | 308293 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no fault_reg |
| M475 | next | `Red_LED1 |=> !CP_sync` | 50026 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no CP_sync |
| M476 | next | `Red_LED1 |=> PGOOD_comp_sync` | 50026 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no PGOOD_comp_sync |
| M477 | next | `Red_LED1 |=> !en_from_switch_sync_db` | 50026 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && $past(latch_stat_sync_db) |=> !en_from_switch_sync_db` |
| M478 | next | `!en_from_switch_sync |=> !en_from_switch_sync_db` | 142915 | not expressible: the checker has no en_from_switch_sync |
| M479 | next | `Osc_sync |=> !hiccup_done` | 2355387 | not expressible: the checker has no hiccup_done |
| M480 | next | `Osc_sync |=> !en_switch_rise` | 2355387 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | `out_of_reset && $past(out_of_reset) && $past(rst_n) && Osc_sync |=> (!(out_of_reset) || (!$rose(en_from_switch_sync_db)))` |
| M481 | next | `CP_sync |=> !PGOOD` | 744 | not expressible: the checker has no CP_sync |
| M482 | next | `CP_sync |=> !mosi_sync` | 744 | not expressible: the checker has no CP_sync, mosi_sync |
| M483 | next | `CP_sync |=> cs_n_filt` | 744 | not expressible: the checker has no CP_sync, cs_n_filt |
| M484 | next | `CP_sync |=> !mosi_filt` | 744 | not expressible: the checker has no CP_sync, mosi_filt |
| M485 | next | `CP_sync |=> !ss_active` | 744 | not expressible: the checker has no CP_sync |
| M486 | next | `CP_sync |=> !en_switch_rise` | 744 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no CP_sync |
| M487 | next | `CP_sync |=> !spi_integrity_ok` | 744 | not expressible: the checker has no CP_sync, spi_integrity_ok |
| M488 | next | `CP_sync |=> (trip_run == 6'd12)` | 744 | not expressible: the checker has no CP_sync, trip_run |
| M489 | next | `!CP_sync |=> !window_trip` | 5227665 | not expressible: the checker has no CP_sync, window_trip |
| M490 | next | `OTP_sync |=> (duty_count == 8'd0)` | 12 | not expressible: the checker has no OTP_sync, duty_count |
| M491 | next | `!PGOOD_comp_sync |=> !PGOOD` | 7513 | not expressible: the checker has no PGOOD_comp_sync |
| M492 | next | `!PGOOD_comp_sync |=> !ss_active` | 7513 | not expressible: the checker has no PGOOD_comp_sync |
| M493 | next | `!PGOOD_comp_sync |=> (fault_time == 24'd0)` | 7513 | not expressible: the checker has no PGOOD_comp_sync, fault_time |
| M494 | next | `!PGOOD_comp_sync |=> !en_switch_rise` | 7513 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no PGOOD_comp_sync |
| M495 | next | `!PGOOD_comp_sync |=> (fault_reg == 5'd0)` | 7513 | not expressible: the checker has no PGOOD_comp_sync, fault_reg |
| M496 | next | `!PGOOD_comp_sync |=> !spi_wr_en` | 7513 | not expressible: the checker has no PGOOD_comp_sync, spi_wr_en |
| M497 | next | `!PGOOD_comp_sync |=> !spi_integrity_ok` | 7513 | not expressible: the checker has no PGOOD_comp_sync, spi_integrity_ok |
| M498 | next | `!PGOOD_comp_sync |=> (trip_run == 6'd12)` | 7513 | not expressible: the checker has no PGOOD_comp_sync, trip_run |
| M499 | next | `sck_sync |=> !cs_n_sync` | 25600 | not expressible: the checker has no cs_n_sync, sck_sync |
| M500 | next | `sck_sync |=> !cs_n_filt` | 25600 | not expressible: the checker has no cs_n_filt, sck_sync |
| M501 | next | `sck_sync |=> !spi_rd_first` | 25600 | not expressible: the checker has no sck_sync, spi_rd_first |
| M502 | next | `!sck_sync |=> !spi_wr_en` | 5202809 | not expressible: the checker has no sck_sync, spi_wr_en |
| M503 | next | `!sck_sync |=> !spi_rd_byte_done` | 5202809 | not expressible: the checker has no sck_sync, spi_rd_byte_done |
| M504 | next | `cs_n_sync |=> !MISO` | 5111488 | not expressible: the checker has no cs_n_sync |
| M505 | next | `cs_n_sync |=> !sck_sync` | 5111488 | not expressible: the checker has no cs_n_sync, sck_sync |
| M506 | next | `cs_n_sync |=> !sck_filt` | 5111488 | not expressible: the checker has no cs_n_sync, sck_filt |
| M507 | next | `!cs_n_sync |=> !CP_sync` | 116921 | not expressible: the checker has no CP_sync, cs_n_sync |
| M508 | next | `!cs_n_sync |=> !ss_active` | 116921 | not expressible: the checker has no cs_n_sync |
| M509 | next | `!cs_n_sync |=> !hiccup_active` | 116921 | not expressible: the checker has no cs_n_sync |
| M510 | next | `!cs_n_sync |=> !en_switch_rise` | 116921 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no cs_n_sync |
| M511 | next | `!cs_n_sync |=> !spi_integrity_ok` | 116921 | not expressible: the checker has no cs_n_sync, spi_integrity_ok |
| M512 | next | `mosi_sync |=> !CP_sync` | 11650 | not expressible: the checker has no CP_sync, mosi_sync |
| M513 | next | `mosi_sync |=> !ss_active` | 11650 | not expressible: the checker has no mosi_sync |
| M514 | next | `mosi_sync |=> !hiccup_active` | 11650 | not expressible: the checker has no mosi_sync |
| M515 | next | `mosi_sync |=> !en_switch_rise` | 11650 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no mosi_sync |
| M516 | next | `mosi_sync |=> !spi_rd_first` | 11650 | not expressible: the checker has no mosi_sync, spi_rd_first |
| M517 | next | `mosi_sync |=> !sdio_oe` | 11650 | not expressible: the checker has no mosi_sync, sdio_oe |
| M518 | next | `!en_from_switch_sync_db |=> (sup_state == 2'd0)` | 3142915 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `$past(rst_n) && !en_from_switch_sync_db |=> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd0)` |
| M519 | next | `OTP_sync_db |=> Red_LED1` | 50027 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && OTP_sync_db |=> $past(latch_stat_sync_db)` |
| M520 | next | `!OTP_sync_db |=> !Red_LED1` | 5178382 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && !OTP_sync_db |=> !$past(latch_stat_sync_db)` |
| M521 | next | `sck_filt |=> !cs_n_sync` | 25600 | not expressible: the checker has no cs_n_sync, sck_filt |
| M522 | next | `sck_filt |=> !cs_n_filt` | 25600 | not expressible: the checker has no cs_n_filt, sck_filt |
| M523 | next | `sck_filt |=> !spi_rd_byte_done` | 25600 | not expressible: the checker has no sck_filt, spi_rd_byte_done |
| M524 | next | `!sck_filt |=> !spi_wr_en` | 5202809 | not expressible: the checker has no sck_filt, spi_wr_en |
| M525 | next | `!sck_filt |=> !spi_rd_first` | 5202809 | not expressible: the checker has no sck_filt, spi_rd_first |
| M526 | next | `cs_n_filt |=> !sck_sync` | 5111488 | not expressible: the checker has no cs_n_filt, sck_sync |
| M527 | next | `cs_n_filt |=> !sck_filt` | 5111488 | not expressible: the checker has no cs_n_filt, sck_filt |
| M528 | next | `cs_n_filt |=> !sdio_oe` | 5111488 | not expressible: the checker has no cs_n_filt, sdio_oe |
| M529 | next | `!cs_n_filt |=> !CP_sync` | 116921 | not expressible: the checker has no CP_sync, cs_n_filt |
| M530 | next | `!cs_n_filt |=> !ss_active` | 116921 | not expressible: the checker has no cs_n_filt |
| M531 | next | `!cs_n_filt |=> !hiccup_active` | 116921 | not expressible: the checker has no cs_n_filt |
| M532 | next | `!cs_n_filt |=> !en_switch_rise` | 116921 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no cs_n_filt |
| M533 | next | `!cs_n_filt |=> !spi_integrity_ok` | 116921 | not expressible: the checker has no cs_n_filt, spi_integrity_ok |
| M534 | next | `mosi_filt |=> !CP_sync` | 11650 | not expressible: the checker has no CP_sync, mosi_filt |
| M535 | next | `mosi_filt |=> !ss_active` | 11650 | not expressible: the checker has no mosi_filt |
| M536 | next | `mosi_filt |=> !hiccup_active` | 11650 | not expressible: the checker has no mosi_filt |
| M537 | next | `mosi_filt |=> !en_switch_rise` | 11650 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no mosi_filt |
| M538 | next | `mosi_filt |=> !spi_rd_first` | 11650 | not expressible: the checker has no mosi_filt, spi_rd_first |
| M539 | next | `mosi_filt |=> !sdio_oe` | 11650 | not expressible: the checker has no mosi_filt, sdio_oe |
| M540 | next | `ss_active |=> En` | 31372 | `$past(rst_n) && ss_active |=> En` |
| M541 | next | `ss_active |=> !CP_sync` | 31372 | not expressible: the checker has no CP_sync |
| M542 | next | `ss_active |=> PGOOD_comp_sync` | 31372 | not expressible: the checker has no PGOOD_comp_sync |
| M543 | next | `ss_active |=> cs_n_sync` | 31372 | not expressible: the checker has no cs_n_sync |
| M544 | next | `ss_active |=> !mosi_sync` | 31372 | not expressible: the checker has no mosi_sync |
| M545 | next | `ss_active |=> cs_n_filt` | 31372 | not expressible: the checker has no cs_n_filt |
| M546 | next | `ss_active |=> !mosi_filt` | 31372 | not expressible: the checker has no mosi_filt |
| M547 | next | `ss_active |=> (duty_count == 8'd49)` | 31372 | not expressible: the checker has no duty_count |
| M548 | next | `run_active |=> SS_done` | 1954117 | not expressible: the checker has no SS_done |
| M549 | next | `!run_active |=> !PGOOD` | 3274292 | `$past(rst_n) && !run_active |=> !PGOOD` |
| M550 | next | `hiccup_active |=> cs_n_sync` | 100002 | not expressible: the checker has no cs_n_sync |
| M551 | next | `hiccup_active |=> !mosi_sync` | 100002 | not expressible: the checker has no mosi_sync |
| M552 | next | `hiccup_active |=> cs_n_filt` | 100002 | not expressible: the checker has no cs_n_filt |
| M553 | next | `hiccup_active |=> !mosi_filt` | 100002 | not expressible: the checker has no mosi_filt |
| M554 | next | `!hiccup_active |=> !hiccup_done` | 5128407 | not expressible: the checker has no hiccup_done |
| M555 | next | `SS_done |=> !ss_active` | 1954122 | not expressible: the checker has no SS_done |
| M556 | next | `!SS_done |=> !run_active` | 3274287 | not expressible: the checker has no SS_done |
| M557 | next | `(strike_level == 2'd0) |=> !hiccup_done` | 5022124 | not expressible: the checker has no hiccup_done, strike_level |
| M558 | next | `(duty_count == 8'd0) |=> OTP_sync_db` | 414 | not expressible: the checker has no duty_count |
| M559 | next | `(duty_count == 8'd0) |=> !spi_wr_en` | 414 | not expressible: the checker has no duty_count, spi_wr_en |
| M560 | next | `(duty_count == 8'd0) |=> !spi_rd_first` | 414 | not expressible: the checker has no duty_count, spi_rd_first |
| M561 | next | `(duty_count == 8'd0) |=> !spi_integrity_ok` | 414 | not expressible: the checker has no duty_count, spi_integrity_ok |
| M562 | next | `(duty_count == 8'd0) |=> !sdio_oe` | 414 | not expressible: the checker has no duty_count, sdio_oe |
| M563 | next | `(duty_count == 8'd0) |=> (trip_run == 6'd12)` | 414 | not expressible: the checker has no duty_count, trip_run |
| M564 | next | `(duty_count == 8'd0) |=> (hiccup_base == 20'd250000)` | 414 | not expressible: the checker has no duty_count, hiccup_base |
| M565 | next | `(duty_count == 8'd0) |=> (cycles_per_step == 7'd16)` | 414 | not expressible: the checker has no cycles_per_step, duty_count |
| M566 | next | `(duty_count == 8'd0) |=> (clean_run_target == 19'd450000)` | 414 | not expressible: the checker has no clean_run_target, duty_count |
| M567 | next | `(duty_count == 8'd42) |=> !cs_n_sync` | 111 | not expressible: the checker has no cs_n_sync, duty_count |
| M568 | next | `(duty_count == 8'd42) |=> OTP_sync_db` | 111 | not expressible: the checker has no duty_count |
| M569 | next | `(duty_count == 8'd42) |=> !cs_n_filt` | 111 | not expressible: the checker has no cs_n_filt, duty_count |
| M570 | next | `(duty_count == 8'd42) |=> !spi_wr_en` | 111 | not expressible: the checker has no duty_count, spi_wr_en |
| M571 | next | `(duty_count == 8'd42) |=> !spi_rd_first` | 111 | not expressible: the checker has no duty_count, spi_rd_first |
| M572 | next | `(duty_count == 8'd42) |=> !sdio_oe` | 111 | not expressible: the checker has no duty_count, sdio_oe |
| M573 | next | `(duty_count == 8'd42) |=> (trip_run == 6'd12)` | 111 | not expressible: the checker has no duty_count, trip_run |
| M574 | next | `(duty_count == 8'd42) |=> (hiccup_base == 20'd250000)` | 111 | not expressible: the checker has no duty_count, hiccup_base |
| M575 | next | `(duty_count == 8'd42) |=> (cycles_per_step == 7'd16)` | 111 | not expressible: the checker has no cycles_per_step, duty_count |
| M576 | next | `(duty_count == 8'd42) |=> (clean_run_target == 19'd450000)` | 111 | not expressible: the checker has no clean_run_target, duty_count |
| M577 | next | `(duty_count == 8'd46) |=> !PGOOD` | 111 | not expressible: the checker has no duty_count |
| M578 | next | `(duty_count == 8'd46) |=> !CP_sync` | 111 | not expressible: the checker has no CP_sync, duty_count |
| M579 | next | `(duty_count == 8'd46) |=> PGOOD_comp_sync` | 111 | not expressible: the checker has no PGOOD_comp_sync, duty_count |
| M580 | next | `(duty_count == 8'd46) |=> cs_n_sync` | 111 | not expressible: the checker has no cs_n_sync, duty_count |
| M581 | next | `(duty_count == 8'd46) |=> !mosi_sync` | 111 | not expressible: the checker has no duty_count, mosi_sync |
| M582 | next | `(duty_count == 8'd46) |=> cs_n_filt` | 111 | not expressible: the checker has no cs_n_filt, duty_count |
| M583 | next | `(duty_count == 8'd46) |=> !mosi_filt` | 111 | not expressible: the checker has no duty_count, mosi_filt |
| M584 | next | `(duty_count == 8'd46) |=> run_active` | 111 | not expressible: the checker has no duty_count |
| M585 | next | `(duty_count == 8'd46) |=> (fault_time == 24'd0)` | 111 | not expressible: the checker has no duty_count, fault_time |
| M586 | next | `(duty_count == 8'd46) |=> (sup_state == 2'd2)` | 111 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M587 | next | `(duty_count == 8'd46) |=> (fault_reg == 5'd0)` | 111 | not expressible: the checker has no duty_count, fault_reg |
| M588 | next | `(duty_count == 8'd86) |=> !PGOOD` | 74 | not expressible: the checker has no duty_count |
| M589 | next | `(duty_count == 8'd86) |=> !CP_sync` | 74 | not expressible: the checker has no CP_sync, duty_count |
| M590 | next | `(duty_count == 8'd86) |=> PGOOD_comp_sync` | 74 | not expressible: the checker has no PGOOD_comp_sync, duty_count |
| M591 | next | `(duty_count == 8'd86) |=> cs_n_sync` | 74 | not expressible: the checker has no cs_n_sync, duty_count |
| M592 | next | `(duty_count == 8'd86) |=> !mosi_sync` | 74 | not expressible: the checker has no duty_count, mosi_sync |
| M593 | next | `(duty_count == 8'd86) |=> cs_n_filt` | 74 | not expressible: the checker has no cs_n_filt, duty_count |
| M594 | next | `(duty_count == 8'd86) |=> !mosi_filt` | 74 | not expressible: the checker has no duty_count, mosi_filt |
| M595 | next | `(duty_count == 8'd86) |=> run_active` | 74 | not expressible: the checker has no duty_count |
| M596 | next | `(duty_count == 8'd86) |=> (fault_time == 24'd0)` | 74 | not expressible: the checker has no duty_count, fault_time |
| M597 | next | `(duty_count == 8'd86) |=> (sup_state == 2'd2)` | 74 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M598 | next | `(duty_count == 8'd86) |=> (fault_reg == 5'd0)` | 74 | not expressible: the checker has no duty_count, fault_reg |
| M599 | next | `(duty_count == 8'd99) |=> !PGOOD` | 320 | not expressible: the checker has no duty_count |
| M600 | next | `(duty_count == 8'd99) |=> !CP_sync` | 320 | not expressible: the checker has no CP_sync, duty_count |
| M601 | next | `(duty_count == 8'd99) |=> PGOOD_comp_sync` | 320 | not expressible: the checker has no PGOOD_comp_sync, duty_count |
| M602 | next | `(duty_count == 8'd99) |=> cs_n_sync` | 320 | not expressible: the checker has no cs_n_sync, duty_count |
| M603 | next | `(duty_count == 8'd99) |=> !mosi_sync` | 320 | not expressible: the checker has no duty_count, mosi_sync |
| M604 | next | `(duty_count == 8'd99) |=> cs_n_filt` | 320 | not expressible: the checker has no cs_n_filt, duty_count |
| M605 | next | `(duty_count == 8'd99) |=> !mosi_filt` | 320 | not expressible: the checker has no duty_count, mosi_filt |
| M606 | next | `(duty_count == 8'd99) |=> run_active` | 320 | not expressible: the checker has no duty_count |
| M607 | next | `(duty_count == 8'd99) |=> (fault_time == 24'd0)` | 320 | not expressible: the checker has no duty_count, fault_time |
| M608 | next | `(duty_count == 8'd99) |=> (sup_state == 2'd2)` | 320 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M609 | next | `(duty_count == 8'd99) |=> (fault_reg == 5'd0)` | 320 | not expressible: the checker has no duty_count, fault_reg |
| M610 | next | `(fault_time == 24'd0) |=> (strike_level == 2'd0)` | 5022123 | not expressible: the checker has no fault_time, strike_level |
| M611 | next | `(fault_time == 24'd22) |=> (strike_level == 2'd1)` | 206286 | not expressible: the checker has no fault_time, strike_level |
| M612 | next | `(sup_state == 2'd0) |=> (fault_time == 24'd0)` | 3142918 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no fault_time |
| M613 | next | `(sup_state == 2'd0) |=> (fault_reg == 5'd0)` | 3142918 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no fault_reg |
| M614 | next | `(sup_state == 2'd1) |=> En` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | `$past(rst_n) && (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd1) |=> En` |
| M615 | next | `(sup_state == 2'd1) |=> !CP_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no CP_sync |
| M616 | next | `(sup_state == 2'd1) |=> PGOOD_comp_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no PGOOD_comp_sync |
| M617 | next | `(sup_state == 2'd1) |=> cs_n_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_sync |
| M618 | next | `(sup_state == 2'd1) |=> !mosi_sync` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_sync |
| M619 | next | `(sup_state == 2'd1) |=> cs_n_filt` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_filt |
| M620 | next | `(sup_state == 2'd1) |=> !mosi_filt` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_filt |
| M621 | next | `(sup_state == 2'd1) |=> (duty_count == 8'd49)` | 31372 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no duty_count |
| M622 | next | `(sup_state == 2'd2) |=> SS_done` | 1954117 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no SS_done |
| M623 | next | `(sup_state == 2'd3) |=> cs_n_sync` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_sync |
| M624 | next | `(sup_state == 2'd3) |=> !mosi_sync` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_sync |
| M625 | next | `(sup_state == 2'd3) |=> cs_n_filt` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no cs_n_filt |
| M626 | next | `(sup_state == 2'd3) |=> !mosi_filt` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no mosi_filt |
| M627 | next | `(fault_reg == 5'd0) |=> (strike_level == 2'd0)` | 5022123 | not expressible: the checker has no fault_reg, strike_level |
| M628 | next | `(fault_reg == 5'd1) |=> (strike_level == 2'd1)` | 206286 | not expressible: the checker has no fault_reg, strike_level |
| M629 | next | `spi_wr_en |=> PGOOD_comp_sync` | 46 | not expressible: the checker has no PGOOD_comp_sync, spi_wr_en |
| M630 | next | `spi_wr_en |=> sck_sync` | 46 | not expressible: the checker has no sck_sync, spi_wr_en |
| M631 | next | `spi_wr_en |=> sck_filt` | 46 | not expressible: the checker has no sck_filt, spi_wr_en |
| M632 | next | `spi_wr_en |=> (duty_count == 8'd49)` | 46 | not expressible: the checker has no duty_count, spi_wr_en |
| M633 | next | `spi_wr_en |=> !sdio_oe` | 46 | not expressible: the checker has no sdio_oe, spi_wr_en |
| M634 | next | `spi_wr_en |=> (hiccup_base == 20'd250000)` | 46 | not expressible: the checker has no hiccup_base, spi_wr_en |
| M635 | next | `spi_wr_en |=> (cycles_per_step == 7'd16)` | 46 | not expressible: the checker has no cycles_per_step, spi_wr_en |
| M636 | next | `spi_wr_en |=> (clean_run_target == 19'd450000)` | 46 | not expressible: the checker has no clean_run_target, spi_wr_en |
| M637 | next | `spi_rd_first |=> !sck_sync` | 24 | not expressible: the checker has no sck_sync, spi_rd_first |
| M638 | next | `spi_rd_first |=> !cs_n_sync` | 24 | not expressible: the checker has no cs_n_sync, spi_rd_first |
| M639 | next | `spi_rd_first |=> !mosi_sync` | 24 | not expressible: the checker has no mosi_sync, spi_rd_first |
| M640 | next | `spi_rd_first |=> !sck_filt` | 24 | not expressible: the checker has no sck_filt, spi_rd_first |
| M641 | next | `spi_rd_first |=> !cs_n_filt` | 24 | not expressible: the checker has no cs_n_filt, spi_rd_first |
| M642 | next | `spi_rd_first |=> !mosi_filt` | 24 | not expressible: the checker has no mosi_filt, spi_rd_first |
| M643 | next | `spi_rd_first |=> (duty_count == 8'd49)` | 24 | not expressible: the checker has no duty_count, spi_rd_first |
| M644 | next | `spi_rd_first |=> !sdio_oe` | 24 | not expressible: the checker has no sdio_oe, spi_rd_first |
| M645 | next | `spi_rd_byte_done |=> sck_sync` | 24 | not expressible: the checker has no sck_sync, spi_rd_byte_done |
| M646 | next | `spi_rd_byte_done |=> sck_filt` | 24 | not expressible: the checker has no sck_filt, spi_rd_byte_done |
| M647 | next | `spi_rd_byte_done |=> sdio_oe` | 24 | not expressible: the checker has no sdio_oe, spi_rd_byte_done |
| M648 | next | `sdio_oe |=> !CP_sync` | 10800 | not expressible: the checker has no CP_sync, sdio_oe |
| M649 | next | `sdio_oe |=> !mosi_sync` | 10800 | not expressible: the checker has no mosi_sync, sdio_oe |
| M650 | next | `sdio_oe |=> !mosi_filt` | 10800 | not expressible: the checker has no mosi_filt, sdio_oe |
| M651 | next | `sdio_oe |=> !ss_active` | 10800 | not expressible: the checker has no sdio_oe |
| M652 | next | `sdio_oe |=> !hiccup_active` | 10800 | not expressible: the checker has no sdio_oe |
| M653 | next | `sdio_oe |=> (duty_count == 8'd49)` | 10800 | not expressible: the checker has no duty_count, sdio_oe |
| M654 | next | `sdio_oe |=> !en_switch_rise` | 10800 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible: the checker has no sdio_oe |
| M655 | next | `sdio_oe |=> !spi_wr_en` | 10800 | not expressible: the checker has no sdio_oe, spi_wr_en |
| M656 | next | `sdio_oe |=> !spi_rd_first` | 10800 | not expressible: the checker has no sdio_oe, spi_rd_first |
| M657 | next | `sdio_oe |=> !spi_integrity_ok` | 10800 | not expressible: the checker has no sdio_oe, spi_integrity_ok |
| M658 | next | `!sdio_oe |=> !MISO` | 5217609 | not expressible: the checker has no sdio_oe |
| M659 | next | `!sdio_oe |=> !spi_rd_byte_done` | 5217609 | not expressible: the checker has no sdio_oe, spi_rd_byte_done |
| M660 | next | `(trip_run == 6'd13) |=> !CP_sync` | 64100 | not expressible: the checker has no CP_sync, trip_run |
| M661 | next | `(trip_run == 6'd13) |=> PGOOD_comp_sync` | 64100 | not expressible: the checker has no PGOOD_comp_sync, trip_run |
| M662 | next | `(trip_run == 6'd13) |=> (duty_count == 8'd49)` | 64100 | not expressible: the checker has no duty_count, trip_run |
| M663 | next | `(trip_run == 6'd13) |=> (hiccup_base == 20'd250000)` | 64100 | not expressible: the checker has no hiccup_base, trip_run |
| M664 | next | `(trip_run == 6'd13) |=> (cycles_per_step == 7'd16)` | 64100 | not expressible: the checker has no cycles_per_step, trip_run |
| M665 | next | `(trip_run == 6'd13) |=> (clean_run_target == 19'd450000)` | 64100 | not expressible: the checker has no clean_run_target, trip_run |
| M666 | next | `(trip_run == 6'd14) |=> !CP_sync` | 1362 | not expressible: the checker has no CP_sync, trip_run |
| M667 | next | `(trip_run == 6'd14) |=> PGOOD_comp_sync` | 1362 | not expressible: the checker has no PGOOD_comp_sync, trip_run |
| M668 | next | `(trip_run == 6'd14) |=> (duty_count == 8'd49)` | 1362 | not expressible: the checker has no duty_count, trip_run |
| M669 | next | `(trip_run == 6'd14) |=> !spi_wr_en` | 1362 | not expressible: the checker has no spi_wr_en, trip_run |
| M670 | next | `(trip_run == 6'd14) |=> !spi_integrity_ok` | 1362 | not expressible: the checker has no spi_integrity_ok, trip_run |
| M671 | next | `(trip_run == 6'd14) |=> (hiccup_base == 20'd250000)` | 1362 | not expressible: the checker has no hiccup_base, trip_run |
| M672 | next | `(trip_run == 6'd14) |=> (cycles_per_step == 7'd16)` | 1362 | not expressible: the checker has no cycles_per_step, trip_run |
| M673 | next | `(trip_run == 6'd14) |=> (clean_run_target == 19'd450000)` | 1362 | not expressible: the checker has no clean_run_target, trip_run |
| M674 | next | `!en_from_switch_sync_db_d |=> (fault_time == 24'd0)` | 3142918 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no fault_time |
| M675 | next | `!en_from_switch_sync_db_d |=> (fault_reg == 5'd0)` | 3142918 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no fault_reg |
| M676 | bounded_response | `sck_sync |-> ##[1:8] sck_filt` | 25600 (delay 8; open 0) | not expressible: the checker has no sck_filt, sck_sync |
| M677 | bounded_response | `!cs_n_sync |-> ##[1:8] !cs_n_filt` | 116921 (delay 8; open 0) | not expressible: the checker has no cs_n_filt, cs_n_sync |
| M678 | bounded_response | `mosi_sync |-> ##[1:8] mosi_filt` | 11650 (delay 8; open 0) | not expressible: the checker has no mosi_filt, mosi_sync |
| M679 | eventually | `MISO is followed by sck_filt within the run (longest wait 60076)` | 2048 (delay 60076; open 0) | not expressible as drafted: the longest wait (60076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M680 | eventually | `MISO is followed by spi_rd_byte_done within the run (longest wait 64100)` | 2024 (delay 64100; open 0) | not expressible as drafted: the longest wait (64100 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M681 | eventually | `MISO is followed by (trip_run == 6'd14) within the run (longest wait 63076)` | 300 (delay 63076; open 0) | not expressible as drafted: the longest wait (63076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M682 | eventually | `PWM_out is followed by (trip_run == 6'd14) within the run (longest wait 71897)` | 8580 (delay 71897; open 0) | not expressible as drafted: the longest wait (71897 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M683 | eventually | `En is followed by MISO within the run (longest wait 502251)` | 1981825 (delay 502251; open 0) | not expressible as drafted: the longest wait (502251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M684 | eventually | `En is followed by PGOOD within the run (longest wait 457374)` | 1672152 (delay 457374; open 0) | not expressible as drafted: the longest wait (457374 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M685 | eventually | `En is followed by pgood_LED within the run (longest wait 457375)` | 1672152 (delay 457375; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (457375 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M686 | eventually | `En is followed by sck_filt within the run (longest wait 500076)` | 1984422 (delay 500076; open 0) | not expressible as drafted: the longest wait (500076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M687 | eventually | `En is followed by mosi_filt within the run (longest wait 500901)` | 1981872 (delay 500901; open 0) | not expressible as drafted: the longest wait (500901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M688 | eventually | `En is followed by ss_active within the run (longest wait 195968)` | 127334 (delay 195968; open 0) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M689 | eventually | `En is followed by hiccup_active within the run (longest wait 103810)` | 103810 (delay 103810; open 0) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M690 | eventually | `En is followed by hiccup_done within the run (longest wait 203811)` | 103810 (delay 203811; open 0) | not expressible as drafted: the longest wait (203811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M691 | eventually | `En is followed by window_trip within the run (longest wait 103809)` | 103809 (delay 103809; open 0) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M692 | eventually | `En is followed by (strike_level == 2'd1) within the run (longest wait 103811)` | 210094 (delay 103811; open 0) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M693 | eventually | `En is followed by (fault_time == 24'd22) within the run (longest wait 103810)` | 210094 (delay 103810; open 0) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M694 | eventually | `En is followed by (sup_state == 2'd1) within the run (longest wait 195968)` | 127334 (delay 195968; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M695 | eventually | `En is followed by (sup_state == 2'd3) within the run (longest wait 103810)` | 103810 (delay 103810; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M696 | eventually | `En is followed by (fault_reg == 5'd1) within the run (longest wait 103810)` | 210094 (delay 103810; open 0) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M697 | eventually | `En is followed by spi_rd_first within the run (longest wait 501250)` | 1983075 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M698 | eventually | `En is followed by spi_rd_byte_done within the run (longest wait 501250)` | 1984350 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M699 | eventually | `En is followed by sdio_oe within the run (longest wait 500801)` | 1984500 (delay 500801; open 0) | not expressible as drafted: the longest wait (500801 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M700 | eventually | `PGOOD is followed by MISO within the run (longest wait 401807)` | 306855 (delay 401807; open 0) | not expressible as drafted: the longest wait (401807 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M701 | eventually | `PGOOD is followed by sck_filt within the run (longest wait 399632)` | 308154 (delay 399632; open 0) | not expressible as drafted: the longest wait (399632 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M702 | eventually | `PGOOD is followed by mosi_filt within the run (longest wait 400457)` | 307304 (delay 400457; open 0) | not expressible as drafted: the longest wait (400457 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M703 | eventually | `PGOOD is followed by spi_rd_first within the run (longest wait 400806)` | 307705 (delay 400806; open 0) | not expressible as drafted: the longest wait (400806 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M704 | eventually | `PGOOD is followed by spi_rd_byte_done within the run (longest wait 400806)` | 308130 (delay 400806; open 0) | not expressible as drafted: the longest wait (400806 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M705 | eventually | `PGOOD is followed by sdio_oe within the run (longest wait 400357)` | 308180 (delay 400357; open 0) | not expressible as drafted: the longest wait (400357 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M706 | eventually | `Green_LED is followed by MISO within the run (longest wait 502251)` | 1981822 (delay 502251; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (502251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M707 | eventually | `Green_LED is followed by PGOOD within the run (longest wait 457373)` | 1672151 (delay 457373; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (457373 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M708 | eventually | `Green_LED is followed by pgood_LED within the run (longest wait 457374)` | 1672151 (delay 457374; open 0; restated: Green_LED as $past(En), pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (457374 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M709 | eventually | `Green_LED is followed by sck_filt within the run (longest wait 500076)` | 1984419 (delay 500076; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (500076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M710 | eventually | `Green_LED is followed by mosi_filt within the run (longest wait 500901)` | 1981869 (delay 500901; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (500901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M711 | eventually | `Green_LED is followed by ss_active within the run (longest wait 195968)` | 127331 (delay 195968; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M712 | eventually | `Green_LED is followed by hiccup_active within the run (longest wait 103809)` | 103810 (delay 103809; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M713 | eventually | `Green_LED is followed by hiccup_done within the run (longest wait 203810)` | 103810 (delay 203810; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (203810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M714 | eventually | `Green_LED is followed by window_trip within the run (longest wait 103808)` | 103808 (delay 103808; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (103808 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M715 | eventually | `Green_LED is followed by (strike_level == 2'd1) within the run (longest wait 103810)` | 210093 (delay 103810; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M716 | eventually | `Green_LED is followed by (fault_time == 24'd22) within the run (longest wait 103809)` | 210093 (delay 103809; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M717 | eventually | `Green_LED is followed by (sup_state == 2'd1) within the run (longest wait 195968)` | 127331 (delay 195968; open 0; restated: Green_LED as $past(En), sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M718 | eventually | `Green_LED is followed by (sup_state == 2'd3) within the run (longest wait 103809)` | 103810 (delay 103809; open 0; restated: Green_LED as $past(En), sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M719 | eventually | `Green_LED is followed by (fault_reg == 5'd1) within the run (longest wait 103809)` | 210093 (delay 103809; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M720 | eventually | `Green_LED is followed by spi_rd_first within the run (longest wait 501250)` | 1983072 (delay 501250; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M721 | eventually | `Green_LED is followed by spi_rd_byte_done within the run (longest wait 501250)` | 1984347 (delay 501250; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M722 | eventually | `Green_LED is followed by sdio_oe within the run (longest wait 500801)` | 1984497 (delay 500801; open 0; restated: Green_LED as $past(En)) | not expressible as drafted: the longest wait (500801 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M723 | eventually | `pgood_LED is followed by MISO within the run (longest wait 401807)` | 306854 (delay 401807; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (401807 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M724 | eventually | `pgood_LED is followed by sck_filt within the run (longest wait 399632)` | 308153 (delay 399632; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (399632 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M725 | eventually | `pgood_LED is followed by mosi_filt within the run (longest wait 400457)` | 307303 (delay 400457; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (400457 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M726 | eventually | `pgood_LED is followed by spi_rd_first within the run (longest wait 400806)` | 307704 (delay 400806; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (400806 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M727 | eventually | `pgood_LED is followed by spi_rd_byte_done within the run (longest wait 400806)` | 308129 (delay 400806; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (400806 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M728 | eventually | `pgood_LED is followed by sdio_oe within the run (longest wait 400357)` | 308179 (delay 400357; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (400357 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M729 | eventually | `Red_LED1 is followed by MISO within the run (longest wait 1106559)` | 50010 (delay 1106559; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (1106559 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M730 | eventually | `Red_LED1 is followed by sck_filt within the run (longest wait 1100076)` | 50010 (delay 1100076; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (1100076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M731 | eventually | `Red_LED1 is followed by mosi_filt within the run (longest wait 1100101)` | 50010 (delay 1100101; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (1100101 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M732 | eventually | `Red_LED1 is followed by spi_wr_en within the run (longest wait 62500)` | 26754 (delay 62500; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (62500 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M733 | eventually | `Red_LED1 is followed by spi_rd_first within the run (longest wait 1106408)` | 50010 (delay 1106408; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (1106408 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M734 | eventually | `Red_LED1 is followed by spi_rd_byte_done within the run (longest wait 1106833)` | 50010 (delay 1106833; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (1106833 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M735 | eventually | `Red_LED1 is followed by spi_integrity_ok within the run (longest wait 64100)` | 26904 (delay 64100; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (64100 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M736 | eventually | `Red_LED1 is followed by sdio_oe within the run (longest wait 1106434)` | 50010 (delay 1106434; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (1106434 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M737 | eventually | `Red_LED1 is followed by (trip_run == 6'd13) within the run (longest wait 7835)` | 10002 (delay 7835; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (7835 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M738 | eventually | `Red_LED1 is followed by (trip_run == 6'd14) within the run (longest wait 71935)` | 10002 (delay 71935; open 0; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible as drafted: the longest wait (71935 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M739 | eventually | `CP_sync is followed by sck_filt within the run (longest wait 205003)` | 742 (delay 205003; open 0) | not expressible as drafted: the longest wait (205003 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M740 | eventually | `CP_sync is followed by mosi_filt within the run (longest wait 204978)` | 742 (delay 204978; open 0) | not expressible as drafted: the longest wait (204978 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M741 | eventually | `sck_sync is followed by sdio_oe within the run (longest wait 1106409)` | 25600 (delay 1106409; open 0) | not expressible as drafted: the longest wait (1106409 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M742 | eventually | `sck_sync is followed by (trip_run == 6'd14) within the run (longest wait 66910)` | 4000 (delay 66910; open 0) | not expressible as drafted: the longest wait (66910 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M743 | eventually | `mosi_sync is followed by MISO within the run (longest wait 1106509)` | 11200 (delay 1106509; open 0) | not expressible as drafted: the longest wait (1106509 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M744 | eventually | `mosi_sync is followed by sck_filt within the run (longest wait 76)` | 11650 (delay 76; open 0) | not expressible as drafted: the longest wait (76 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M745 | eventually | `mosi_sync is followed by spi_rd_first within the run (longest wait 1106358)` | 11650 (delay 1106358; open 0) | not expressible as drafted: the longest wait (1106358 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M746 | eventually | `mosi_sync is followed by spi_rd_byte_done within the run (longest wait 1106783)` | 11650 (delay 1106783; open 0) | not expressible as drafted: the longest wait (1106783 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M747 | eventually | `mosi_sync is followed by sdio_oe within the run (longest wait 1106384)` | 11650 (delay 1106384; open 0) | not expressible as drafted: the longest wait (1106384 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M748 | eventually | `mosi_sync is followed by (trip_run == 6'd14) within the run (longest wait 66885)` | 2900 (delay 66885; open 0) | not expressible as drafted: the longest wait (66885 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M749 | eventually | `en_from_switch_sync_db is followed by MISO within the run (longest wait 502251)` | 2081830 (delay 502251; open 0) | not expressible as drafted: the longest wait (502251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M750 | eventually | `en_from_switch_sync_db is followed by PGOOD within the run (longest wait 457375)` | 1672153 (delay 457375; open 0) | not expressible as drafted: the longest wait (457375 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M751 | eventually | `en_from_switch_sync_db is followed by pgood_LED within the run (longest wait 457376)` | 1672153 (delay 457376; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (457376 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M752 | eventually | `en_from_switch_sync_db is followed by sck_filt within the run (longest wait 500076)` | 2084427 (delay 500076; open 0) | not expressible as drafted: the longest wait (500076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M753 | eventually | `en_from_switch_sync_db is followed by mosi_filt within the run (longest wait 500901)` | 2081877 (delay 500901; open 0) | not expressible as drafted: the longest wait (500901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M754 | eventually | `en_from_switch_sync_db is followed by ss_active within the run (longest wait 195968)` | 227339 (delay 195968; open 0) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M755 | eventually | `en_from_switch_sync_db is followed by hiccup_active within the run (longest wait 103811)` | 203812 (delay 103811; open 0) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M756 | eventually | `en_from_switch_sync_db is followed by hiccup_done within the run (longest wait 203812)` | 203813 (delay 203812; open 0) | not expressible as drafted: the longest wait (203812 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M757 | eventually | `en_from_switch_sync_db is followed by window_trip within the run (longest wait 103810)` | 103810 (delay 103810; open 0) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M758 | eventually | `en_from_switch_sync_db is followed by (strike_level == 2'd1) within the run (longest wait 103812)` | 310097 (delay 103812; open 0) | not expressible as drafted: the longest wait (103812 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M759 | eventually | `en_from_switch_sync_db is followed by (fault_time == 24'd22) within the run (longest wait 103811)` | 310097 (delay 103811; open 0) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M760 | eventually | `en_from_switch_sync_db is followed by (sup_state == 2'd1) within the run (longest wait 195968)` | 227339 (delay 195968; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M761 | eventually | `en_from_switch_sync_db is followed by (sup_state == 2'd3) within the run (longest wait 103811)` | 203812 (delay 103811; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M762 | eventually | `en_from_switch_sync_db is followed by (fault_reg == 5'd1) within the run (longest wait 103811)` | 310097 (delay 103811; open 0) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M763 | eventually | `en_from_switch_sync_db is followed by spi_rd_first within the run (longest wait 501250)` | 2083080 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M764 | eventually | `en_from_switch_sync_db is followed by spi_rd_byte_done within the run (longest wait 501250)` | 2084355 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M765 | eventually | `en_from_switch_sync_db is followed by sdio_oe within the run (longest wait 500801)` | 2084505 (delay 500801; open 0) | not expressible as drafted: the longest wait (500801 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M766 | eventually | `OTP_sync_db is followed by MISO within the run (longest wait 1106560)` | 50010 (delay 1106560; open 0) | not expressible as drafted: the longest wait (1106560 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M767 | eventually | `OTP_sync_db is followed by sck_filt within the run (longest wait 1100076)` | 50010 (delay 1100076; open 0) | not expressible as drafted: the longest wait (1100076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M768 | eventually | `OTP_sync_db is followed by mosi_filt within the run (longest wait 1100101)` | 50010 (delay 1100101; open 0) | not expressible as drafted: the longest wait (1100101 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M769 | eventually | `OTP_sync_db is followed by spi_wr_en within the run (longest wait 62500)` | 26757 (delay 62500; open 0) | not expressible as drafted: the longest wait (62500 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M770 | eventually | `OTP_sync_db is followed by spi_rd_first within the run (longest wait 1106409)` | 50010 (delay 1106409; open 0) | not expressible as drafted: the longest wait (1106409 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M771 | eventually | `OTP_sync_db is followed by spi_rd_byte_done within the run (longest wait 1106834)` | 50010 (delay 1106834; open 0) | not expressible as drafted: the longest wait (1106834 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M772 | eventually | `OTP_sync_db is followed by spi_integrity_ok within the run (longest wait 64100)` | 26907 (delay 64100; open 0) | not expressible as drafted: the longest wait (64100 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M773 | eventually | `OTP_sync_db is followed by sdio_oe within the run (longest wait 1106435)` | 50010 (delay 1106435; open 0) | not expressible as drafted: the longest wait (1106435 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M774 | eventually | `OTP_sync_db is followed by (trip_run == 6'd13) within the run (longest wait 7836)` | 10002 (delay 7836; open 0) | not expressible as drafted: the longest wait (7836 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M775 | eventually | `sck_filt is followed by sdio_oe within the run (longest wait 1106401)` | 25600 (delay 1106401; open 0) | not expressible as drafted: the longest wait (1106401 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M776 | eventually | `sck_filt is followed by (trip_run == 6'd14) within the run (longest wait 66902)` | 4000 (delay 66902; open 0) | not expressible as drafted: the longest wait (66902 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M777 | eventually | `mosi_filt is followed by MISO within the run (longest wait 1106501)` | 11200 (delay 1106501; open 0) | not expressible as drafted: the longest wait (1106501 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M778 | eventually | `mosi_filt is followed by sck_filt within the run (longest wait 76)` | 11650 (delay 76; open 0) | not expressible as drafted: the longest wait (76 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M779 | eventually | `mosi_filt is followed by spi_rd_first within the run (longest wait 1106350)` | 11650 (delay 1106350; open 0) | not expressible as drafted: the longest wait (1106350 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M780 | eventually | `mosi_filt is followed by spi_rd_byte_done within the run (longest wait 1106775)` | 11650 (delay 1106775; open 0) | not expressible as drafted: the longest wait (1106775 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M781 | eventually | `mosi_filt is followed by sdio_oe within the run (longest wait 1106376)` | 11650 (delay 1106376; open 0) | not expressible as drafted: the longest wait (1106376 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M782 | eventually | `mosi_filt is followed by (trip_run == 6'd14) within the run (longest wait 66877)` | 2900 (delay 66877; open 0) | not expressible as drafted: the longest wait (66877 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M783 | eventually | `ss_active is followed by MISO within the run (longest wait 104596)` | 31372 (delay 104596; open 0) | not expressible as drafted: the longest wait (104596 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M784 | eventually | `ss_active is followed by PGOOD within the run (longest wait 457374)` | 7825 (delay 457374; open 0) | not expressible as drafted: the longest wait (457374 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M785 | eventually | `ss_active is followed by pgood_LED within the run (longest wait 457375)` | 7825 (delay 457375; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (457375 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M786 | eventually | `ss_active is followed by sck_filt within the run (longest wait 103720)` | 31372 (delay 103720; open 0) | not expressible as drafted: the longest wait (103720 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M787 | eventually | `ss_active is followed by mosi_filt within the run (longest wait 103695)` | 31372 (delay 103695; open 0) | not expressible as drafted: the longest wait (103695 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M788 | eventually | `ss_active is followed by hiccup_active within the run (longest wait 103810)` | 7845 (delay 103810; open 0) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M789 | eventually | `ss_active is followed by hiccup_done within the run (longest wait 203811)` | 7845 (delay 203811; open 0) | not expressible as drafted: the longest wait (203811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M790 | eventually | `ss_active is followed by window_trip within the run (longest wait 103809)` | 7845 (delay 103809; open 0) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M791 | eventually | `ss_active is followed by (strike_level == 2'd1) within the run (longest wait 103811)` | 15674 (delay 103811; open 0) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M792 | eventually | `ss_active is followed by (fault_time == 24'd22) within the run (longest wait 103810)` | 15674 (delay 103810; open 0) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M793 | eventually | `ss_active is followed by (sup_state == 2'd3) within the run (longest wait 103810)` | 7845 (delay 103810; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M794 | eventually | `ss_active is followed by (fault_reg == 5'd1) within the run (longest wait 103810)` | 15674 (delay 103810; open 0) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M795 | eventually | `ss_active is followed by spi_rd_first within the run (longest wait 104445)` | 31372 (delay 104445; open 0) | not expressible as drafted: the longest wait (104445 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M796 | eventually | `ss_active is followed by spi_rd_byte_done within the run (longest wait 104870)` | 31372 (delay 104870; open 0) | not expressible as drafted: the longest wait (104870 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M797 | eventually | `ss_active is followed by sdio_oe within the run (longest wait 104471)` | 31372 (delay 104471; open 0) | not expressible as drafted: the longest wait (104471 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M798 | eventually | `run_active is followed by MISO within the run (longest wait 502251)` | 1950453 (delay 502251; open 0) | not expressible as drafted: the longest wait (502251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M799 | eventually | `run_active is followed by PGOOD within the run (longest wait 456993)` | 1664327 (delay 456993; open 0) | not expressible as drafted: the longest wait (456993 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M800 | eventually | `run_active is followed by pgood_LED within the run (longest wait 456993)` | 1664327 (delay 456993; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (456993 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M801 | eventually | `run_active is followed by sck_filt within the run (longest wait 500076)` | 1953050 (delay 500076; open 0) | not expressible as drafted: the longest wait (500076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M802 | eventually | `run_active is followed by mosi_filt within the run (longest wait 500901)` | 1950500 (delay 500901; open 0) | not expressible as drafted: the longest wait (500901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M803 | eventually | `run_active is followed by ss_active within the run (longest wait 195967)` | 95965 (delay 195967; open 0) | not expressible as drafted: the longest wait (195967 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M804 | eventually | `run_active is followed by hiccup_active within the run (longest wait 95965)` | 95965 (delay 95965; open 0) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M805 | eventually | `run_active is followed by hiccup_done within the run (longest wait 195966)` | 95965 (delay 195966; open 0) | not expressible as drafted: the longest wait (195966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M806 | eventually | `run_active is followed by window_trip within the run (longest wait 95964)` | 95964 (delay 95964; open 0) | not expressible as drafted: the longest wait (95964 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M807 | eventually | `run_active is followed by (strike_level == 2'd1) within the run (longest wait 95966)` | 194420 (delay 95966; open 0) | not expressible as drafted: the longest wait (95966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M808 | eventually | `run_active is followed by (fault_time == 24'd22) within the run (longest wait 95965)` | 194420 (delay 95965; open 0) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M809 | eventually | `run_active is followed by (sup_state == 2'd1) within the run (longest wait 195967)` | 95965 (delay 195967; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (195967 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M810 | eventually | `run_active is followed by (sup_state == 2'd3) within the run (longest wait 95965)` | 95965 (delay 95965; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M811 | eventually | `run_active is followed by (fault_reg == 5'd1) within the run (longest wait 95965)` | 194420 (delay 95965; open 0) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M812 | eventually | `run_active is followed by spi_rd_first within the run (longest wait 501250)` | 1951703 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M813 | eventually | `run_active is followed by spi_rd_byte_done within the run (longest wait 501250)` | 1952978 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M814 | eventually | `run_active is followed by sdio_oe within the run (longest wait 500801)` | 1953128 (delay 500801; open 0) | not expressible as drafted: the longest wait (500801 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M815 | eventually | `hiccup_active is followed by MISO within the run (longest wait 204598)` | 100002 (delay 204598; open 0) | not expressible as drafted: the longest wait (204598 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M816 | eventually | `hiccup_active is followed by sck_filt within the run (longest wait 203722)` | 100002 (delay 203722; open 0) | not expressible as drafted: the longest wait (203722 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M817 | eventually | `hiccup_active is followed by mosi_filt within the run (longest wait 203697)` | 100002 (delay 203697; open 0) | not expressible as drafted: the longest wait (203697 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M818 | eventually | `hiccup_active is followed by ss_active within the run (longest wait 100002)` | 100002 (delay 100002; open 0) | not expressible as drafted: the longest wait (100002 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M819 | eventually | `hiccup_active is followed by hiccup_done within the run (longest wait 100001)` | 100002 (delay 100001; open 0) | not expressible as drafted: the longest wait (100001 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M820 | eventually | `hiccup_active is followed by (sup_state == 2'd1) within the run (longest wait 100002)` | 100002 (delay 100002; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (100002 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M821 | eventually | `hiccup_active is followed by spi_rd_first within the run (longest wait 204447)` | 100002 (delay 204447; open 0) | not expressible as drafted: the longest wait (204447 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M822 | eventually | `hiccup_active is followed by spi_rd_byte_done within the run (longest wait 204872)` | 100002 (delay 204872; open 0) | not expressible as drafted: the longest wait (204872 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M823 | eventually | `hiccup_active is followed by sdio_oe within the run (longest wait 204473)` | 100002 (delay 204473; open 0) | not expressible as drafted: the longest wait (204473 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M824 | eventually | `SS_done is followed by MISO within the run (longest wait 502251)` | 1950458 (delay 502251; open 0) | not expressible as drafted: the longest wait (502251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M825 | eventually | `SS_done is followed by PGOOD within the run (longest wait 456993)` | 1664328 (delay 456993; open 0) | not expressible as drafted: the longest wait (456993 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M826 | eventually | `SS_done is followed by pgood_LED within the run (longest wait 456993)` | 1664328 (delay 456993; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (456993 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M827 | eventually | `SS_done is followed by sck_filt within the run (longest wait 500076)` | 1953055 (delay 500076; open 0) | not expressible as drafted: the longest wait (500076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M828 | eventually | `SS_done is followed by mosi_filt within the run (longest wait 500901)` | 1950505 (delay 500901; open 0) | not expressible as drafted: the longest wait (500901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M829 | eventually | `SS_done is followed by ss_active within the run (longest wait 195968)` | 95967 (delay 195968; open 0) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M830 | eventually | `SS_done is followed by hiccup_active within the run (longest wait 95966)` | 95967 (delay 95966; open 0) | not expressible as drafted: the longest wait (95966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M831 | eventually | `SS_done is followed by hiccup_done within the run (longest wait 195967)` | 95967 (delay 195967; open 0) | not expressible as drafted: the longest wait (195967 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M832 | eventually | `SS_done is followed by window_trip within the run (longest wait 95965)` | 95965 (delay 95965; open 0) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M833 | eventually | `SS_done is followed by (strike_level == 2'd1) within the run (longest wait 95967)` | 194423 (delay 95967; open 0) | not expressible as drafted: the longest wait (95967 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M834 | eventually | `SS_done is followed by (fault_time == 24'd22) within the run (longest wait 95966)` | 194423 (delay 95966; open 0) | not expressible as drafted: the longest wait (95966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M835 | eventually | `SS_done is followed by (sup_state == 2'd1) within the run (longest wait 195968)` | 95967 (delay 195968; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M836 | eventually | `SS_done is followed by (sup_state == 2'd3) within the run (longest wait 95966)` | 95967 (delay 95966; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (95966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M837 | eventually | `SS_done is followed by (fault_reg == 5'd1) within the run (longest wait 95966)` | 194423 (delay 95966; open 0) | not expressible as drafted: the longest wait (95966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M838 | eventually | `SS_done is followed by spi_rd_first within the run (longest wait 501250)` | 1951708 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M839 | eventually | `SS_done is followed by spi_rd_byte_done within the run (longest wait 501250)` | 1952983 (delay 501250; open 0) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M840 | eventually | `SS_done is followed by sdio_oe within the run (longest wait 500801)` | 1953133 (delay 500801; open 0) | not expressible as drafted: the longest wait (500801 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M841 | eventually | `(strike_level == 2'd1) is followed by MISO within the run (longest wait 204597)` | 206146 (delay 204597; open 0) | not expressible as drafted: the longest wait (204597 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M842 | eventually | `(strike_level == 2'd1) is followed by sck_filt within the run (longest wait 203721)` | 206145 (delay 203721; open 0) | not expressible as drafted: the longest wait (203721 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M843 | eventually | `(strike_level == 2'd1) is followed by mosi_filt within the run (longest wait 203696)` | 205295 (delay 203696; open 0) | not expressible as drafted: the longest wait (203696 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M844 | eventually | `(strike_level == 2'd1) is followed by ss_active within the run (longest wait 100001)` | 107829 (delay 100001; open 0) | not expressible as drafted: the longest wait (100001 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M845 | eventually | `(strike_level == 2'd1) is followed by hiccup_done within the run (longest wait 100000)` | 100001 (delay 100000; open 0) | not expressible as drafted: the longest wait (100000 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M846 | eventually | `(strike_level == 2'd1) is followed by (sup_state == 2'd1) within the run (longest wait 100001)` | 107829 (delay 100001; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (100001 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M847 | eventually | `(strike_level == 2'd1) is followed by spi_rd_first within the run (longest wait 204446)` | 205696 (delay 204446; open 0) | not expressible as drafted: the longest wait (204446 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M848 | eventually | `(strike_level == 2'd1) is followed by spi_rd_byte_done within the run (longest wait 204871)` | 206121 (delay 204871; open 0) | not expressible as drafted: the longest wait (204871 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M849 | eventually | `(strike_level == 2'd1) is followed by sdio_oe within the run (longest wait 204472)` | 206171 (delay 204472; open 0) | not expressible as drafted: the longest wait (204472 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M850 | eventually | `(duty_count == 8'd0) is followed by sck_filt within the run (longest wait 50083)` | 397 (delay 50083; open 0) | not expressible as drafted: the longest wait (50083 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M851 | eventually | `(duty_count == 8'd0) is followed by mosi_filt within the run (longest wait 50058)` | 397 (delay 50058; open 0) | not expressible as drafted: the longest wait (50058 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M852 | eventually | `(duty_count == 8'd0) is followed by spi_wr_en within the run (longest wait 6185)` | 295 (delay 6185; open 0) | not expressible as drafted: the longest wait (6185 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M853 | eventually | `(duty_count == 8'd0) is followed by spi_integrity_ok within the run (longest wait 7835)` | 295 (delay 7835; open 0) | not expressible as drafted: the longest wait (7835 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M854 | eventually | `(duty_count == 8'd42) is followed by MISO within the run (longest wait 1106514)` | 111 (delay 1106514; open 0) | not expressible as drafted: the longest wait (1106514 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M855 | eventually | `(duty_count == 8'd42) is followed by PGOOD within the run (longest wait 1462980)` | 111 (delay 1462980; open 0) | not expressible as drafted: the longest wait (1462980 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M856 | eventually | `(duty_count == 8'd42) is followed by pgood_LED within the run (longest wait 1462981)` | 111 (delay 1462981; open 0; restated: pgood_LED as $past(switch_supply)) | not expressible as drafted: the longest wait (1462981 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M857 | eventually | `(duty_count == 8'd42) is followed by mosi_filt within the run (longest wait 101)` | 111 (delay 101; open 0) | not expressible as drafted: the longest wait (101 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M858 | eventually | `(duty_count == 8'd42) is followed by ss_active within the run (longest wait 1005606)` | 111 (delay 1005606; open 0) | not expressible as drafted: the longest wait (1005606 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M859 | eventually | `(duty_count == 8'd42) is followed by (sup_state == 2'd1) within the run (longest wait 1005606)` | 111 (delay 1005606; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (1005606 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M860 | eventually | `(duty_count == 8'd42) is followed by en_switch_rise within the run (longest wait 1005605)` | 111 (delay 1005605; open 0; restated: en_switch_rise as $rose(en_from_switch_sync_db)) | not expressible as drafted: the longest wait (1005605 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M861 | eventually | `(duty_count == 8'd42) is followed by spi_wr_en within the run (longest wait 1139)` | 111 (delay 1139; open 0) | not expressible as drafted: the longest wait (1139 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M862 | eventually | `(duty_count == 8'd42) is followed by spi_rd_first within the run (longest wait 1106363)` | 111 (delay 1106363; open 0) | not expressible as drafted: the longest wait (1106363 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M863 | eventually | `(duty_count == 8'd42) is followed by spi_rd_byte_done within the run (longest wait 1106788)` | 111 (delay 1106788; open 0) | not expressible as drafted: the longest wait (1106788 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M864 | eventually | `(duty_count == 8'd42) is followed by spi_integrity_ok within the run (longest wait 5589)` | 111 (delay 5589; open 0) | not expressible as drafted: the longest wait (5589 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M865 | eventually | `(duty_count == 8'd42) is followed by sdio_oe within the run (longest wait 1106389)` | 111 (delay 1106389; open 0) | not expressible as drafted: the longest wait (1106389 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M866 | eventually | `(fault_time == 24'd22) is followed by MISO within the run (longest wait 204598)` | 206147 (delay 204598; open 0) | not expressible as drafted: the longest wait (204598 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M867 | eventually | `(fault_time == 24'd22) is followed by sck_filt within the run (longest wait 203722)` | 206146 (delay 203722; open 0) | not expressible as drafted: the longest wait (203722 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M868 | eventually | `(fault_time == 24'd22) is followed by mosi_filt within the run (longest wait 203697)` | 205296 (delay 203697; open 0) | not expressible as drafted: the longest wait (203697 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M869 | eventually | `(fault_time == 24'd22) is followed by ss_active within the run (longest wait 100002)` | 107830 (delay 100002; open 0) | not expressible as drafted: the longest wait (100002 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M870 | eventually | `(fault_time == 24'd22) is followed by hiccup_done within the run (longest wait 100001)` | 100002 (delay 100001; open 0) | not expressible as drafted: the longest wait (100001 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M871 | eventually | `(fault_time == 24'd22) is followed by (sup_state == 2'd1) within the run (longest wait 100002)` | 107830 (delay 100002; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (100002 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M872 | eventually | `(fault_time == 24'd22) is followed by spi_rd_first within the run (longest wait 204447)` | 205697 (delay 204447; open 0) | not expressible as drafted: the longest wait (204447 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M873 | eventually | `(fault_time == 24'd22) is followed by spi_rd_byte_done within the run (longest wait 204872)` | 206122 (delay 204872; open 0) | not expressible as drafted: the longest wait (204872 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M874 | eventually | `(fault_time == 24'd22) is followed by sdio_oe within the run (longest wait 204473)` | 206172 (delay 204473; open 0) | not expressible as drafted: the longest wait (204473 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M875 | eventually | `(sup_state == 2'd1) is followed by MISO within the run (longest wait 104596)` | 31372 (delay 104596; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (104596 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M876 | eventually | `(sup_state == 2'd1) is followed by PGOOD within the run (longest wait 457374)` | 7825 (delay 457374; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (457374 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M877 | eventually | `(sup_state == 2'd1) is followed by pgood_LED within the run (longest wait 457375)` | 7825 (delay 457375; open 0; restated: pgood_LED as $past(switch_supply), sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (457375 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M878 | eventually | `(sup_state == 2'd1) is followed by sck_filt within the run (longest wait 103720)` | 31372 (delay 103720; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103720 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M879 | eventually | `(sup_state == 2'd1) is followed by mosi_filt within the run (longest wait 103695)` | 31372 (delay 103695; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103695 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M880 | eventually | `(sup_state == 2'd1) is followed by hiccup_active within the run (longest wait 103810)` | 7845 (delay 103810; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M881 | eventually | `(sup_state == 2'd1) is followed by hiccup_done within the run (longest wait 203811)` | 7845 (delay 203811; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (203811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M882 | eventually | `(sup_state == 2'd1) is followed by window_trip within the run (longest wait 103809)` | 7845 (delay 103809; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M883 | eventually | `(sup_state == 2'd1) is followed by (strike_level == 2'd1) within the run (longest wait 103811)` | 15674 (delay 103811; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M884 | eventually | `(sup_state == 2'd1) is followed by (fault_time == 24'd22) within the run (longest wait 103810)` | 15674 (delay 103810; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M885 | eventually | `(sup_state == 2'd1) is followed by (fault_reg == 5'd1) within the run (longest wait 103810)` | 15674 (delay 103810; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M886 | eventually | `(sup_state == 2'd1) is followed by spi_rd_first within the run (longest wait 104445)` | 31372 (delay 104445; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (104445 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M887 | eventually | `(sup_state == 2'd1) is followed by spi_rd_byte_done within the run (longest wait 104870)` | 31372 (delay 104870; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (104870 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M888 | eventually | `(sup_state == 2'd1) is followed by sdio_oe within the run (longest wait 104471)` | 31372 (delay 104471; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (104471 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M889 | eventually | `(sup_state == 2'd2) is followed by MISO within the run (longest wait 502251)` | 1950453 (delay 502251; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (502251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M890 | eventually | `(sup_state == 2'd2) is followed by PGOOD within the run (longest wait 456993)` | 1664327 (delay 456993; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (456993 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M891 | eventually | `(sup_state == 2'd2) is followed by pgood_LED within the run (longest wait 456993)` | 1664327 (delay 456993; open 0; restated: pgood_LED as $past(switch_supply), sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (456993 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M892 | eventually | `(sup_state == 2'd2) is followed by sck_filt within the run (longest wait 500076)` | 1953050 (delay 500076; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (500076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M893 | eventually | `(sup_state == 2'd2) is followed by mosi_filt within the run (longest wait 500901)` | 1950500 (delay 500901; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (500901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M894 | eventually | `(sup_state == 2'd2) is followed by ss_active within the run (longest wait 195967)` | 95965 (delay 195967; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (195967 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M895 | eventually | `(sup_state == 2'd2) is followed by hiccup_active within the run (longest wait 95965)` | 95965 (delay 95965; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M896 | eventually | `(sup_state == 2'd2) is followed by hiccup_done within the run (longest wait 195966)` | 95965 (delay 195966; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (195966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M897 | eventually | `(sup_state == 2'd2) is followed by window_trip within the run (longest wait 95964)` | 95964 (delay 95964; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (95964 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M898 | eventually | `(sup_state == 2'd2) is followed by (strike_level == 2'd1) within the run (longest wait 95966)` | 194420 (delay 95966; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (95966 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M899 | eventually | `(sup_state == 2'd2) is followed by (fault_time == 24'd22) within the run (longest wait 95965)` | 194420 (delay 95965; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M900 | eventually | `(sup_state == 2'd2) is followed by (fault_reg == 5'd1) within the run (longest wait 95965)` | 194420 (delay 95965; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (95965 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M901 | eventually | `(sup_state == 2'd2) is followed by spi_rd_first within the run (longest wait 501250)` | 1951703 (delay 501250; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M902 | eventually | `(sup_state == 2'd2) is followed by spi_rd_byte_done within the run (longest wait 501250)` | 1952978 (delay 501250; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M903 | eventually | `(sup_state == 2'd2) is followed by sdio_oe within the run (longest wait 500801)` | 1953128 (delay 500801; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (500801 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M904 | eventually | `(sup_state == 2'd3) is followed by MISO within the run (longest wait 204598)` | 100002 (delay 204598; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (204598 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M905 | eventually | `(sup_state == 2'd3) is followed by sck_filt within the run (longest wait 203722)` | 100002 (delay 203722; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (203722 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M906 | eventually | `(sup_state == 2'd3) is followed by mosi_filt within the run (longest wait 203697)` | 100002 (delay 203697; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (203697 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M907 | eventually | `(sup_state == 2'd3) is followed by ss_active within the run (longest wait 100002)` | 100002 (delay 100002; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (100002 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M908 | eventually | `(sup_state == 2'd3) is followed by hiccup_done within the run (longest wait 100001)` | 100002 (delay 100001; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (100001 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M909 | eventually | `(sup_state == 2'd3) is followed by spi_rd_first within the run (longest wait 204447)` | 100002 (delay 204447; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (204447 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M910 | eventually | `(sup_state == 2'd3) is followed by spi_rd_byte_done within the run (longest wait 204872)` | 100002 (delay 204872; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (204872 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M911 | eventually | `(sup_state == 2'd3) is followed by sdio_oe within the run (longest wait 204473)` | 100002 (delay 204473; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (204473 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M912 | eventually | `(fault_reg == 5'd1) is followed by MISO within the run (longest wait 204598)` | 206147 (delay 204598; open 0) | not expressible as drafted: the longest wait (204598 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M913 | eventually | `(fault_reg == 5'd1) is followed by sck_filt within the run (longest wait 203722)` | 206146 (delay 203722; open 0) | not expressible as drafted: the longest wait (203722 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M914 | eventually | `(fault_reg == 5'd1) is followed by mosi_filt within the run (longest wait 203697)` | 205296 (delay 203697; open 0) | not expressible as drafted: the longest wait (203697 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M915 | eventually | `(fault_reg == 5'd1) is followed by ss_active within the run (longest wait 100002)` | 107830 (delay 100002; open 0) | not expressible as drafted: the longest wait (100002 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M916 | eventually | `(fault_reg == 5'd1) is followed by hiccup_done within the run (longest wait 100001)` | 100002 (delay 100001; open 0) | not expressible as drafted: the longest wait (100001 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M917 | eventually | `(fault_reg == 5'd1) is followed by (sup_state == 2'd1) within the run (longest wait 100002)` | 107830 (delay 100002; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible as drafted: the longest wait (100002 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M918 | eventually | `(fault_reg == 5'd1) is followed by spi_rd_first within the run (longest wait 204447)` | 205697 (delay 204447; open 0) | not expressible as drafted: the longest wait (204447 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M919 | eventually | `(fault_reg == 5'd1) is followed by spi_rd_byte_done within the run (longest wait 204872)` | 206122 (delay 204872; open 0) | not expressible as drafted: the longest wait (204872 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M920 | eventually | `(fault_reg == 5'd1) is followed by sdio_oe within the run (longest wait 204473)` | 206172 (delay 204473; open 0) | not expressible as drafted: the longest wait (204473 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M921 | eventually | `sdio_oe is followed by (trip_run == 6'd14) within the run (longest wait 63301)` | 900 (delay 63301; open 0) | not expressible as drafted: the longest wait (63301 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M922 | eventually | `(trip_run == 6'd13) is followed by MISO within the run (longest wait 63901)` | 64100 (delay 63901; open 0) | not expressible as drafted: the longest wait (63901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M923 | eventually | `(trip_run == 6'd13) is followed by sck_filt within the run (longest wait 60076)` | 64100 (delay 60076; open 0) | not expressible as drafted: the longest wait (60076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M924 | eventually | `(trip_run == 6'd13) is followed by mosi_filt within the run (longest wait 61101)` | 64100 (delay 61101; open 0) | not expressible as drafted: the longest wait (61101 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M925 | eventually | `(trip_run == 6'd13) is followed by spi_rd_first within the run (longest wait 64100)` | 64100 (delay 64100; open 0) | not expressible as drafted: the longest wait (64100 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M926 | eventually | `(trip_run == 6'd13) is followed by spi_rd_byte_done within the run (longest wait 64100)` | 64100 (delay 64100; open 0) | not expressible as drafted: the longest wait (64100 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M927 | eventually | `(trip_run == 6'd13) is followed by sdio_oe within the run (longest wait 63651)` | 64100 (delay 63651; open 0) | not expressible as drafted: the longest wait (63651 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M928 | eventually | `en_from_switch_sync_db_d is followed by MISO within the run (longest wait 502251)` | 2081827 (delay 502251; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (502251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M929 | eventually | `en_from_switch_sync_db_d is followed by PGOOD within the run (longest wait 457374)` | 1672152 (delay 457374; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (457374 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M930 | eventually | `en_from_switch_sync_db_d is followed by pgood_LED within the run (longest wait 457375)` | 1672152 (delay 457375; open 0; restated: pgood_LED as $past(switch_supply), en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (457375 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M931 | eventually | `en_from_switch_sync_db_d is followed by sck_filt within the run (longest wait 500076)` | 2084424 (delay 500076; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (500076 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M932 | eventually | `en_from_switch_sync_db_d is followed by mosi_filt within the run (longest wait 500901)` | 2081874 (delay 500901; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (500901 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M933 | eventually | `en_from_switch_sync_db_d is followed by ss_active within the run (longest wait 195968)` | 227336 (delay 195968; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M934 | eventually | `en_from_switch_sync_db_d is followed by hiccup_active within the run (longest wait 103810)` | 203811 (delay 103810; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M935 | eventually | `en_from_switch_sync_db_d is followed by hiccup_done within the run (longest wait 203811)` | 203812 (delay 203811; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (203811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M936 | eventually | `en_from_switch_sync_db_d is followed by window_trip within the run (longest wait 103809)` | 103809 (delay 103809; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (103809 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M937 | eventually | `en_from_switch_sync_db_d is followed by (strike_level == 2'd1) within the run (longest wait 103811)` | 310096 (delay 103811; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (103811 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M938 | eventually | `en_from_switch_sync_db_d is followed by (fault_time == 24'd22) within the run (longest wait 103810)` | 310096 (delay 103810; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M939 | eventually | `en_from_switch_sync_db_d is followed by (sup_state == 2'd1) within the run (longest wait 195968)` | 227336 (delay 195968; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0), en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (sup_state defined on the value combinations the traces reached) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (195968 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M940 | eventually | `en_from_switch_sync_db_d is followed by (sup_state == 2'd3) within the run (longest wait 103810)` | 203811 (delay 103810; open 0; restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0), en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (sup_state defined on the value combinations the traces reached) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M941 | eventually | `en_from_switch_sync_db_d is followed by (fault_reg == 5'd1) within the run (longest wait 103810)` | 310096 (delay 103810; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (103810 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M942 | eventually | `en_from_switch_sync_db_d is followed by spi_rd_first within the run (longest wait 501250)` | 2083077 (delay 501250; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M943 | eventually | `en_from_switch_sync_db_d is followed by spi_rd_byte_done within the run (longest wait 501250)` | 2084352 (delay 501250; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (501250 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M944 | eventually | `en_from_switch_sync_db_d is followed by sdio_oe within the run (longest wait 500801)` | 2084502 (delay 500801; open 0; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (500801 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M945 | sticky | `en_from_switch_sync stays true until reset` | 5085497 (rises 3) | not expressible: the checker has no en_from_switch_sync |
| M946 | sticky | `!OTP_sync stays true until reset` | 5228403 (rises 6) | not expressible: the checker has no OTP_sync |
| M947 | sticky | `en_from_switch_sync_db stays true until reset` | 2085497 (rises 3) | `$past(rst_n) && en_from_switch_sync_db |=> en_from_switch_sync_db` |
| M948 | sticky | `!OTP_sync_db stays true until reset` | 5178387 (rises 5) | `$past(rst_n) && !OTP_sync_db |=> !OTP_sync_db` |
| M949 | sticky | `(strike_level == 2'd1) stays true until reset` | 206286 (rises 1) | not expressible: the checker has no strike_level |
| M950 | sticky | `(fault_time == 24'd22) stays true until reset` | 206287 (rises 1) | not expressible: the checker has no fault_time |
| M951 | sticky | `(fault_reg == 5'd1) stays true until reset` | 206287 (rises 1) | not expressible: the checker has no fault_reg |
| M952 | sticky | `(trip_run == 6'd14) stays true until reset` | 1363 (rises 1) | not expressible: the checker has no trip_run |
| M953 | sticky | `(hiccup_base == 20'd50000) stays true until reset` | 5085542 (rises 3) | not expressible: the checker has no hiccup_base |
| M954 | sticky | `(cycles_per_step == 7'd1) stays true until reset` | 5085542 (rises 3) | not expressible: the checker has no cycles_per_step |
| M955 | sticky | `(clean_run_target == 19'd45000) stays true until reset` | 5085542 (rises 3) | not expressible: the checker has no clean_run_target |
| M956 | sticky | `en_from_switch_sync_db_d stays true until reset` | 2085494 (rises 3; restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past(en_from_switch_sync_db) |=> (!(out_of_reset) || ($past(en_from_switch_sync_db)))` |
| M957 | holds_until | `!PWM_out, once true, ends only on the clock after Osc_in` | 3956841 (ends 47105) | not expressible: the checker has no Osc_in |
| M958 | holds_until | `!Osc_sync, once true, ends only on the clock after !PWM_out` | 2873025 (ends 47106) | `$past(rst_n) && !Osc_sync && PWM_out |=> !Osc_sync` |
| M959 | holds_until | `OTP_sync, once true, ends only on the clock after Red_LED1` | 12 (ends 6; restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no OTP_sync |
| M960 | holds_until | `!PGOOD_comp_sync, once true, ends only on the clock after !Osc_sync` | 7513 (ends 8) | not expressible: the checker has no PGOOD_comp_sync |
| M961 | holds_until | `!PGOOD_comp_sync, once true, ends only on the clock after !PWM_out` | 7513 (ends 8) | not expressible: the checker has no PGOOD_comp_sync |
| M962 | holds_until | `sck_sync, once true, ends only on the clock after sck_filt` | 25600 (ends 1024) | not expressible: the checker has no sck_filt, sck_sync |
| M963 | holds_until | `!cs_n_sync, once true, ends only on the clock after !cs_n_filt` | 116921 (ends 29) | not expressible: the checker has no cs_n_filt, cs_n_sync |
| M964 | holds_until | `mosi_sync, once true, ends only on the clock after mosi_filt` | 11650 (ends 145) | not expressible: the checker has no mosi_filt, mosi_sync |
| M965 | holds_until | `mosi_sync, once true, ends only on the clock after sck_filt` | 11650 (ends 145) | not expressible: the checker has no mosi_sync, sck_filt |
| M966 | holds_until | `OTP_sync_db, once true, ends only on the clock after Red_LED1` | 50028 (ends 5; restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && OTP_sync_db && !$past(latch_stat_sync_db) |=> OTP_sync_db` |
| M967 | holds_until | `OTP_sync_db, once true, ends only on the clock after !PWM_out` | 50028 (ends 5) | `$past(rst_n) && OTP_sync_db && PWM_out |=> OTP_sync_db` |
| M968 | holds_until | `mosi_filt, once true, ends only on the clock after sck_filt` | 11650 (ends 145) | not expressible: the checker has no mosi_filt, sck_filt |
| M969 | changes_only_when | `MISO changes only on the clock after sdio_oe` | 50 | not expressible: the checker has no sdio_oe |
| M970 | changes_only_when | `MISO changes only on the clock after !CS_n` | 50 | not expressible: the checker has no CS_n |
| M971 | changes_only_when | `Red_LED1 changes only on the clock after !en_from_switch_sync_db` | 11 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && en_from_switch_sync_db |=> $stable($past(latch_stat_sync_db))` |
| M972 | changes_only_when | `Red_LED1 changes only on the clock after !PWM_out` | 11 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && PWM_out |=> $stable($past(latch_stat_sync_db))` |
| M973 | changes_only_when | `sck_sync changes only on the clock after !CS_n` | 2048 | not expressible: the checker has no CS_n, sck_sync |
| M974 | changes_only_when | `sck_sync changes only on the clock after !cs_n_filt` | 2048 | not expressible: the checker has no cs_n_filt, sck_sync |
| M975 | changes_only_when | `mosi_sync changes only on the clock after !CS_n` | 290 | not expressible: the checker has no CS_n, mosi_sync |
| M976 | changes_only_when | `sck_filt changes only on the clock after !CS_n` | 2048 | not expressible: the checker has no CS_n, sck_filt |
| M977 | changes_only_when | `sck_filt changes only on the clock after !cs_n_filt` | 2048 | not expressible: the checker has no cs_n_filt, sck_filt |
| M978 | changes_only_when | `mosi_filt changes only on the clock after !CS_n` | 290 | not expressible: the checker has no CS_n, mosi_filt |
| M979 | changes_only_when | `mosi_filt changes only on the clock after !cs_n_sync` | 290 | not expressible: the checker has no cs_n_sync, mosi_filt |
| M980 | changes_only_when | `max_on_counts changes only on the clock after Green_LED` | 285 (restated: Green_LED as $past(En)) | not expressible: the checker has no max_on_counts |
| M981 | changes_only_when | `max_on_counts changes only on the clock after !run_active` | 285 | not expressible: the checker has no max_on_counts |
| M982 | changes_only_when | `duty_count changes only on the clock after !Osc_in` | 10 | not expressible: the checker has no Osc_in, duty_count |
| M983 | changes_only_when | `duty_count changes only on the clock after !Osc_sync` | 10 | not expressible: the checker has no duty_count |
| M984 | changes_only_when | `prev_period changes only on the clock after Osc_sync` | 15 | not expressible: the checker has no prev_period |
| M985 | changes_only_when | `prev_period changes only on the clock after Osc_in` | 15 | not expressible: the checker has no Osc_in, prev_period |
| M986 | changes_only_when | `fault_count_run changes only on the clock after CP_sync` | 13 | not expressible: the checker has no CP_sync, fault_count_run |
| M987 | changes_only_when | `fault_count_run changes only on the clock after SS_done` | 13 | not expressible: the checker has no SS_done, fault_count_run |
| M988 | changes_only_when | `spi_addr changes only on the clock after SCK` | 99 | not expressible: the checker has no SCK, spi_addr |
| M989 | changes_only_when | `spi_addr changes only on the clock after sck_filt` | 99 | not expressible: the checker has no sck_filt, spi_addr |
| M990 | changes_only_when | `spi_wr_en changes only on the clock after SCK` | 92 | not expressible: the checker has no SCK, spi_wr_en |
| M991 | changes_only_when | `spi_wr_en changes only on the clock after sck_filt` | 92 | not expressible: the checker has no sck_filt, spi_wr_en |
| M992 | changes_only_when | `spi_wdata changes only on the clock after SCK` | 46 | not expressible: the checker has no SCK, spi_wdata |
| M993 | changes_only_when | `spi_wdata changes only on the clock after sck_filt` | 46 | not expressible: the checker has no sck_filt, spi_wdata |
| M994 | changes_only_when | `spi_rd_first changes only on the clock after !CS_n` | 48 | not expressible: the checker has no CS_n, spi_rd_first |
| M995 | changes_only_when | `spi_rd_first changes only on the clock after !cs_n_filt` | 48 | not expressible: the checker has no cs_n_filt, spi_rd_first |
| M996 | changes_only_when | `spi_rd_byte_done changes only on the clock after sdio_oe` | 48 | not expressible: the checker has no sdio_oe, spi_rd_byte_done |
| M997 | changes_only_when | `spi_rd_byte_done changes only on the clock after SCK` | 48 | not expressible: the checker has no SCK, spi_rd_byte_done |
| M998 | changes_only_when | `spi_integrity_ok changes only on the clock after (clean_run_target == 19'd450000)` | 10 | not expressible: the checker has no clean_run_target, spi_integrity_ok |
| M999 | changes_only_when | `spi_integrity_ok changes only on the clock after !PWM_out` | 10 | not expressible: the checker has no spi_integrity_ok |
| M1000 | changes_with | `MISO changes only on a clock where sdio_oe` | 50 | not expressible: the checker has no sdio_oe |
| M1001 | changes_with | `MISO changes only on a clock where !CS_n` | 50 | not expressible: the checker has no CS_n |
| M1002 | changes_with | `Red_LED1 changes only on a clock where !en_from_switch_sync_db` | 11 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `($past(rst_n) && $changed($past(latch_stat_sync_db))) |-> !en_from_switch_sync_db` |
| M1003 | changes_with | `Red_LED1 changes only on a clock where !PWM_out` | 11 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `($past(rst_n) && $changed($past(latch_stat_sync_db))) |-> !PWM_out` |
| M1004 | changes_with | `sck_sync changes only on a clock where !CS_n` | 2048 | not expressible: the checker has no CS_n, sck_sync |
| M1005 | changes_with | `sck_sync changes only on a clock where !cs_n_filt` | 2048 | not expressible: the checker has no cs_n_filt, sck_sync |
| M1006 | changes_with | `mosi_sync changes only on a clock where !CS_n` | 290 | not expressible: the checker has no CS_n, mosi_sync |
| M1007 | changes_with | `mosi_sync changes only on a clock where !cs_n_sync` | 290 | not expressible: the checker has no cs_n_sync, mosi_sync |
| M1008 | changes_with | `sck_filt changes only on a clock where !CS_n` | 2048 | not expressible: the checker has no CS_n, sck_filt |
| M1009 | changes_with | `sck_filt changes only on a clock where !cs_n_filt` | 2048 | not expressible: the checker has no cs_n_filt, sck_filt |
| M1010 | changes_with | `mosi_filt changes only on a clock where !CS_n` | 290 | not expressible: the checker has no CS_n, mosi_filt |
| M1011 | changes_with | `mosi_filt changes only on a clock where !cs_n_filt` | 290 | not expressible: the checker has no cs_n_filt, mosi_filt |
| M1012 | changes_with | `max_on_counts changes only on a clock where en_from_switch_sync_db_d` | 285 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no max_on_counts |
| M1013 | changes_with | `max_on_counts changes only on a clock where !run_active` | 285 | not expressible: the checker has no max_on_counts |
| M1014 | changes_with | `duty_count changes only on a clock where !Osc_in` | 10 | not expressible: the checker has no Osc_in, duty_count |
| M1015 | changes_with | `duty_count changes only on a clock where !Osc_sync` | 10 | not expressible: the checker has no duty_count |
| M1016 | changes_with | `prev_period changes only on a clock where PWM_out` | 15 | not expressible: the checker has no prev_period |
| M1017 | changes_with | `prev_period changes only on a clock where Osc_sync` | 15 | not expressible: the checker has no prev_period |
| M1018 | changes_with | `fault_count_run changes only on a clock where PWM_out` | 13 | not expressible: the checker has no fault_count_run |
| M1019 | changes_with | `fault_count_run changes only on a clock where en_from_switch_sync_db_d` | 13 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no fault_count_run |
| M1020 | changes_with | `spi_addr changes only on a clock where SCK` | 99 | not expressible: the checker has no SCK, spi_addr |
| M1021 | changes_with | `spi_addr changes only on a clock where sck_filt` | 99 | not expressible: the checker has no sck_filt, spi_addr |
| M1022 | changes_with | `spi_wr_en changes only on a clock where SCK` | 92 | not expressible: the checker has no SCK, spi_wr_en |
| M1023 | changes_with | `spi_wr_en changes only on a clock where sck_filt` | 92 | not expressible: the checker has no sck_filt, spi_wr_en |
| M1024 | changes_with | `spi_wdata changes only on a clock where spi_wr_en` | 46 | not expressible: the checker has no spi_wdata, spi_wr_en |
| M1025 | changes_with | `spi_rd_first changes only on a clock where !CS_n` | 48 | not expressible: the checker has no CS_n, spi_rd_first |
| M1026 | changes_with | `spi_rd_first changes only on a clock where !cs_n_filt` | 48 | not expressible: the checker has no cs_n_filt, spi_rd_first |
| M1027 | changes_with | `spi_rd_byte_done changes only on a clock where sdio_oe` | 48 | not expressible: the checker has no sdio_oe, spi_rd_byte_done |
| M1028 | changes_with | `spi_rd_byte_done changes only on a clock where SCK` | 48 | not expressible: the checker has no SCK, spi_rd_byte_done |
| M1029 | changes_with | `spi_integrity_ok changes only on a clock where !en_from_switch` | 10 | not expressible: the checker has no en_from_switch, spi_integrity_ok |
| M1030 | changes_with | `spi_integrity_ok changes only on a clock where !PWM_out` | 10 | not expressible: the checker has no spi_integrity_ok |
| M1031 | changes_need_input | `max_on_counts changes only within 3 clocks of a change of an input` | 285 (delay 3) | not expressible: the checker has no CP_trig, CS_n, MOSI, OTP_trig, Osc_in, PGOOD_comp, SCK, UVLO_trig, en_from_switch, latch_stat, max_on_counts, rst_n_pin |
| M1032 | changes_need_input | `duty_count changes only within 3 clocks of a change of an input` | 10 (delay 3) | not expressible: the checker has no CP_trig, CS_n, MOSI, OTP_trig, Osc_in, PGOOD_comp, SCK, UVLO_trig, duty_count, en_from_switch, latch_stat, rst_n_pin |
| M1033 | changes_need_input | `prev_period changes only within 3 clocks of a change of an input` | 13 (delay 3) | not expressible: the checker has no CP_trig, CS_n, MOSI, OTP_trig, Osc_in, PGOOD_comp, SCK, UVLO_trig, en_from_switch, latch_stat, prev_period, rst_n_pin |
| M1034 | changes_need_input | `fault_count_run changes only within 2 clocks of a change of an input` | 13 (delay 2) | not expressible: the checker has no CP_trig, CS_n, MOSI, OTP_trig, Osc_in, PGOOD_comp, SCK, UVLO_trig, en_from_switch, fault_count_run, latch_stat, rst_n_pin |
| M1035 | pulse_width | `spi_wr_en is high at most 1 clock at a time` | 46 (pulses 46) | not expressible: the checker has no spi_wr_en |
| M1036 | pulse_width | `spi_rd_first is high at most 1 clock at a time` | 24 (pulses 24) | not expressible: the checker has no spi_rd_first |
| M1037 | pulse_width | `spi_rd_byte_done is high at most 1 clock at a time` | 24 (pulses 24) | not expressible: the checker has no spi_rd_byte_done |
| M1038 | min_gap | `PWM_out stays low at least 3 clocks between pulses` | 47099 (gaps 47099) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $rose(PWM_out)) |-> (!$past(PWM_out, 2) && !$past(PWM_out, 3))` |
| M1039 | counter_step | `timestamp_ms steps only by hold, +1` | 103 (steps hold 5228306, inc 103, dec 0, clear 0) | not expressible: the checker has no timestamp_ms |
| M1040 | counter_step | `fault_count_run steps only by hold, +1, clear to 0` | 12 (steps hold 5228396, inc 12, dec 0, clear 1) | not expressible: the checker has no fault_count_run |
| M1041 | counter_bound | `max_on_counts tops out at 83: from there it only holds or returns to 12` | 1954121 (held 1954121) | not expressible: the checker has no max_on_counts |
| M1042 | counter_bound | `timestamp_ms saturates at 53: from there it only holds` | 27804 (held 27804) | not expressible: the checker has no timestamp_ms |
| M1043 | implies_and | `(MISO && !En) -> !en_from_switch_sync_db` | 350 | `(MISO && !En) |-> !en_from_switch_sync_db` |
| M1044 | implies_and | `(MISO && En) -> run_active` | 1700 | `(MISO && En) |-> run_active` |
| M1045 | implies_and | `(MISO && en_from_switch_sync_db) -> run_active` | 1700 | `(MISO && en_from_switch_sync_db) |-> run_active` |
| M1046 | implies_and | `(MISO && !PGOOD_comp) -> !PGOOD` | 150 | not expressible: the checker has no PGOOD_comp |
| M1047 | implies_and | `(!Osc_in && PWM_out) -> En` | 53220 | not expressible: the checker has no Osc_in |
| M1048 | implies_and | `(PWM_out && !Red_LED1) -> !OTP_sync_db` | 1265698 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && (PWM_out && !$past(latch_stat_sync_db)) |-> !OTP_sync_db` |
| M1049 | implies_and | `(!CS_n && !En) -> !en_from_switch_sync_db` | 92421 | not expressible: the checker has no CS_n |
| M1050 | implies_and | `(!PWM_out && (strike_level == 2'd0)) -> !hiccup_active` | 3809463 | not expressible: the checker has no strike_level |
| M1051 | implies_and | `(PWM_out && !Green_LED) -> !ss_active` | 379806 (restated: Green_LED as $past(En)) | `$past(rst_n) && (PWM_out && !$past(En)) |-> !ss_active` |
| M1052 | implies_and | `(PWM_out && Red_LED1) -> OTP_sync_db` | 5876 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && (PWM_out && $past(latch_stat_sync_db)) |-> OTP_sync_db` |
| M1053 | implies_and | `(!Osc_in && PWM_out) -> en_from_switch_sync_db` | 53220 | not expressible: the checker has no Osc_in |
| M1054 | implies_and | `(!En && (fault_reg == 5'd1)) -> hiccup_active` | 100002 | not expressible: the checker has no fault_reg |
| M1055 | implies_and | `(!CS_n && En) -> run_active` | 24500 | not expressible: the checker has no CS_n |
| M1056 | implies_and | `(!En && !hiccup_active) -> !Green_LED` | 3142921 (restated: Green_LED as $past(En)) | `$past(rst_n) && (!En && !hiccup_active) |-> !$past(En)` |
| M1057 | implies_and | `(MISO && !PGOOD) -> !pgood_LED` | 1450 (restated: pgood_LED as $past(switch_supply)) | `$past(rst_n) && (MISO && !PGOOD) |-> !$past(switch_supply)` |
| M1058 | implies_and | `(En && !ss_active) -> Green_LED` | 1954120 (restated: Green_LED as $past(En)) | `$past(rst_n) && (En && !ss_active) |-> $past(En)` |
| M1059 | implies_and | `(PWM_out && PGOOD) -> pgood_LED` | 138840 (restated: pgood_LED as $past(switch_supply)) | `$past(rst_n) && (PWM_out && PGOOD) |-> $past(switch_supply)` |
| M1060 | implies_and | `(!En && !hiccup_active) -> !SS_done` | 3142921 | not expressible: the checker has no SS_done |
| M1061 | implies_and | `(MISO && !En) -> !en_from_switch_sync` | 350 | not expressible: the checker has no en_from_switch_sync |
| M1062 | implies_and | `(!ss_active && !hiccup_active) -> !hiccup_done` | 5097041 | not expressible: the checker has no hiccup_done |
| M1063 | implies_and | `(!En && en_from_switch_sync_db) -> !mosi_filt` | 100005 | not expressible: the checker has no mosi_filt |
| M1064 | implies_and | `(!En && en_from_switch_sync_db) -> !sck_filt` | 100005 | not expressible: the checker has no sck_filt |
| M1065 | implies_and | `(en_from_switch_sync_db && !run_active) -> !sdio_oe` | 131377 | not expressible: the checker has no sdio_oe |
| M1066 | implies_and | `(en_from_switch_sync_db && !run_active) -> !spi_rd_byte_done` | 131377 | not expressible: the checker has no spi_rd_byte_done |
| M1067 | implies_and | `(PWM_out && !run_active) -> !spi_rd_first` | 391195 | not expressible: the checker has no spi_rd_first |
| M1068 | implies_and | `(En && !ss_active) -> SS_done` | 1954120 | not expressible: the checker has no SS_done |
| M1069 | implies_and | `(MISO && !En) -> (clean_run_target == 19'd450000)` | 350 | not expressible: the checker has no clean_run_target |
| M1070 | implies_and | `(!En && en_from_switch_sync_db) -> cs_n_filt` | 100005 | not expressible: the checker has no cs_n_filt |
| M1071 | implies_and | `(!OTP_sync_db && !run_active) -> (duty_count == 8'd49)` | 3224267 | not expressible: the checker has no duty_count |
| M1072 | implies_and | `(!En && !hiccup_active) -> (fault_reg == 5'd0)` | 3142921 | not expressible: the checker has no fault_reg |
| M1073 | implies_and | `(!En && !hiccup_active) -> (strike_level == 2'd0)` | 3142921 | not expressible: the checker has no strike_level |
| M1074 | implies_and | `(!PWM_out && hiccup_active) -> (strike_level == 2'd1)` | 88290 | not expressible: the checker has no strike_level |
| M1075 | implies_and | `(MISO && OTP_sync_db) -> (trip_run == 6'd13)` | 150 | not expressible: the checker has no trip_run |
| M1076 | implies_and | `(MISO && (clean_run_target == 19'd45000)) -> En` | 1700 | not expressible: the checker has no clean_run_target |
| M1077 | implies_and | `(!Osc_in && PWM_out) -> !OTP_sync_db` | 53220 | not expressible: the checker has no Osc_in |
| M1078 | implies_and | `(SCK && !En) -> !en_from_switch_sync_db` | 13600 | not expressible: the checker has no SCK |
| M1079 | implies_and | `(!PWM_out && Green_LED) -> !hiccup_active` | 1093721 (restated: Green_LED as $past(En)) | `$past(rst_n) && (!PWM_out && $past(En)) |-> !hiccup_active` |
| M1080 | implies_and | `(MISO && Red_LED1) -> OTP_sync_db` | 150 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && (MISO && $past(latch_stat_sync_db)) |-> OTP_sync_db` |
| M1081 | implies_and | `(MISO && (clean_run_target == 19'd45000)) -> en_from_switch_sync_db` | 1700 | not expressible: the checker has no clean_run_target |
| M1082 | next_and | `(MISO && !run_active) |=> !En` | 350 | `$past(rst_n) && (MISO && !run_active) |=> !En` |
| M1083 | next_and | `(en_from_switch_sync_db && !run_active) |=> !MISO` | 131377 | `$past(rst_n) && (en_from_switch_sync_db && !run_active) |=> !MISO` |
| M1084 | next_and | `(MISO && en_from_switch_sync_db) |=> En` | 1700 | `$past(rst_n) && (MISO && en_from_switch_sync_db) |=> En` |
| M1085 | next_and | `(MISO && !En) |=> !en_from_switch_sync_db` | 350 | `$past(rst_n) && (MISO && !En) |=> !en_from_switch_sync_db` |
| M1086 | next_and | `(MISO && En) |=> run_active` | 1700 | `$past(rst_n) && (MISO && En) |=> run_active` |
| M1087 | next_and | `(!En && en_from_switch_sync_db) |=> !MISO` | 100005 | `$past(rst_n) && (!En && en_from_switch_sync_db) |=> !MISO` |
| M1088 | next_and | `(MISO && !run_active) |=> !en_from_switch_sync_db` | 350 | `$past(rst_n) && (MISO && !run_active) |=> !en_from_switch_sync_db` |
| M1089 | next_and | `(MISO && en_from_switch_sync_db) |=> run_active` | 1700 | `$past(rst_n) && (MISO && en_from_switch_sync_db) |=> run_active` |
| M1090 | next_and | `(En && !run_active) |=> !MISO` | 31372 | `$past(rst_n) && (En && !run_active) |=> !MISO` |
| M1091 | next_and | `(PWM_out && !Green_LED) |=> !En` | 379806 (restated: Green_LED as $past(En)) | `$past(rst_n) && (PWM_out && !$past(En)) |=> !En` |
| M1092 | next_and | `(!run_active && (clean_run_target == 19'd45000)) |=> !MISO` | 3131422 | not expressible: the checker has no clean_run_target |
| M1093 | next_and | `(MISO && !pgood_LED) |=> !PGOOD` | 1450 (restated: pgood_LED as $past(switch_supply)) | `$past(rst_n) && (MISO && !$past(switch_supply)) |=> !PGOOD` |
| M1094 | next_and | `(!Osc_in && !En) |=> !PWM_out` | 1782162 | not expressible: the checker has no Osc_in |
| M1095 | next_and | `(!PWM_out && Green_LED) |=> En` | 1093720 (restated: Green_LED as $past(En)) | `$past(rst_n) && (!PWM_out && $past(En)) |=> En` |
| M1096 | next_and | `(MISO && pgood_LED) |=> PGOOD` | 600 (restated: pgood_LED as $past(switch_supply)) | `$past(rst_n) && (MISO && $past(switch_supply)) |=> PGOOD` |
| M1097 | next_and | `(!CS_n && !En) |=> !en_from_switch_sync_db` | 92421 | not expressible: the checker has no CS_n |
| M1098 | next_and | `(!PWM_out && (strike_level == 2'd0)) |=> !hiccup_active` | 3809459 | not expressible: the checker has no strike_level |
| M1099 | next_and | `(PWM_out && !Green_LED) |=> !ss_active` | 379806 (restated: Green_LED as $past(En)) | `$past(rst_n) && (PWM_out && !$past(En)) |=> !ss_active` |
| M1100 | next_and | `(PWM_out && Red_LED1) |=> OTP_sync_db` | 5876 (restated: Red_LED1 as $past(latch_stat_sync_db)) | `$past(rst_n) && (PWM_out && $past(latch_stat_sync_db)) |=> OTP_sync_db` |
| M1101 | next_and | `(!PWM_out && SS_done) |=> run_active` | 1073744 | not expressible: the checker has no SS_done |
| M1102 | next_and | `(En && !SS_done) |=> ss_active` | 31368 | not expressible: the checker has no SS_done |
| M1103 | next_and | `(MISO && en_from_switch_sync_db) |=> Green_LED` | 1700 (restated: Green_LED as $past(En)) | `$past(rst_n) && (MISO && en_from_switch_sync_db) |=> $past(En)` |
| M1104 | next_and | `(!ss_active && !run_active) |=> !SS_done` | 3242920 | not expressible: the checker has no SS_done |
| M1105 | next_and | `(MISO && !En) |=> !en_from_switch_sync` | 350 | not expressible: the checker has no en_from_switch_sync |
| M1106 | next_and | `(en_from_switch_sync_db && !run_active) |=> !mosi_filt` | 131377 | not expressible: the checker has no mosi_filt |
| M1107 | next_and | `(en_from_switch_sync_db && !run_active) |=> !sck_filt` | 131377 | not expressible: the checker has no sck_filt |
| M1108 | next_and | `(en_from_switch_sync_db && !run_active) |=> !sdio_oe` | 131377 | not expressible: the checker has no sdio_oe |
| M1109 | next_and | `(en_from_switch_sync_db && !run_active) |=> !spi_rd_byte_done` | 131377 | not expressible: the checker has no spi_rd_byte_done |
| M1110 | next_and | `(PWM_out && !run_active) |=> !spi_rd_first` | 391195 | not expressible: the checker has no spi_rd_first |
| M1111 | next_and | `(En && !ss_active) |=> SS_done` | 1954117 | not expressible: the checker has no SS_done |
| M1112 | next_and | `(MISO && !En) |=> (clean_run_target == 19'd450000)` | 350 | not expressible: the checker has no clean_run_target |
| M1113 | next_and | `(en_from_switch_sync_db && !run_active) |=> cs_n_filt` | 131377 | not expressible: the checker has no cs_n_filt |
| M1114 | next_and | `(!OTP_sync_db && !run_active) |=> (duty_count == 8'd49)` | 3224265 | not expressible: the checker has no duty_count |
| M1115 | next_and | `(!En && !hiccup_active) |=> (fault_reg == 5'd0)` | 3142918 | not expressible: the checker has no fault_reg |
| M1116 | next_and | `(!En && !hiccup_active) |=> (strike_level == 2'd0)` | 3142918 | not expressible: the checker has no strike_level |
| M1117 | next_and | `(MISO && OTP_sync_db) |=> (trip_run == 6'd13)` | 150 | not expressible: the checker has no trip_run |
| M1118 | next_and | `(!CS_n && !run_active) |=> !En` | 92421 | not expressible: the checker has no CS_n |
| M1119 | next_and | `(en_from_switch && !run_active) |=> !MISO` | 3131383 | not expressible: the checker has no en_from_switch |
| M1120 | next_and | `(MISO && !PGOOD_comp) |=> !PGOOD` | 150 | not expressible: the checker has no PGOOD_comp |
| M1121 | cond_const | `!Green_LED -> max_on_counts == 12` | 3242926 (restated: Green_LED as $past(En)) | not expressible: the checker has no max_on_counts |
| M1122 | cond_const | `SS_done -> max_on_counts == 83` | 1954125 | not expressible: the checker has no SS_done, max_on_counts |
| M1123 | cond_const | `PGOOD -> prev_period == 110` | 308295 | not expressible: the checker has no prev_period |
| M1124 | cond_const | `pgood_LED -> prev_period == 110` | 308294 (restated: pgood_LED as $past(switch_supply)) | not expressible: the checker has no prev_period |
| M1125 | cond_const | `OTP_sync_db -> timestamp_ms == 0` | 50028 | not expressible: the checker has no timestamp_ms |
| M1126 | cond_const | `Red_LED1 -> timestamp_ms == 0` | 50027 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no timestamp_ms |
| M1127 | cond_const | `!SS_done -> fault_count_run == 0` | 3274290 | not expressible: the checker has no SS_done, fault_count_run |
| M1128 | cond_const | `PGOOD -> fault_count_run == 0` | 308295 | not expressible: the checker has no fault_count_run |
| M1129 | cond_const | `hiccup_active -> spi_addr == 19` | 100002 | not expressible: the checker has no spi_addr |
| M1130 | cond_const | `CP_trig -> spi_addr == 19` | 732 | not expressible: the checker has no CP_trig, spi_addr |
| M1131 | cond_const | `en_from_switch_sync_db -> spi_wdata == 0` | 2085497 | not expressible: the checker has no spi_wdata |
| M1132 | cond_const | `!PGOOD_comp_sync -> spi_wdata == 0` | 7513 | not expressible: the checker has no PGOOD_comp_sync, spi_wdata |
| M1133 | cond_const | `hiccup_active -> spi_rdata == 49` | 100002 | not expressible: the checker has no spi_rdata |
| M1134 | cond_const | `CP_trig -> spi_rdata == 49` | 732 | not expressible: the checker has no CP_trig, spi_rdata |
| M1135 | cond_eq | `OTP_sync -> duty_count == prev_period` | 12 | not expressible: the checker has no OTP_sync, duty_count, prev_period |
| M1136 | cond_eq | `OTP_sync -> duty_count == spi_wdata` | 12 | not expressible: the checker has no OTP_sync, duty_count, spi_wdata |
| M1137 | cond_eq | `hiccup_active -> duty_count == spi_rdata` | 100002 | not expressible: the checker has no duty_count, spi_rdata |
| M1138 | cond_eq | `CP_trig -> duty_count == spi_rdata` | 732 | not expressible: the checker has no CP_trig, duty_count, spi_rdata |
| M1139 | cond_eq | `OTP_sync -> prev_period == spi_wdata` | 12 | not expressible: the checker has no OTP_sync, prev_period, spi_wdata |
| M1140 | cond_eq | `OTP_sync_db -> timestamp_ms == fault_time` | 50028 | not expressible: the checker has no fault_time, timestamp_ms |
| M1141 | cond_eq | `Red_LED1 -> timestamp_ms == fault_time` | 50027 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no fault_time, timestamp_ms |
| M1142 | cond_eq | `!en_from_switch_sync_db_d -> sup_state == strike_level` | 3142921 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0), en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (sup_state defined on the value combinations the traces reached) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no strike_level |
| M1143 | cond_eq | `!en_from_switch_sync_db_d -> fault_count_run == fault_reg` | 3142921 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no fault_count_run, fault_reg |
| M1144 | cond_eq | `PGOOD -> fault_count_run == fault_reg` | 308295 | not expressible: the checker has no fault_count_run, fault_reg |
| M1145 | cond_load | `OTP_sync |=> duty_count == $past(prev_period)` | 12 | not expressible: the checker has no OTP_sync, duty_count, prev_period |
| M1146 | cond_load | `OTP_sync |=> duty_count == $past(spi_wdata)` | 12 | not expressible: the checker has no OTP_sync, duty_count, spi_wdata |
| M1147 | cond_load | `hiccup_active |=> duty_count == $past(spi_rdata)` | 100002 | not expressible: the checker has no duty_count, spi_rdata |
| M1148 | cond_load | `CP_trig |=> duty_count == $past(spi_rdata)` | 732 | not expressible: the checker has no CP_trig, duty_count, spi_rdata |
| M1149 | cond_load | `OTP_sync |=> prev_period == $past(duty_count)` | 12 | not expressible: the checker has no OTP_sync, duty_count, prev_period |
| M1150 | cond_load | `OTP_sync |=> prev_period == $past(spi_wdata)` | 12 | not expressible: the checker has no OTP_sync, prev_period, spi_wdata |
| M1151 | cond_load | `OTP_sync_db |=> timestamp_ms == $past(fault_time)` | 50027 | not expressible: the checker has no fault_time, timestamp_ms |
| M1152 | cond_load | `Red_LED1 |=> timestamp_ms == $past(fault_time)` | 50026 (restated: Red_LED1 as $past(latch_stat_sync_db)) | not expressible: the checker has no fault_time, timestamp_ms |
| M1153 | cond_load | `!en_from_switch_sync_db |=> sup_state == $past(strike_level)` | 3142915 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | not expressible: the checker has no strike_level |
| M1154 | cond_load | `!en_from_switch_sync_db_d |=> fault_count_run == $past(fault_reg)` | 3142918 (restated: en_from_switch_sync_db_d as $past(en_from_switch_sync_db) (en_from_switch_sync_db_d defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no fault_count_run, fault_reg |
| M1155 | cond_load | `PGOOD |=> fault_count_run == $past(fault_reg)` | 308294 | not expressible: the checker has no fault_count_run, fault_reg |
| M1156 | cond_load | `OTP_sync |=> spi_wdata == $past(duty_count)` | 12 | not expressible: the checker has no OTP_sync, duty_count, spi_wdata |
| M1157 | cond_load | `OTP_sync |=> spi_wdata == $past(prev_period)` | 12 | not expressible: the checker has no OTP_sync, prev_period, spi_wdata |
| M1158 | cond_load | `hiccup_active |=> spi_rdata == $past(duty_count)` | 100002 | not expressible: the checker has no duty_count, spi_rdata |
| M1159 | cond_load | `CP_trig |=> spi_rdata == $past(duty_count)` | 732 | not expressible: the checker has no CP_trig, duty_count, spi_rdata |
| M1160 | change_follows | `MISO changes only 1 clock after a change of sck_filt` | 50 (delay 1) | not expressible: the checker has no sck_filt |
| M1161 | change_follows | `CP_sync changes only 2 clocks after a change of PWM_out` | 30 (delay 2) | not expressible: the checker has no CP_sync |
| M1162 | change_follows | `CP_sync changes only 3 clocks after a change of Osc_sync` | 30 (delay 3) | not expressible: the checker has no CP_sync |
| M1163 | change_follows | `sck_filt changes only 8 clocks after a change of sck_sync (and after every one)` | 2048 (delay 8) | not expressible: the checker has no sck_filt, sck_sync |
| M1164 | change_follows | `cs_n_filt changes only 8 clocks after a change of cs_n_sync (and after every one)` | 58 (delay 8) | not expressible: the checker has no cs_n_filt, cs_n_sync |
| M1165 | change_follows | `mosi_filt changes only 8 clocks after a change of mosi_sync (and after every one)` | 290 (delay 8) | not expressible: the checker has no mosi_filt, mosi_sync |
| M1166 | change_follows | `duty_count changes only 1 clock after a change of Osc_sync` | 10 (delay 1) | not expressible: the checker has no duty_count |
| M1167 | change_follows | `duty_count changes only 3 clocks after a change of Osc_in` | 10 (delay 3) | not expressible: the checker has no Osc_in, duty_count |
| M1168 | change_follows | `prev_period changes only 0 clocks after a change of PWM_out` | 15 (delay 0) | not expressible: the checker has no prev_period |
| M1169 | change_follows | `prev_period changes only 1 clock after a change of Osc_sync` | 15 (delay 1) | not expressible: the checker has no prev_period |
| M1170 | change_follows | `spi_wdata changes only 0 clocks after a change of spi_wr_en` | 46 (delay 0) | not expressible: the checker has no spi_wdata, spi_wr_en |
| M1171 | change_follows | `spi_wdata changes only 1 clock after a change of sck_filt` | 46 (delay 1) | not expressible: the checker has no sck_filt, spi_wdata |
| M1172 | cond_step | `(CP_trig && Osc_sync) |=> fault_count_run == $past(fault_count_run) + 1` | 12 | not expressible: the checker has no CP_trig, fault_count_run |
| M1173 | cond_step | `spi_wr_en |=> spi_addr == $past(spi_addr) + 1` | 46 | not expressible: the checker has no spi_addr, spi_wr_en |
| M1174 | cond_step | `spi_rd_byte_done |=> spi_addr == $past(spi_addr) + 1` | 24 | not expressible: the checker has no spi_addr, spi_rd_byte_done |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>22 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | eq | `PGOOD == switch_supply` | 5228415 | `PGOOD == switch_supply` | a_switch_supply_is_pgood | implied |
| L2 | implies | `PGOOD -> run_active` | 308295 | `PGOOD |-> run_active` | a_pgood_only_running | implied |
| L3 | implies | `Green_LED -> en_from_switch_sync_db_d` | 1985489 | `$past(rst_n) && out_of_reset && $past(En) |-> $past(en_from_switch_sync_db)` | a_en_gated_by_faults | implied |
| L4 | implies | `ss_active -> (sup_state == 2'd1)` | 31372 | `ss_active |-> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd1)` | no assertion | true by construction |
| L5 | implies | `(sup_state == 2'd0) -> !En` | 3142921 | `(((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd0) |-> !En` | no assertion | true by construction |
| L6 | implies | `(sup_state == 2'd1) -> ss_active` | 31372 | `(((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd1) |-> ss_active` | no assertion | true by construction |
| L7 | implies | `(sup_state == 2'd2) -> En` | 1954120 | `(((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd2) |-> En` | no assertion | true by construction |
| L8 | implies | `(sup_state == 2'd2) -> run_active` | 1954120 | `(((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd2) |-> run_active` | a_en_only_switching_states | implied |
| L9 | implies | `(sup_state == 2'd3) -> !En` | 100002 | `(((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd3) |-> !En` | no assertion | true by construction |
| L10 | implies | `(sup_state == 2'd3) -> hiccup_active` | 100002 | `(((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd3) |-> hiccup_active` | no assertion | true by construction |
| L11 | implies | `!en_from_switch_sync_db -> !en_switch_rise` | 3142918 | `$past(rst_n) && out_of_reset && !en_from_switch_sync_db |-> !$rose(en_from_switch_sync_db)` | no assertion | true by construction |
| L12 | mutex | `never Green_LED and Red_LED1 together` | 50027 | `$past(rst_n) |-> (!($past(En) && $past(latch_stat_sync_db)))` | a_en_gated_by_faults | implied |
| L13 | next | `En |=> Green_LED` | 1985489 | `$past(rst_n) && En |=> $past(En)` | no assertion | true by construction |
| L14 | next | `!En |=> !Green_LED` | 3242920 | `$past(rst_n) && !En |=> !$past(En)` | no assertion | true by construction |
| L15 | next | `PGOOD |=> pgood_LED` | 308294 | `$past(rst_n) && PGOOD |=> $past(switch_supply)` | a_switch_supply_is_pgood | implied |
| L16 | next | `!PGOOD |=> !pgood_LED` | 4920115 | `$past(rst_n) && !PGOOD |=> !$past(switch_supply)` | a_switch_supply_is_pgood | implied |
| L17 | next | `!Osc_sync |=> !PWM_out` | 2873022 | `$past(rst_n) && !Osc_sync |=> !PWM_out` | a_pwm_only_when_modulator | implied but after an unsampled reset pulse |
| L18 | next | `en_from_switch_sync_db |=> en_from_switch_sync_db_d` | 2085494 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && en_from_switch_sync_db |=> (!(out_of_reset) || ($past(en_from_switch_sync_db)))` | no assertion | true by construction |
| L19 | next | `!en_from_switch_sync_db |=> !en_from_switch_sync_db_d` | 3142915 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && !en_from_switch_sync_db |=> (!(out_of_reset) || (!$past(en_from_switch_sync_db)))` | no assertion | true by construction |
| L20 | holds_until | `!PWM_out, once true, ends only on the clock after Osc_sync` | 3956841 | `$past(rst_n) && !PWM_out && !Osc_sync |=> !PWM_out` | a_pwm_only_when_modulator | implied but after an unsampled reset pulse |
| L21 | implies_and | `(En && !ss_active) -> run_active` | 1954120 | `(En && !ss_active) |-> run_active` | a_en_only_switching_states | implied |
| L22 | next_and | `(!ss_active && !run_active) |=> !Green_LED` | 3242920 | `$past(rst_n) && (!ss_active && !run_active) |=> !$past(En)` | a_en_only_switching_states | implied |

</details>

## Stimulus pace

Since: candidates that most likely say only how the stimulus is paced: the same rule holds on an input that drives the signal (its changes follow that input's), so the traces cannot tell the design's rule from the stimulus's pace. Listed apart and not judged; a shadow profile with a faster or slower input is what would tell them apart.

<details><summary>27 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Why |
|---|---|---|---:|---|---|
| P1 | eventually | `En is followed by (duty_count == 8'd46) within the run (longest wait 102716)` | 102826 | not expressible as drafted: the longest wait (102716 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P2 | eventually | `En is followed by (duty_count == 8'd86) within the run (longest wait 103147)` | 103220 | not expressible as drafted: the longest wait (103147 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P3 | eventually | `En is followed by (duty_count == 8'd99) within the run (longest wait 102827)` | 103146 | not expressible as drafted: the longest wait (102827 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P4 | eventually | `Green_LED is followed by (duty_count == 8'd46) within the run (longest wait 102715)` | 102825 | not expressible as drafted: the longest wait (102715 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P5 | eventually | `Green_LED is followed by (duty_count == 8'd86) within the run (longest wait 103146)` | 103219 | not expressible as drafted: the longest wait (103146 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P6 | eventually | `Green_LED is followed by (duty_count == 8'd99) within the run (longest wait 102826)` | 103145 | not expressible as drafted: the longest wait (102826 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P7 | eventually | `en_from_switch_sync_db is followed by (duty_count == 8'd46) within the run (longest wait 102717)` | 102827 | not expressible as drafted: the longest wait (102717 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P8 | eventually | `en_from_switch_sync_db is followed by (duty_count == 8'd86) within the run (longest wait 103148)` | 103221 | not expressible as drafted: the longest wait (103148 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P9 | eventually | `en_from_switch_sync_db is followed by (duty_count == 8'd99) within the run (longest wait 102828)` | 103147 | not expressible as drafted: the longest wait (102828 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P10 | eventually | `ss_active is followed by (duty_count == 8'd46) within the run (longest wait 102716)` | 7873 | not expressible as drafted: the longest wait (102716 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P11 | eventually | `ss_active is followed by (duty_count == 8'd86) within the run (longest wait 103147)` | 7873 | not expressible as drafted: the longest wait (103147 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P12 | eventually | `ss_active is followed by (duty_count == 8'd99) within the run (longest wait 102827)` | 7873 | not expressible as drafted: the longest wait (102827 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P13 | eventually | `run_active is followed by (duty_count == 8'd46) within the run (longest wait 94843)` | 94953 | not expressible as drafted: the longest wait (94843 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P14 | eventually | `run_active is followed by (duty_count == 8'd86) within the run (longest wait 95274)` | 95347 | not expressible as drafted: the longest wait (95274 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P15 | eventually | `run_active is followed by (duty_count == 8'd99) within the run (longest wait 94954)` | 95273 | not expressible as drafted: the longest wait (94954 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P16 | eventually | `SS_done is followed by (duty_count == 8'd46) within the run (longest wait 94844)` | 94954 | not expressible as drafted: the longest wait (94844 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P17 | eventually | `SS_done is followed by (duty_count == 8'd86) within the run (longest wait 95275)` | 95348 | not expressible as drafted: the longest wait (95275 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P18 | eventually | `SS_done is followed by (duty_count == 8'd99) within the run (longest wait 94955)` | 95274 | not expressible as drafted: the longest wait (94955 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P19 | eventually | `(sup_state == 2'd1) is followed by (duty_count == 8'd46) within the run (longest wait 102716)` | 7873 | not expressible as drafted: the longest wait (102716 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P20 | eventually | `(sup_state == 2'd1) is followed by (duty_count == 8'd86) within the run (longest wait 103147)` | 7873 | not expressible as drafted: the longest wait (103147 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P21 | eventually | `(sup_state == 2'd1) is followed by (duty_count == 8'd99) within the run (longest wait 102827)` | 7873 | not expressible as drafted: the longest wait (102827 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P22 | eventually | `(sup_state == 2'd2) is followed by (duty_count == 8'd46) within the run (longest wait 94843)` | 94953 | not expressible as drafted: the longest wait (94843 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P23 | eventually | `(sup_state == 2'd2) is followed by (duty_count == 8'd86) within the run (longest wait 95274)` | 95347 | not expressible as drafted: the longest wait (95274 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P24 | eventually | `(sup_state == 2'd2) is followed by (duty_count == 8'd99) within the run (longest wait 94954)` | 95273 | not expressible as drafted: the longest wait (94954 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P25 | eventually | `en_from_switch_sync_db_d is followed by (duty_count == 8'd46) within the run (longest wait 102716)` | 102826 | not expressible as drafted: the longest wait (102716 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P26 | eventually | `en_from_switch_sync_db_d is followed by (duty_count == 8'd86) within the run (longest wait 103147)` | 103220 | not expressible as drafted: the longest wait (103147 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |
| P27 | eventually | `en_from_switch_sync_db_d is followed by (duty_count == 8'd99) within the run (longest wait 102827)` | 103146 | not expressible as drafted: the longest wait (102827 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | duty_count changes only after a change of Osc_in; the wait is the stimulus's |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `duty_count` | internal | 8 | M12, M95, M172, M177, M195, M209, M216, M219, M233, M235, M245, M247, M257, M259, M279, M471, M547, M558, M568, M577, M584, M586, M588, M595, M597, M599, M606, M608, M621, M854, M855, M856, M858, M859, M860, M983, M1015, M1071, M1114, M1166, P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11, P12, P13, P14, P15, P19, P20, P21, P22, P23, P24, P25, P26, P27, N9, N37, N54, N58 | M79, M94, M96, M97, M98, M99, M163, M188, M210, M211, M212, M213, M214, M215, M217, M218, M220, M221, M222, M223, M224, M225, M226, M227, M228, M229, M230, M231, M232, M234, M236, M237, M238, M239, M240, M241, M242, M243, M244, M246, M248, M249, M250, M251, M252, M253, M254, M255, M256, M258, M260, M264, M294, M300, M304, M309, M310, M316, M347, M452, M459, M490, M559, M560, M561, M562, M563, M564, M565, M566, M567, M569, M570, M571, M572, M573, M574, M575, M576, M578, M579, M580, M581, M582, M583, M585, M587, M589, M590, M591, M592, M593, M594, M596, M598, M600, M601, M602, M603, M604, M605, M607, M609, M632, M643, M653, M662, M668, M850, M851, M852, M853, M857, M861, M862, M863, M864, M865, M982, M1014, M1032, M1135, M1136, M1137, M1138, M1145, M1146, M1147, M1148, M1149, M1156, M1158, M1159, M1167, P16, P17, P18, N42, N51, N52, N53, N55, N56, N57, N59 | no definition over the checker's ports was found |
| `mosi_filt` | internal | 1 | M278, M287, M535, M536, M537, M546, M553, M620, M626, M687, M702, M710, M725, M731, M753, M768, M777, M787, M802, M817, M879, M893, M906, M932, M1063, M1106 | M21, M25, M26, M38, M48, M49, M232, M244, M256, M402, M450, M484, M534, M538, M539, M583, M594, M605, M642, M650, M678, M740, M778, M779, M780, M781, M782, M828, M843, M851, M857, M868, M914, M924, M964, M968, M978, M979, M1010, M1011, M1165, N42, N49 | no definition over the checker's ports was found |
| `sdio_oe` | internal | 1 | M158, M280, M290, M441, M651, M652, M654, M658, M699, M705, M722, M728, M736, M765, M773, M797, M814, M823, M888, M903, M911, M944, M969, M1000, M1065, M1108 | M25, M27, M32, M48, M50, M56, M308, M309, M391, M408, M438, M517, M528, M539, M562, M572, M633, M644, M647, M648, M649, M650, M653, M655, M656, M657, M659, M741, M747, M775, M781, M840, M849, M865, M874, M920, M921, M927, M996, M1027 | no definition over the checker's ports was found |
| `fault_reg` | internal | 5 | M117, M175, M180, M204, M268, M289, M370, M474, M613, M675, M696, M719, M762, M794, M811, M885, M900, M912, M915, M917, M941, M951, M1054, M1072, M1115 | M91, M97, M104, M111, M114, M127, M128, M129, M130, M131, M166, M208, M236, M248, M260, M262, M265, M291, M292, M293, M294, M295, M350, M357, M455, M462, M495, M587, M598, M609, M627, M628, M837, M913, M914, M916, M918, M919, M920, M1143, M1144, M1154, M1155 | no definition over the checker's ports was found |
| `SS_done` | internal | 1 | M197, M205, M281, M414, M419, M468, M548, M555, M556, M622, M824, M825, M826, M829, M830, M835, M836, M1060, M1068, M1101, M1102, M1104, M1111, N11 | M44, M827, M828, M831, M832, M833, M834, M837, M838, M839, M840, M987, M1122, M1127, P16, P17, P18 | no definition over the checker's ports was found |
| `fault_time` | internal | 24 | M173, M178, M202, M267, M288, M368, M472, M612, M674, M693, M716, M759, M792, M808, M866, M869, M871, M884, M899, M938, M950 | M82, M94, M101, M108, M114, M115, M116, M164, M207, M234, M246, M258, M261, M262, M263, M264, M265, M292, M295, M348, M355, M453, M460, M493, M585, M596, M607, M610, M611, M834, M867, M868, M870, M872, M873, M874, M1140, M1141, M1151, M1152 | no definition over the checker's ports was found |
| `strike_level` | internal | 2 | M83, M692, M715, M758, M791, M807, M841, M844, M846, M883, M898, M937, M949, M1050, M1073, M1074, M1098, M1116, M1142, M1153 | M78, M79, M80, M81, M82, M84, M85, M86, M87, M88, M185, M206, M207, M208, M261, M291, M557, M610, M611, M627, M628, M833, M842, M843, M845, M847, M848, M849 | no definition over the checker's ports was found |
| `sck_filt` | internal | 1 | M679, M686, M701, M709, M724, M730, M752, M767, M786, M801, M816, M878, M892, M905, M931, M1064, M1107, M1160 | M30, M54, M64, M67, M299, M307, M380, M401, M428, M506, M521, M522, M523, M524, M525, M527, M631, M640, M646, M676, M739, M744, M775, M776, M778, M827, M842, M850, M867, M913, M923, M962, M965, M968, M976, M977, M989, M991, M993, M1008, M1009, M1021, M1023, M1163, M1171 | no definition over the checker's ports was found |
| `spi_rd_byte_done` | internal | 1 | M680, M698, M704, M721, M727, M734, M764, M771, M796, M813, M822, M887, M902, M910, M943, M1037, M1066, M1109 | M26, M28, M33, M49, M51, M57, M66, M69, M305, M306, M307, M308, M383, M390, M407, M425, M503, M523, M645, M646, M647, M659, M746, M780, M839, M848, M863, M873, M919, M926, M996, M997, M1027, M1028, M1174 | no definition over the checker's ports was found |
| `spi_rd_first` | internal | 1 | M697, M703, M720, M726, M733, M763, M770, M795, M812, M821, M886, M901, M909, M942, M1036, M1067, M1110 | M21, M22, M23, M25, M26, M27, M28, M30, M31, M32, M33, M38, M39, M40, M41, M42, M48, M49, M50, M51, M54, M55, M56, M57, M64, M65, M66, M67, M68, M69, M304, M377, M382, M389, M406, M423, M437, M501, M516, M525, M538, M560, M571, M637, M638, M639, M640, M641, M642, M643, M644, M656, M745, M779, M838, M847, M862, M872, M918, M925, M994, M995, M1025, M1026 | no definition over the checker's ports was found |
| `CS_n` | input | 1 | M190, M199, M270, M282, M343, M378, M426, M429, M430, M431, M970, M1001, M1049, M1055, M1097, M1118 | M155, M215, M225, M237, M249, M341, M342, M344, M379, M380, M381, M382, M383, M427, M428, M432, M973, M975, M976, M978, M994, M1004, M1006, M1008, M1010, M1025, M1031, M1032, M1033, M1034, N51 | no definition over the checker's ports was found |
| `hiccup_done` | internal | 1 | M464, M467, M479, M554, M690, M713, M756, M789, M805, M819, M881, M896, M908, M935, M1062, N1 | M206, M341, M360, M364, M442, M557, M831, M845, M870, M916 | no definition over the checker's ports was found |
| `cs_n_filt` | internal | 1 | M194, M201, M277, M286, M365, M440, M530, M531, M532, M545, M552, M619, M625, M1070, M1113 | M41, M64, M65, M66, M161, M184, M220, M231, M243, M255, M364, M366, M374, M422, M449, M483, M500, M522, M526, M527, M528, M529, M533, M569, M582, M593, M604, M641, M677, M963, M974, M977, M995, M1005, M1009, M1011, M1026, M1164, N47, N59 | no definition over the checker's ports was found |
| `max_on_counts` | internal | 7 | M10, M11, M89, M980, M981, M1012, M1013, M1041, M1121, N4, N5, N6, N7, N8, N19 | M78, M90, M91, M92, M93, M1031, M1122 | no definition over the checker's ports was found |
| `trip_run` | internal | 6 | M19, M20, M119, M314, M315, M681, M682, M737, M738, M774, M922, M952, M1075, M1117 | M85, M124, M128, M138, M139, M186, M211, M221, M310, M311, M312, M313, M316, M317, M318, M319, M320, M321, M323, M329, M335, M359, M488, M498, M563, M573, M660, M661, M662, M663, M664, M665, M666, M667, M668, M669, M670, M671, M672, M673, M742, M748, M776, M782, M921, M923, M924, M925, M926, M927, N47, N48, N49, N50 | no definition over the checker's ports was found |
| `cs_n_sync` | internal | 1 | M193, M200, M275, M284, M361, M439, M504, M508, M509, M510, M543, M550, M617, M623 | M42, M67, M68, M69, M155, M160, M183, M218, M229, M241, M253, M360, M362, M373, M421, M447, M499, M505, M506, M507, M511, M521, M567, M580, M591, M602, M638, M677, M963, M979, M1007, M1164, N48, N60 | no definition over the checker's ports was found |
| `PGOOD_comp_sync` | internal | 1 | M171, M192, M274, M356, M476, M491, M492, M494, M542, M616, M960, M961, N27, N41 | M153, M159, M217, M228, M240, M252, M297, M354, M355, M357, M358, M359, M417, M446, M493, M495, M496, M497, M498, M579, M590, M601, M629, M661, M667, M1132 | no definition over the checker's ports was found |
| `CP_trig` | input | 1 | M162, M165, M392, M393, M394, M395, M396, M400, M403, M404, M445, M451, M454 | M149, M159, M160, M161, M163, M164, M166, M397, M398, M399, M401, M402, M405, M406, M407, M408, M446, M447, M448, M449, M450, M452, M453, M455, M456, M1031, M1032, M1033, M1034, M1130, M1134, M1138, M1148, M1159, M1172 | no definition over the checker's ports was found |
| `window_trip` | internal | 1 | M351, M352, M367, M691, M714, M757, M790, M806, M882, M897, M936, N2 | M263, M293, M342, M345, M353, M354, M444, M456, M489, M832 | no definition over the checker's ports was found |
| `CP_sync` | internal | 1 | M273, M469, M475, M481, M485, M486, M541, M615, M1161, M1162 | M21, M22, M23, M24, M25, M26, M27, M28, M29, M30, M31, M32, M33, M149, M182, M183, M184, M185, M186, M187, M227, M239, M251, M353, M371, M385, M433, M457, M482, M483, M484, M487, M488, M489, M507, M512, M529, M534, M578, M589, M600, M648, M660, M666, M739, M740, M986 | no definition over the checker's ports was found |
| `mosi_sync` | internal | 1 | M276, M285, M513, M514, M515, M544, M551, M618, M624, M743 | M22, M27, M28, M39, M50, M51, M156, M230, M242, M254, M399, M448, M482, M512, M516, M517, M581, M592, M603, M639, M649, M678, M744, M745, M746, M747, M748, M964, M965, M975, M1006, M1007, M1165, N50 | no definition over the checker's ports was found |
| `PGOOD_comp` | input | 1 | M346, M349, M458, M461, M1046, M1120, N28, N29, N38, N39 | M153, M182, M347, M348, M350, M457, M459, M460, M462, M1031, M1032, M1033, M1034 | no definition over the checker's ports was found |
| `prev_period` | internal | 8 | M13, M102, M984, M1016, M1017, M1123, M1124, M1168, M1169 | M77, M80, M100, M101, M103, M104, M105, M106, M107, M985, M1033, M1135, M1139, M1145, M1149, M1150, M1157 | no definition over the checker's ports was found |
| `MOSI` | input | 1 | M271, M283, M384, M387, M388, M434, M435, M436 | M156, M226, M238, M250, M385, M386, M389, M390, M391, M433, M437, M438, M1031, M1032, M1033, M1034, N60 | no definition over the checker's ports was found |
| `Osc_in` | input | 1 | M148, M443, M957, M1047, M1053, M1077, M1094, N10 | M345, M442, M444, M982, M985, M1014, M1031, M1032, M1033, M1034, M1167 | no definition over the checker's ports was found |
| `clean_run_target` | internal | 19 | M121, M955, M1069, M1076, M1081, M1092, M1112 | M88, M93, M99, M107, M113, M116, M126, M131, M133, M135, M137, M139, M141, M169, M214, M224, M303, M313, M321, M325, M327, M331, M333, M334, M335, M336, M337, M338, M339, M566, M576, M636, M665, M673, M998, N32, N34, N35, N36, N57 | no definition over the checker's ports was found |
| `timestamp_ms` | internal | 24 | M14, M109, M1039, M1042, M1125, M1126 | M81, M100, M108, M110, M111, M112, M113, M1140, M1141, M1151, M1152 | no definition over the checker's ports was found |
| `spi_integrity_ok` | internal | 1 | M466, M735, M772, M999, M1030 | M210, M318, M322, M328, M334, M344, M358, M362, M366, M432, M487, M497, M511, M533, M561, M657, M670, M853, M864, M998, M1029 | no definition over the checker's ports was found |
| `fault_count_run` | internal | 5 | M15, M1018, M1019, M1040, M1128 | M90, M96, M103, M110, M122, M123, M124, M125, M126, M986, M987, M1034, M1127, M1143, M1144, M1154, M1155, M1172 | no definition over the checker's ports was found |
| `en_from_switch_sync` | internal | 1 | M189, M478, M945, M1061, M1105 | M45, M181, M463, N13, N44, N45, N53 | no definition over the checker's ports was found |
| `OTP_sync` | internal | 1 | M411, M416, M946, M959 | M34, M37, M38, M39, M40, M43, M44, M45, M46, M47, M48, M49, M50, M51, M52, M53, M54, M55, M56, M57, M73, M74, M150, M151, M152, M187, M188, M372, M386, M397, M409, M417, M490, M1135, M1136, M1139, M1145, M1146, M1149, M1150, M1156, M1157, N14 | no definition over the checker's ports was found |
| `spi_addr` | internal | 7 | M16, M118, M1129, N20 | M84, M105, M122, M127, M132, M133, M988, M989, M1020, M1021, M1130, M1173, M1174 | no definition over the checker's ports was found |
| `spi_wr_en` | internal | 1 | M732, M769, M1035 | M23, M24, M29, M32, M33, M34, M37, M40, M41, M42, M43, M44, M45, M46, M47, M52, M53, M56, M57, M66, M69, M296, M297, M298, M299, M300, M301, M302, M303, M317, M381, M405, M410, M424, M496, M502, M524, M559, M570, M629, M630, M631, M632, M633, M634, M635, M636, M655, M669, M852, M861, M990, M991, M1022, M1023, M1024, M1170, M1173 | no definition over the checker's ports was found |
| `SCK` | input | 1 | M375, M376, M1078 | M154, M296, M305, M371, M372, M373, M374, M377, M421, M422, M423, M424, M425, M988, M990, M992, M997, M1020, M1022, M1028, M1031, M1032, M1033, M1034 | no definition over the checker's ports was found |
| `en_switch_rise` | internal | 1 | M157, N17, N18 | N12, N13, N14, N15, N16 | no definition over the checker's ports was found |
| `Red_LED1` | output | 1 | M145, M146, M147 | M150 | a registered copy is restated with $past |
| `hiccup_base` | internal | 20 | M120, M953 | M86, M92, M98, M106, M112, M115, M125, M129, M132, M134, M136, M138, M140, M167, M212, M222, M301, M311, M319, M322, M323, M324, M325, M326, M327, M330, M332, M336, M338, M564, M574, M634, M663, M671, N31, N32, N33, N35, N43, N44, N55 | no definition over the checker's ports was found |
| `spi_wdata` | internal | 8 | M17, M1131 | M134, M135, M992, M993, M1024, M1132, M1136, M1139, M1146, M1150, M1156, M1157, M1170, M1171 | no definition over the checker's ports was found |
| `spi_rdata` | internal | 8 | M18, M1133 | M77, M123, M136, M137, M1134, M1137, M1138, M1147, M1148, M1158, M1159 | no definition over the checker's ports was found |
| `pgood_LED` | output | 1 | M143, M144 | - | a registered copy is restated with $past |
| `cycles_per_step` | internal | 7 | M954 | M87, M130, M140, M141, M168, M213, M223, M302, M312, M320, M324, M326, M328, M329, M330, M331, M332, M333, M337, M339, M565, M575, M635, M664, M672, N31, N33, N34, N36, N56 | no definition over the checker's ports was found |
| `en_from_switch` | input | 1 | M1119 | M167, M168, M169, M181, M409, M410, M463, M1029, M1031, M1032, M1033, M1034, N12, N43, N45, N52 | no definition over the checker's ports was found |
| `Red_LED2` | output | 1 | M71 | M151 | no definition over the checker's ports was found |
| `Red_LED3` | output | 1 | M72 | M152 | no definition over the checker's ports was found |
| `Green_LED` | output | 1 | M142 | - | a registered copy is restated with $past |
| `fault_count_ss` | internal | 6 | M3 | - | no definition over the checker's ports was found |
| `fault_reg_read_done` | internal | 1 | M4 | - | no definition over the checker's ports was found |
| `max_on_limit` | internal | 7 | M9 | - | no definition over the checker's ports was found |
| `max_strikes` | internal | 2 | M8 | - | no definition over the checker's ports was found |
| `sdio_out` | internal | 1 | M70 | - | no definition over the checker's ports was found |
| `spi_abort` | internal | 1 | M5 | - | no definition over the checker's ports was found |
| `trip_ss` | internal | 6 | M7 | - | no definition over the checker's ports was found |
| `window_trip_SS` | internal | 1 | M2 | - | no definition over the checker's ports was found |
| `sck_sync` | internal | 1 | - | M31, M55, M65, M68, M154, M298, M306, M379, M398, M427, M499, M500, M501, M502, M503, M505, M526, M630, M637, M645, M676, M741, M742, M962, M973, M974, M1004, M1005, M1163 | no definition over the checker's ports was found |
| `OTP_trig` | input | 1 | - | M1031, M1032, M1033, M1034 | no definition over the checker's ports was found |
| `UVLO_trig` | input | 1 | - | M1031, M1032, M1033, M1034 | no definition over the checker's ports was found |
| `latch_stat` | input | 1 | - | M1031, M1032, M1033, M1034 | no definition over the checker's ports was found |
| `rst_n_pin` | input | 1 | - | M1031, M1032, M1033, M1034 | no definition over the checker's ports was found |
| `UVLO_sync` | internal | 1 | - | M73, N15 | no definition over the checker's ports was found |
| `latch_stat_sync` | internal | 1 | - | M74, N16 | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- values held on at most 2 counted clocks: `window_trip == 1` (1 clock, testbench clock 4948938); `hiccup_done == 1` (2 clocks, testbench clock 5048940, testbench clock 5048941)

- two values together on at most 2 counted clocks: `CP_sync == 1 && hiccup_active == 1` (1 clock, testbench clock 4948939); `CP_sync == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `CP_trig == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `CS_n == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `En == 0 && Green_LED == 1` (1 clock, testbench clock 4948939); `En == 0 && SS_done == 1` (1 clock, testbench clock 4948939); `En == 0 && hiccup_done == 1` (1 clock, testbench clock 5048940); `En == 1 && hiccup_done == 1` (1 clock, testbench clock 5048941); `En == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `Green_LED == 1 && hiccup_active == 1` (1 clock, testbench clock 4948939); `Green_LED == 1 && sup_state == 3` (1 clock, testbench clock 4948939); `Green_LED == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `MISO == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `MOSI == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `OTP_sync == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `OTP_sync_db == 0 && spi_integrity_ok == 1` (1 clock, testbench clock 5227183); `OTP_sync_db == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `OTP_sync_db == 1 && spi_rd_byte_done == 1` (1 clock, testbench clock 5164282); `OTP_sync_db == 1 && spi_rd_first == 1` (1 clock, testbench clock 5163857); `Osc_in == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `Osc_sync == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `PGOOD == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `PGOOD_comp == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `PGOOD_comp_sync == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `PWM_out == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `Red_LED1 == 0 && spi_integrity_ok == 1` (1 clock, testbench clock 5227183); `Red_LED1 == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `Red_LED1 == 1 && spi_rd_byte_done == 1` (1 clock, testbench clock 5164282); `Red_LED1 == 1 && spi_rd_first == 1` (1 clock, testbench clock 5163857); `SCK == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `SS_done == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `cs_n_filt == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `cs_n_sync == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `en_from_switch == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `en_from_switch_sync == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `en_from_switch_sync_db == 1 && window_trip == 1` (1 clock, testbench clock 4948938); `hiccup_active == 0 && hiccup_done == 1` (1 clock, testbench clock 5048941); `hiccup_active == 0 && window_trip == 1` (1 clock, testbench clock 4948938); `hiccup_active == 1 && SS_done == 1` (1 clock, testbench clock 4948939); `hiccup_active == 1 && hiccup_done == 1` (1 clock, testbench clock 5048940)

- input combinations never reached: `CP_trig == 1 && PGOOD_comp == 0`; `CP_trig == 1 && en_from_switch == 0`; `CP_trig == 1 while sup_state == 0`; `CP_trig == 1 while sup_state == 1`; `CP_trig == 1 while sup_state == 3`; `CS_n == 0 && CP_trig == 1`; `CS_n == 0 while sup_state == 1`; `CS_n == 0 while sup_state == 3`; `MOSI == 1 && CP_trig == 1`; `MOSI == 1 while sup_state == 1`; `MOSI == 1 while sup_state == 3`; `PGOOD_comp == 0 && en_from_switch == 0`; `PGOOD_comp == 0 while sup_state == 0`; `PGOOD_comp == 0 while sup_state == 1`; `PGOOD_comp == 0 while sup_state == 3`; `SCK == 1 && CP_trig == 1`; `SCK == 1 && CS_n == 1`; `SCK == 1 while sup_state == 1`; `SCK == 1 while sup_state == 3`; `en_from_switch == 0 while sup_state == 1`; `en_from_switch == 0 while sup_state == 2`; `en_from_switch == 0 while sup_state == 3`

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | constant | `hiccup_done is always 0` | 5228415 | 1 time | E26 | not expressible: the checker has no hiccup_done |
| N2 | constant | `window_trip is always 0` | 5228415 | 1 time | E25 | not expressible: the checker has no window_trip |
| N3 | constant | `en_switch_rise is always 0` | 5228415 (restated: en_switch_rise as $rose(en_from_switch_sync_db)) | 3 times | E7, E17, E23 | `$past(rst_n) && out_of_reset |-> ($rose(en_from_switch_sync_db) == 1'd0)` |
| N4 | changes_only_when | `max_on_counts changes only on the clock after ss_active` | 285 | 1 time | E25 | not expressible: the checker has no max_on_counts |
| N5 | changes_only_when | `max_on_counts changes only on the clock after (sup_state == 2'd1)` | 285 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | 1 time | E25 | not expressible: the checker has no max_on_counts |
| N6 | changes_with | `max_on_counts changes only on a clock where ss_active` | 285 | 1 time | E25 | not expressible: the checker has no max_on_counts |
| N7 | changes_with | `max_on_counts changes only on a clock where (sup_state == 2'd1)` | 285 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | 1 time | E25 | not expressible: the checker has no max_on_counts |
| N8 | change_follows | `max_on_counts changes only 1 clock after a change of Osc_sync` | 285 (delay 1) | 1 time | E25 | not expressible: the checker has no max_on_counts |
| N9 | sticky | `(duty_count == 8'd49) stays true until reset` | 5227384 (rises 6) | 1 time | E19 | not expressible: the checker has no duty_count |
| N10 | holds_until | `Red_LED1, once true, ends only on the clock after !Osc_in` | 50027 (ends 5; restated: Red_LED1 as $past(latch_stat_sync_db)) | 1 time | E6 | not expressible: the checker has no Osc_in |
| N11 | past | `run_active == $past(SS_done)` | 5228409 | 1 time | E25 | not expressible: the checker has no SS_done |
| N12 | past | `en_switch_rise == $fell(en_from_switch)` | 5228409 | 3 times | E7, E17, E23 | not expressible: the checker has no en_from_switch, en_switch_rise |
| N13 | past | `en_switch_rise == $fell(en_from_switch_sync)` | 5228409 | 3 times | E7, E17, E23 | not expressible: the checker has no en_from_switch_sync, en_switch_rise |
| N14 | past | `en_switch_rise == $rose(OTP_sync)` | 5228409 | 3 times | E7, E17, E23 | not expressible: the checker has no OTP_sync, en_switch_rise |
| N15 | past | `en_switch_rise == $rose(UVLO_sync)` | 5228409 | 3 times | E7, E17, E23 | not expressible: the checker has no UVLO_sync, en_switch_rise |
| N16 | past | `en_switch_rise == $rose(latch_stat_sync)` | 5228409 | 3 times | E7, E17, E23 | not expressible: the checker has no en_switch_rise, latch_stat_sync |
| N17 | past | `en_switch_rise == $rose(OTP_sync_db)` | 5228409 | 3 times | E7, E17, E23 | not expressible: the checker has no en_switch_rise |
| N18 | past | `en_switch_rise == $rose(UVLO_sync_db)` | 5228409 | 3 times | E7, E17, E23 | not expressible: the checker has no en_switch_rise |
| N19 | counter_step | `max_on_counts steps only by hold, +1` | 284 (steps hold 5228124, inc 284, dec 0, clear 0) | 1 time | E25 | not expressible: the checker has no max_on_counts |
| N20 | counter_bound | `spi_addr saturates at 91: from there it only holds` | 3301344 (held 3301344) | 3 times | E8, E18, E24 | not expressible: the checker has no spi_addr |
| N21 | next | `hiccup_active |=> !En` | 100002 | 1 time | E26 | `$past(rst_n) && hiccup_active |=> !En` |
| N22 | next | `hiccup_active |=> !ss_active` | 100002 | 1 time | E26 | `$past(rst_n) && hiccup_active |=> !ss_active` |
| N23 | next | `hiccup_active |=> (sup_state == 2'd3)` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | 1 time | E26 | `$past(rst_n) && hiccup_active |=> (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd3)` |
| N24 | next | `(sup_state == 2'd3) |=> !En` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | 1 time | E26 | `$past(rst_n) && (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd3) |=> !En` |
| N25 | next | `(sup_state == 2'd3) |=> !ss_active` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | 1 time | E26 | `$past(rst_n) && (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd3) |=> !ss_active` |
| N26 | next | `(sup_state == 2'd3) |=> hiccup_active` | 100002 (restated: sup_state as ((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) (sup_state defined on the value combinations the traces reached)) | 1 time | E26 | `$past(rst_n) && (((ss_active) ? 2'd1 : (En && !ss_active) ? 2'd2 : (hiccup_active) ? 2'd3 : 2'd0) == 2'd3) |=> hiccup_active` |
| N27 | next | `PGOOD |=> PGOOD_comp_sync` | 308294 | 2 times | E10, E12 | not expressible: the checker has no PGOOD_comp_sync |
| N28 | next | `!PGOOD_comp |=> !PGOOD` | 7501 | 2 times | E10, E12 | not expressible: the checker has no PGOOD_comp |
| N29 | next | `!PGOOD_comp |=> !pgood_LED` | 7501 (restated: pgood_LED as $past(switch_supply)) | 2 times | E10, E12 | not expressible: the checker has no PGOOD_comp |
| N30 | next | `!pgood_LED |=> !PGOOD` | 4920116 (restated: pgood_LED as $past(switch_supply)) | 3 times | E9, E11, E13 | `$past(rst_n) && !$past(switch_supply) |=> !PGOOD` |
| N31 | next | `(hiccup_base == 20'd250000) |=> (cycles_per_step == 7'd16)` | 142870 | 3 times | E4, E15, E21 | not expressible: the checker has no cycles_per_step, hiccup_base |
| N32 | next | `(hiccup_base == 20'd250000) |=> (clean_run_target == 19'd450000)` | 142870 | 3 times | E4, E15, E21 | not expressible: the checker has no clean_run_target, hiccup_base |
| N33 | next | `(cycles_per_step == 7'd16) |=> (hiccup_base == 20'd250000)` | 142870 | 3 times | E4, E15, E21 | not expressible: the checker has no cycles_per_step, hiccup_base |
| N34 | next | `(cycles_per_step == 7'd16) |=> (clean_run_target == 19'd450000)` | 142870 | 3 times | E4, E15, E21 | not expressible: the checker has no clean_run_target, cycles_per_step |
| N35 | next | `(clean_run_target == 19'd450000) |=> (hiccup_base == 20'd250000)` | 142870 | 3 times | E4, E15, E21 | not expressible: the checker has no clean_run_target, hiccup_base |
| N36 | next | `(clean_run_target == 19'd450000) |=> (cycles_per_step == 7'd16)` | 142870 | 3 times | E4, E15, E21 | not expressible: the checker has no clean_run_target, cycles_per_step |
| N37 | implies | `(duty_count == 8'd42) -> !PWM_out` | 111 | 1 time | E3 | not expressible: the checker has no duty_count |
| N38 | implies | `PGOOD -> PGOOD_comp` | 308295 | 2 times | E10, E12 | not expressible: the checker has no PGOOD_comp |
| N39 | implies | `pgood_LED -> PGOOD_comp` | 308294 (restated: pgood_LED as $past(switch_supply)) | 2 times | E10, E12 | not expressible: the checker has no PGOOD_comp |
| N40 | implies | `pgood_LED -> PGOOD` | 308294 (restated: pgood_LED as $past(switch_supply)) | 2 times | E10, E12 | `$past(rst_n) && $past(switch_supply) |-> PGOOD` |
| N41 | implies | `pgood_LED -> PGOOD_comp_sync` | 308294 (restated: pgood_LED as $past(switch_supply)) | 2 times | E10, E12 | not expressible: the checker has no PGOOD_comp_sync |
| N42 | implies | `(duty_count == 8'd0) -> !mosi_filt` | 415 | 2 times | E14, E20 | not expressible: the checker has no duty_count, mosi_filt |
| N43 | implies | `(hiccup_base == 20'd50000) -> en_from_switch` | 5085542 | 3 times | E4, E15, E21 | not expressible: the checker has no en_from_switch, hiccup_base |
| N44 | implies | `(hiccup_base == 20'd50000) -> en_from_switch_sync` | 5085542 | 3 times | E4, E15, E21 | not expressible: the checker has no en_from_switch_sync, hiccup_base |
| N45 | implies | `en_from_switch -> en_from_switch_sync` | 5085503 | 3 times | E5, E16, E22 | not expressible: the checker has no en_from_switch, en_from_switch_sync |
| N46 | implies | `PGOOD -> pgood_LED` | 308295 (restated: pgood_LED as $past(switch_supply)) | 3 times | E9, E11, E13 | `$past(rst_n) && PGOOD |-> $past(switch_supply)` |
| N47 | bounded_response | `(trip_run == 6'd14) |-> ##[1:8] !cs_n_filt` | 1247 (delay 8; open 116) | 1 time | E29 | not expressible: the checker has no cs_n_filt, trip_run |
| N48 | bounded_response | `(trip_run == 6'd14) |-> ##[1:8] !cs_n_sync` | 1239 (delay 8; open 124) | 1 time | E29 | not expressible: the checker has no cs_n_sync, trip_run |
| N49 | bounded_response | `(trip_run == 6'd14) |-> ##[1:8] mosi_filt` | 222 (delay 8; open 1141) | 1 time | E31 | not expressible: the checker has no mosi_filt, trip_run |
| N50 | bounded_response | `(trip_run == 6'd14) |-> ##[1:8] mosi_sync` | 214 (delay 8; open 1149) | 1 time | E30 | not expressible: the checker has no mosi_sync, trip_run |
| N51 | bounded_response | `!CS_n |-> ##[1:8] (duty_count == 8'd42)` | 156 (delay 8; open 73099) | 1 time | E1 | not expressible: the checker has no CS_n, duty_count |
| N52 | bounded_response | `!en_from_switch |-> ##[1:8] (duty_count == 8'd42)` | 156 (delay 8; open 73299) | 1 time | E1 | not expressible: the checker has no duty_count, en_from_switch |
| N53 | bounded_response | `!en_from_switch_sync |-> ##[1:8] (duty_count == 8'd42)` | 156 (delay 8; open 73299) | 1 time | E1 | not expressible: the checker has no duty_count, en_from_switch_sync |
| N54 | bounded_response | `OTP_sync_db |-> ##[1:8] (duty_count == 8'd42)` | 156 (delay 8; open 10002) | 1 time | E1 | not expressible: the checker has no duty_count |
| N55 | bounded_response | `(hiccup_base == 20'd250000) |-> ##[1:8] (duty_count == 8'd42)` | 156 (delay 8; open 73299) | 1 time | E1 | not expressible: the checker has no duty_count, hiccup_base |
| N56 | bounded_response | `(cycles_per_step == 7'd16) |-> ##[1:8] (duty_count == 8'd42)` | 156 (delay 8; open 73299) | 1 time | E1 | not expressible: the checker has no cycles_per_step, duty_count |
| N57 | bounded_response | `(clean_run_target == 19'd450000) |-> ##[1:8] (duty_count == 8'd42)` | 156 (delay 8; open 73299) | 1 time | E1 | not expressible: the checker has no clean_run_target, duty_count |
| N58 | bounded_response | `Red_LED1 |-> ##[1:8] (duty_count == 8'd42)` | 155 (delay 8; open 10002; restated: Red_LED1 as $past(latch_stat_sync_db)) | 1 time | E1 | not expressible: the checker has no duty_count |
| N59 | bounded_response | `!cs_n_filt |-> ##[1:8] (duty_count == 8'd42)` | 146 (delay 8; open 73099) | 1 time | E2 | not expressible: the checker has no cs_n_filt, duty_count |
| N60 | bounded_response | `MOSI |-> ##[1:8] !cs_n_sync` | 11650 (delay 8; open 0) | 2 times | E27, E28 | not expressible: the checker has no MOSI, cs_n_sync |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 52740 (VCD time 1054810000), 8 clocks into its run of counted clocks after a reset; breaks N51, N52, N53, N54, N55, N56, N57, N58.

```
                        -8     -7     -6     -5     -4     -3     -2     -1     *0      1      2      3      4      5      6      7      8
reset                    .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .
rst_n_pin                1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
SCK                      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
CS_n                     0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
MOSI                     0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
Osc_in                   1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
CP_trig                  0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
OTP_trig                 0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
UVLO_trig                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
latch_stat               0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
PGOOD_comp               1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
en_from_switch           0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
Red_LED1                 0      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
en_from_switch_sync      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
OTP_sync_db              1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
duty_count               0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
sup_state                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
hiccup_base         250000 250000 250000 250000 250000 250000 250000 250000 250000 250000 250000 250000 250000 250000 250000 250000 250000
cycles_per_step         16     16     16     16     16     16     16     16     16     16     16     16     16     16     16     16     16
clean_run_target    450000 450000 450000 450000 450000 450000 450000 450000 450000 450000 450000 450000 450000 450000 450000 450000 450000
```

**E2** - trace `testbench`, clock 52750 (VCD time 1055010000), 18 clocks into its run of counted clocks after a reset; breaks N59.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n_filt        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E3** - trace `testbench`, clock 52839 (VCD time 1056790000), 107 clocks into its run of counted clocks after a reset; breaks N37.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PWM_out          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
duty_count      42  42  42  42  42  42  42  42  42  42  42  42  42  42  42  42  42
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E4** - trace `testbench`, clock 58368 (VCD time 1167370000), 5636 clocks into its run of counted clocks after a reset; breaks N31, N32, N33, N34, N35, N36, N43, N44.

```
                        -8     -7     -6     -5     -4     -3     -2     -1     *0      1      2      3      4      5      6      7      8
reset                    .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .
rst_n_pin                1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
SCK                      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
CS_n                     1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
MOSI                     0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
Osc_in                   0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
CP_trig                  0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
OTP_trig                 0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
UVLO_trig                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
latch_stat               0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
PGOOD_comp               1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
en_from_switch           0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
en_from_switch_sync      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
sup_state                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
hiccup_base         250000 250000 250000 250000 250000 250000 250000 250000  50000  50000  50000  50000  50000  50000  50000  50000  50000
cycles_per_step         16     16     16     16     16     16     16     16      1      1      1      1      1      1      1      1      1
clean_run_target    450000 450000 450000 450000 450000 450000 450000 450000  45000  45000  45000  45000  45000  45000  45000  45000  45000
```

**E5** - trace `testbench`, clock 58381 (VCD time 1167630000), 5649 clocks into its run of counted clocks after a reset; breaks N45.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n                  1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI                  0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in                0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
CP_trig               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
en_from_switch_sync   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
sup_state             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E6** - trace `testbench`, clock 62735 (VCD time 1254710000), 10003 clocks into its run of counted clocks after a reset; breaks N10.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Red_LED1         1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E7** - trace `testbench`, clock 1058383 (VCD time 21167670000), 1005651 clocks into its run of counted clocks after a reset; breaks N3, N12, N13, N14, N15, N16, N17, N18.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n                  1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI                  0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in                0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
CP_trig               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch_sync   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
OTP_sync              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_sync             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat_sync       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_sync_db           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_sync_db          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state             0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
en_switch_rise        0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
```

**E8** - trace `testbench`, clock 1158767 (VCD time 23175350000), 1106035 clocks into its run of counted clocks after a reset; breaks N20.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sup_state        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
spi_addr        91  91  91  91  91  91  91  91  16  16  16  16  16  16  16  16  16
```

**E9** - trace `testbench`, clock 1515758 (VCD time 30315170000), 1463026 clocks into its run of counted clocks after a reset; breaks N30, N46.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
PGOOD            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pgood_LED        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
sup_state        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
```

**E10** - trace `testbench`, clock 1663383 (VCD time 33267670000), 1610651 clocks into its run of counted clocks after a reset; breaks N27, N28, N29, N38, N39, N40, N41.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n              1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in            1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0
CP_trig           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp        1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0
en_from_switch    1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
PGOOD             1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pgood_LED         1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
PGOOD_comp_sync   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
```

**E11** - trace `testbench`, clock 2120375 (VCD time 42407510000), 2067643 clocks into its run of counted clocks after a reset; breaks N30, N46.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
PGOOD            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pgood_LED        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
sup_state        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
```

**E12** - trace `testbench`, clock 2225883 (VCD time 44517670000), 2173151 clocks into its run of counted clocks after a reset; breaks N27, N28, N29, N38, N39, N40, N41.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n              1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
CP_trig           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp        1   1   1   1   1   1   0   1   1   1   1   1   1   1   1   1   1
en_from_switch    1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
PGOOD             1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pgood_LED         1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
PGOOD_comp_sync   1   1   1   1   1   1   1   1   0   1   1   1   1   1   1   1   1
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
```

**E13** - trace `testbench`, clock 2675375 (VCD time 53507510000), 2622643 clocks into its run of counted clocks after a reset; breaks N30, N46.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
PGOOD            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pgood_LED        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
sup_state        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
```

**E14** - trace `testbench`, clock 2730618 (VCD time 54612370000), 59 clocks into its run of counted clocks after a reset; breaks N42.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Osc_in           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
mosi_filt        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
duty_count       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E15** - trace `testbench`, clock 2736195 (VCD time 54723910000), 5636 clocks into its run of counted clocks after a reset; breaks N31, N32, N33, N34, N35, N36, N43, N44.

```
                        -8     -7     -6     -5     -4     -3     -2     -1     *0      1      2      3      4      5      6      7      8
reset                    .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .
rst_n_pin                1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
SCK                      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
CS_n                     1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
MOSI                     0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
Osc_in                   1      1      1      1      1      1      1      1      1      1      1      1      1      0      0      0      0
CP_trig                  0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
OTP_trig                 0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
UVLO_trig                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
latch_stat               0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
PGOOD_comp               1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
en_from_switch           0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
en_from_switch_sync      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
sup_state                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
hiccup_base         250000 250000 250000 250000 250000 250000 250000 250000  50000  50000  50000  50000  50000  50000  50000  50000  50000
cycles_per_step         16     16     16     16     16     16     16     16      1      1      1      1      1      1      1      1      1
clean_run_target    450000 450000 450000 450000 450000 450000 450000 450000  45000  45000  45000  45000  45000  45000  45000  45000  45000
```

**E16** - trace `testbench`, clock 2736208 (VCD time 54724170000), 5649 clocks into its run of counted clocks after a reset; breaks N45.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n                  1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI                  0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in                0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
en_from_switch_sync   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
sup_state             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E17** - trace `testbench`, clock 3736210 (VCD time 74724210000), 1005651 clocks into its run of counted clocks after a reset; breaks N3, N12, N13, N14, N15, N16, N17, N18.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n                  1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI                  0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in                0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch_sync   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
OTP_sync              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_sync             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat_sync       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_sync_db           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_sync_db          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state             0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
en_switch_rise        0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
```

**E18** - trace `testbench`, clock 3836594 (VCD time 76731890000), 1106035 clocks into its run of counted clocks after a reset; breaks N20.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sup_state        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
spi_addr        91  91  91  91  91  91  91  91  16  16  16  16  16  16  16  16  16
```

**E19** - trace `testbench`, clock 3838927 (VCD time 76778550000), 1108368 clocks into its run of counted clocks after a reset; breaks N9.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
duty_count      49  49  49  49  49  49  49  49  46  46  46  46  46  46  46  46  46
sup_state        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
```

**E20** - trace `testbench`, clock 3839536 (VCD time 76790730000), 59 clocks into its run of counted clocks after a reset; breaks N42.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Osc_in           1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
mosi_filt        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
duty_count       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0  49  49
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E21** - trace `testbench`, clock 3845113 (VCD time 76902270000), 5636 clocks into its run of counted clocks after a reset; breaks N31, N32, N33, N34, N35, N36, N43, N44.

```
                        -8     -7     -6     -5     -4     -3     -2     -1     *0      1      2      3      4      5      6      7      8
reset                    .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .      .
rst_n_pin                1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
SCK                      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
CS_n                     1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
MOSI                     0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
Osc_in                   0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
CP_trig                  0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
OTP_trig                 0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
UVLO_trig                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
latch_stat               0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
PGOOD_comp               1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1      1
en_from_switch           0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
en_from_switch_sync      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
sup_state                0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0      0
hiccup_base         250000 250000 250000 250000 250000 250000 250000 250000  50000  50000  50000  50000  50000  50000  50000  50000  50000
cycles_per_step         16     16     16     16     16     16     16     16      1      1      1      1      1      1      1      1      1
clean_run_target    450000 450000 450000 450000 450000 450000 450000 450000  45000  45000  45000  45000  45000  45000  45000  45000  45000
```

**E22** - trace `testbench`, clock 3845126 (VCD time 76902530000), 5649 clocks into its run of counted clocks after a reset; breaks N45.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n                  1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI                  0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in                0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
en_from_switch_sync   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
sup_state             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E23** - trace `testbench`, clock 4845128 (VCD time 96902570000), 1005651 clocks into its run of counted clocks after a reset; breaks N3, N12, N13, N14, N15, N16, N17, N18.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n                  1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI                  0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in                0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch_sync   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
OTP_sync              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_sync             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat_sync       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_sync_db           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_sync_db          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state             0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
en_switch_rise        0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
```

**E24** - trace `testbench`, clock 4945512 (VCD time 98910250000), 1106035 clocks into its run of counted clocks after a reset; breaks N20.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sup_state        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
spi_addr        91  91  91  91  91  91  91  91  16  16  16  16  16  16  16  16  16
```

**E25** - trace `testbench`, clock 4948938 (VCD time 98978770000), 1109461 clocks into its run of counted clocks after a reset; breaks N2, N4, N5, N6, N7, N8, N11, N19.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Osc_sync         0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
ss_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active       1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
SS_done          1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0
window_trip      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
max_on_counts   83  83  83  83  83  83  83  83  83  83  12  12  12  12  12  12  12
sup_state        2   2   2   2   2   2   2   2   2   3   3   3   3   3   3   3   3
```

**E26** - trace `testbench`, clock 5048940 (VCD time 100978810000), 1209463 clocks into its run of counted clocks after a reset; breaks N1, N21, N22, N23, N24, N25, N26.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
En               0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
ss_active        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
hiccup_active    1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
hiccup_done      0   0   0   0   0   0   0   0   1   1   0   0   0   0   0   0   0
sup_state        3   3   3   3   3   3   3   3   3   1   1   1   1   1   1   1   1
```

**E27** - trace `testbench`, clock 5163081 (VCD time 103261630000), 7833 clocks into its run of counted clocks after a reset; breaks N60.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Osc_in           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n_sync        0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E28** - trace `testbench`, clock 5227181 (VCD time 104543630000), 71933 clocks into its run of counted clocks after a reset; breaks N60.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
MOSI             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Osc_in           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n_sync        0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E29** - trace `testbench`, clock 5227192 (VCD time 104543850000), 71944 clocks into its run of counted clocks after a reset; breaks N47, N48.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
MOSI             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Osc_in           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n_sync        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0
cs_n_filt        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run        14  14  14  14  14  14  14  14  14  14  14  14  14  14  14  14  14
```

**E30** - trace `testbench`, clock 5227306 (VCD time 104546130000), 72058 clocks into its run of counted clocks after a reset; breaks N50.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
mosi_sync        1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run        14  14  14  14  14  14  14  14  14  14  14  14  14  14  14  14  14
```

**E31** - trace `testbench`, clock 5227314 (VCD time 104546290000), 72066 clocks into its run of counted clocks after a reset; breaks N49.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
rst_n_pin        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
SCK              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
CS_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
MOSI             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Osc_in           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
CP_trig          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
OTP_trig         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO_trig        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_stat       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
PGOOD_comp       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_from_switch   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
mosi_filt        1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run        14  14  14  14  14  14  14  14  14  14  14  14  14  14  14  14  14
```
