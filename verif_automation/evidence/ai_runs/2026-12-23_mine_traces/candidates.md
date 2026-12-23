# Trace-mined candidates for `reg_file` - 2026-12-23 - commit 3b9a84c

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 1011399 | 1011189 | 210 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=16, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |
| shadow | shadow seeds 1-8 | 160028 | 159879 | 149 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=8, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |
| shadow_r2 | shadow seeds 9-16 | 256034 | 255776 | 258 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=8, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |
| testbench_s2 | testbench seeds 2 | 316699 | 316694 | 5 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=16, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |

Pulses no clock edge sampled - an input or the reset that moved and came back between two rising edges, which every rule here, sampled at the edges, cannot see; a break within 8 clocks after one is marked: `rst_n` to 1 in testbench at 11753070024-11753080024 (before clock 587665).

Capture: the clock cap: 732761 clocks captured, max_clocks 600000. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `addr` (input, 7 bit), `wr_en` (input, 1 bit), `wdata` (input, 8 bit), `rdata` (output, 8 bit), `rd_first` (input, 1 bit), `rd_byte_done` (input, 1 bit), `integrity_OK` (input, 1 bit), `txn_abort` (input, 1 bit), `sup_state` (input, 2 bit), `pgood` (input, 1 bit), `latch_state` (input, 1 bit), `en_switch` (input, 1 bit), `en_switch_rise` (input, 1 bit), `cp_state` (input, 1 bit), `otp_state` (input, 1 bit), `uvlo_state` (input, 1 bit), `strike_level` (input, 2 bit), `duty_count` (input, 8 bit), `prev_period` (input, 8 bit), `fault_count_run` (input, 5 bit), `fault_count_ss` (input, 6 bit), `fault_reg` (input, 5 bit), `fault_time` (input, 24 bit), `timestamp_ms` (input, 24 bit), `spi_enable` (output, 1 bit), `trip_run` (output, 6 bit), `trip_ss` (output, 6 bit), `max_strikes` (output, 2 bit), `max_on_limit` (output, 7 bit), `hiccup_base` (output, 20 bit), `cycles_per_step` (output, 7 bit), `clean_run_target` (output, 19 bit), `fault_reg_read_done` (output, 1 bit), `write_rejected` (internal, 1 bit), `scratch_r` (internal, 8 bit), `scratch_temp` (internal, 8 bit), `scratch_pending` (internal, 1 bit), `disable_armed` (internal, 1 bit), `unlock_armed` (internal, 1 bit), `arm_timer` (internal, 8 to 16 bit), `temp_trip_run` (internal, 8 bit), `temp_trip_ss` (internal, 8 bit), `temp_max_strk` (internal, 8 bit), `temp_max_on` (internal, 8 bit), `temp_hiccup_0` (internal, 8 bit), `temp_hiccup_1` (internal, 8 bit), `temp_hiccup_2` (internal, 8 bit), `temp_cyc_step` (internal, 8 bit), `temp_clean_0` (internal, 8 bit), `temp_clean_1` (internal, 8 bit), `temp_clean_2` (internal, 8 bit), `temp_dirty` (internal, 11 bit), `en_pending` (internal, 1 bit), `en_pending_val` (internal, 1 bit), `bus_err_count` (internal, 16 bit), `timestamp_snap` (internal, 24 bit), `wd_mark` (internal, 24 bit), `wd_expired` (internal, 1 bit), `wd_restored` (internal, 1 bit), `temp_hiccup_full` (internal, 24 bit), `temp_clean_full` (internal, 24 bit), `hiccup_all` (internal, 1 bit), `hiccup_any` (internal, 1 bit), `clean_all` (internal, 1 bit), `clean_any` (internal, 1 bit), `off_ok` (internal, 1 bit), `off_change` (internal, 1 bit), `threshold_reject` (internal, 1 bit).

State registers: `sup_state` (enum).

| Template | Candidates | Anomalies |
|---|---:|---:|
| constant | 2 | 0 |
| range | 13 | 0 |
| onehot_group | 5 | 0 |
| neq | 1 | 0 |
| le | 11 | 0 |
| implies | 159 | 22 |
| mutex | 16 | 6 |
| next | 167 | 12 |
| eventually | 108 | 0 |
| sticky | 19 | 3 |
| holds_until | 8 | 7 |
| changes_only_when | 37 | 3 |
| changes_with | 29 | 5 |
| changes_need_input | 39 | 0 |
| pulse_width | 3 | 0 |
| min_gap | 1 | 2 |
| counter_step | 2 | 0 |
| counter_bound | 1 | 0 |
| transitions | 1 | 0 |
| implies_and | 40 | 0 |
| next_and | 40 | 0 |
| cond_const | 37 | 0 |
| cond_eq | 95 | 0 |
| cond_load | 157 | 0 |
| change_follows | 23 | 0 |
| after_reset | 7 | 0 |
| cond_step | 4 | 0 |
| **total** | 1025 | 60 |

Not listed: 149 a cause past max_causes; 35 a contrapositive twin; 1 a differential rule that holds on the other kind when tested directly; 10 a mutex inside a listed one-hot group; 116 a next or bounded rule whose consequent is an input; 33 a next rule implied by a same-clock rule and a sticky one; 24 a next-clock near-rule whose same-clock twin shows the same breaks; 4 a response whose consequent recurs within the bound on its own (the antecedent plays no part); 413 a three-signal rule merged into one over a set of values; 671 a three-signal rule past max_triples (implies_and); 730 a three-signal rule past max_triples (next_and); 12 a weaker cause of a listed stability rule; 36 a weaker consequent of a listed implication; 94 an anomaly past max_anomalies; 4 an eventually rule from a configuration input's level; 14 below the support threshold; 336 implied through another listed implication; 13 over inputs alone (stimulus, not design); 21 the contrapositive of a listed implication.

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `clean_all == (&(temp_dirty[10:8]))` (since: its RTL expression, confirmed on every counted clock); `clean_any == (|(temp_dirty[10:8]))` (since: its RTL expression, confirmed on every counted clock); `hiccup_all == (&(temp_dirty[6:4]))` (since: its RTL expression, confirmed on every counted clock); `hiccup_any == (|(temp_dirty[6:4]))` (since: its RTL expression, confirmed on every counted clock); `off_change == ((((temp_dirty[7] && (temp_cyc_step != 8'(cycles_per_step))) || (|(temp_dirty[6:4]) && (temp_hiccup_full != 24'(hiccup_base)))) || (|(temp_dirty[10:8]) && (temp_clean_full != 24'(clean_run_target)))))` (since: its RTL expression, confirmed on every counted clock); `off_ok == ((sup_state == 2'd0))` (4 combinations seen); `threshold_reject == ((((!(unlock_armed) || ((((temp_dirty[7] && (temp_cyc_step != 8'(cycles_per_step))) || (|(temp_dirty[6:4]) && (temp_hiccup_full != 24'(hiccup_base)))) || (|(temp_dirty[10:8]) && (temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(temp_dirty[6:4]) && !(&(temp_dirty[6:4])))) || (|(temp_dirty[10:8]) && !(&(temp_dirty[10:8])))))` (since: its RTL expression, confirmed on every counted clock).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | constant | `hiccup_base is always 250000` | 1743538 | `hiccup_base == 20'd250000` |
| M2 | constant | `clean_run_target is always 450000` | 1743538 | `clean_run_target == 19'd450000` |
| M3 | range | `trip_run <= 16` | 1743538 (distinct 6; numeric bound over traces built with different parameters) | `trip_run <= 6'd16` |
| M4 | range | `trip_run >= 1` | 1743538 (distinct 6; numeric bound over traces built with different parameters) | `trip_run >= 6'd1` |
| M5 | range | `trip_ss <= 32` | 1743538 (distinct 6; numeric bound over traces built with different parameters) | `trip_ss <= 6'd32` |
| M6 | range | `trip_ss >= 1` | 1743538 (distinct 6; numeric bound over traces built with different parameters) | `trip_ss >= 6'd1` |
| M7 | range | `max_strikes >= 1` | 1743538 (distinct 3; numeric bound over traces built with different parameters) | `max_strikes >= 2'd1` |
| M8 | range | `max_on_limit <= ADDR_MAX_ON` | 1743538 (distinct 6) | not expressible: the checker has no ADDR_MAX_ON |
| M9 | range | `max_on_limit >= 12` | 1743538 (distinct 6; numeric bound over traces built with different parameters) | `max_on_limit >= 7'd12` |
| M10 | range | `cycles_per_step <= 64` | 1743538 (distinct 6; numeric bound over traces built with different parameters) | `cycles_per_step <= 7'd64` |
| M11 | range | `cycles_per_step >= 1` | 1743538 (distinct 6; numeric bound over traces built with different parameters) | `cycles_per_step >= 7'd1` |
| M12 | range | `timestamp_snap <= 15275580` | 1743538 (distinct 1634; numeric bound over traces built with different parameters) | `dut_timestamp_snap <= 24'd15275580` |
| M13 | range | `wd_mark <= 15275580` | 1743538 (distinct 2798; numeric bound over traces built with different parameters) | `dut_wd_mark <= 24'd15275580` |
| M14 | range | `temp_hiccup_full <= 16768423` | 1743538 (distinct 554; numeric bound over traces built with different parameters) | `dut_temp_hiccup_full <= 24'd16768423` |
| M15 | range | `temp_clean_full <= 16761767` | 1743538 (distinct 538; numeric bound over traces built with different parameters) | `dut_temp_clean_full <= 24'd16761767` |
| M16 | onehot_group | `$onehot0({clean_all, disable_armed, wd_expired})` | 1743538 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M17 | onehot_group | `$onehot0({clean_all, fault_reg_read_done, wd_expired})` | 1743538 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M18 | onehot_group | `$onehot0({clean_all, wd_expired, wd_restored})` | 1743538 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M19 | onehot_group | `$onehot0({disable_armed, hiccup_all, wd_expired})` | 1743538 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M20 | onehot_group | `$onehot0({fault_reg_read_done, hiccup_all, wd_expired})` | 1743538 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M21 | neq | `trip_run != trip_ss` | 1743538 | `trip_run != trip_ss` |
| M22 | le | `strike_level <= trip_run` | 1743538 (strict 1743538) | not expressible: the checker has no strike_level |
| M23 | le | `max_strikes <= max_on_limit` | 1743538 (strict 1743538) | `max_strikes <= max_on_limit` |
| M24 | le | `strike_level <= max_strikes` | 1743538 (strict 1639432) | not expressible: the checker has no strike_level |
| M25 | le | `sup_state <= max_on_limit` | 1743538 (strict 1743538) | `sup_state <= max_on_limit` |
| M26 | le | `strike_level <= max_on_limit` | 1743538 (strict 1743538) | not expressible: the checker has no strike_level |
| M27 | le | `temp_hiccup_0 <= temp_hiccup_full` | 1743538 (strict 728473) | not expressible: the checker has no temp_hiccup_0 |
| M28 | le | `temp_hiccup_1 <= temp_hiccup_full` | 1743538 (strict 761194) | not expressible: the checker has no temp_hiccup_1 |
| M29 | le | `temp_hiccup_2 <= temp_hiccup_full` | 1743538 (strict 761194) | not expressible: the checker has no temp_hiccup_2 |
| M30 | le | `temp_clean_0 <= temp_clean_full` | 1743538 (strict 689222) | not expressible: the checker has no temp_clean_0 |
| M31 | le | `temp_clean_1 <= temp_clean_full` | 1743538 (strict 723525) | not expressible: the checker has no temp_clean_1 |
| M32 | le | `temp_clean_2 <= temp_clean_full` | 1743538 (strict 723525) | not expressible: the checker has no temp_clean_2 |
| M33 | implies | `(sup_state == 2'd0) -> off_ok` | 1095414 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `(sup_state == 2'd0) |-> ((sup_state == 2'd0))` |
| M34 | implies | `(sup_state == 2'd1) -> (max_strikes == 2'd3)` | 96227 | `(sup_state == 2'd1) |-> (max_strikes == 2'd3)` |
| M35 | implies | `(sup_state == 2'd1) -> !hiccup_all` | 96227 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `(sup_state == 2'd1) |-> !(&(dut_temp_dirty[6:4]))` |
| M36 | implies | `(sup_state == 2'd1) -> !clean_all` | 96227 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `(sup_state == 2'd1) |-> !(&(dut_temp_dirty[10:8]))` |
| M37 | implies | `(sup_state == 2'd3) -> !wd_expired` | 345870 | not expressible: the checker has no wd_expired |
| M38 | implies | `pgood -> (max_strikes == 2'd3)` | 220851 | not expressible: the checker has no pgood |
| M39 | implies | `latch_state -> (max_strikes == 2'd3)` | 222736 | not expressible: the checker has no latch_state |
| M40 | implies | `en_switch -> (max_strikes == 2'd3)` | 224584 | not expressible: the checker has no en_switch |
| M41 | implies | `en_switch_rise -> (max_strikes == 2'd3)` | 179 | `en_switch_rise |-> (max_strikes == 2'd3)` |
| M42 | implies | `cp_state -> (max_strikes == 2'd3)` | 221943 | not expressible: the checker has no cp_state |
| M43 | implies | `otp_state -> (max_strikes == 2'd3)` | 351463 | not expressible: the checker has no otp_state |
| M44 | implies | `uvlo_state -> (max_strikes == 2'd3)` | 223469 | not expressible: the checker has no uvlo_state |
| M45 | implies | `(strike_level == 2'd1) -> (max_strikes == 2'd3)` | 119261 | not expressible: the checker has no strike_level |
| M46 | implies | `(strike_level == 2'd1) -> !wd_expired` | 119261 | not expressible: the checker has no strike_level, wd_expired |
| M47 | implies | `(strike_level == 2'd2) -> (max_strikes == 2'd3)` | 118024 | not expressible: the checker has no strike_level |
| M48 | implies | `(strike_level == 2'd3) -> (max_strikes == 2'd3)` | 104106 | not expressible: the checker has no strike_level |
| M49 | implies | `(strike_level == 2'd3) -> !wd_expired` | 104106 | not expressible: the checker has no strike_level, wd_expired |
| M50 | implies | `(trip_run == 6'd1) -> (sup_state == 2'd3)` | 36313 | `(trip_run == 6'd1) |-> (sup_state == 2'd3)` |
| M51 | implies | `(trip_run == 6'd1) -> !en_switch_rise` | 36313 | `(trip_run == 6'd1) |-> !en_switch_rise` |
| M52 | implies | `(trip_run == 6'd1) -> otp_state` | 36313 | not expressible: the checker has no otp_state |
| M53 | implies | `(trip_run == 6'd1) -> (trip_ss == 6'd4)` | 36313 | `(trip_run == 6'd1) |-> (trip_ss == 6'd4)` |
| M54 | implies | `(trip_run == 6'd1) -> (max_on_limit == 7'd13)` | 36313 | `(trip_run == 6'd1) |-> (max_on_limit == 7'd13)` |
| M55 | implies | `(trip_run == 6'd1) -> !scratch_pending` | 36313 | `(trip_run == 6'd1) |-> !dut_scratch_pending` |
| M56 | implies | `(trip_run == 6'd1) -> !en_pending` | 36313 | `(trip_run == 6'd1) |-> !dut_en_pending` |
| M57 | implies | `(trip_run == 6'd1) -> !clean_all` | 36313 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `(trip_run == 6'd1) |-> !(&(dut_temp_dirty[10:8]))` |
| M58 | implies | `(trip_run == 6'd5) -> !pgood` | 96505 | not expressible: the checker has no pgood |
| M59 | implies | `(trip_run == 6'd5) -> !latch_state` | 96505 | not expressible: the checker has no latch_state |
| M60 | implies | `(trip_run == 6'd5) -> !en_switch` | 96505 | not expressible: the checker has no en_switch |
| M61 | implies | `(trip_run == 6'd5) -> !en_switch_rise` | 96505 | `(trip_run == 6'd5) |-> !en_switch_rise` |
| M62 | implies | `(trip_run == 6'd5) -> !cp_state` | 96505 | not expressible: the checker has no cp_state |
| M63 | implies | `(trip_run == 6'd5) -> !otp_state` | 96505 | not expressible: the checker has no otp_state |
| M64 | implies | `(trip_run == 6'd5) -> !uvlo_state` | 96505 | not expressible: the checker has no uvlo_state |
| M65 | implies | `(trip_run == 6'd5) -> (strike_level == 2'd0)` | 96505 | not expressible: the checker has no strike_level |
| M66 | implies | `(trip_run == 6'd5) -> spi_enable` | 96505 | `(trip_run == 6'd5) |-> spi_enable` |
| M67 | implies | `(trip_run == 6'd5) -> (cycles_per_step == 7'd1)` | 96505 | `(trip_run == 6'd5) |-> (cycles_per_step == 7'd1)` |
| M68 | implies | `(trip_run == 6'd5) -> !disable_armed` | 96505 | `(trip_run == 6'd5) |-> !dut_disable_armed` |
| M69 | implies | `(trip_run == 6'd5) -> !hiccup_all` | 96505 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `(trip_run == 6'd5) |-> !(&(dut_temp_dirty[6:4]))` |
| M70 | implies | `(trip_run == 6'd5) -> !clean_any` | 96505 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `(trip_run == 6'd5) |-> !(|(dut_temp_dirty[10:8]))` |
| M71 | implies | `(trip_run == 6'd9) -> !txn_abort` | 92865 | `(trip_run == 6'd9) |-> !txn_abort` |
| M72 | implies | `(trip_run == 6'd9) -> (sup_state == 2'd0)` | 92865 | `(trip_run == 6'd9) |-> (sup_state == 2'd0)` |
| M73 | implies | `(trip_run == 6'd9) -> !pgood` | 92865 | not expressible: the checker has no pgood |
| M74 | implies | `(trip_run == 6'd9) -> !latch_state` | 92865 | not expressible: the checker has no latch_state |
| M75 | implies | `(trip_run == 6'd9) -> !en_switch` | 92865 | not expressible: the checker has no en_switch |
| M76 | implies | `(trip_run == 6'd9) -> !en_switch_rise` | 92865 | `(trip_run == 6'd9) |-> !en_switch_rise` |
| M77 | implies | `(trip_run == 6'd9) -> !cp_state` | 92865 | not expressible: the checker has no cp_state |
| M78 | implies | `(trip_run == 6'd9) -> !otp_state` | 92865 | not expressible: the checker has no otp_state |
| M79 | implies | `(trip_run == 6'd9) -> !uvlo_state` | 92865 | not expressible: the checker has no uvlo_state |
| M80 | implies | `(trip_run == 6'd9) -> (strike_level == 2'd0)` | 92865 | not expressible: the checker has no strike_level |
| M81 | implies | `(trip_run == 6'd9) -> (cycles_per_step == 7'd16)` | 92865 | `(trip_run == 6'd9) |-> (cycles_per_step == 7'd16)` |
| M82 | implies | `(trip_run == 6'd9) -> !unlock_armed` | 92865 | `(trip_run == 6'd9) |-> !dut_unlock_armed` |
| M83 | implies | `(trip_run == 6'd9) -> !hiccup_any` | 92865 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `(trip_run == 6'd9) |-> !(|(dut_temp_dirty[6:4]))` |
| M84 | implies | `(trip_run == 6'd9) -> !clean_any` | 92865 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `(trip_run == 6'd9) |-> !(|(dut_temp_dirty[10:8]))` |
| M85 | implies | `(trip_run == 6'd9) -> off_ok` | 92865 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `(trip_run == 6'd9) |-> ((sup_state == 2'd0))` |
| M86 | implies | `(trip_run == 6'd9) -> !off_change` | 92865 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `(trip_run == 6'd9) |-> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M87 | implies | `(trip_run == 6'd12) -> (max_strikes == 2'd3)` | 1203322 | `(trip_run == 6'd12) |-> (max_strikes == 2'd3)` |
| M88 | implies | `(trip_run == 6'd13) -> (sup_state == 2'd3)` | 68506 | `(trip_run == 6'd13) |-> (sup_state == 2'd3)` |
| M89 | implies | `(trip_run == 6'd13) -> otp_state` | 68506 | not expressible: the checker has no otp_state |
| M90 | implies | `(trip_run == 6'd13) -> (trip_ss == 6'd1)` | 68506 | `(trip_run == 6'd13) |-> (trip_ss == 6'd1)` |
| M91 | implies | `(trip_run == 6'd13) -> (max_on_limit == 7'd13)` | 68506 | `(trip_run == 6'd13) |-> (max_on_limit == 7'd13)` |
| M92 | implies | `(trip_run == 6'd13) -> !en_pending` | 68506 | `(trip_run == 6'd13) |-> !dut_en_pending` |
| M93 | implies | `(trip_run == 6'd16) -> spi_enable` | 246027 | `(trip_run == 6'd16) |-> spi_enable` |
| M94 | implies | `(trip_ss == 6'd1) -> spi_enable` | 274143 | `(trip_ss == 6'd1) |-> spi_enable` |
| M95 | implies | `(trip_ss == 6'd1) -> (cycles_per_step == 7'd16)` | 274143 | `(trip_ss == 6'd1) |-> (cycles_per_step == 7'd16)` |
| M96 | implies | `(trip_ss == 6'd1) -> !disable_armed` | 274143 | `(trip_ss == 6'd1) |-> !dut_disable_armed` |
| M97 | implies | `(trip_ss == 6'd2) -> (cycles_per_step == 7'd64)` | 950 | `(trip_ss == 6'd2) |-> (cycles_per_step == 7'd64)` |
| M98 | implies | `(trip_ss == 6'd4) -> (sup_state == 2'd3)` | 36313 | `(trip_ss == 6'd4) |-> (sup_state == 2'd3)` |
| M99 | implies | `(trip_ss == 6'd4) -> !en_switch_rise` | 36313 | `(trip_ss == 6'd4) |-> !en_switch_rise` |
| M100 | implies | `(trip_ss == 6'd4) -> otp_state` | 36313 | not expressible: the checker has no otp_state |
| M101 | implies | `(trip_ss == 6'd4) -> (trip_run == 6'd1)` | 36313 | `(trip_ss == 6'd4) |-> (trip_run == 6'd1)` |
| M102 | implies | `(trip_ss == 6'd4) -> (max_on_limit == 7'd13)` | 36313 | `(trip_ss == 6'd4) |-> (max_on_limit == 7'd13)` |
| M103 | implies | `(trip_ss == 6'd4) -> !scratch_pending` | 36313 | `(trip_ss == 6'd4) |-> !dut_scratch_pending` |
| M104 | implies | `(trip_ss == 6'd4) -> !en_pending` | 36313 | `(trip_ss == 6'd4) |-> !dut_en_pending` |
| M105 | implies | `(trip_ss == 6'd4) -> !clean_all` | 36313 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `(trip_ss == 6'd4) |-> !(&(dut_temp_dirty[10:8]))` |
| M106 | implies | `(trip_ss == 6'd20) -> (trip_run == 6'd9)` | 48076 | `(trip_ss == 6'd20) |-> (trip_run == 6'd9)` |
| M107 | implies | `(trip_ss == 6'd20) -> !write_rejected` | 48076 | `(trip_ss == 6'd20) |-> !dut_write_rejected` |
| M108 | implies | `(trip_ss == 6'd20) -> !scratch_pending` | 48076 | `(trip_ss == 6'd20) |-> !dut_scratch_pending` |
| M109 | implies | `(trip_ss == 6'd20) -> !disable_armed` | 48076 | `(trip_ss == 6'd20) |-> !dut_disable_armed` |
| M110 | implies | `(trip_ss == 6'd28) -> (max_strikes == 2'd3)` | 1361630 | `(trip_ss == 6'd28) |-> (max_strikes == 2'd3)` |
| M111 | implies | `(trip_ss == 6'd32) -> spi_enable` | 22426 | `(trip_ss == 6'd32) |-> spi_enable` |
| M112 | implies | `(trip_ss == 6'd32) -> (max_strikes == 2'd3)` | 22426 | `(trip_ss == 6'd32) |-> (max_strikes == 2'd3)` |
| M113 | implies | `(trip_ss == 6'd32) -> !hiccup_all` | 22426 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `(trip_ss == 6'd32) |-> !(&(dut_temp_dirty[6:4]))` |
| M114 | implies | `(max_strikes == 2'd1) -> (trip_run == 6'd16)` | 111033 | `(max_strikes == 2'd1) |-> (trip_run == 6'd16)` |
| M115 | implies | `(max_strikes == 2'd1) -> (trip_ss == 6'd1)` | 111033 | `(max_strikes == 2'd1) |-> (trip_ss == 6'd1)` |
| M116 | implies | `(max_strikes == 2'd1) -> (max_on_limit == 7'd13)` | 111033 | `(max_strikes == 2'd1) |-> (max_on_limit == 7'd13)` |
| M117 | implies | `(max_strikes == 2'd1) -> !en_pending` | 111033 | `(max_strikes == 2'd1) |-> !dut_en_pending` |
| M118 | implies | `(max_strikes == 2'd2) -> (trip_ss == 6'd20)` | 32563 | `(max_strikes == 2'd2) |-> (trip_ss == 6'd20)` |
| M119 | implies | `(max_strikes == 2'd2) -> (max_on_limit == 7'd60)` | 32563 | `(max_strikes == 2'd2) |-> (max_on_limit == 7'd60)` |
| M120 | implies | `(max_on_limit >= ADDR_MAX_ON - 1) -> (max_strikes == 2'd3)` | 1370674 | not expressible: the checker has no ADDR_MAX_ON |
| M121 | implies | `(max_on_limit >= ADDR_MAX_ON - 2) -> (max_strikes == 2'd3)` | 1370674 | not expressible: the checker has no ADDR_MAX_ON |
| M122 | implies | `(max_on_limit == 7'd12) -> spi_enable` | 8671 | `(max_on_limit == 7'd12) |-> spi_enable` |
| M123 | implies | `(max_on_limit == 7'd12) -> (max_strikes == 2'd3)` | 8671 | `(max_on_limit == 7'd12) |-> (max_strikes == 2'd3)` |
| M124 | implies | `(max_on_limit == 7'd12) -> (cycles_per_step == 7'd16)` | 8671 | `(max_on_limit == 7'd12) |-> (cycles_per_step == 7'd16)` |
| M125 | implies | `(max_on_limit == 7'd12) -> !hiccup_all` | 8671 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `(max_on_limit == 7'd12) |-> !(&(dut_temp_dirty[6:4]))` |
| M126 | implies | `(max_on_limit == 7'd13) -> !pgood` | 308207 | not expressible: the checker has no pgood |
| M127 | implies | `(max_on_limit == 7'd13) -> !latch_state` | 308207 | not expressible: the checker has no latch_state |
| M128 | implies | `(max_on_limit == 7'd13) -> !en_switch` | 308207 | not expressible: the checker has no en_switch |
| M129 | implies | `(max_on_limit == 7'd13) -> !cp_state` | 308207 | not expressible: the checker has no cp_state |
| M130 | implies | `(max_on_limit == 7'd13) -> !uvlo_state` | 308207 | not expressible: the checker has no uvlo_state |
| M131 | implies | `(max_on_limit == 7'd13) -> (strike_level == 2'd0)` | 308207 | not expressible: the checker has no strike_level |
| M132 | implies | `(max_on_limit == 7'd13) -> spi_enable` | 308207 | `(max_on_limit == 7'd13) |-> spi_enable` |
| M133 | implies | `(max_on_limit == 7'd13) -> (cycles_per_step == 7'd16)` | 308207 | `(max_on_limit == 7'd13) |-> (cycles_per_step == 7'd16)` |
| M134 | implies | `(max_on_limit == 7'd13) -> !disable_armed` | 308207 | `(max_on_limit == 7'd13) |-> !dut_disable_armed` |
| M135 | implies | `(max_on_limit == 7'd16) -> spi_enable` | 2907 | `(max_on_limit == 7'd16) |-> spi_enable` |
| M136 | implies | `(max_on_limit == 7'd16) -> (trip_run == 6'd12)` | 2907 | `(max_on_limit == 7'd16) |-> (trip_run == 6'd12)` |
| M137 | implies | `(max_on_limit == 7'd16) -> (trip_ss == 6'd28)` | 2907 | `(max_on_limit == 7'd16) |-> (trip_ss == 6'd28)` |
| M138 | implies | `(max_on_limit == 7'd16) -> (cycles_per_step == 7'd16)` | 2907 | `(max_on_limit == 7'd16) |-> (cycles_per_step == 7'd16)` |
| M139 | implies | `(max_on_limit == 7'd16) -> !fault_reg_read_done` | 2907 | `(max_on_limit == 7'd16) |-> !fault_reg_read_done` |
| M140 | implies | `(max_on_limit == 7'd16) -> !hiccup_all` | 2907 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `(max_on_limit == 7'd16) |-> !(&(dut_temp_dirty[6:4]))` |
| M141 | implies | `(max_on_limit == 7'd16) -> !clean_all` | 2907 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `(max_on_limit == 7'd16) |-> !(&(dut_temp_dirty[10:8]))` |
| M142 | implies | `(max_on_limit == 7'd60) -> (trip_ss == 6'd20)` | 32563 | `(max_on_limit == 7'd60) |-> (trip_ss == 6'd20)` |
| M143 | implies | `(max_on_limit == 7'd60) -> (max_strikes == 2'd2)` | 32563 | `(max_on_limit == 7'd60) |-> (max_strikes == 2'd2)` |
| M144 | implies | `(max_on_limit == 7'd65) -> (trip_run == 6'd12)` | 20516 | `(max_on_limit == 7'd65) |-> (trip_run == 6'd12)` |
| M145 | implies | `(max_on_limit == 7'd65) -> !hiccup_all` | 20516 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `(max_on_limit == 7'd65) |-> !(&(dut_temp_dirty[6:4]))` |
| M146 | implies | `(max_on_limit == 7'd65) -> !clean_all` | 20516 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `(max_on_limit == 7'd65) |-> !(&(dut_temp_dirty[10:8]))` |
| M147 | implies | `(max_on_limit == 7'd83) -> (max_strikes == 2'd3)` | 1370674 | `(max_on_limit == 7'd83) |-> (max_strikes == 2'd3)` |
| M148 | implies | `(cycles_per_step == 7'd1) -> (trip_ss == 6'd28)` | 153248 | `(cycles_per_step == 7'd1) |-> (trip_ss == 6'd28)` |
| M149 | implies | `(cycles_per_step == 7'd3) -> spi_enable` | 3010 | `(cycles_per_step == 7'd3) |-> spi_enable` |
| M150 | implies | `(cycles_per_step == 7'd3) -> (trip_run == 6'd12)` | 3010 | `(cycles_per_step == 7'd3) |-> (trip_run == 6'd12)` |
| M151 | implies | `(cycles_per_step == 7'd3) -> (trip_ss == 6'd28)` | 3010 | `(cycles_per_step == 7'd3) |-> (trip_ss == 6'd28)` |
| M152 | implies | `(cycles_per_step == 7'd3) -> !fault_reg_read_done` | 3010 | `(cycles_per_step == 7'd3) |-> !fault_reg_read_done` |
| M153 | implies | `(cycles_per_step == 7'd3) -> !hiccup_all` | 3010 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `(cycles_per_step == 7'd3) |-> !(&(dut_temp_dirty[6:4]))` |
| M154 | implies | `(cycles_per_step == 7'd6) -> !integrity_OK` | 152 | `(cycles_per_step == 7'd6) |-> !integrity_OK` |
| M155 | implies | `(cycles_per_step == 7'd6) -> !txn_abort` | 152 | `(cycles_per_step == 7'd6) |-> !txn_abort` |
| M156 | implies | `(cycles_per_step == 7'd6) -> (sup_state == 2'd0)` | 152 | `(cycles_per_step == 7'd6) |-> (sup_state == 2'd0)` |
| M157 | implies | `(cycles_per_step == 7'd6) -> !en_switch_rise` | 152 | `(cycles_per_step == 7'd6) |-> !en_switch_rise` |
| M158 | implies | `(cycles_per_step == 7'd6) -> (trip_run == 6'd16)` | 152 | `(cycles_per_step == 7'd6) |-> (trip_run == 6'd16)` |
| M159 | implies | `(cycles_per_step == 7'd6) -> (trip_ss == 6'd28)` | 152 | `(cycles_per_step == 7'd6) |-> (trip_ss == 6'd28)` |
| M160 | implies | `(cycles_per_step == 7'd6) -> !fault_reg_read_done` | 152 | `(cycles_per_step == 7'd6) |-> !fault_reg_read_done` |
| M161 | implies | `(cycles_per_step == 7'd6) -> !write_rejected` | 152 | `(cycles_per_step == 7'd6) |-> !dut_write_rejected` |
| M162 | implies | `(cycles_per_step == 7'd6) -> !scratch_pending` | 152 | `(cycles_per_step == 7'd6) |-> !dut_scratch_pending` |
| M163 | implies | `(cycles_per_step == 7'd6) -> !disable_armed` | 152 | `(cycles_per_step == 7'd6) |-> !dut_disable_armed` |
| M164 | implies | `(cycles_per_step == 7'd6) -> !unlock_armed` | 152 | `(cycles_per_step == 7'd6) |-> !dut_unlock_armed` |
| M165 | implies | `(cycles_per_step == 7'd6) -> !hiccup_any` | 152 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `(cycles_per_step == 7'd6) |-> !(|(dut_temp_dirty[6:4]))` |
| M166 | implies | `(cycles_per_step == 7'd6) -> !clean_any` | 152 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `(cycles_per_step == 7'd6) |-> !(|(dut_temp_dirty[10:8]))` |
| M167 | implies | `(cycles_per_step == 7'd6) -> off_ok` | 152 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `(cycles_per_step == 7'd6) |-> ((sup_state == 2'd0))` |
| M168 | implies | `(cycles_per_step == 7'd17) -> spi_enable` | 10898 | `(cycles_per_step == 7'd17) |-> spi_enable` |
| M169 | implies | `(cycles_per_step == 7'd17) -> (max_on_limit == 7'd65)` | 10898 | `(cycles_per_step == 7'd17) |-> (max_on_limit == 7'd65)` |
| M170 | implies | `(cycles_per_step == 7'd64) -> spi_enable` | 1364 | `(cycles_per_step == 7'd64) |-> spi_enable` |
| M171 | implies | `(cycles_per_step == 7'd64) -> (trip_run == 6'd12)` | 1364 | `(cycles_per_step == 7'd64) |-> (trip_run == 6'd12)` |
| M172 | implies | `(cycles_per_step == 7'd64) -> !fault_reg_read_done` | 1364 | `(cycles_per_step == 7'd64) |-> !fault_reg_read_done` |
| M173 | implies | `(cycles_per_step == 7'd64) -> !hiccup_any` | 1364 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `(cycles_per_step == 7'd64) |-> !(|(dut_temp_dirty[6:4]))` |
| M174 | implies | `(cycles_per_step == 7'd64) -> !clean_all` | 1364 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `(cycles_per_step == 7'd64) |-> !(&(dut_temp_dirty[10:8]))` |
| M175 | implies | `fault_reg_read_done -> rd_byte_done` | 104 | `fault_reg_read_done |-> rd_byte_done` |
| M176 | implies | `scratch_pending -> (max_strikes == 2'd3)` | 63621 | `dut_scratch_pending |-> (max_strikes == 2'd3)` |
| M177 | implies | `disable_armed -> (max_strikes == 2'd3)` | 24370 | `dut_disable_armed |-> (max_strikes == 2'd3)` |
| M178 | implies | `en_pending_val -> en_pending` | 158828 | `dut_en_pending_val |-> dut_en_pending` |
| M179 | implies | `wd_expired -> (trip_run == 6'd12)` | 11 | not expressible: the checker has no wd_expired |
| M180 | implies | `wd_expired -> (trip_ss == 6'd28)` | 11 | not expressible: the checker has no wd_expired |
| M181 | implies | `wd_expired -> (cycles_per_step == 7'd16)` | 11 | not expressible: the checker has no wd_expired |
| M182 | implies | `wd_restored -> spi_enable` | 88097 | `dut_wd_restored |-> spi_enable` |
| M183 | implies | `wd_restored -> (trip_run == 6'd12)` | 88097 | `dut_wd_restored |-> (trip_run == 6'd12)` |
| M184 | implies | `wd_restored -> (trip_ss == 6'd28)` | 88097 | `dut_wd_restored |-> (trip_ss == 6'd28)` |
| M185 | implies | `wd_restored -> (cycles_per_step == 7'd16)` | 88097 | `dut_wd_restored |-> (cycles_per_step == 7'd16)` |
| M186 | implies | `hiccup_all -> hiccup_any` | 17268 (restated: hiccup_all as (&(dut_temp_dirty[6:4])), hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_all, hiccup_any defined by its RTL expression, confirmed on every trace)) | `(&(dut_temp_dirty[6:4])) |-> (|(dut_temp_dirty[6:4]))` |
| M187 | implies | `hiccup_any -> spi_enable` | 106983 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `(|(dut_temp_dirty[6:4])) |-> spi_enable` |
| M188 | implies | `clean_all -> spi_enable` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `(&(dut_temp_dirty[10:8])) |-> spi_enable` |
| M189 | implies | `clean_all -> clean_any` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])), clean_any as (|(dut_temp_dirty[10:8])) (clean_all, clean_any defined by its RTL expression, confirmed on every trace)) | `(&(dut_temp_dirty[10:8])) |-> (|(dut_temp_dirty[10:8]))` |
| M190 | implies | `off_ok -> (sup_state == 2'd0)` | 1095414 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `((sup_state == 2'd0)) |-> (sup_state == 2'd0)` |
| M191 | implies | `!unlock_armed -> threshold_reject` | 1643553 (restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | `!dut_unlock_armed |-> ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8])))))` |
| M192 | mutex | `never wd_expired and wr_en together` | 11 | not expressible: the checker has no wd_expired |
| M193 | mutex | `never rd_first and wd_expired together` | 11 | not expressible: the checker has no wd_expired |
| M194 | mutex | `never rd_byte_done and wd_expired together` | 11 | not expressible: the checker has no wd_expired |
| M195 | mutex | `never fault_reg_read_done and integrity_OK together` | 104 | `!(fault_reg_read_done && integrity_OK)` |
| M196 | mutex | `never fault_reg_read_done and txn_abort together` | 104 | `!(fault_reg_read_done && txn_abort)` |
| M197 | mutex | `never en_switch_rise and fault_reg_read_done together` | 104 | `!(en_switch_rise && fault_reg_read_done)` |
| M198 | mutex | `never en_switch_rise and wd_expired together` | 11 | not expressible: the checker has no wd_expired |
| M199 | mutex | `never en_switch_rise and hiccup_all together` | 179 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `!(en_switch_rise && (&(dut_temp_dirty[6:4])))` |
| M200 | mutex | `never clean_all and en_switch_rise together` | 179 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `!((&(dut_temp_dirty[10:8])) && en_switch_rise)` |
| M201 | mutex | `never otp_state and wd_expired together` | 11 | not expressible: the checker has no otp_state, wd_expired |
| M202 | mutex | `never uvlo_state and wd_expired together` | 11 | not expressible: the checker has no uvlo_state, wd_expired |
| M203 | mutex | `never spi_enable and wd_expired together` | 11 | not expressible: the checker has no wd_expired |
| M204 | mutex | `never hiccup_all and scratch_pending together` | 17268 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `!((&(dut_temp_dirty[6:4])) && dut_scratch_pending)` |
| M205 | mutex | `never hiccup_any and wd_expired together` | 11 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M206 | mutex | `never clean_any and wd_expired together` | 11 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M207 | mutex | `never off_change and wd_expired together` | 11 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M208 | next | `wr_en |=> !wd_expired` | 41757 | not expressible: the checker has no wd_expired |
| M209 | next | `rd_first |=> !fault_reg_read_done` | 4018 | `$past(rst_n) && rd_first |=> !fault_reg_read_done` |
| M210 | next | `rd_first |=> !wd_expired` | 4018 | not expressible: the checker has no wd_expired |
| M211 | next | `rd_byte_done |=> !wd_expired` | 5634 | not expressible: the checker has no wd_expired |
| M212 | next | `integrity_OK |=> !fault_reg_read_done` | 1280 | `$past(rst_n) && integrity_OK |=> !fault_reg_read_done` |
| M213 | next | `integrity_OK |=> !scratch_pending` | 1280 | `$past(rst_n) && integrity_OK |=> !dut_scratch_pending` |
| M214 | next | `integrity_OK |=> !disable_armed` | 1280 | `$past(rst_n) && integrity_OK |=> !dut_disable_armed` |
| M215 | next | `integrity_OK |=> !unlock_armed` | 1280 | `$past(rst_n) && integrity_OK |=> !dut_unlock_armed` |
| M216 | next | `integrity_OK |=> !en_pending` | 1280 | `$past(rst_n) && integrity_OK |=> !dut_en_pending` |
| M217 | next | `integrity_OK |=> !wd_expired` | 1280 | not expressible: the checker has no wd_expired |
| M218 | next | `integrity_OK |=> !hiccup_any` | 1280 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && integrity_OK |=> !(|(dut_temp_dirty[6:4]))` |
| M219 | next | `integrity_OK |=> !clean_any` | 1280 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && integrity_OK |=> !(|(dut_temp_dirty[10:8]))` |
| M220 | next | `integrity_OK |=> !off_change` | 1280 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && integrity_OK |=> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M221 | next | `txn_abort |=> !fault_reg_read_done` | 1053 | `$past(rst_n) && txn_abort |=> !fault_reg_read_done` |
| M222 | next | `txn_abort |=> !scratch_pending` | 1053 | `$past(rst_n) && txn_abort |=> !dut_scratch_pending` |
| M223 | next | `txn_abort |=> !disable_armed` | 1053 | `$past(rst_n) && txn_abort |=> !dut_disable_armed` |
| M224 | next | `txn_abort |=> !unlock_armed` | 1053 | `$past(rst_n) && txn_abort |=> !dut_unlock_armed` |
| M225 | next | `txn_abort |=> !en_pending` | 1053 | `$past(rst_n) && txn_abort |=> !dut_en_pending` |
| M226 | next | `txn_abort |=> !wd_expired` | 1053 | not expressible: the checker has no wd_expired |
| M227 | next | `txn_abort |=> !hiccup_any` | 1053 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && txn_abort |=> !(|(dut_temp_dirty[6:4]))` |
| M228 | next | `txn_abort |=> !clean_any` | 1053 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && txn_abort |=> !(|(dut_temp_dirty[10:8]))` |
| M229 | next | `txn_abort |=> !off_change` | 1053 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && txn_abort |=> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M230 | next | `(sup_state == 2'd1) |=> (max_strikes == 2'd3)` | 96196 | `$past(rst_n) && (sup_state == 2'd1) |=> (max_strikes == 2'd3)` |
| M231 | next | `(sup_state == 2'd1) |=> !hiccup_all` | 96196 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (sup_state == 2'd1) |=> !(&(dut_temp_dirty[6:4]))` |
| M232 | next | `(sup_state == 2'd1) |=> !clean_all` | 96196 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (sup_state == 2'd1) |=> !(&(dut_temp_dirty[10:8]))` |
| M233 | next | `(sup_state == 2'd3) |=> !wd_expired` | 345835 | not expressible: the checker has no wd_expired |
| M234 | next | `pgood |=> (max_strikes == 2'd3)` | 220772 | not expressible: the checker has no pgood |
| M235 | next | `latch_state |=> (max_strikes == 2'd3)` | 222656 | not expressible: the checker has no latch_state |
| M236 | next | `en_switch |=> (max_strikes == 2'd3)` | 224508 | not expressible: the checker has no en_switch |
| M237 | next | `en_switch_rise |=> (max_strikes == 2'd3)` | 179 | `$past(rst_n) && en_switch_rise |=> (max_strikes == 2'd3)` |
| M238 | next | `en_switch_rise |=> !hiccup_all` | 179 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && en_switch_rise |=> !(&(dut_temp_dirty[6:4]))` |
| M239 | next | `en_switch_rise |=> !clean_all` | 179 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && en_switch_rise |=> !(&(dut_temp_dirty[10:8]))` |
| M240 | next | `cp_state |=> (max_strikes == 2'd3)` | 221870 | not expressible: the checker has no cp_state |
| M241 | next | `otp_state |=> (max_strikes == 2'd3)` | 351389 | not expressible: the checker has no otp_state |
| M242 | next | `uvlo_state |=> (max_strikes == 2'd3)` | 223395 | not expressible: the checker has no uvlo_state |
| M243 | next | `uvlo_state |=> !wd_expired` | 223395 | not expressible: the checker has no uvlo_state, wd_expired |
| M244 | next | `(strike_level == 2'd1) |=> (max_strikes == 2'd3)` | 119228 | not expressible: the checker has no strike_level |
| M245 | next | `(strike_level == 2'd1) |=> !wd_expired` | 119228 | not expressible: the checker has no strike_level, wd_expired |
| M246 | next | `(strike_level == 2'd2) |=> (max_strikes == 2'd3)` | 117982 | not expressible: the checker has no strike_level |
| M247 | next | `(strike_level == 2'd3) |=> (max_strikes == 2'd3)` | 104073 | not expressible: the checker has no strike_level |
| M248 | next | `(strike_level == 2'd3) |=> !wd_expired` | 104073 | not expressible: the checker has no strike_level, wd_expired |
| M249 | next | `spi_enable |=> !wd_expired` | 1529968 | not expressible: the checker has no wd_expired |
| M250 | next | `!spi_enable |=> !hiccup_any` | 213387 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !spi_enable |=> !(|(dut_temp_dirty[6:4]))` |
| M251 | next | `!spi_enable |=> !clean_all` | 213387 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !spi_enable |=> !(&(dut_temp_dirty[10:8]))` |
| M252 | next | `(trip_run == 6'd5) |=> spi_enable` | 96504 | `$past(rst_n) && (trip_run == 6'd5) |=> spi_enable` |
| M253 | next | `(trip_run == 6'd5) |=> (max_on_limit >= ADDR_MAX_ON - 1)` | 96504 | not expressible: the checker has no ADDR_MAX_ON |
| M254 | next | `(trip_run == 6'd5) |=> (max_on_limit >= ADDR_MAX_ON - 2)` | 96504 | not expressible: the checker has no ADDR_MAX_ON |
| M255 | next | `(trip_run == 6'd5) |=> (max_on_limit == 7'd83)` | 96504 | `$past(rst_n) && (trip_run == 6'd5) |=> (max_on_limit == 7'd83)` |
| M256 | next | `(trip_run == 6'd5) |=> (cycles_per_step == 7'd1)` | 96504 | `$past(rst_n) && (trip_run == 6'd5) |=> (cycles_per_step == 7'd1)` |
| M257 | next | `(trip_run == 6'd5) |=> !disable_armed` | 96504 | `$past(rst_n) && (trip_run == 6'd5) |=> !dut_disable_armed` |
| M258 | next | `(trip_run == 6'd5) |=> !hiccup_all` | 96504 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (trip_run == 6'd5) |=> !(&(dut_temp_dirty[6:4]))` |
| M259 | next | `(trip_run == 6'd5) |=> !clean_any` | 96504 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (trip_run == 6'd5) |=> !(|(dut_temp_dirty[10:8]))` |
| M260 | next | `(trip_run == 6'd9) |=> (cycles_per_step == 7'd16)` | 92860 | `$past(rst_n) && (trip_run == 6'd9) |=> (cycles_per_step == 7'd16)` |
| M261 | next | `(trip_run == 6'd9) |=> !unlock_armed` | 92860 | `$past(rst_n) && (trip_run == 6'd9) |=> !dut_unlock_armed` |
| M262 | next | `(trip_run == 6'd9) |=> !wd_expired` | 92860 | not expressible: the checker has no wd_expired |
| M263 | next | `(trip_run == 6'd9) |=> !wd_restored` | 92860 | `$past(rst_n) && (trip_run == 6'd9) |=> !dut_wd_restored` |
| M264 | next | `(trip_run == 6'd9) |=> !hiccup_any` | 92860 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (trip_run == 6'd9) |=> !(|(dut_temp_dirty[6:4]))` |
| M265 | next | `(trip_run == 6'd9) |=> !clean_any` | 92860 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (trip_run == 6'd9) |=> !(|(dut_temp_dirty[10:8]))` |
| M266 | next | `(trip_run == 6'd9) |=> off_ok` | 92860 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `$past(rst_n) && (trip_run == 6'd9) |=> ((sup_state == 2'd0))` |
| M267 | next | `(trip_run == 6'd9) |=> !off_change` | 92860 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (trip_run == 6'd9) |=> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M268 | next | `(trip_run == 6'd13) |=> !en_pending` | 68506 | `$past(rst_n) && (trip_run == 6'd13) |=> !dut_en_pending` |
| M269 | next | `(trip_run == 6'd16) |=> spi_enable` | 246017 | `$past(rst_n) && (trip_run == 6'd16) |=> spi_enable` |
| M270 | next | `(trip_run == 6'd16) |=> !wd_restored` | 246017 | `$past(rst_n) && (trip_run == 6'd16) |=> !dut_wd_restored` |
| M271 | next | `(trip_ss == 6'd1) |=> spi_enable` | 274142 | `$past(rst_n) && (trip_ss == 6'd1) |=> spi_enable` |
| M272 | next | `(trip_ss == 6'd1) |=> (cycles_per_step == 7'd16)` | 274142 | `$past(rst_n) && (trip_ss == 6'd1) |=> (cycles_per_step == 7'd16)` |
| M273 | next | `(trip_ss == 6'd1) |=> !disable_armed` | 274142 | `$past(rst_n) && (trip_ss == 6'd1) |=> !dut_disable_armed` |
| M274 | next | `(trip_ss == 6'd1) |=> !wd_restored` | 274142 | `$past(rst_n) && (trip_ss == 6'd1) |=> !dut_wd_restored` |
| M275 | next | `(trip_ss == 6'd20) |=> !write_rejected` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> !dut_write_rejected` |
| M276 | next | `(trip_ss == 6'd20) |=> !scratch_pending` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> !dut_scratch_pending` |
| M277 | next | `(trip_ss == 6'd20) |=> !disable_armed` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> !dut_disable_armed` |
| M278 | next | `(trip_ss == 6'd32) |=> spi_enable` | 22421 | `$past(rst_n) && (trip_ss == 6'd32) |=> spi_enable` |
| M279 | next | `(trip_ss == 6'd32) |=> (max_strikes == 2'd3)` | 22421 | `$past(rst_n) && (trip_ss == 6'd32) |=> (max_strikes == 2'd3)` |
| M280 | next | `(trip_ss == 6'd32) |=> !wd_restored` | 22421 | `$past(rst_n) && (trip_ss == 6'd32) |=> !dut_wd_restored` |
| M281 | next | `(trip_ss == 6'd32) |=> !hiccup_all` | 22421 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (trip_ss == 6'd32) |=> !(&(dut_temp_dirty[6:4]))` |
| M282 | next | `(max_strikes == 2'd1) |=> (trip_run == 6'd16)` | 111033 | `$past(rst_n) && (max_strikes == 2'd1) |=> (trip_run == 6'd16)` |
| M283 | next | `(max_strikes == 2'd1) |=> (trip_ss == 6'd1)` | 111033 | `$past(rst_n) && (max_strikes == 2'd1) |=> (trip_ss == 6'd1)` |
| M284 | next | `(max_strikes == 2'd1) |=> !scratch_pending` | 111033 | `$past(rst_n) && (max_strikes == 2'd1) |=> !dut_scratch_pending` |
| M285 | next | `(max_strikes == 2'd1) |=> !en_pending` | 111033 | `$past(rst_n) && (max_strikes == 2'd1) |=> !dut_en_pending` |
| M286 | next | `(max_on_limit == 7'd12) |=> spi_enable` | 8668 | `$past(rst_n) && (max_on_limit == 7'd12) |=> spi_enable` |
| M287 | next | `(max_on_limit == 7'd12) |=> (max_strikes == 2'd3)` | 8668 | `$past(rst_n) && (max_on_limit == 7'd12) |=> (max_strikes == 2'd3)` |
| M288 | next | `(max_on_limit == 7'd12) |=> (cycles_per_step == 7'd16)` | 8668 | `$past(rst_n) && (max_on_limit == 7'd12) |=> (cycles_per_step == 7'd16)` |
| M289 | next | `(max_on_limit == 7'd12) |=> !hiccup_all` | 8668 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (max_on_limit == 7'd12) |=> !(&(dut_temp_dirty[6:4]))` |
| M290 | next | `(max_on_limit == 7'd13) |=> spi_enable` | 308206 | `$past(rst_n) && (max_on_limit == 7'd13) |=> spi_enable` |
| M291 | next | `(max_on_limit == 7'd13) |=> (cycles_per_step == 7'd16)` | 308206 | `$past(rst_n) && (max_on_limit == 7'd13) |=> (cycles_per_step == 7'd16)` |
| M292 | next | `(max_on_limit == 7'd13) |=> !disable_armed` | 308206 | `$past(rst_n) && (max_on_limit == 7'd13) |=> !dut_disable_armed` |
| M293 | next | `(max_on_limit == 7'd16) |=> spi_enable` | 2906 | `$past(rst_n) && (max_on_limit == 7'd16) |=> spi_enable` |
| M294 | next | `(max_on_limit == 7'd16) |=> (trip_run == 6'd12)` | 2906 | `$past(rst_n) && (max_on_limit == 7'd16) |=> (trip_run == 6'd12)` |
| M295 | next | `(max_on_limit == 7'd16) |=> (trip_ss == 6'd28)` | 2906 | `$past(rst_n) && (max_on_limit == 7'd16) |=> (trip_ss == 6'd28)` |
| M296 | next | `(max_on_limit == 7'd16) |=> (cycles_per_step == 7'd16)` | 2906 | `$past(rst_n) && (max_on_limit == 7'd16) |=> (cycles_per_step == 7'd16)` |
| M297 | next | `(max_on_limit == 7'd16) |=> !fault_reg_read_done` | 2906 | `$past(rst_n) && (max_on_limit == 7'd16) |=> !fault_reg_read_done` |
| M298 | next | `(max_on_limit == 7'd16) |=> !hiccup_all` | 2906 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (max_on_limit == 7'd16) |=> !(&(dut_temp_dirty[6:4]))` |
| M299 | next | `(max_on_limit == 7'd16) |=> !clean_all` | 2906 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (max_on_limit == 7'd16) |=> !(&(dut_temp_dirty[10:8]))` |
| M300 | next | `(max_on_limit == 7'd65) |=> (trip_run == 6'd12)` | 20514 | `$past(rst_n) && (max_on_limit == 7'd65) |=> (trip_run == 6'd12)` |
| M301 | next | `(max_on_limit == 7'd65) |=> !hiccup_all` | 20514 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (max_on_limit == 7'd65) |=> !(&(dut_temp_dirty[6:4]))` |
| M302 | next | `(max_on_limit == 7'd65) |=> !clean_all` | 20514 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (max_on_limit == 7'd65) |=> !(&(dut_temp_dirty[10:8]))` |
| M303 | next | `(cycles_per_step == 7'd1) |=> (trip_ss == 6'd28)` | 153247 | `$past(rst_n) && (cycles_per_step == 7'd1) |=> (trip_ss == 6'd28)` |
| M304 | next | `(cycles_per_step == 7'd1) |=> !wd_expired` | 153247 | not expressible: the checker has no wd_expired |
| M305 | next | `(cycles_per_step == 7'd1) |=> !wd_restored` | 153247 | `$past(rst_n) && (cycles_per_step == 7'd1) |=> !dut_wd_restored` |
| M306 | next | `(cycles_per_step == 7'd3) |=> spi_enable` | 3009 | `$past(rst_n) && (cycles_per_step == 7'd3) |=> spi_enable` |
| M307 | next | `(cycles_per_step == 7'd3) |=> (trip_run == 6'd12)` | 3009 | `$past(rst_n) && (cycles_per_step == 7'd3) |=> (trip_run == 6'd12)` |
| M308 | next | `(cycles_per_step == 7'd3) |=> (trip_ss == 6'd28)` | 3009 | `$past(rst_n) && (cycles_per_step == 7'd3) |=> (trip_ss == 6'd28)` |
| M309 | next | `(cycles_per_step == 7'd3) |=> (max_on_limit >= ADDR_MAX_ON - 1)` | 3009 | not expressible: the checker has no ADDR_MAX_ON |
| M310 | next | `(cycles_per_step == 7'd3) |=> (max_on_limit >= ADDR_MAX_ON - 2)` | 3009 | not expressible: the checker has no ADDR_MAX_ON |
| M311 | next | `(cycles_per_step == 7'd3) |=> (max_on_limit == 7'd83)` | 3009 | `$past(rst_n) && (cycles_per_step == 7'd3) |=> (max_on_limit == 7'd83)` |
| M312 | next | `(cycles_per_step == 7'd3) |=> !fault_reg_read_done` | 3009 | `$past(rst_n) && (cycles_per_step == 7'd3) |=> !fault_reg_read_done` |
| M313 | next | `(cycles_per_step == 7'd3) |=> !wd_restored` | 3009 | `$past(rst_n) && (cycles_per_step == 7'd3) |=> !dut_wd_restored` |
| M314 | next | `(cycles_per_step == 7'd3) |=> !hiccup_all` | 3009 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (cycles_per_step == 7'd3) |=> !(&(dut_temp_dirty[6:4]))` |
| M315 | next | `(cycles_per_step == 7'd6) |=> (trip_run == 6'd16)` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> (trip_run == 6'd16)` |
| M316 | next | `(cycles_per_step == 7'd6) |=> (trip_ss == 6'd28)` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> (trip_ss == 6'd28)` |
| M317 | next | `(cycles_per_step == 7'd6) |=> (max_on_limit >= ADDR_MAX_ON - 1)` | 151 | not expressible: the checker has no ADDR_MAX_ON |
| M318 | next | `(cycles_per_step == 7'd6) |=> (max_on_limit >= ADDR_MAX_ON - 2)` | 151 | not expressible: the checker has no ADDR_MAX_ON |
| M319 | next | `(cycles_per_step == 7'd6) |=> (max_on_limit == 7'd83)` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> (max_on_limit == 7'd83)` |
| M320 | next | `(cycles_per_step == 7'd6) |=> !fault_reg_read_done` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> !fault_reg_read_done` |
| M321 | next | `(cycles_per_step == 7'd6) |=> !write_rejected` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> !dut_write_rejected` |
| M322 | next | `(cycles_per_step == 7'd6) |=> !scratch_pending` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> !dut_scratch_pending` |
| M323 | next | `(cycles_per_step == 7'd6) |=> !disable_armed` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> !dut_disable_armed` |
| M324 | next | `(cycles_per_step == 7'd6) |=> !unlock_armed` | 151 | `$past(rst_n) && (cycles_per_step == 7'd6) |=> !dut_unlock_armed` |
| M325 | next | `(cycles_per_step == 7'd6) |=> !hiccup_any` | 151 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (cycles_per_step == 7'd6) |=> !(|(dut_temp_dirty[6:4]))` |
| M326 | next | `(cycles_per_step == 7'd6) |=> !clean_any` | 151 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (cycles_per_step == 7'd6) |=> !(|(dut_temp_dirty[10:8]))` |
| M327 | next | `(cycles_per_step == 7'd6) |=> off_ok` | 151 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `$past(rst_n) && (cycles_per_step == 7'd6) |=> ((sup_state == 2'd0))` |
| M328 | next | `(cycles_per_step == 7'd17) |=> spi_enable` | 10897 | `$past(rst_n) && (cycles_per_step == 7'd17) |=> spi_enable` |
| M329 | next | `(cycles_per_step == 7'd64) |=> spi_enable` | 1362 | `$past(rst_n) && (cycles_per_step == 7'd64) |=> spi_enable` |
| M330 | next | `(cycles_per_step == 7'd64) |=> (trip_run == 6'd12)` | 1362 | `$past(rst_n) && (cycles_per_step == 7'd64) |=> (trip_run == 6'd12)` |
| M331 | next | `(cycles_per_step == 7'd64) |=> (max_on_limit >= ADDR_MAX_ON - 1)` | 1362 | not expressible: the checker has no ADDR_MAX_ON |
| M332 | next | `(cycles_per_step == 7'd64) |=> (max_on_limit >= ADDR_MAX_ON - 2)` | 1362 | not expressible: the checker has no ADDR_MAX_ON |
| M333 | next | `(cycles_per_step == 7'd64) |=> (max_on_limit == 7'd83)` | 1362 | `$past(rst_n) && (cycles_per_step == 7'd64) |=> (max_on_limit == 7'd83)` |
| M334 | next | `(cycles_per_step == 7'd64) |=> !fault_reg_read_done` | 1362 | `$past(rst_n) && (cycles_per_step == 7'd64) |=> !fault_reg_read_done` |
| M335 | next | `(cycles_per_step == 7'd64) |=> !wd_restored` | 1362 | `$past(rst_n) && (cycles_per_step == 7'd64) |=> !dut_wd_restored` |
| M336 | next | `(cycles_per_step == 7'd64) |=> !hiccup_any` | 1362 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (cycles_per_step == 7'd64) |=> !(|(dut_temp_dirty[6:4]))` |
| M337 | next | `(cycles_per_step == 7'd64) |=> !clean_all` | 1362 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (cycles_per_step == 7'd64) |=> !(&(dut_temp_dirty[10:8]))` |
| M338 | next | `fault_reg_read_done |=> !hiccup_all` | 104 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && fault_reg_read_done |=> !(&(dut_temp_dirty[6:4]))` |
| M339 | next | `fault_reg_read_done |=> !clean_all` | 104 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && fault_reg_read_done |=> !(&(dut_temp_dirty[10:8]))` |
| M340 | next | `scratch_pending |=> (max_strikes == 2'd3)` | 63611 | `$past(rst_n) && dut_scratch_pending |=> (max_strikes == 2'd3)` |
| M341 | next | `scratch_pending |=> !hiccup_all` | 63611 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && dut_scratch_pending |=> !(&(dut_temp_dirty[6:4]))` |
| M342 | next | `disable_armed |=> (max_strikes == 2'd3)` | 24366 | `$past(rst_n) && dut_disable_armed |=> (max_strikes == 2'd3)` |
| M343 | next | `disable_armed |=> !wd_expired` | 24366 | not expressible: the checker has no wd_expired |
| M344 | next | `disable_armed |=> !hiccup_all` | 24366 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && dut_disable_armed |=> !(&(dut_temp_dirty[6:4]))` |
| M345 | next | `disable_armed |=> !clean_all` | 24366 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && dut_disable_armed |=> !(&(dut_temp_dirty[10:8]))` |
| M346 | next | `wd_expired |=> spi_enable` | 11 | not expressible: the checker has no wd_expired |
| M347 | next | `wd_expired |=> (trip_run == 6'd12)` | 11 | not expressible: the checker has no wd_expired |
| M348 | next | `wd_expired |=> (trip_ss == 6'd28)` | 11 | not expressible: the checker has no wd_expired |
| M349 | next | `wd_expired |=> (max_on_limit >= ADDR_MAX_ON - 1)` | 11 | not expressible: the checker has no wd_expired |
| M350 | next | `wd_expired |=> (max_on_limit >= ADDR_MAX_ON - 2)` | 11 | not expressible: the checker has no wd_expired |
| M351 | next | `wd_expired |=> (max_on_limit == 7'd83)` | 11 | not expressible: the checker has no wd_expired |
| M352 | next | `wd_expired |=> (cycles_per_step == 7'd16)` | 11 | not expressible: the checker has no wd_expired |
| M353 | next | `wd_expired |=> !disable_armed` | 11 | not expressible: the checker has no wd_expired |
| M354 | next | `wd_expired |=> !clean_any` | 11 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M355 | next | `wd_expired |=> !off_change` | 11 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M356 | next | `wd_restored |=> (trip_run == 6'd12)` | 88088 | `$past(rst_n) && dut_wd_restored |=> (trip_run == 6'd12)` |
| M357 | next | `wd_restored |=> (trip_ss == 6'd28)` | 88088 | `$past(rst_n) && dut_wd_restored |=> (trip_ss == 6'd28)` |
| M358 | next | `wd_restored |=> (max_on_limit >= ADDR_MAX_ON - 1)` | 88088 | not expressible: the checker has no ADDR_MAX_ON |
| M359 | next | `wd_restored |=> (max_on_limit >= ADDR_MAX_ON - 2)` | 88088 | not expressible: the checker has no ADDR_MAX_ON |
| M360 | next | `wd_restored |=> (max_on_limit == 7'd83)` | 88088 | `$past(rst_n) && dut_wd_restored |=> (max_on_limit == 7'd83)` |
| M361 | next | `wd_restored |=> (cycles_per_step == 7'd16)` | 88088 | `$past(rst_n) && dut_wd_restored |=> (cycles_per_step == 7'd16)` |
| M362 | next | `wd_restored |=> !clean_all` | 88088 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && dut_wd_restored |=> !(&(dut_temp_dirty[10:8]))` |
| M363 | next | `hiccup_all |=> spi_enable` | 17268 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[6:4])) |=> spi_enable` |
| M364 | next | `hiccup_all |=> !fault_reg_read_done` | 17268 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[6:4])) |=> !fault_reg_read_done` |
| M365 | next | `hiccup_all |=> !scratch_pending` | 17268 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[6:4])) |=> !dut_scratch_pending` |
| M366 | next | `hiccup_all |=> !disable_armed` | 17268 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[6:4])) |=> !dut_disable_armed` |
| M367 | next | `!hiccup_any |=> !hiccup_all` | 1636396 (restated: hiccup_all as (&(dut_temp_dirty[6:4])), hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_all, hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !(|(dut_temp_dirty[6:4])) |=> !(&(dut_temp_dirty[6:4]))` |
| M368 | next | `clean_all |=> spi_enable` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[10:8])) |=> spi_enable` |
| M369 | next | `clean_all |=> !fault_reg_read_done` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[10:8])) |=> !fault_reg_read_done` |
| M370 | next | `clean_all |=> !disable_armed` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[10:8])) |=> !dut_disable_armed` |
| M371 | next | `clean_all |=> !wd_restored` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (&(dut_temp_dirty[10:8])) |=> !dut_wd_restored` |
| M372 | next | `clean_any |=> !wd_expired` | 86906 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M373 | next | `!clean_any |=> !clean_all` | 1656449 (restated: clean_all as (&(dut_temp_dirty[10:8])), clean_any as (|(dut_temp_dirty[10:8])) (clean_all, clean_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !(|(dut_temp_dirty[10:8])) |=> !(&(dut_temp_dirty[10:8]))` |
| M374 | next | `off_change |=> !wd_expired` | 188522 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no wd_expired |
| M375 | eventually | `en_switch_rise is followed by scratch_pending within the run (longest wait 5650)` | 130 (delay 5650; open 0) | not expressible as drafted: the longest wait (5650 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M376 | eventually | `en_switch_rise is followed by hiccup_any within the run (longest wait 7990)` | 142 (delay 7990; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (7990 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M377 | eventually | `(trip_run == 6'd5) is followed by scratch_pending within the run (longest wait 43126)` | 54525 (delay 43126; open 0) | not expressible as drafted: the longest wait (43126 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M378 | eventually | `(trip_run == 6'd5) is followed by unlock_armed within the run (longest wait 8509)` | 10968 (delay 8509; open 0) | not expressible as drafted: the longest wait (8509 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M379 | eventually | `(trip_run == 6'd5) is followed by en_pending within the run (longest wait 41876)` | 62462 (delay 41876; open 0) | not expressible as drafted: the longest wait (41876 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M380 | eventually | `(trip_run == 6'd5) is followed by en_pending_val within the run (longest wait 41876)` | 62462 (delay 41876; open 0) | not expressible as drafted: the longest wait (41876 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M381 | eventually | `(trip_run == 6'd5) is followed by hiccup_any within the run (longest wait 10909)` | 10968 (delay 10909; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (10909 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M382 | eventually | `(trip_run == 6'd9) is followed by scratch_pending within the run (longest wait 1200)` | 2498 (delay 1200; open 0) | not expressible as drafted: the longest wait (1200 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M383 | eventually | `(trip_run == 6'd9) is followed by disable_armed within the run (longest wait 18701)` | 27061 (delay 18701; open 0) | not expressible as drafted: the longest wait (18701 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M384 | eventually | `(trip_run == 6'd9) is followed by en_pending within the run (longest wait 16600)` | 25347 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M385 | eventually | `(trip_run == 6'd9) is followed by en_pending_val within the run (longest wait 16600)` | 17049 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M386 | eventually | `(trip_run == 6'd13) is followed by unlock_armed within the run (longest wait 48459)` | 68506 (delay 48459; open 0) | not expressible as drafted: the longest wait (48459 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M387 | eventually | `(trip_run == 6'd13) is followed by hiccup_all within the run (longest wait 37049)` | 68506 (delay 37049; open 0; restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (37049 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M388 | eventually | `(trip_run == 6'd13) is followed by hiccup_any within the run (longest wait 35833)` | 68506 (delay 35833; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (35833 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M389 | eventually | `(trip_run == 6'd13) is followed by clean_any within the run (longest wait 38265)` | 68506 (delay 38265; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (38265 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M390 | eventually | `(trip_ss == 6'd2) is followed by scratch_pending within the run (longest wait 256)` | 599 (delay 256; open 0) | not expressible as drafted: the longest wait (256 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M391 | eventually | `(trip_ss == 6'd2) is followed by disable_armed within the run (longest wait 461)` | 477 (delay 461; open 0) | not expressible as drafted: the longest wait (461 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M392 | eventually | `(trip_ss == 6'd2) is followed by unlock_armed within the run (longest wait 63)` | 107 (delay 63; open 0) | not expressible as drafted: the longest wait (63 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M393 | eventually | `(trip_ss == 6'd2) is followed by en_pending within the run (longest wait 280)` | 599 (delay 280; open 0) | not expressible as drafted: the longest wait (280 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M394 | eventually | `(trip_ss == 6'd2) is followed by en_pending_val within the run (longest wait 280)` | 599 (delay 280; open 0) | not expressible as drafted: the longest wait (280 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M395 | eventually | `(trip_ss == 6'd2) is followed by clean_any within the run (longest wait 763)` | 949 (delay 763; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (763 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M396 | eventually | `(trip_ss == 6'd20) is followed by en_pending within the run (longest wait 16600)` | 17049 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M397 | eventually | `(trip_ss == 6'd20) is followed by en_pending_val within the run (longest wait 16600)` | 17049 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M398 | eventually | `(trip_ss == 6'd32) is followed by scratch_pending within the run (longest wait 3191)` | 19883 (delay 3191; open 0) | not expressible as drafted: the longest wait (3191 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M399 | eventually | `(trip_ss == 6'd32) is followed by unlock_armed within the run (longest wait 2027)` | 19996 (delay 2027; open 0) | not expressible as drafted: the longest wait (2027 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M400 | eventually | `(trip_ss == 6'd32) is followed by en_pending within the run (longest wait 995)` | 21868 (delay 995; open 0) | not expressible as drafted: the longest wait (995 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M401 | eventually | `(trip_ss == 6'd32) is followed by en_pending_val within the run (longest wait 995)` | 21868 (delay 995; open 0) | not expressible as drafted: the longest wait (995 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M402 | eventually | `(trip_ss == 6'd32) is followed by hiccup_any within the run (longest wait 1563)` | 19250 (delay 1563; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1563 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M403 | eventually | `(trip_ss == 6'd32) is followed by clean_any within the run (longest wait 1756)` | 19646 (delay 1756; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1756 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M404 | eventually | `(max_strikes == 2'd1) is followed by scratch_pending within the run (longest wait 182438)` | 111033 (delay 182438; open 0) | not expressible as drafted: the longest wait (182438 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M405 | eventually | `(max_strikes == 2'd1) is followed by unlock_armed within the run (longest wait 60207)` | 111033 (delay 60207; open 0) | not expressible as drafted: the longest wait (60207 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M406 | eventually | `(max_strikes == 2'd1) is followed by en_pending within the run (longest wait 167463)` | 111033 (delay 167463; open 0) | not expressible as drafted: the longest wait (167463 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M407 | eventually | `(max_strikes == 2'd1) is followed by en_pending_val within the run (longest wait 167463)` | 111033 (delay 167463; open 0) | not expressible as drafted: the longest wait (167463 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M408 | eventually | `(max_strikes == 2'd1) is followed by hiccup_all within the run (longest wait 65807)` | 111033 (delay 65807; open 0; restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (65807 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M409 | eventually | `(max_strikes == 2'd1) is followed by hiccup_any within the run (longest wait 64207)` | 111033 (delay 64207; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (64207 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M410 | eventually | `(max_strikes == 2'd1) is followed by clean_all within the run (longest wait 69007)` | 111033 (delay 69007; open 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (69007 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M411 | eventually | `(max_strikes == 2'd1) is followed by clean_any within the run (longest wait 67407)` | 111033 (delay 67407; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (67407 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M412 | eventually | `(max_strikes == 2'd2) is followed by en_pending within the run (longest wait 16600)` | 17049 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M413 | eventually | `(max_strikes == 2'd2) is followed by en_pending_val within the run (longest wait 16600)` | 17049 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M414 | eventually | `(max_on_limit == 7'd12) is followed by scratch_pending within the run (longest wait 3191)` | 8258 (delay 3191; open 0) | not expressible as drafted: the longest wait (3191 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M415 | eventually | `(max_on_limit == 7'd12) is followed by disable_armed within the run (longest wait 1466)` | 7031 (delay 1466; open 0) | not expressible as drafted: the longest wait (1466 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M416 | eventually | `(max_on_limit == 7'd12) is followed by unlock_armed within the run (longest wait 2027)` | 7687 (delay 2027; open 0) | not expressible as drafted: the longest wait (2027 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M417 | eventually | `(max_on_limit == 7'd12) is followed by en_pending within the run (longest wait 995)` | 8618 (delay 995; open 0) | not expressible as drafted: the longest wait (995 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M418 | eventually | `(max_on_limit == 7'd12) is followed by en_pending_val within the run (longest wait 995)` | 8618 (delay 995; open 0) | not expressible as drafted: the longest wait (995 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M419 | eventually | `(max_on_limit == 7'd12) is followed by hiccup_any within the run (longest wait 1401)` | 7634 (delay 1401; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1401 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M420 | eventually | `(max_on_limit == 7'd12) is followed by clean_all within the run (longest wait 6141)` | 6141 (delay 6141; open 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (6141 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M421 | eventually | `(max_on_limit == 7'd12) is followed by clean_any within the run (longest wait 1756)` | 8251 (delay 1756; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1756 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M422 | eventually | `(max_on_limit == 7'd16) is followed by scratch_pending within the run (longest wait 1839)` | 2545 (delay 1839; open 0) | not expressible as drafted: the longest wait (1839 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M423 | eventually | `(max_on_limit == 7'd16) is followed by disable_armed within the run (longest wait 848)` | 975 (delay 848; open 0) | not expressible as drafted: the longest wait (848 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M424 | eventually | `(max_on_limit == 7'd16) is followed by unlock_armed within the run (longest wait 832)` | 1732 (delay 832; open 0) | not expressible as drafted: the longest wait (832 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M425 | eventually | `(max_on_limit == 7'd16) is followed by en_pending within the run (longest wait 638)` | 2906 (delay 638; open 0) | not expressible as drafted: the longest wait (638 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M426 | eventually | `(max_on_limit == 7'd16) is followed by en_pending_val within the run (longest wait 638)` | 2906 (delay 638; open 0) | not expressible as drafted: the longest wait (638 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M427 | eventually | `(max_on_limit == 7'd16) is followed by hiccup_any within the run (longest wait 1039)` | 2906 (delay 1039; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1039 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M428 | eventually | `(max_on_limit == 7'd16) is followed by clean_any within the run (longest wait 1665)` | 1732 (delay 1665; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1665 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M429 | eventually | `(max_on_limit == 7'd60) is followed by en_pending within the run (longest wait 16600)` | 17049 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M430 | eventually | `(max_on_limit == 7'd60) is followed by en_pending_val within the run (longest wait 16600)` | 17049 (delay 16600; open 0) | not expressible as drafted: the longest wait (16600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M431 | eventually | `(max_on_limit == 7'd65) is followed by scratch_pending within the run (longest wait 4460)` | 20288 (delay 4460; open 0) | not expressible as drafted: the longest wait (4460 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M432 | eventually | `(max_on_limit == 7'd65) is followed by disable_armed within the run (longest wait 3903)` | 19125 (delay 3903; open 0) | not expressible as drafted: the longest wait (3903 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M433 | eventually | `(max_on_limit == 7'd65) is followed by unlock_armed within the run (longest wait 2483)` | 18668 (delay 2483; open 0) | not expressible as drafted: the longest wait (2483 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M434 | eventually | `(max_on_limit == 7'd65) is followed by en_pending within the run (longest wait 1171)` | 20312 (delay 1171; open 0) | not expressible as drafted: the longest wait (1171 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M435 | eventually | `(max_on_limit == 7'd65) is followed by en_pending_val within the run (longest wait 1171)` | 20312 (delay 1171; open 0) | not expressible as drafted: the longest wait (1171 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M436 | eventually | `(max_on_limit == 7'd65) is followed by hiccup_any within the run (longest wait 2171)` | 18590 (delay 2171; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (2171 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M437 | eventually | `(max_on_limit == 7'd65) is followed by clean_any within the run (longest wait 3418)` | 17153 (delay 3418; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (3418 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M438 | eventually | `(cycles_per_step == 7'd1) is followed by scratch_pending within the run (longest wait 69577)` | 111268 (delay 69577; open 0) | not expressible as drafted: the longest wait (69577 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M439 | eventually | `(cycles_per_step == 7'd1) is followed by disable_armed within the run (longest wait 3903)` | 7935 (delay 3903; open 0) | not expressible as drafted: the longest wait (3903 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M440 | eventually | `(cycles_per_step == 7'd1) is followed by unlock_armed within the run (longest wait 27601)` | 67711 (delay 27601; open 0) | not expressible as drafted: the longest wait (27601 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M441 | eventually | `(cycles_per_step == 7'd1) is followed by en_pending within the run (longest wait 77690)` | 119205 (delay 77690; open 0) | not expressible as drafted: the longest wait (77690 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M442 | eventually | `(cycles_per_step == 7'd1) is followed by en_pending_val within the run (longest wait 77690)` | 119205 (delay 77690; open 0) | not expressible as drafted: the longest wait (77690 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M443 | eventually | `(cycles_per_step == 7'd1) is followed by hiccup_all within the run (longest wait 17008)` | 18657 (delay 17008; open 0; restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (17008 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M444 | eventually | `(cycles_per_step == 7'd1) is followed by hiccup_any within the run (longest wait 41060)` | 67711 (delay 41060; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (41060 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M445 | eventually | `(cycles_per_step == 7'd1) is followed by clean_all within the run (longest wait 18608)` | 18657 (delay 18608; open 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (18608 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M446 | eventually | `(cycles_per_step == 7'd1) is followed by clean_any within the run (longest wait 17808)` | 26592 (delay 17808; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (17808 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M447 | eventually | `(cycles_per_step == 7'd3) is followed by scratch_pending within the run (longest wait 981)` | 2068 (delay 981; open 0) | not expressible as drafted: the longest wait (981 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M448 | eventually | `(cycles_per_step == 7'd3) is followed by disable_armed within the run (longest wait 2000)` | 2576 (delay 2000; open 0) | not expressible as drafted: the longest wait (2000 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M449 | eventually | `(cycles_per_step == 7'd3) is followed by unlock_armed within the run (longest wait 2297)` | 3009 (delay 2297; open 0) | not expressible as drafted: the longest wait (2297 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M450 | eventually | `(cycles_per_step == 7'd3) is followed by en_pending within the run (longest wait 592)` | 3009 (delay 592; open 0) | not expressible as drafted: the longest wait (592 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M451 | eventually | `(cycles_per_step == 7'd3) is followed by en_pending_val within the run (longest wait 592)` | 3009 (delay 592; open 0) | not expressible as drafted: the longest wait (592 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M452 | eventually | `(cycles_per_step == 7'd3) is followed by hiccup_any within the run (longest wait 491)` | 775 (delay 491; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (491 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M453 | eventually | `(cycles_per_step == 7'd3) is followed by clean_all within the run (longest wait 1889)` | 1957 (delay 1889; open 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1889 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M454 | eventually | `(cycles_per_step == 7'd3) is followed by clean_any within the run (longest wait 726)` | 1957 (delay 726; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (726 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M455 | eventually | `(cycles_per_step == 7'd17) is followed by scratch_pending within the run (longest wait 4460)` | 10874 (delay 4460; open 0) | not expressible as drafted: the longest wait (4460 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M456 | eventually | `(cycles_per_step == 7'd17) is followed by disable_armed within the run (longest wait 2622)` | 10157 (delay 2622; open 0) | not expressible as drafted: the longest wait (2622 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M457 | eventually | `(cycles_per_step == 7'd17) is followed by unlock_armed within the run (longest wait 2483)` | 9051 (delay 2483; open 0) | not expressible as drafted: the longest wait (2483 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M458 | eventually | `(cycles_per_step == 7'd17) is followed by en_pending within the run (longest wait 776)` | 10695 (delay 776; open 0) | not expressible as drafted: the longest wait (776 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M459 | eventually | `(cycles_per_step == 7'd17) is followed by en_pending_val within the run (longest wait 776)` | 10695 (delay 776; open 0) | not expressible as drafted: the longest wait (776 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M460 | eventually | `(cycles_per_step == 7'd17) is followed by hiccup_any within the run (longest wait 1817)` | 10004 (delay 1817; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1817 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M461 | eventually | `(cycles_per_step == 7'd17) is followed by clean_any within the run (longest wait 1592)` | 9218 (delay 1592; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1592 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M462 | eventually | `(cycles_per_step == 7'd64) is followed by scratch_pending within the run (longest wait 256)` | 599 (delay 256; open 0) | not expressible as drafted: the longest wait (256 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M463 | eventually | `(cycles_per_step == 7'd64) is followed by disable_armed within the run (longest wait 461)` | 477 (delay 461; open 0) | not expressible as drafted: the longest wait (461 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M464 | eventually | `(cycles_per_step == 7'd64) is followed by unlock_armed within the run (longest wait 313)` | 520 (delay 313; open 0) | not expressible as drafted: the longest wait (313 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M465 | eventually | `(cycles_per_step == 7'd64) is followed by en_pending within the run (longest wait 280)` | 926 (delay 280; open 0) | not expressible as drafted: the longest wait (280 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M466 | eventually | `(cycles_per_step == 7'd64) is followed by en_pending_val within the run (longest wait 280)` | 926 (delay 280; open 0) | not expressible as drafted: the longest wait (280 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M467 | eventually | `(cycles_per_step == 7'd64) is followed by clean_any within the run (longest wait 763)` | 1276 (delay 763; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (763 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M468 | eventually | `disable_armed is followed by unlock_armed within the run (longest wait 18700)` | 13911 (delay 18700; open 0) | not expressible as drafted: the longest wait (18700 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M469 | eventually | `disable_armed is followed by en_pending within the run (longest wait 6600)` | 23357 (delay 6600; open 0) | not expressible as drafted: the longest wait (6600 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M470 | eventually | `disable_armed is followed by en_pending_val within the run (longest wait 36950)` | 18157 (delay 36950; open 0) | not expressible as drafted: the longest wait (36950 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M471 | eventually | `disable_armed is followed by hiccup_any within the run (longest wait 2302)` | 14457 (delay 2302; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (2302 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M472 | eventually | `wd_restored is followed by scratch_pending within the run (longest wait 1499)` | 6124 (delay 1499; open 0) | not expressible as drafted: the longest wait (1499 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M473 | eventually | `wd_restored is followed by disable_armed within the run (longest wait 777)` | 1050 (delay 777; open 0) | not expressible as drafted: the longest wait (777 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M474 | eventually | `wd_restored is followed by unlock_armed within the run (longest wait 1554)` | 5945 (delay 1554; open 0) | not expressible as drafted: the longest wait (1554 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M475 | eventually | `wd_restored is followed by en_pending within the run (longest wait 590)` | 8657 (delay 590; open 0) | not expressible as drafted: the longest wait (590 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M476 | eventually | `wd_restored is followed by en_pending_val within the run (longest wait 590)` | 8370 (delay 590; open 0) | not expressible as drafted: the longest wait (590 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M477 | eventually | `wd_restored is followed by hiccup_all within the run (longest wait 3424)` | 3755 (delay 3424; open 0; restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (3424 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M478 | eventually | `wd_restored is followed by hiccup_any within the run (longest wait 1278)` | 7323 (delay 1278; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (1278 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M479 | eventually | `wd_restored is followed by clean_any within the run (longest wait 791)` | 8212 (delay 791; open 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (791 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M480 | eventually | `clean_all is followed by scratch_pending within the run (longest wait 140611)` | 718 (delay 140611; open 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (140611 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M481 | eventually | `clean_all is followed by unlock_armed within the run (longest wait 82906)` | 551 (delay 82906; open 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (82906 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M482 | eventually | `clean_all is followed by hiccup_any within the run (longest wait 64207)` | 649 (delay 64207; open 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])), clean_all as (&(dut_temp_dirty[10:8])) (hiccup_any, clean_all defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (64207 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M483 | sticky | `(trip_run == 6'd1) stays true until reset` | 36313 (rises 1) | `$past(rst_n) && (trip_run == 6'd1) |=> (trip_run == 6'd1)` |
| M484 | sticky | `(trip_run == 6'd5) stays true until reset` | 96505 (rises 1) | `$past(rst_n) && (trip_run == 6'd5) |=> (trip_run == 6'd5)` |
| M485 | sticky | `(trip_run == 6'd9) stays true until reset` | 92865 (rises 5) | `$past(rst_n) && (trip_run == 6'd9) |=> (trip_run == 6'd9)` |
| M486 | sticky | `(trip_ss == 6'd2) stays true until reset` | 950 (rises 1) | `$past(rst_n) && (trip_ss == 6'd2) |=> (trip_ss == 6'd2)` |
| M487 | sticky | `(trip_ss == 6'd4) stays true until reset` | 36313 (rises 1) | `$past(rst_n) && (trip_ss == 6'd4) |=> (trip_ss == 6'd4)` |
| M488 | sticky | `(trip_ss == 6'd20) stays true until reset` | 48076 (rises 2) | `$past(rst_n) && (trip_ss == 6'd20) |=> (trip_ss == 6'd20)` |
| M489 | sticky | `(max_strikes == 2'd2) stays true until reset` | 32563 (rises 1) | `$past(rst_n) && (max_strikes == 2'd2) |=> (max_strikes == 2'd2)` |
| M490 | sticky | `(max_on_limit < ADDR_MAX_ON) stays true until reset` | 372864 (rises 8) | not expressible: the checker has no ADDR_MAX_ON |
| M491 | sticky | `(max_on_limit < ADDR_MAX_ON - 1) stays true until reset` | 372864 (rises 8) | not expressible: the checker has no ADDR_MAX_ON |
| M492 | sticky | `(max_on_limit < ADDR_MAX_ON - 2) stays true until reset` | 372864 (rises 8) | not expressible: the checker has no ADDR_MAX_ON |
| M493 | sticky | `(max_on_limit == 7'd12) stays true until reset` | 8671 (rises 3) | `$past(rst_n) && (max_on_limit == 7'd12) |=> (max_on_limit == 7'd12)` |
| M494 | sticky | `(max_on_limit == 7'd13) stays true until reset` | 308207 (rises 1) | `$past(rst_n) && (max_on_limit == 7'd13) |=> (max_on_limit == 7'd13)` |
| M495 | sticky | `(max_on_limit == 7'd16) stays true until reset` | 2907 (rises 1) | `$past(rst_n) && (max_on_limit == 7'd16) |=> (max_on_limit == 7'd16)` |
| M496 | sticky | `(max_on_limit == 7'd60) stays true until reset` | 32563 (rises 1) | `$past(rst_n) && (max_on_limit == 7'd60) |=> (max_on_limit == 7'd60)` |
| M497 | sticky | `(max_on_limit == 7'd65) stays true until reset` | 20516 (rises 2) | `$past(rst_n) && (max_on_limit == 7'd65) |=> (max_on_limit == 7'd65)` |
| M498 | sticky | `(cycles_per_step == 7'd3) stays true until reset` | 3010 (rises 1) | `$past(rst_n) && (cycles_per_step == 7'd3) |=> (cycles_per_step == 7'd3)` |
| M499 | sticky | `(cycles_per_step == 7'd6) stays true until reset` | 152 (rises 1) | `$past(rst_n) && (cycles_per_step == 7'd6) |=> (cycles_per_step == 7'd6)` |
| M500 | sticky | `(cycles_per_step == 7'd17) stays true until reset` | 10898 (rises 1) | `$past(rst_n) && (cycles_per_step == 7'd17) |=> (cycles_per_step == 7'd17)` |
| M501 | sticky | `(cycles_per_step == 7'd64) stays true until reset` | 1364 (rises 2) | `$past(rst_n) && (cycles_per_step == 7'd64) |=> (cycles_per_step == 7'd64)` |
| M502 | holds_until | `spi_enable, once true, ends only on the clock after integrity_OK` | 1530148 (ends 21) | `$past(rst_n) && spi_enable && !integrity_OK |=> spi_enable` |
| M503 | holds_until | `spi_enable, once true, ends only on the clock after en_pending` | 1530148 (ends 21) | `$past(rst_n) && spi_enable && !dut_en_pending |=> spi_enable` |
| M504 | holds_until | `!spi_enable, once true, ends only on the clock after !uvlo_state` | 213390 (ends 18) | not expressible: the checker has no uvlo_state |
| M505 | holds_until | `!spi_enable, once true, ends only on the clock after !off_change` | 213390 (ends 18; restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !spi_enable && ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) |=> !spi_enable` |
| M506 | holds_until | `write_rejected, once true, ends only on the clock after !threshold_reject` | 697251 (ends 34; restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && dut_write_rejected && ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) |=> dut_write_rejected` |
| M507 | holds_until | `hiccup_all, once true, ends only on the clock after !cp_state` | 17268 (ends 12; restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no cp_state |
| M508 | holds_until | `clean_all, once true, ends only on the clock after !pgood` | 718 (ends 9; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no pgood |
| M509 | holds_until | `!off_change, once true, ends only on the clock after wr_en` | 1554956 (ends 1159; restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) && !wr_en |=> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M510 | changes_only_when | `trip_run changes only on the clock after integrity_OK` | 19 | `$past(rst_n) && !integrity_OK |=> $stable(trip_run)` |
| M511 | changes_only_when | `trip_run changes only on the clock after !threshold_reject` | 19 (restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) |=> $stable(trip_run)` |
| M512 | changes_only_when | `trip_ss changes only on the clock after integrity_OK` | 12 | `$past(rst_n) && !integrity_OK |=> $stable(trip_ss)` |
| M513 | changes_only_when | `trip_ss changes only on the clock after !threshold_reject` | 12 (restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) |=> $stable(trip_ss)` |
| M514 | changes_only_when | `write_rejected changes only on the clock after integrity_OK` | 194 | `$past(rst_n) && !integrity_OK |=> $stable(dut_write_rejected)` |
| M515 | changes_only_when | `write_rejected changes only on the clock after spi_enable` | 194 | `$past(rst_n) && !spi_enable |=> $stable(dut_write_rejected)` |
| M516 | changes_only_when | `scratch_r changes only on the clock after integrity_OK` | 207 | `$past(rst_n) && !integrity_OK |=> $stable(dut_scratch_r)` |
| M517 | changes_only_when | `scratch_r changes only on the clock after scratch_pending` | 207 | `$past(rst_n) && !dut_scratch_pending |=> $stable(dut_scratch_r)` |
| M518 | changes_only_when | `scratch_temp changes only on the clock after wr_en` | 578 | not expressible: the checker has no scratch_temp |
| M519 | changes_only_when | `temp_trip_run changes only on the clock after wr_en` | 906 | not expressible: the checker has no temp_trip_run |
| M520 | changes_only_when | `temp_trip_ss changes only on the clock after wr_en` | 952 | not expressible: the checker has no temp_trip_ss |
| M521 | changes_only_when | `temp_max_strk changes only on the clock after wr_en` | 872 | not expressible: the checker has no temp_max_strk |
| M522 | changes_only_when | `temp_max_on changes only on the clock after wr_en` | 937 | not expressible: the checker has no temp_max_on |
| M523 | changes_only_when | `temp_hiccup_0 changes only on the clock after wr_en` | 292 | not expressible: the checker has no temp_hiccup_0 |
| M524 | changes_only_when | `temp_hiccup_0 changes only on the clock after spi_enable` | 292 | not expressible: the checker has no temp_hiccup_0 |
| M525 | changes_only_when | `temp_hiccup_1 changes only on the clock after wr_en` | 350 | not expressible: the checker has no temp_hiccup_1 |
| M526 | changes_only_when | `temp_hiccup_1 changes only on the clock after spi_enable` | 350 | not expressible: the checker has no temp_hiccup_1 |
| M527 | changes_only_when | `temp_hiccup_2 changes only on the clock after wr_en` | 391 | not expressible: the checker has no temp_hiccup_2 |
| M528 | changes_only_when | `temp_hiccup_2 changes only on the clock after spi_enable` | 391 | not expressible: the checker has no temp_hiccup_2 |
| M529 | changes_only_when | `temp_cyc_step changes only on the clock after wr_en` | 891 | `$past(rst_n) && !wr_en |=> $stable(dut_temp_cyc_step)` |
| M530 | changes_only_when | `temp_cyc_step changes only on the clock after spi_enable` | 891 | `$past(rst_n) && !spi_enable |=> $stable(dut_temp_cyc_step)` |
| M531 | changes_only_when | `temp_clean_0 changes only on the clock after wr_en` | 349 | not expressible: the checker has no temp_clean_0 |
| M532 | changes_only_when | `temp_clean_0 changes only on the clock after spi_enable` | 349 | not expressible: the checker has no temp_clean_0 |
| M533 | changes_only_when | `temp_clean_1 changes only on the clock after wr_en` | 333 | not expressible: the checker has no temp_clean_1 |
| M534 | changes_only_when | `temp_clean_1 changes only on the clock after spi_enable` | 333 | not expressible: the checker has no temp_clean_1 |
| M535 | changes_only_when | `temp_clean_2 changes only on the clock after wr_en` | 320 | not expressible: the checker has no temp_clean_2 |
| M536 | changes_only_when | `wd_expired changes only on the clock after !spi_enable` | 22 | not expressible: the checker has no wd_expired |
| M537 | changes_only_when | `wd_expired changes only on the clock after (trip_run == 6'd12)` | 22 | not expressible: the checker has no wd_expired |
| M538 | changes_only_when | `wd_restored changes only on the clock after (trip_run == 6'd12)` | 11 | `$past(rst_n) && !(trip_run == 6'd12) |=> $stable(dut_wd_restored)` |
| M539 | changes_only_when | `wd_restored changes only on the clock after (trip_ss == 6'd28)` | 11 | `$past(rst_n) && !(trip_ss == 6'd28) |=> $stable(dut_wd_restored)` |
| M540 | changes_only_when | `temp_hiccup_full changes only on the clock after wr_en` | 1033 | `$past(rst_n) && !wr_en |=> $stable(dut_temp_hiccup_full)` |
| M541 | changes_only_when | `temp_hiccup_full changes only on the clock after spi_enable` | 1033 | `$past(rst_n) && !spi_enable |=> $stable(dut_temp_hiccup_full)` |
| M542 | changes_only_when | `temp_clean_full changes only on the clock after wr_en` | 1002 | `$past(rst_n) && !wr_en |=> $stable(dut_temp_clean_full)` |
| M543 | changes_only_when | `hiccup_all changes only on the clock after hiccup_any` | 24 (restated: hiccup_all as (&(dut_temp_dirty[6:4])), hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_all, hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !(|(dut_temp_dirty[6:4])) |=> $stable((&(dut_temp_dirty[6:4])))` |
| M544 | changes_only_when | `hiccup_any changes only on the clock after spi_enable` | 1096 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !spi_enable |=> $stable((|(dut_temp_dirty[6:4])))` |
| M545 | changes_only_when | `clean_all changes only on the clock after clean_any` | 18 (restated: clean_all as (&(dut_temp_dirty[10:8])), clean_any as (|(dut_temp_dirty[10:8])) (clean_all, clean_any defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !(|(dut_temp_dirty[10:8])) |=> $stable((&(dut_temp_dirty[10:8])))` |
| M546 | changes_only_when | `clean_all changes only on the clock after spi_enable` | 18 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !spi_enable |=> $stable((&(dut_temp_dirty[10:8])))` |
| M547 | changes_with | `spi_enable changes only on a clock where !off_change` | 39 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(spi_enable)) |-> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M548 | changes_with | `trip_run changes only on a clock where !write_rejected` | 19 | `($past(rst_n) && $changed(trip_run)) |-> !dut_write_rejected` |
| M549 | changes_with | `trip_run changes only on a clock where !off_change` | 19 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(trip_run)) |-> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M550 | changes_with | `trip_ss changes only on a clock where !write_rejected` | 12 | `($past(rst_n) && $changed(trip_ss)) |-> !dut_write_rejected` |
| M551 | changes_with | `trip_ss changes only on a clock where !off_change` | 12 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(trip_ss)) |-> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M552 | changes_with | `write_rejected changes only on a clock where !off_change` | 194 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(dut_write_rejected)) |-> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M553 | changes_with | `scratch_r changes only on a clock where !off_change` | 207 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(dut_scratch_r)) |-> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M554 | changes_with | `temp_hiccup_0 changes only on a clock where hiccup_any` | 292 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_hiccup_0 |
| M555 | changes_with | `temp_hiccup_0 changes only on a clock where off_change` | 292 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_hiccup_0 |
| M556 | changes_with | `temp_hiccup_1 changes only on a clock where hiccup_any` | 350 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_hiccup_1 |
| M557 | changes_with | `temp_hiccup_1 changes only on a clock where off_change` | 350 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_hiccup_1 |
| M558 | changes_with | `temp_hiccup_2 changes only on a clock where hiccup_any` | 391 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_hiccup_2 |
| M559 | changes_with | `temp_cyc_step changes only on a clock where spi_enable` | 891 | `($past(rst_n) && $changed(dut_temp_cyc_step)) |-> spi_enable` |
| M560 | changes_with | `temp_clean_0 changes only on a clock where clean_any` | 349 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_clean_0 |
| M561 | changes_with | `temp_clean_0 changes only on a clock where off_change` | 349 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_clean_0 |
| M562 | changes_with | `temp_clean_1 changes only on a clock where clean_any` | 333 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_clean_1 |
| M563 | changes_with | `temp_clean_1 changes only on a clock where off_change` | 333 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_clean_1 |
| M564 | changes_with | `temp_clean_2 changes only on a clock where clean_any` | 320 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no temp_clean_2 |
| M565 | changes_with | `bus_err_count changes only on a clock where !off_change` | 1052 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(dut_bus_err_count)) |-> !((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| M566 | changes_with | `wd_mark changes only on a clock where spi_enable` | 4302 | `($past(rst_n) && $changed(dut_wd_mark)) |-> spi_enable` |
| M567 | changes_with | `wd_expired changes only on a clock where (trip_run == 6'd12)` | 22 | not expressible: the checker has no wd_expired |
| M568 | changes_with | `wd_expired changes only on a clock where (trip_ss == 6'd28)` | 22 | not expressible: the checker has no wd_expired |
| M569 | changes_with | `wd_restored changes only on a clock where (trip_run == 6'd12)` | 11 | `($past(rst_n) && $changed(dut_wd_restored)) |-> (trip_run == 6'd12)` |
| M570 | changes_with | `wd_restored changes only on a clock where (trip_ss == 6'd28)` | 11 | `($past(rst_n) && $changed(dut_wd_restored)) |-> (trip_ss == 6'd28)` |
| M571 | changes_with | `temp_hiccup_full changes only on a clock where hiccup_any` | 1033 (restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(dut_temp_hiccup_full)) |-> (|(dut_temp_dirty[6:4]))` |
| M572 | changes_with | `temp_clean_full changes only on a clock where clean_any` | 1002 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(dut_temp_clean_full)) |-> (|(dut_temp_dirty[10:8]))` |
| M573 | changes_with | `hiccup_all changes only on a clock where spi_enable` | 24 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed((&(dut_temp_dirty[6:4])))) |-> spi_enable` |
| M574 | changes_with | `clean_all changes only on a clock where !pgood` | 18 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no pgood |
| M575 | changes_with | `clean_all changes only on a clock where spi_enable` | 18 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed((&(dut_temp_dirty[10:8])))) |-> spi_enable` |
| M576 | changes_need_input | `rdata changes only within 1 clock of a change of an input` | 20737 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M577 | changes_need_input | `spi_enable changes only within 1 clock of a change of an input` | 39 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M578 | changes_need_input | `trip_run changes only within 0 clocks of a change of an input` | 19 (delay 0) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M579 | changes_need_input | `trip_ss changes only within 0 clocks of a change of an input` | 12 (delay 0) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M580 | changes_need_input | `fault_reg_read_done changes only within 0 clocks of a change of an input` | 208 (delay 0) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M581 | changes_need_input | `write_rejected changes only within 0 clocks of a change of an input` | 194 (delay 0) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M582 | changes_need_input | `scratch_r changes only within 0 clocks of a change of an input` | 207 (delay 0) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M583 | changes_need_input | `scratch_temp changes only within 1 clock of a change of an input` | 577 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, scratch_temp, strike_level, uvlo_state |
| M584 | changes_need_input | `scratch_pending changes only within 1 clock of a change of an input` | 711 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M585 | changes_need_input | `disable_armed changes only within 1 clock of a change of an input` | 690 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M586 | changes_need_input | `unlock_armed changes only within 2 clocks of a change of an input` | 1107 (delay 2) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M587 | changes_need_input | `temp_trip_run changes only within 1 clock of a change of an input` | 905 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_trip_run, uvlo_state |
| M588 | changes_need_input | `temp_trip_ss changes only within 1 clock of a change of an input` | 952 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_trip_ss, uvlo_state |
| M589 | changes_need_input | `temp_max_strk changes only within 1 clock of a change of an input` | 871 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_max_strk, uvlo_state |
| M590 | changes_need_input | `temp_max_on changes only within 1 clock of a change of an input` | 937 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_max_on, uvlo_state |
| M591 | changes_need_input | `temp_hiccup_0 changes only within 1 clock of a change of an input` | 291 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_hiccup_0, uvlo_state |
| M592 | changes_need_input | `temp_hiccup_1 changes only within 1 clock of a change of an input` | 350 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_hiccup_1, uvlo_state |
| M593 | changes_need_input | `temp_hiccup_2 changes only within 1 clock of a change of an input` | 391 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_hiccup_2, uvlo_state |
| M594 | changes_need_input | `temp_cyc_step changes only within 1 clock of a change of an input` | 890 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M595 | changes_need_input | `temp_clean_0 changes only within 1 clock of a change of an input` | 349 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_clean_0, uvlo_state |
| M596 | changes_need_input | `temp_clean_1 changes only within 1 clock of a change of an input` | 333 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_clean_1, uvlo_state |
| M597 | changes_need_input | `temp_clean_2 changes only within 1 clock of a change of an input` | 320 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, temp_clean_2, uvlo_state |
| M598 | changes_need_input | `temp_dirty changes only within 1 clock of a change of an input` | 5431 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M599 | changes_need_input | `en_pending changes only within 1 clock of a change of an input` | 2076 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M600 | changes_need_input | `en_pending_val changes only within 1 clock of a change of an input` | 2032 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M601 | changes_need_input | `bus_err_count changes only within 0 clocks of a change of an input` | 1052 (delay 0) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M602 | changes_need_input | `timestamp_snap changes only within 0 clocks of a change of an input` | 2356 (delay 0) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M603 | changes_need_input | `wd_mark changes only within 2 clocks of a change of an input` | 4153 (delay 2) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M604 | changes_need_input | `wd_expired changes only within 1 clock of a change of an input` | 22 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state, wd_expired |
| M605 | changes_need_input | `wd_restored changes only within 1 clock of a change of an input` | 11 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M606 | changes_need_input | `temp_hiccup_full changes only within 1 clock of a change of an input` | 1032 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M607 | changes_need_input | `temp_clean_full changes only within 1 clock of a change of an input` | 1002 (delay 1) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M608 | changes_need_input | `hiccup_all changes only within 0 clocks of a change of an input` | 24 (delay 0; restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M609 | changes_need_input | `hiccup_any changes only within 1 clock of a change of an input` | 1095 (delay 1; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M610 | changes_need_input | `clean_all changes only within 0 clocks of a change of an input` | 18 (delay 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M611 | changes_need_input | `clean_any changes only within 1 clock of a change of an input` | 1046 (delay 1; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M612 | changes_need_input | `off_ok changes only within 0 clocks of a change of an input` | 609 (delay 0; restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M613 | changes_need_input | `off_change changes only within 1 clock of a change of an input` | 2256 (delay 1; restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M614 | changes_need_input | `threshold_reject changes only within 1 clock of a change of an input` | 771 (delay 1; restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no cp_state, duty_count, en_switch, fault_count_run, fault_count_ss, fault_reg, fault_time, latch_state, otp_state, pgood, prev_period, strike_level, uvlo_state |
| M615 | pulse_width | `fault_reg_read_done is high at most 1 clock at a time` | 104 (pulses 104) | `($past(rst_n) && $past(fault_reg_read_done)) |-> !fault_reg_read_done` |
| M616 | pulse_width | `wd_expired is high at most 1 clock at a time` | 11 (pulses 11) | not expressible: the checker has no wd_expired |
| M617 | pulse_width | `hiccup_any is high at least 3 clocks at a time` | 560 (pulses 560; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $fell((|(dut_temp_dirty[6:4])))) |-> ($past((|(dut_temp_dirty[6:4])), 2) && $past((|(dut_temp_dirty[6:4])), 3))` |
| M618 | min_gap | `off_ok stays low at least 7 clocks between pulses` | 229 (gaps 229; restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $rose(((sup_state == 2'd0)))) |-> (!$past(((sup_state == 2'd0)), 2) && !$past(((sup_state == 2'd0)), 3) && !$past(((sup_state == 2'd0)), 4) && !$past(((sup_state == 2'd0)), 5) && !$past(((sup_state == 2'd0)), 6) && !$past(((sup_state == 2'd0)), 7))` |
| M619 | counter_step | `arm_timer steps only by hold, +1, clear to 0` | 122463 (steps hold 1620075, inc 122463, dec 0, clear 817) | `$past(rst_n) |-> ((dut_arm_timer == $past(dut_arm_timer)) || (dut_arm_timer == $past(dut_arm_timer) + 1'b1) || (dut_arm_timer == '0))` |
| M620 | counter_step | `bus_err_count steps only by hold, +1` | 1052 (steps hold 1742303, inc 1052, dec 0, clear 0) | `$past(rst_n) |-> ((dut_bus_err_count == $past(dut_bus_err_count)) || (dut_bus_err_count == $past(dut_bus_err_count) + 1'b1))` |
| M621 | counter_bound | `bus_err_count saturates at 65535: from there it only holds` | 52733 (held 52733; numeric bound over traces built with different parameters) | `($past(rst_n) && ($past(dut_bus_err_count) == 16'd65535)) |-> ((dut_bus_err_count == 16'd65535))` |
| M622 | transitions | `sup_state steps only 0->1, 0->2, 0->3, 1->0, 1->2, 1->3, 2->0, 2->1, 2->3, 3->0, 3->1, 3->2` | 1246 (steps 0->1 94, 0->2 111, 0->3 101, 1->0 82, 1->2 104, 1->3 110, 2->0 96, 2->1 105, 2->3 119, 3->0 125, 3->1 92, 3->2 107) | `($past(rst_n) && $changed(sup_state)) |-> ((($past(sup_state) == pmic_types_pkg::S_OFF) && (sup_state == pmic_types_pkg::S_SS)) || (($past(sup_state) == pmic_types_pkg::S_OFF) && (sup_state == pmic_types_pkg::S_RUN)) || (($past(sup_state) == pmic_types_pkg::S_OFF) && (sup_state == pmic_types_pkg::S_HICCUP)) || (($past(sup_state) == pmic_types_pkg::S_SS) && (sup_state == pmic_types_pkg::S_OFF)) || (($past(sup_state) == pmic_types_pkg::S_SS) && (sup_state == pmic_types_pkg::S_RUN)) || (($past(sup_state) == pmic_types_pkg::S_SS) && (sup_state == pmic_types_pkg::S_HICCUP)) || (($past(sup_state) == pmic_types_pkg::S_RUN) && (sup_state == pmic_types_pkg::S_OFF)) || (($past(sup_state) == pmic_types_pkg::S_RUN) && (sup_state == pmic_types_pkg::S_SS)) || (($past(sup_state) == pmic_types_pkg::S_RUN) && (sup_state == pmic_types_pkg::S_HICCUP)) || (($past(sup_state) == pmic_types_pkg::S_HICCUP) && (sup_state == pmic_types_pkg::S_OFF)) || (($past(sup_state) == pmic_types_pkg::S_HICCUP) && (sup_state == pmic_types_pkg::S_SS)) || (($past(sup_state) == pmic_types_pkg::S_HICCUP) && (sup_state == pmic_types_pkg::S_RUN)))` |
| M623 | implies_and | `(!write_rejected && (trip_run inside {6'd1, 6'd5, 6'd13})) -> !fault_reg_read_done` | 41891 | `(!dut_write_rejected && (trip_run inside {6'd1, 6'd5, 6'd13})) |-> !fault_reg_read_done` |
| M624 | implies_and | `(!spi_enable && (max_on_limit == 7'd65)) -> (cycles_per_step == 7'd1)` | 354 | `(!spi_enable && (max_on_limit == 7'd65)) |-> (cycles_per_step == 7'd1)` |
| M625 | implies_and | `((trip_run == 6'd16) && (sup_state inside {2'd1, 2'd2, 2'd3})) -> (cycles_per_step == 7'd16)` | 221730 | `((trip_run == 6'd16) && (sup_state inside {2'd1, 2'd2, 2'd3})) |-> (cycles_per_step == 7'd16)` |
| M626 | implies_and | `((trip_run == 6'd12) && (trip_ss == 6'd32)) -> (cycles_per_step == 7'd17)` | 3680 | `((trip_run == 6'd12) && (trip_ss == 6'd32)) |-> (cycles_per_step == 7'd17)` |
| M627 | implies_and | `(!spi_enable && (trip_ss == 6'd20)) -> (max_on_limit == 7'd60)` | 17050 | `(!spi_enable && (trip_ss == 6'd20)) |-> (max_on_limit == 7'd60)` |
| M628 | implies_and | `((cycles_per_step == 7'd1) && (sup_state inside {2'd1, 2'd3})) -> (max_on_limit == 7'd65)` | 3788 | `((cycles_per_step == 7'd1) && (sup_state inside {2'd1, 2'd3})) |-> (max_on_limit == 7'd65)` |
| M629 | implies_and | `((trip_ss == 6'd28) && (trip_run inside {6'd9, 6'd16})) -> (max_on_limit == 7'd83)` | 66433 | `((trip_ss == 6'd28) && (trip_run inside {6'd9, 6'd16})) |-> (max_on_limit == 7'd83)` |
| M630 | implies_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) -> (max_strikes == 2'd1)` | 67665 | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |-> (max_strikes == 2'd1)` |
| M631 | implies_and | `((sup_state == 2'd0) && write_rejected) -> (max_strikes == 2'd3)` | 208627 | `((sup_state == 2'd0) && dut_write_rejected) |-> (max_strikes == 2'd3)` |
| M632 | implies_and | `((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) -> spi_enable` | 145313 | `((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) |-> spi_enable` |
| M633 | implies_and | `((cycles_per_step == 7'd1) && (sup_state inside {2'd1, 2'd3})) -> (trip_run == 6'd12)` | 3788 | `((cycles_per_step == 7'd1) && (sup_state inside {2'd1, 2'd3})) |-> (trip_run == 6'd12)` |
| M634 | implies_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) -> (trip_run == 6'd16)` | 67665 | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |-> (trip_run == 6'd16)` |
| M635 | implies_and | `((trip_run == 6'd16) && (max_on_limit == 7'd13)) -> (trip_ss == 6'd1)` | 203388 | `((trip_run == 6'd16) && (max_on_limit == 7'd13)) |-> (trip_ss == 6'd1)` |
| M636 | implies_and | `((cycles_per_step == 7'd64) && write_rejected) -> (trip_ss == 6'd2)` | 350 | `((cycles_per_step == 7'd64) && dut_write_rejected) |-> (trip_ss == 6'd2)` |
| M637 | implies_and | `((trip_run == 6'd9) && en_pending_val) -> (trip_ss == 6'd20)` | 450 | `((trip_run == 6'd9) && dut_en_pending_val) |-> (trip_ss == 6'd20)` |
| M638 | implies_and | `((trip_run == 6'd12) && (cycles_per_step == 7'd16)) -> (trip_ss == 6'd28)` | 1131307 | `((trip_run == 6'd12) && (cycles_per_step == 7'd16)) |-> (trip_ss == 6'd28)` |
| M639 | implies_and | `((trip_run == 6'd16) && (max_on_limit == 7'd12)) -> (trip_ss == 6'd32)` | 7151 | `((trip_run == 6'd16) && (max_on_limit == 7'd12)) |-> (trip_ss == 6'd32)` |
| M640 | implies_and | `((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) -> !disable_armed` | 145313 | `((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) |-> !dut_disable_armed` |
| M641 | implies_and | `(!write_rejected && (max_on_limit inside {7'd13, 7'd16})) -> !en_pending` | 118808 | `(!dut_write_rejected && (max_on_limit inside {7'd13, 7'd16})) |-> !dut_en_pending` |
| M642 | implies_and | `(!write_rejected && (max_on_limit inside {7'd13, 7'd16})) -> !en_pending_val` | 118808 | `(!dut_write_rejected && (max_on_limit inside {7'd13, 7'd16})) |-> !dut_en_pending_val` |
| M643 | implies_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) -> !scratch_pending` | 67665 | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |-> !dut_scratch_pending` |
| M644 | implies_and | `(write_rejected && (trip_run inside {6'd1, 6'd5})) -> !unlock_armed` | 116449 | `(dut_write_rejected && (trip_run inside {6'd1, 6'd5})) |-> !dut_unlock_armed` |
| M645 | implies_and | `(!write_rejected && (sup_state inside {2'd1, 2'd2, 2'd3})) -> !wd_restored` | 159500 | `(!dut_write_rejected && (sup_state inside {2'd1, 2'd2, 2'd3})) |-> !dut_wd_restored` |
| M646 | implies_and | `((sup_state == 2'd0) && (max_on_limit inside {7'd13, 7'd16})) -> !write_rejected` | 13756 | `((sup_state == 2'd0) && (max_on_limit inside {7'd13, 7'd16})) |-> !dut_write_rejected` |
| M647 | implies_and | `((sup_state == 2'd2) && (cycles_per_step == 7'd3)) -> en_pending` | 120 | `((sup_state == 2'd2) && (cycles_per_step == 7'd3)) |-> dut_en_pending` |
| M648 | implies_and | `(en_pending && (trip_ss inside {6'd1, 6'd2, 6'd20, 6'd32})) -> en_pending_val` | 11570 | `(dut_en_pending && (trip_ss inside {6'd1, 6'd2, 6'd20, 6'd32})) |-> dut_en_pending_val` |
| M649 | implies_and | `((sup_state == 2'd3) && (max_strikes == 2'd1)) -> write_rejected` | 43368 | `((sup_state == 2'd3) && (max_strikes == 2'd1)) |-> dut_write_rejected` |
| M650 | implies_and | `(unlock_armed && (max_on_limit inside {7'd12, 7'd13})) -> !fault_reg_read_done` | 41414 | `(dut_unlock_armed && (max_on_limit inside {7'd12, 7'd13})) |-> !fault_reg_read_done` |
| M651 | implies_and | `(!spi_enable && (max_on_limit == 7'd83)) -> (cycles_per_step == 7'd16)` | 195986 | `(!spi_enable && (max_on_limit == 7'd83)) |-> (cycles_per_step == 7'd16)` |
| M652 | implies_and | `((trip_ss == 6'd32) && (max_on_limit == 7'd65)) -> (cycles_per_step == 7'd17)` | 3680 | `((trip_ss == 6'd32) && (max_on_limit == 7'd65)) |-> (cycles_per_step == 7'd17)` |
| M653 | implies_and | `((trip_run == 6'd9) && en_pending_val) -> (max_on_limit == 7'd60)` | 450 | `((trip_run == 6'd9) && dut_en_pending_val) |-> (max_on_limit == 7'd60)` |
| M654 | implies_and | `((trip_run == 6'd12) && (trip_ss == 6'd32)) -> (max_on_limit == 7'd65)` | 3680 | `((trip_run == 6'd12) && (trip_ss == 6'd32)) |-> (max_on_limit == 7'd65)` |
| M655 | implies_and | `((trip_run == 6'd9) && (max_strikes == 2'd3)) -> (max_on_limit == 7'd83)` | 60302 | `((trip_run == 6'd9) && (max_strikes == 2'd3)) |-> (max_on_limit == 7'd83)` |
| M656 | implies_and | `(spi_enable && en_pending) -> (max_strikes == 2'd3)` | 160056 | `(spi_enable && dut_en_pending) |-> (max_strikes == 2'd3)` |
| M657 | implies_and | `((cycles_per_step == 7'd1) && (sup_state inside {2'd2, 2'd3})) -> spi_enable` | 37267 | `((cycles_per_step == 7'd1) && (sup_state inside {2'd2, 2'd3})) |-> spi_enable` |
| M658 | implies_and | `(!spi_enable && unlock_armed) -> (trip_run == 6'd12)` | 1695 | `(!spi_enable && dut_unlock_armed) |-> (trip_run == 6'd12)` |
| M659 | implies_and | `((sup_state == 2'd2) && (trip_ss == 6'd1)) -> (trip_run == 6'd16)` | 54680 | `((sup_state == 2'd2) && (trip_ss == 6'd1)) |-> (trip_run == 6'd16)` |
| M660 | implies_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) -> (trip_ss == 6'd1)` | 67665 | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |-> (trip_ss == 6'd1)` |
| M661 | implies_and | `((cycles_per_step == 7'd64) && scratch_pending) -> (trip_ss == 6'd2)` | 344 | `((cycles_per_step == 7'd64) && dut_scratch_pending) |-> (trip_ss == 6'd2)` |
| M662 | implies_and | `(!spi_enable && (max_on_limit inside {7'd65, 7'd83})) -> (trip_ss == 6'd28)` | 196340 | `(!spi_enable && (max_on_limit inside {7'd65, 7'd83})) |-> (trip_ss == 6'd28)` |
| M663 | next_and | `(unlock_armed && (sup_state inside {2'd0, 2'd3})) |=> !fault_reg_read_done` | 73457 | `$past(rst_n) && (dut_unlock_armed && (sup_state inside {2'd0, 2'd3})) |=> !fault_reg_read_done` |
| M664 | next_and | `(!spi_enable && (max_on_limit == 7'd65)) |=> (cycles_per_step == 7'd1)` | 354 | `$past(rst_n) && (!spi_enable && (max_on_limit == 7'd65)) |=> (cycles_per_step == 7'd1)` |
| M665 | next_and | `((trip_run == 6'd16) && (sup_state inside {2'd1, 2'd2, 2'd3})) |=> (cycles_per_step == 7'd16)` | 221724 | `$past(rst_n) && ((trip_run == 6'd16) && (sup_state inside {2'd1, 2'd2, 2'd3})) |=> (cycles_per_step == 7'd16)` |
| M666 | next_and | `((trip_ss == 6'd28) && (trip_run inside {6'd9, 6'd16})) |=> (max_on_limit == 7'd83)` | 66425 | `$past(rst_n) && ((trip_ss == 6'd28) && (trip_run inside {6'd9, 6'd16})) |=> (max_on_limit == 7'd83)` |
| M667 | next_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> (max_strikes == 2'd1)` | 67665 | `$past(rst_n) && ((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> (max_strikes == 2'd1)` |
| M668 | next_and | `((sup_state == 2'd0) && write_rejected) |=> (max_strikes == 2'd3)` | 208592 | `$past(rst_n) && ((sup_state == 2'd0) && dut_write_rejected) |=> (max_strikes == 2'd3)` |
| M669 | next_and | `((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) |=> spi_enable` | 145312 | `$past(rst_n) && ((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) |=> spi_enable` |
| M670 | next_and | `((cycles_per_step == 7'd1) && (sup_state inside {2'd1, 2'd3})) |=> (trip_run == 6'd12)` | 3788 | `$past(rst_n) && ((cycles_per_step == 7'd1) && (sup_state inside {2'd1, 2'd3})) |=> (trip_run == 6'd12)` |
| M671 | next_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> (trip_run == 6'd16)` | 67665 | `$past(rst_n) && ((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> (trip_run == 6'd16)` |
| M672 | next_and | `((trip_run == 6'd16) && (max_on_limit == 7'd13)) |=> (trip_ss == 6'd1)` | 203388 | `$past(rst_n) && ((trip_run == 6'd16) && (max_on_limit == 7'd13)) |=> (trip_ss == 6'd1)` |
| M673 | next_and | `((trip_run == 6'd9) && write_rejected) |=> (trip_ss == 6'd28)` | 39574 | `$past(rst_n) && ((trip_run == 6'd9) && dut_write_rejected) |=> (trip_ss == 6'd28)` |
| M674 | next_and | `((trip_run == 6'd16) && (max_on_limit == 7'd12)) |=> (trip_ss == 6'd32)` | 7150 | `$past(rst_n) && ((trip_run == 6'd16) && (max_on_limit == 7'd12)) |=> (trip_ss == 6'd32)` |
| M675 | next_and | `((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) |=> !disable_armed` | 145312 | `$past(rst_n) && ((max_on_limit == 7'd83) && (cycles_per_step == 7'd1)) |=> !dut_disable_armed` |
| M676 | next_and | `(!write_rejected && (max_on_limit inside {7'd13, 7'd16})) |=> !en_pending` | 118808 | `$past(rst_n) && (!dut_write_rejected && (max_on_limit inside {7'd13, 7'd16})) |=> !dut_en_pending` |
| M677 | next_and | `(!write_rejected && (max_on_limit inside {7'd13, 7'd16})) |=> !en_pending_val` | 118808 | `$past(rst_n) && (!dut_write_rejected && (max_on_limit inside {7'd13, 7'd16})) |=> !dut_en_pending_val` |
| M678 | next_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> !scratch_pending` | 67665 | `$past(rst_n) && ((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> !dut_scratch_pending` |
| M679 | next_and | `(write_rejected && (trip_run inside {6'd1, 6'd5})) |=> !unlock_armed` | 116447 | `$past(rst_n) && (dut_write_rejected && (trip_run inside {6'd1, 6'd5})) |=> !dut_unlock_armed` |
| M680 | next_and | `(!write_rejected && (sup_state inside {2'd1, 2'd2, 2'd3})) |=> !wd_restored` | 159486 | `$past(rst_n) && (!dut_write_rejected && (sup_state inside {2'd1, 2'd2, 2'd3})) |=> !dut_wd_restored` |
| M681 | next_and | `((sup_state == 2'd0) && (max_on_limit inside {7'd13, 7'd16})) |=> !write_rejected` | 13756 | `$past(rst_n) && ((sup_state == 2'd0) && (max_on_limit inside {7'd13, 7'd16})) |=> !dut_write_rejected` |
| M682 | next_and | `((sup_state == 2'd2) && (cycles_per_step == 7'd3)) |=> en_pending` | 119 | `$past(rst_n) && ((sup_state == 2'd2) && (cycles_per_step == 7'd3)) |=> dut_en_pending` |
| M683 | next_and | `((sup_state == 2'd2) && (cycles_per_step == 7'd3)) |=> en_pending_val` | 119 | `$past(rst_n) && ((sup_state == 2'd2) && (cycles_per_step == 7'd3)) |=> dut_en_pending_val` |
| M684 | next_and | `((cycles_per_step == 7'd64) && disable_armed) |=> scratch_pending` | 17 | `$past(rst_n) && ((cycles_per_step == 7'd64) && dut_disable_armed) |=> dut_scratch_pending` |
| M685 | next_and | `(wr_en && (trip_run == 6'd1)) |=> unlock_armed` | 10 | `$past(rst_n) && (wr_en && (trip_run == 6'd1)) |=> dut_unlock_armed` |
| M686 | next_and | `((cycles_per_step == 7'd1) && (sup_state inside {2'd2, 2'd3})) |=> write_rejected` | 37267 | `$past(rst_n) && ((cycles_per_step == 7'd1) && (sup_state inside {2'd2, 2'd3})) |=> dut_write_rejected` |
| M687 | next_and | `(unlock_armed && (trip_run inside {6'd1, 6'd5, 6'd13, 6'd16})) |=> !fault_reg_read_done` | 47621 | `$past(rst_n) && (dut_unlock_armed && (trip_run inside {6'd1, 6'd5, 6'd13, 6'd16})) |=> !fault_reg_read_done` |
| M688 | next_and | `(!spi_enable && (max_on_limit == 7'd83)) |=> (cycles_per_step == 7'd16)` | 195983 | `$past(rst_n) && (!spi_enable && (max_on_limit == 7'd83)) |=> (cycles_per_step == 7'd16)` |
| M689 | next_and | `((trip_run == 6'd9) && (max_strikes == 2'd3)) |=> (max_on_limit == 7'd83)` | 60298 | `$past(rst_n) && ((trip_run == 6'd9) && (max_strikes == 2'd3)) |=> (max_on_limit == 7'd83)` |
| M690 | next_and | `(spi_enable && en_pending) |=> (max_strikes == 2'd3)` | 160006 | `$past(rst_n) && (spi_enable && dut_en_pending) |=> (max_strikes == 2'd3)` |
| M691 | next_and | `(!write_rejected && (sup_state inside {2'd1, 2'd3})) |=> spi_enable` | 80221 | `$past(rst_n) && (!dut_write_rejected && (sup_state inside {2'd1, 2'd3})) |=> spi_enable` |
| M692 | next_and | `((trip_ss == 6'd28) && (max_on_limit == 7'd12)) |=> (trip_run == 6'd12)` | 1518 | `$past(rst_n) && ((trip_ss == 6'd28) && (max_on_limit == 7'd12)) |=> (trip_run == 6'd12)` |
| M693 | next_and | `((sup_state == 2'd2) && (trip_ss == 6'd1)) |=> (trip_run == 6'd16)` | 54679 | `$past(rst_n) && ((sup_state == 2'd2) && (trip_ss == 6'd1)) |=> (trip_run == 6'd16)` |
| M694 | next_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> (trip_ss == 6'd1)` | 67665 | `$past(rst_n) && ((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> (trip_ss == 6'd1)` |
| M695 | next_and | `(!spi_enable && write_rejected) |=> (trip_ss == 6'd28)` | 37542 | `$past(rst_n) && (!spi_enable && dut_write_rejected) |=> (trip_ss == 6'd28)` |
| M696 | next_and | `((max_on_limit == 7'd12) && disable_armed) |=> (trip_ss == 6'd32)` | 822 | `$past(rst_n) && ((max_on_limit == 7'd12) && dut_disable_armed) |=> (trip_ss == 6'd32)` |
| M697 | next_and | `(wd_restored && (sup_state inside {2'd0, 2'd1, 2'd3})) |=> !disable_armed` | 84814 | `$past(rst_n) && (dut_wd_restored && (sup_state inside {2'd0, 2'd1, 2'd3})) |=> !dut_disable_armed` |
| M698 | next_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> !en_pending` | 67665 | `$past(rst_n) && ((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> !dut_en_pending` |
| M699 | next_and | `((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> !en_pending_val` | 67665 | `$past(rst_n) && ((max_on_limit == 7'd13) && (sup_state inside {2'd0, 2'd2})) |=> !dut_en_pending_val` |
| M700 | next_and | `(!spi_enable && (trip_run == 6'd9)) |=> !scratch_pending` | 53324 | `$past(rst_n) && (!spi_enable && (trip_run == 6'd9)) |=> !dut_scratch_pending` |
| M701 | next_and | `(!write_rejected && wd_restored) |=> !unlock_armed` | 78874 | `$past(rst_n) && (!dut_write_rejected && dut_wd_restored) |=> !dut_unlock_armed` |
| M702 | next_and | `(!write_rejected && unlock_armed) |=> !wd_restored` | 45450 | `$past(rst_n) && (!dut_write_rejected && dut_unlock_armed) |=> !dut_wd_restored` |
| M703 | cond_const | `(max_strikes == 2'd1) -> scratch_r == 0` | 111033 | `(max_strikes == 2'd1) |-> (dut_scratch_r == 8'd0)` |
| M704 | cond_const | `(trip_ss == 6'd20) -> scratch_r == 0` | 48076 | `(trip_ss == 6'd20) |-> (dut_scratch_r == 8'd0)` |
| M705 | cond_const | `(max_strikes == 2'd1) -> scratch_temp == 0` | 111033 | not expressible: the checker has no scratch_temp |
| M706 | cond_const | `(trip_ss == 6'd20) -> scratch_temp == 0` | 48076 | not expressible: the checker has no scratch_temp |
| M707 | cond_const | `(trip_ss == 6'd20) -> temp_trip_run == 9` | 48076 | not expressible: the checker has no temp_trip_run |
| M708 | cond_const | `(trip_run == 6'd1) -> temp_trip_run == 1` | 36313 | not expressible: the checker has no temp_trip_run |
| M709 | cond_const | `(trip_ss == 6'd20) -> temp_trip_ss == 20` | 48076 | not expressible: the checker has no temp_trip_ss |
| M710 | cond_const | `(cycles_per_step == 7'd6) -> temp_trip_ss == 167` | 152 | not expressible: the checker has no temp_trip_ss |
| M711 | cond_const | `(trip_run == 6'd5) -> temp_max_strk == 3` | 96505 | not expressible: the checker has no temp_max_strk |
| M712 | cond_const | `(trip_run == 6'd13) -> temp_max_strk == 3` | 68506 | not expressible: the checker has no temp_max_strk |
| M713 | cond_const | `(max_strikes == 2'd1) -> temp_max_on == 13` | 111033 | not expressible: the checker has no temp_max_on |
| M714 | cond_const | `(trip_run == 6'd5) -> temp_max_on == 83` | 96505 | not expressible: the checker has no temp_max_on |
| M715 | cond_const | `(trip_run == 6'd9) -> temp_hiccup_0 == 0` | 92865 | not expressible: the checker has no temp_hiccup_0 |
| M716 | cond_const | `(cycles_per_step == 7'd3) -> temp_hiccup_0 == 0` | 3010 | not expressible: the checker has no temp_hiccup_0 |
| M717 | cond_const | `(trip_run == 6'd5) -> temp_hiccup_1 == 208` | 96505 | not expressible: the checker has no temp_hiccup_1 |
| M718 | cond_const | `(trip_run == 6'd9) -> temp_hiccup_1 == 0` | 92865 | not expressible: the checker has no temp_hiccup_1 |
| M719 | cond_const | `(trip_run == 6'd5) -> temp_hiccup_2 == 3` | 96505 | not expressible: the checker has no temp_hiccup_2 |
| M720 | cond_const | `(trip_run == 6'd9) -> temp_hiccup_2 == 0` | 92865 | not expressible: the checker has no temp_hiccup_2 |
| M721 | cond_const | `(trip_run == 6'd5) -> temp_cyc_step == 1` | 96505 | `(trip_run == 6'd5) |-> (dut_temp_cyc_step == 8'd1)` |
| M722 | cond_const | `(trip_run == 6'd9) -> temp_cyc_step == 0` | 92865 | `(trip_run == 6'd9) |-> (dut_temp_cyc_step == 8'd0)` |
| M723 | cond_const | `(trip_run == 6'd5) -> temp_clean_0 == 208` | 96505 | not expressible: the checker has no temp_clean_0 |
| M724 | cond_const | `(trip_run == 6'd9) -> temp_clean_0 == 0` | 92865 | not expressible: the checker has no temp_clean_0 |
| M725 | cond_const | `(trip_run == 6'd5) -> temp_clean_1 == 221` | 96505 | not expressible: the checker has no temp_clean_1 |
| M726 | cond_const | `(trip_run == 6'd9) -> temp_clean_1 == 0` | 92865 | not expressible: the checker has no temp_clean_1 |
| M727 | cond_const | `(trip_run == 6'd5) -> temp_clean_2 == 6` | 96505 | not expressible: the checker has no temp_clean_2 |
| M728 | cond_const | `(trip_run == 6'd9) -> temp_clean_2 == 0` | 92865 | not expressible: the checker has no temp_clean_2 |
| M729 | cond_const | `(trip_ss == 6'd20) -> temp_dirty == 0` | 48076 | `(trip_ss == 6'd20) |-> (dut_temp_dirty == 11'd0)` |
| M730 | cond_const | `(trip_run == 6'd9) -> bus_err_count == 0` | 92865 | `(trip_run == 6'd9) |-> (dut_bus_err_count == 16'd0)` |
| M731 | cond_const | `(cycles_per_step == 7'd6) -> bus_err_count == 10` | 152 | `(cycles_per_step == 7'd6) |-> (dut_bus_err_count == 16'd10)` |
| M732 | cond_const | `(trip_ss == 6'd20) -> timestamp_snap == 0` | 48076 | `(trip_ss == 6'd20) |-> (dut_timestamp_snap == 24'd0)` |
| M733 | cond_const | `(trip_run == 6'd1) -> timestamp_snap == 12927` | 36313 | `(trip_run == 6'd1) |-> (dut_timestamp_snap == 24'd12927)` |
| M734 | cond_const | `(trip_ss == 6'd20) -> wd_mark == 0` | 48076 | `(trip_ss == 6'd20) |-> (dut_wd_mark == 24'd0)` |
| M735 | cond_const | `(trip_run == 6'd1) -> wd_mark == 12927` | 36313 | `(trip_run == 6'd1) |-> (dut_wd_mark == 24'd12927)` |
| M736 | cond_const | `(trip_run == 6'd9) -> temp_hiccup_full == 0` | 92865 | `(trip_run == 6'd9) |-> (dut_temp_hiccup_full == 24'd0)` |
| M737 | cond_const | `(trip_ss == 6'd2) -> temp_hiccup_full == 65793` | 950 | `(trip_ss == 6'd2) |-> (dut_temp_hiccup_full == 24'd65793)` |
| M738 | cond_const | `(trip_run == 6'd5) -> temp_clean_full == 450000` | 96505 | `(trip_run == 6'd5) |-> (dut_temp_clean_full == 24'd450000)` |
| M739 | cond_const | `(trip_run == 6'd9) -> temp_clean_full == 0` | 92865 | `(trip_run == 6'd9) |-> (dut_temp_clean_full == 24'd0)` |
| M740 | cond_eq | `(max_strikes == 2'd1) -> scratch_r == duty_count` | 111033 | not expressible: the checker has no duty_count |
| M741 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == duty_count` | 48076 | not expressible: the checker has no duty_count |
| M742 | cond_eq | `(max_strikes == 2'd1) -> scratch_r == prev_period` | 111033 | not expressible: the checker has no prev_period |
| M743 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == prev_period` | 48076 | not expressible: the checker has no prev_period |
| M744 | cond_eq | `(max_strikes == 2'd1) -> scratch_r == scratch_temp` | 111033 | not expressible: the checker has no scratch_temp |
| M745 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == scratch_temp` | 48076 | not expressible: the checker has no scratch_temp |
| M746 | cond_eq | `(cycles_per_step == 7'd6) -> scratch_r == temp_max_on` | 152 | not expressible: the checker has no temp_max_on |
| M747 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == temp_hiccup_0` | 48076 | not expressible: the checker has no temp_hiccup_0 |
| M748 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == temp_hiccup_1` | 48076 | not expressible: the checker has no temp_hiccup_1 |
| M749 | cond_eq | `(cycles_per_step == 7'd6) -> scratch_r == temp_hiccup_1` | 152 | not expressible: the checker has no temp_hiccup_1 |
| M750 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == temp_hiccup_2` | 48076 | not expressible: the checker has no temp_hiccup_2 |
| M751 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == temp_cyc_step` | 48076 | `(trip_ss == 6'd20) |-> (dut_scratch_r == dut_temp_cyc_step)` |
| M752 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == temp_clean_0` | 48076 | not expressible: the checker has no temp_clean_0 |
| M753 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == temp_clean_1` | 48076 | not expressible: the checker has no temp_clean_1 |
| M754 | cond_eq | `(trip_ss == 6'd20) -> scratch_r == temp_clean_2` | 48076 | not expressible: the checker has no temp_clean_2 |
| M755 | cond_eq | `(max_strikes == 2'd1) -> scratch_temp == duty_count` | 111033 | not expressible: the checker has no duty_count, scratch_temp |
| M756 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == duty_count` | 48076 | not expressible: the checker has no duty_count, scratch_temp |
| M757 | cond_eq | `(max_strikes == 2'd1) -> scratch_temp == prev_period` | 111033 | not expressible: the checker has no prev_period, scratch_temp |
| M758 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == prev_period` | 48076 | not expressible: the checker has no prev_period, scratch_temp |
| M759 | cond_eq | `(cycles_per_step == 7'd6) -> scratch_temp == temp_max_on` | 152 | not expressible: the checker has no scratch_temp, temp_max_on |
| M760 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == temp_hiccup_0` | 48076 | not expressible: the checker has no scratch_temp, temp_hiccup_0 |
| M761 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == temp_hiccup_1` | 48076 | not expressible: the checker has no scratch_temp, temp_hiccup_1 |
| M762 | cond_eq | `(cycles_per_step == 7'd6) -> scratch_temp == temp_hiccup_1` | 152 | not expressible: the checker has no scratch_temp, temp_hiccup_1 |
| M763 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == temp_hiccup_2` | 48076 | not expressible: the checker has no scratch_temp, temp_hiccup_2 |
| M764 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == temp_cyc_step` | 48076 | not expressible: the checker has no scratch_temp |
| M765 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == temp_clean_0` | 48076 | not expressible: the checker has no scratch_temp, temp_clean_0 |
| M766 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == temp_clean_1` | 48076 | not expressible: the checker has no scratch_temp, temp_clean_1 |
| M767 | cond_eq | `(trip_ss == 6'd20) -> scratch_temp == temp_clean_2` | 48076 | not expressible: the checker has no scratch_temp, temp_clean_2 |
| M768 | cond_eq | `(cycles_per_step == 7'd6) -> temp_trip_run == temp_trip_ss` | 152 | not expressible: the checker has no temp_trip_run, temp_trip_ss |
| M769 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_0 == duty_count` | 92865 | not expressible: the checker has no duty_count, temp_hiccup_0 |
| M770 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_0 == prev_period` | 92865 | not expressible: the checker has no prev_period, temp_hiccup_0 |
| M771 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_0 == temp_hiccup_1` | 92865 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_1 |
| M772 | cond_eq | `(trip_ss == 6'd2) -> temp_hiccup_0 == temp_hiccup_1` | 950 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_1 |
| M773 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_0 == temp_hiccup_2` | 92865 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_2 |
| M774 | cond_eq | `(cycles_per_step == 7'd64) -> temp_hiccup_0 == temp_hiccup_2` | 1364 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_2 |
| M775 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_1 == duty_count` | 92865 | not expressible: the checker has no duty_count, temp_hiccup_1 |
| M776 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_1 == prev_period` | 92865 | not expressible: the checker has no prev_period, temp_hiccup_1 |
| M777 | cond_eq | `(cycles_per_step == 7'd6) -> temp_hiccup_1 == temp_max_on` | 152 | not expressible: the checker has no temp_hiccup_1, temp_max_on |
| M778 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_1 == temp_hiccup_2` | 92865 | not expressible: the checker has no temp_hiccup_1, temp_hiccup_2 |
| M779 | cond_eq | `(trip_ss == 6'd2) -> temp_hiccup_1 == temp_hiccup_2` | 950 | not expressible: the checker has no temp_hiccup_1, temp_hiccup_2 |
| M780 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_2 == duty_count` | 92865 | not expressible: the checker has no duty_count, temp_hiccup_2 |
| M781 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_2 == prev_period` | 92865 | not expressible: the checker has no prev_period, temp_hiccup_2 |
| M782 | cond_eq | `(cycles_per_step == 7'd6) -> temp_hiccup_2 == temp_trip_run` | 152 | not expressible: the checker has no temp_hiccup_2, temp_trip_run |
| M783 | cond_eq | `(cycles_per_step == 7'd6) -> temp_hiccup_2 == temp_trip_ss` | 152 | not expressible: the checker has no temp_hiccup_2, temp_trip_ss |
| M784 | cond_eq | `(trip_run == 6'd5) -> temp_hiccup_2 == temp_max_strk` | 96505 | not expressible: the checker has no temp_hiccup_2, temp_max_strk |
| M785 | cond_eq | `(trip_run == 6'd9) -> temp_cyc_step == duty_count` | 92865 | not expressible: the checker has no duty_count |
| M786 | cond_eq | `(trip_run == 6'd9) -> temp_cyc_step == prev_period` | 92865 | not expressible: the checker has no prev_period |
| M787 | cond_eq | `(trip_run == 6'd9) -> temp_cyc_step == temp_hiccup_0` | 92865 | not expressible: the checker has no temp_hiccup_0 |
| M788 | cond_eq | `(trip_run == 6'd9) -> temp_cyc_step == temp_hiccup_1` | 92865 | not expressible: the checker has no temp_hiccup_1 |
| M789 | cond_eq | `(trip_run == 6'd9) -> temp_cyc_step == temp_hiccup_2` | 92865 | not expressible: the checker has no temp_hiccup_2 |
| M790 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == duty_count` | 92865 | not expressible: the checker has no duty_count, temp_clean_0 |
| M791 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == prev_period` | 92865 | not expressible: the checker has no prev_period, temp_clean_0 |
| M792 | cond_eq | `(cycles_per_step == 7'd6) -> temp_clean_0 == temp_max_strk` | 152 | not expressible: the checker has no temp_clean_0, temp_max_strk |
| M793 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == temp_hiccup_0` | 92865 | not expressible: the checker has no temp_clean_0, temp_hiccup_0 |
| M794 | cond_eq | `(trip_run == 6'd5) -> temp_clean_0 == temp_hiccup_1` | 96505 | not expressible: the checker has no temp_clean_0, temp_hiccup_1 |
| M795 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == temp_hiccup_1` | 92865 | not expressible: the checker has no temp_clean_0, temp_hiccup_1 |
| M796 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == temp_hiccup_2` | 92865 | not expressible: the checker has no temp_clean_0, temp_hiccup_2 |
| M797 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == temp_cyc_step` | 92865 | not expressible: the checker has no temp_clean_0 |
| M798 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == temp_clean_1` | 92865 | not expressible: the checker has no temp_clean_0, temp_clean_1 |
| M799 | cond_eq | `(trip_run == 6'd9) -> temp_clean_0 == temp_clean_2` | 92865 | not expressible: the checker has no temp_clean_0, temp_clean_2 |
| M800 | cond_eq | `(trip_run == 6'd9) -> temp_clean_1 == duty_count` | 92865 | not expressible: the checker has no duty_count, temp_clean_1 |
| M801 | cond_eq | `(trip_run == 6'd9) -> temp_clean_1 == prev_period` | 92865 | not expressible: the checker has no prev_period, temp_clean_1 |
| M802 | cond_eq | `(trip_run == 6'd9) -> temp_clean_1 == temp_hiccup_0` | 92865 | not expressible: the checker has no temp_clean_1, temp_hiccup_0 |
| M803 | cond_eq | `(trip_run == 6'd9) -> temp_clean_1 == temp_hiccup_1` | 92865 | not expressible: the checker has no temp_clean_1, temp_hiccup_1 |
| M804 | cond_eq | `(trip_run == 6'd9) -> temp_clean_1 == temp_hiccup_2` | 92865 | not expressible: the checker has no temp_clean_1, temp_hiccup_2 |
| M805 | cond_eq | `(trip_run == 6'd9) -> temp_clean_1 == temp_cyc_step` | 92865 | not expressible: the checker has no temp_clean_1 |
| M806 | cond_eq | `(trip_run == 6'd9) -> temp_clean_1 == temp_clean_2` | 92865 | not expressible: the checker has no temp_clean_1, temp_clean_2 |
| M807 | cond_eq | `(trip_run == 6'd9) -> temp_clean_2 == duty_count` | 92865 | not expressible: the checker has no duty_count, temp_clean_2 |
| M808 | cond_eq | `(trip_run == 6'd1) -> temp_clean_2 == duty_count` | 36313 | not expressible: the checker has no duty_count, temp_clean_2 |
| M809 | cond_eq | `(trip_run == 6'd9) -> temp_clean_2 == prev_period` | 92865 | not expressible: the checker has no prev_period, temp_clean_2 |
| M810 | cond_eq | `(trip_run == 6'd1) -> temp_clean_2 == prev_period` | 36313 | not expressible: the checker has no prev_period, temp_clean_2 |
| M811 | cond_eq | `(cycles_per_step == 7'd6) -> temp_clean_2 == temp_trip_run` | 152 | not expressible: the checker has no temp_clean_2, temp_trip_run |
| M812 | cond_eq | `(cycles_per_step == 7'd6) -> temp_clean_2 == temp_trip_ss` | 152 | not expressible: the checker has no temp_clean_2, temp_trip_ss |
| M813 | cond_eq | `(trip_run == 6'd9) -> temp_clean_2 == temp_hiccup_0` | 92865 | not expressible: the checker has no temp_clean_2, temp_hiccup_0 |
| M814 | cond_eq | `(trip_run == 6'd9) -> temp_clean_2 == temp_hiccup_1` | 92865 | not expressible: the checker has no temp_clean_2, temp_hiccup_1 |
| M815 | cond_eq | `(trip_run == 6'd9) -> temp_clean_2 == temp_hiccup_2` | 92865 | not expressible: the checker has no temp_clean_2, temp_hiccup_2 |
| M816 | cond_eq | `(cycles_per_step == 7'd6) -> temp_clean_2 == temp_hiccup_2` | 152 | not expressible: the checker has no temp_clean_2, temp_hiccup_2 |
| M817 | cond_eq | `(trip_run == 6'd9) -> temp_clean_2 == temp_cyc_step` | 92865 | not expressible: the checker has no temp_clean_2 |
| M818 | cond_eq | `(trip_ss == 6'd20) -> timestamp_snap == fault_time` | 48076 | not expressible: the checker has no fault_time |
| M819 | cond_eq | `(trip_ss == 6'd20) -> timestamp_snap == timestamp_ms` | 48076 | `(trip_ss == 6'd20) |-> (dut_timestamp_snap == timestamp_ms)` |
| M820 | cond_eq | `(trip_run == 6'd1) -> timestamp_snap == timestamp_ms` | 36313 | `(trip_run == 6'd1) |-> (dut_timestamp_snap == timestamp_ms)` |
| M821 | cond_eq | `(trip_ss == 6'd20) -> timestamp_snap == wd_mark` | 48076 | `(trip_ss == 6'd20) |-> (dut_timestamp_snap == dut_wd_mark)` |
| M822 | cond_eq | `(trip_run == 6'd1) -> timestamp_snap == wd_mark` | 36313 | `(trip_run == 6'd1) |-> (dut_timestamp_snap == dut_wd_mark)` |
| M823 | cond_eq | `(trip_ss == 6'd20) -> wd_mark == fault_time` | 48076 | not expressible: the checker has no fault_time |
| M824 | cond_eq | `(trip_run == 6'd9) -> wd_mark == timestamp_ms` | 92865 | `(trip_run == 6'd9) |-> (dut_wd_mark == timestamp_ms)` |
| M825 | cond_eq | `(trip_run == 6'd1) -> wd_mark == timestamp_ms` | 36313 | `(trip_run == 6'd1) |-> (dut_wd_mark == timestamp_ms)` |
| M826 | cond_eq | `(trip_run == 6'd9) -> temp_hiccup_full == fault_time` | 92865 | not expressible: the checker has no fault_time |
| M827 | cond_eq | `(trip_ss == 6'd20) -> temp_hiccup_full == timestamp_ms` | 48076 | `(trip_ss == 6'd20) |-> (dut_temp_hiccup_full == timestamp_ms)` |
| M828 | cond_eq | `(trip_ss == 6'd20) -> temp_hiccup_full == timestamp_snap` | 48076 | `(trip_ss == 6'd20) |-> (dut_temp_hiccup_full == dut_timestamp_snap)` |
| M829 | cond_eq | `(trip_ss == 6'd20) -> temp_hiccup_full == wd_mark` | 48076 | `(trip_ss == 6'd20) |-> (dut_temp_hiccup_full == dut_wd_mark)` |
| M830 | cond_eq | `(trip_run == 6'd9) -> temp_clean_full == fault_time` | 92865 | not expressible: the checker has no fault_time |
| M831 | cond_eq | `(trip_ss == 6'd20) -> temp_clean_full == timestamp_ms` | 48076 | `(trip_ss == 6'd20) |-> (dut_temp_clean_full == timestamp_ms)` |
| M832 | cond_eq | `(trip_ss == 6'd20) -> temp_clean_full == timestamp_snap` | 48076 | `(trip_ss == 6'd20) |-> (dut_temp_clean_full == dut_timestamp_snap)` |
| M833 | cond_eq | `(trip_ss == 6'd20) -> temp_clean_full == wd_mark` | 48076 | `(trip_ss == 6'd20) |-> (dut_temp_clean_full == dut_wd_mark)` |
| M834 | cond_eq | `(trip_run == 6'd9) -> temp_clean_full == temp_hiccup_full` | 92865 | `(trip_run == 6'd9) |-> (dut_temp_clean_full == dut_temp_hiccup_full)` |
| M835 | cond_load | `(max_strikes == 2'd1) |=> scratch_r == $past(duty_count)` | 111033 | not expressible: the checker has no duty_count |
| M836 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(duty_count)` | 48074 | not expressible: the checker has no duty_count |
| M837 | cond_load | `(max_strikes == 2'd1) |=> scratch_r == $past(prev_period)` | 111033 | not expressible: the checker has no prev_period |
| M838 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(prev_period)` | 48074 | not expressible: the checker has no prev_period |
| M839 | cond_load | `(max_strikes == 2'd1) |=> scratch_r == $past(scratch_temp)` | 111033 | not expressible: the checker has no scratch_temp |
| M840 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp |
| M841 | cond_load | `(cycles_per_step == 7'd6) |=> scratch_r == $past(temp_max_on)` | 151 | not expressible: the checker has no temp_max_on |
| M842 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(temp_hiccup_0)` | 48074 | not expressible: the checker has no temp_hiccup_0 |
| M843 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(temp_hiccup_1)` | 48074 | not expressible: the checker has no temp_hiccup_1 |
| M844 | cond_load | `(cycles_per_step == 7'd6) |=> scratch_r == $past(temp_hiccup_1)` | 151 | not expressible: the checker has no temp_hiccup_1 |
| M845 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(temp_hiccup_2)` | 48074 | not expressible: the checker has no temp_hiccup_2 |
| M846 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(temp_cyc_step)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_scratch_r == $past(dut_temp_cyc_step))` |
| M847 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(temp_clean_0)` | 48074 | not expressible: the checker has no temp_clean_0 |
| M848 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(temp_clean_1)` | 48074 | not expressible: the checker has no temp_clean_1 |
| M849 | cond_load | `(trip_ss == 6'd20) |=> scratch_r == $past(temp_clean_2)` | 48074 | not expressible: the checker has no temp_clean_2 |
| M850 | cond_load | `(max_strikes == 2'd1) |=> scratch_temp == $past(duty_count)` | 111033 | not expressible: the checker has no duty_count, scratch_temp |
| M851 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(duty_count)` | 48074 | not expressible: the checker has no duty_count, scratch_temp |
| M852 | cond_load | `(max_strikes == 2'd1) |=> scratch_temp == $past(prev_period)` | 111033 | not expressible: the checker has no prev_period, scratch_temp |
| M853 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(prev_period)` | 48074 | not expressible: the checker has no prev_period, scratch_temp |
| M854 | cond_load | `(max_strikes == 2'd1) |=> scratch_temp == $past(scratch_r)` | 111033 | not expressible: the checker has no scratch_temp |
| M855 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(scratch_r)` | 48074 | not expressible: the checker has no scratch_temp |
| M856 | cond_load | `(cycles_per_step == 7'd6) |=> scratch_temp == $past(temp_max_on)` | 151 | not expressible: the checker has no scratch_temp, temp_max_on |
| M857 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(temp_hiccup_0)` | 48074 | not expressible: the checker has no scratch_temp, temp_hiccup_0 |
| M858 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(temp_hiccup_1)` | 48074 | not expressible: the checker has no scratch_temp, temp_hiccup_1 |
| M859 | cond_load | `(cycles_per_step == 7'd6) |=> scratch_temp == $past(temp_hiccup_1)` | 151 | not expressible: the checker has no scratch_temp, temp_hiccup_1 |
| M860 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(temp_hiccup_2)` | 48074 | not expressible: the checker has no scratch_temp, temp_hiccup_2 |
| M861 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(temp_cyc_step)` | 48074 | not expressible: the checker has no scratch_temp |
| M862 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(temp_clean_0)` | 48074 | not expressible: the checker has no scratch_temp, temp_clean_0 |
| M863 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(temp_clean_1)` | 48074 | not expressible: the checker has no scratch_temp, temp_clean_1 |
| M864 | cond_load | `(trip_ss == 6'd20) |=> scratch_temp == $past(temp_clean_2)` | 48074 | not expressible: the checker has no scratch_temp, temp_clean_2 |
| M865 | cond_load | `(trip_ss == 6'd20) |=> arm_timer == $past(bus_err_count)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_arm_timer == $past(dut_bus_err_count))` |
| M866 | cond_load | `(cycles_per_step == 7'd6) |=> temp_trip_run == $past(temp_trip_ss)` | 151 | not expressible: the checker has no temp_trip_run, temp_trip_ss |
| M867 | cond_load | `(cycles_per_step == 7'd6) |=> temp_trip_run == $past(temp_hiccup_2)` | 151 | not expressible: the checker has no temp_hiccup_2, temp_trip_run |
| M868 | cond_load | `(cycles_per_step == 7'd6) |=> temp_trip_run == $past(temp_clean_2)` | 151 | not expressible: the checker has no temp_clean_2, temp_trip_run |
| M869 | cond_load | `(cycles_per_step == 7'd6) |=> temp_trip_ss == $past(temp_trip_run)` | 151 | not expressible: the checker has no temp_trip_run, temp_trip_ss |
| M870 | cond_load | `(cycles_per_step == 7'd6) |=> temp_trip_ss == $past(temp_hiccup_2)` | 151 | not expressible: the checker has no temp_hiccup_2, temp_trip_ss |
| M871 | cond_load | `(cycles_per_step == 7'd6) |=> temp_trip_ss == $past(temp_clean_2)` | 151 | not expressible: the checker has no temp_clean_2, temp_trip_ss |
| M872 | cond_load | `(trip_run == 6'd5) |=> temp_max_strk == $past(temp_hiccup_2)` | 96504 | not expressible: the checker has no temp_hiccup_2, temp_max_strk |
| M873 | cond_load | `(cycles_per_step == 7'd6) |=> temp_max_strk == $past(temp_clean_0)` | 151 | not expressible: the checker has no temp_clean_0, temp_max_strk |
| M874 | cond_load | `(cycles_per_step == 7'd6) |=> temp_max_on == $past(scratch_r)` | 151 | not expressible: the checker has no temp_max_on |
| M875 | cond_load | `(cycles_per_step == 7'd6) |=> temp_max_on == $past(scratch_temp)` | 151 | not expressible: the checker has no scratch_temp, temp_max_on |
| M876 | cond_load | `(cycles_per_step == 7'd6) |=> temp_max_on == $past(temp_hiccup_1)` | 151 | not expressible: the checker has no temp_hiccup_1, temp_max_on |
| M877 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(duty_count)` | 92860 | not expressible: the checker has no duty_count, temp_hiccup_0 |
| M878 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(prev_period)` | 92860 | not expressible: the checker has no prev_period, temp_hiccup_0 |
| M879 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_0 == $past(scratch_r)` | 48074 | not expressible: the checker has no temp_hiccup_0 |
| M880 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_0 == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp, temp_hiccup_0 |
| M881 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(temp_hiccup_1)` | 92860 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_1 |
| M882 | cond_load | `(trip_ss == 6'd2) |=> temp_hiccup_0 == $past(temp_hiccup_1)` | 949 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_1 |
| M883 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(temp_hiccup_2)` | 92860 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_2 |
| M884 | cond_load | `(cycles_per_step == 7'd64) |=> temp_hiccup_0 == $past(temp_hiccup_2)` | 1362 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_2 |
| M885 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(temp_cyc_step)` | 92860 | not expressible: the checker has no temp_hiccup_0 |
| M886 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(temp_clean_0)` | 92860 | not expressible: the checker has no temp_clean_0, temp_hiccup_0 |
| M887 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(temp_clean_1)` | 92860 | not expressible: the checker has no temp_clean_1, temp_hiccup_0 |
| M888 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_0 == $past(temp_clean_2)` | 92860 | not expressible: the checker has no temp_clean_2, temp_hiccup_0 |
| M889 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(duty_count)` | 92860 | not expressible: the checker has no duty_count, temp_hiccup_1 |
| M890 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(prev_period)` | 92860 | not expressible: the checker has no prev_period, temp_hiccup_1 |
| M891 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_1 == $past(scratch_r)` | 48074 | not expressible: the checker has no temp_hiccup_1 |
| M892 | cond_load | `(cycles_per_step == 7'd6) |=> temp_hiccup_1 == $past(scratch_r)` | 151 | not expressible: the checker has no temp_hiccup_1 |
| M893 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_1 == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp, temp_hiccup_1 |
| M894 | cond_load | `(cycles_per_step == 7'd6) |=> temp_hiccup_1 == $past(scratch_temp)` | 151 | not expressible: the checker has no scratch_temp, temp_hiccup_1 |
| M895 | cond_load | `(cycles_per_step == 7'd6) |=> temp_hiccup_1 == $past(temp_max_on)` | 151 | not expressible: the checker has no temp_hiccup_1, temp_max_on |
| M896 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(temp_hiccup_0)` | 92860 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_1 |
| M897 | cond_load | `(trip_ss == 6'd2) |=> temp_hiccup_1 == $past(temp_hiccup_0)` | 949 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_1 |
| M898 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(temp_hiccup_2)` | 92860 | not expressible: the checker has no temp_hiccup_1, temp_hiccup_2 |
| M899 | cond_load | `(trip_ss == 6'd2) |=> temp_hiccup_1 == $past(temp_hiccup_2)` | 949 | not expressible: the checker has no temp_hiccup_1, temp_hiccup_2 |
| M900 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(temp_cyc_step)` | 92860 | not expressible: the checker has no temp_hiccup_1 |
| M901 | cond_load | `(trip_run == 6'd5) |=> temp_hiccup_1 == $past(temp_clean_0)` | 96504 | not expressible: the checker has no temp_clean_0, temp_hiccup_1 |
| M902 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(temp_clean_0)` | 92860 | not expressible: the checker has no temp_clean_0, temp_hiccup_1 |
| M903 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(temp_clean_1)` | 92860 | not expressible: the checker has no temp_clean_1, temp_hiccup_1 |
| M904 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_1 == $past(temp_clean_2)` | 92860 | not expressible: the checker has no temp_clean_2, temp_hiccup_1 |
| M905 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(duty_count)` | 92860 | not expressible: the checker has no duty_count, temp_hiccup_2 |
| M906 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(prev_period)` | 92860 | not expressible: the checker has no prev_period, temp_hiccup_2 |
| M907 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_2 == $past(scratch_r)` | 48074 | not expressible: the checker has no temp_hiccup_2 |
| M908 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_2 == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp, temp_hiccup_2 |
| M909 | cond_load | `(cycles_per_step == 7'd6) |=> temp_hiccup_2 == $past(temp_trip_run)` | 151 | not expressible: the checker has no temp_hiccup_2, temp_trip_run |
| M910 | cond_load | `(cycles_per_step == 7'd6) |=> temp_hiccup_2 == $past(temp_trip_ss)` | 151 | not expressible: the checker has no temp_hiccup_2, temp_trip_ss |
| M911 | cond_load | `(trip_run == 6'd5) |=> temp_hiccup_2 == $past(temp_max_strk)` | 96504 | not expressible: the checker has no temp_hiccup_2, temp_max_strk |
| M912 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(temp_hiccup_0)` | 92860 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_2 |
| M913 | cond_load | `(cycles_per_step == 7'd64) |=> temp_hiccup_2 == $past(temp_hiccup_0)` | 1362 | not expressible: the checker has no temp_hiccup_0, temp_hiccup_2 |
| M914 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(temp_hiccup_1)` | 92860 | not expressible: the checker has no temp_hiccup_1, temp_hiccup_2 |
| M915 | cond_load | `(trip_ss == 6'd2) |=> temp_hiccup_2 == $past(temp_hiccup_1)` | 949 | not expressible: the checker has no temp_hiccup_1, temp_hiccup_2 |
| M916 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(temp_cyc_step)` | 92860 | not expressible: the checker has no temp_hiccup_2 |
| M917 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(temp_clean_0)` | 92860 | not expressible: the checker has no temp_clean_0, temp_hiccup_2 |
| M918 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(temp_clean_1)` | 92860 | not expressible: the checker has no temp_clean_1, temp_hiccup_2 |
| M919 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_2 == $past(temp_clean_2)` | 92860 | not expressible: the checker has no temp_clean_2, temp_hiccup_2 |
| M920 | cond_load | `(cycles_per_step == 7'd6) |=> temp_hiccup_2 == $past(temp_clean_2)` | 151 | not expressible: the checker has no temp_clean_2, temp_hiccup_2 |
| M921 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(duty_count)` | 92860 | not expressible: the checker has no duty_count |
| M922 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(prev_period)` | 92860 | not expressible: the checker has no prev_period |
| M923 | cond_load | `(trip_ss == 6'd20) |=> temp_cyc_step == $past(scratch_r)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_temp_cyc_step == $past(dut_scratch_r))` |
| M924 | cond_load | `(trip_ss == 6'd20) |=> temp_cyc_step == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp |
| M925 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(temp_hiccup_0)` | 92860 | not expressible: the checker has no temp_hiccup_0 |
| M926 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(temp_hiccup_1)` | 92860 | not expressible: the checker has no temp_hiccup_1 |
| M927 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(temp_hiccup_2)` | 92860 | not expressible: the checker has no temp_hiccup_2 |
| M928 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(temp_clean_0)` | 92860 | not expressible: the checker has no temp_clean_0 |
| M929 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(temp_clean_1)` | 92860 | not expressible: the checker has no temp_clean_1 |
| M930 | cond_load | `(trip_run == 6'd9) |=> temp_cyc_step == $past(temp_clean_2)` | 92860 | not expressible: the checker has no temp_clean_2 |
| M931 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(duty_count)` | 92860 | not expressible: the checker has no duty_count, temp_clean_0 |
| M932 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(prev_period)` | 92860 | not expressible: the checker has no prev_period, temp_clean_0 |
| M933 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_0 == $past(scratch_r)` | 48074 | not expressible: the checker has no temp_clean_0 |
| M934 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_0 == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp, temp_clean_0 |
| M935 | cond_load | `(cycles_per_step == 7'd6) |=> temp_clean_0 == $past(temp_max_strk)` | 151 | not expressible: the checker has no temp_clean_0, temp_max_strk |
| M936 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(temp_hiccup_0)` | 92860 | not expressible: the checker has no temp_clean_0, temp_hiccup_0 |
| M937 | cond_load | `(trip_run == 6'd5) |=> temp_clean_0 == $past(temp_hiccup_1)` | 96504 | not expressible: the checker has no temp_clean_0, temp_hiccup_1 |
| M938 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(temp_hiccup_1)` | 92860 | not expressible: the checker has no temp_clean_0, temp_hiccup_1 |
| M939 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(temp_hiccup_2)` | 92860 | not expressible: the checker has no temp_clean_0, temp_hiccup_2 |
| M940 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(temp_cyc_step)` | 92860 | not expressible: the checker has no temp_clean_0 |
| M941 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(temp_clean_1)` | 92860 | not expressible: the checker has no temp_clean_0, temp_clean_1 |
| M942 | cond_load | `(trip_run == 6'd9) |=> temp_clean_0 == $past(temp_clean_2)` | 92860 | not expressible: the checker has no temp_clean_0, temp_clean_2 |
| M943 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(duty_count)` | 92860 | not expressible: the checker has no duty_count, temp_clean_1 |
| M944 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(prev_period)` | 92860 | not expressible: the checker has no prev_period, temp_clean_1 |
| M945 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_1 == $past(scratch_r)` | 48074 | not expressible: the checker has no temp_clean_1 |
| M946 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_1 == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp, temp_clean_1 |
| M947 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(temp_hiccup_0)` | 92860 | not expressible: the checker has no temp_clean_1, temp_hiccup_0 |
| M948 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(temp_hiccup_1)` | 92860 | not expressible: the checker has no temp_clean_1, temp_hiccup_1 |
| M949 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(temp_hiccup_2)` | 92860 | not expressible: the checker has no temp_clean_1, temp_hiccup_2 |
| M950 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(temp_cyc_step)` | 92860 | not expressible: the checker has no temp_clean_1 |
| M951 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(temp_clean_0)` | 92860 | not expressible: the checker has no temp_clean_0, temp_clean_1 |
| M952 | cond_load | `(trip_run == 6'd9) |=> temp_clean_1 == $past(temp_clean_2)` | 92860 | not expressible: the checker has no temp_clean_1, temp_clean_2 |
| M953 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(duty_count)` | 92860 | not expressible: the checker has no duty_count, temp_clean_2 |
| M954 | cond_load | `(trip_run == 6'd1) |=> temp_clean_2 == $past(duty_count)` | 36312 | not expressible: the checker has no duty_count, temp_clean_2 |
| M955 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(prev_period)` | 92860 | not expressible: the checker has no prev_period, temp_clean_2 |
| M956 | cond_load | `(trip_run == 6'd1) |=> temp_clean_2 == $past(prev_period)` | 36312 | not expressible: the checker has no prev_period, temp_clean_2 |
| M957 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_2 == $past(scratch_r)` | 48074 | not expressible: the checker has no temp_clean_2 |
| M958 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_2 == $past(scratch_temp)` | 48074 | not expressible: the checker has no scratch_temp, temp_clean_2 |
| M959 | cond_load | `(cycles_per_step == 7'd6) |=> temp_clean_2 == $past(temp_trip_run)` | 151 | not expressible: the checker has no temp_clean_2, temp_trip_run |
| M960 | cond_load | `(cycles_per_step == 7'd6) |=> temp_clean_2 == $past(temp_trip_ss)` | 151 | not expressible: the checker has no temp_clean_2, temp_trip_ss |
| M961 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(temp_hiccup_0)` | 92860 | not expressible: the checker has no temp_clean_2, temp_hiccup_0 |
| M962 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(temp_hiccup_1)` | 92860 | not expressible: the checker has no temp_clean_2, temp_hiccup_1 |
| M963 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(temp_hiccup_2)` | 92860 | not expressible: the checker has no temp_clean_2, temp_hiccup_2 |
| M964 | cond_load | `(cycles_per_step == 7'd6) |=> temp_clean_2 == $past(temp_hiccup_2)` | 151 | not expressible: the checker has no temp_clean_2, temp_hiccup_2 |
| M965 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(temp_cyc_step)` | 92860 | not expressible: the checker has no temp_clean_2 |
| M966 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(temp_clean_0)` | 92860 | not expressible: the checker has no temp_clean_0, temp_clean_2 |
| M967 | cond_load | `(trip_run == 6'd9) |=> temp_clean_2 == $past(temp_clean_1)` | 92860 | not expressible: the checker has no temp_clean_1, temp_clean_2 |
| M968 | cond_load | `(trip_ss == 6'd20) |=> timestamp_snap == $past(fault_time)` | 48074 | not expressible: the checker has no fault_time |
| M969 | cond_load | `(trip_ss == 6'd20) |=> timestamp_snap == $past(timestamp_ms)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_timestamp_snap == $past(timestamp_ms))` |
| M970 | cond_load | `(trip_run == 6'd1) |=> timestamp_snap == $past(timestamp_ms)` | 36312 | `$past(rst_n) && (trip_run == 6'd1) |=> (dut_timestamp_snap == $past(timestamp_ms))` |
| M971 | cond_load | `(trip_ss == 6'd20) |=> timestamp_snap == $past(wd_mark)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_timestamp_snap == $past(dut_wd_mark))` |
| M972 | cond_load | `(trip_run == 6'd1) |=> timestamp_snap == $past(wd_mark)` | 36312 | `$past(rst_n) && (trip_run == 6'd1) |=> (dut_timestamp_snap == $past(dut_wd_mark))` |
| M973 | cond_load | `(trip_ss == 6'd20) |=> timestamp_snap == $past(temp_hiccup_full)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_timestamp_snap == $past(dut_temp_hiccup_full))` |
| M974 | cond_load | `(trip_ss == 6'd20) |=> timestamp_snap == $past(temp_clean_full)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_timestamp_snap == $past(dut_temp_clean_full))` |
| M975 | cond_load | `(trip_ss == 6'd20) |=> wd_mark == $past(fault_time)` | 48074 | not expressible: the checker has no fault_time |
| M976 | cond_load | `spi_enable |=> wd_mark == $past(timestamp_ms)` | 1529968 | `$past(rst_n) && spi_enable |=> (dut_wd_mark == $past(timestamp_ms))` |
| M977 | cond_load | `(trip_run == 6'd9) |=> wd_mark == $past(timestamp_ms)` | 92860 | `$past(rst_n) && (trip_run == 6'd9) |=> (dut_wd_mark == $past(timestamp_ms))` |
| M978 | cond_load | `(trip_ss == 6'd20) |=> wd_mark == $past(timestamp_snap)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_wd_mark == $past(dut_timestamp_snap))` |
| M979 | cond_load | `(trip_run == 6'd1) |=> wd_mark == $past(timestamp_snap)` | 36312 | `$past(rst_n) && (trip_run == 6'd1) |=> (dut_wd_mark == $past(dut_timestamp_snap))` |
| M980 | cond_load | `(trip_ss == 6'd20) |=> wd_mark == $past(temp_hiccup_full)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_wd_mark == $past(dut_temp_hiccup_full))` |
| M981 | cond_load | `(trip_ss == 6'd20) |=> wd_mark == $past(temp_clean_full)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_wd_mark == $past(dut_temp_clean_full))` |
| M982 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_full == $past(fault_time)` | 92860 | not expressible: the checker has no fault_time |
| M983 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_full == $past(timestamp_ms)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_temp_hiccup_full == $past(timestamp_ms))` |
| M984 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_full == $past(timestamp_snap)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_temp_hiccup_full == $past(dut_timestamp_snap))` |
| M985 | cond_load | `(trip_ss == 6'd20) |=> temp_hiccup_full == $past(wd_mark)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_temp_hiccup_full == $past(dut_wd_mark))` |
| M986 | cond_load | `(trip_run == 6'd9) |=> temp_hiccup_full == $past(temp_clean_full)` | 92860 | `$past(rst_n) && (trip_run == 6'd9) |=> (dut_temp_hiccup_full == $past(dut_temp_clean_full))` |
| M987 | cond_load | `(trip_run == 6'd9) |=> temp_clean_full == $past(fault_time)` | 92860 | not expressible: the checker has no fault_time |
| M988 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_full == $past(timestamp_ms)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_temp_clean_full == $past(timestamp_ms))` |
| M989 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_full == $past(timestamp_snap)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_temp_clean_full == $past(dut_timestamp_snap))` |
| M990 | cond_load | `(trip_ss == 6'd20) |=> temp_clean_full == $past(wd_mark)` | 48074 | `$past(rst_n) && (trip_ss == 6'd20) |=> (dut_temp_clean_full == $past(dut_wd_mark))` |
| M991 | cond_load | `(trip_run == 6'd9) |=> temp_clean_full == $past(temp_hiccup_full)` | 92860 | `$past(rst_n) && (trip_run == 6'd9) |=> (dut_temp_clean_full == $past(dut_temp_hiccup_full))` |
| M992 | change_follows | `trip_run changes only 0 clocks after a change of threshold_reject` | 19 (delay 0; restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(trip_run)) |-> $changed(((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))))` |
| M993 | change_follows | `trip_run changes only 0 clocks after a change of unlock_armed` | 19 (delay 0) | `($past(rst_n) && $changed(trip_run)) |-> $changed(dut_unlock_armed)` |
| M994 | change_follows | `trip_ss changes only 0 clocks after a change of threshold_reject` | 12 (delay 0; restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(trip_ss)) |-> $changed(((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))))` |
| M995 | change_follows | `trip_ss changes only 0 clocks after a change of unlock_armed` | 12 (delay 0) | `($past(rst_n) && $changed(trip_ss)) |-> $changed(dut_unlock_armed)` |
| M996 | change_follows | `fault_reg_read_done changes only 0 clocks after a change of rd_byte_done` | 208 (delay 0) | `($past(rst_n) && $changed(fault_reg_read_done)) |-> $changed(rd_byte_done)` |
| M997 | change_follows | `write_rejected changes only 0 clocks after a change of integrity_OK` | 194 (delay 0) | `($past(rst_n) && $changed(dut_write_rejected)) |-> $changed(integrity_OK)` |
| M998 | change_follows | `write_rejected changes only 0 clocks after a change of temp_dirty` | 194 (delay 0) | `($past(rst_n) && $changed(dut_write_rejected)) |-> $changed(dut_temp_dirty)` |
| M999 | change_follows | `scratch_r changes only 0 clocks after a change of scratch_pending` | 207 (delay 0) | `($past(rst_n) && $changed(dut_scratch_r)) |-> $changed(dut_scratch_pending)` |
| M1000 | change_follows | `scratch_r changes only 0 clocks after a change of integrity_OK` | 207 (delay 0) | `($past(rst_n) && $changed(dut_scratch_r)) |-> $changed(integrity_OK)` |
| M1001 | change_follows | `temp_hiccup_0 changes only 0 clocks after a change of temp_hiccup_full` | 292 (delay 0) | not expressible: the checker has no temp_hiccup_0 |
| M1002 | change_follows | `temp_hiccup_1 changes only 0 clocks after a change of temp_hiccup_full` | 350 (delay 0) | not expressible: the checker has no temp_hiccup_1 |
| M1003 | change_follows | `temp_hiccup_2 changes only 0 clocks after a change of temp_hiccup_full` | 391 (delay 0) | not expressible: the checker has no temp_hiccup_2 |
| M1004 | change_follows | `temp_clean_0 changes only 0 clocks after a change of temp_clean_full` | 349 (delay 0) | not expressible: the checker has no temp_clean_0 |
| M1005 | change_follows | `temp_clean_1 changes only 0 clocks after a change of temp_clean_full` | 333 (delay 0) | not expressible: the checker has no temp_clean_1 |
| M1006 | change_follows | `temp_clean_2 changes only 0 clocks after a change of temp_clean_full` | 320 (delay 0) | not expressible: the checker has no temp_clean_2 |
| M1007 | change_follows | `bus_err_count changes only 0 clocks after a change of txn_abort` | 1052 (delay 0) | `($past(rst_n) && $changed(dut_bus_err_count)) |-> $changed(txn_abort)` |
| M1008 | change_follows | `timestamp_snap changes only 0 clocks after a change of rd_first` | 2356 (delay 0) | `($past(rst_n) && $changed(dut_timestamp_snap)) |-> $changed(rd_first)` |
| M1009 | change_follows | `wd_restored changes only 0 clocks after a change of spi_enable` | 11 (delay 0) | `($past(rst_n) && $changed(dut_wd_restored)) |-> $changed(spi_enable)` |
| M1010 | change_follows | `hiccup_all changes only 0 clocks after a change of temp_dirty` | 24 (delay 0; restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed((&(dut_temp_dirty[6:4])))) |-> $changed(dut_temp_dirty)` |
| M1011 | change_follows | `hiccup_any changes only 0 clocks after a change of temp_dirty` | 1096 (delay 0; restated: hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed((|(dut_temp_dirty[6:4])))) |-> $changed(dut_temp_dirty)` |
| M1012 | change_follows | `clean_all changes only 0 clocks after a change of temp_dirty` | 18 (delay 0; restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed((&(dut_temp_dirty[10:8])))) |-> $changed(dut_temp_dirty)` |
| M1013 | change_follows | `clean_any changes only 0 clocks after a change of temp_dirty` | 1046 (delay 0; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed((|(dut_temp_dirty[10:8])))) |-> $changed(dut_temp_dirty)` |
| M1014 | change_follows | `off_ok changes only 0 clocks after a change of sup_state` | 609 (delay 0; restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | `($past(rst_n) && $changed(((sup_state == 2'd0)))) |-> $changed(sup_state)` |
| M1015 | after_reset | `spi_enable holds on the first 15 clocks after every reset release` | 183 (delay 15) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4) || !$past(rst_n, 5) || !$past(rst_n, 6) || !$past(rst_n, 7) || !$past(rst_n, 8) || !$past(rst_n, 9) || !$past(rst_n, 10) || !$past(rst_n, 11) || !$past(rst_n, 12) || !$past(rst_n, 13) || !$past(rst_n, 14) || !$past(rst_n, 15)) |-> spi_enable` |
| M1016 | after_reset | `(trip_run == 6'd12) holds on the first 15 clocks after every reset release` | 183 (delay 15) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4) || !$past(rst_n, 5) || !$past(rst_n, 6) || !$past(rst_n, 7) || !$past(rst_n, 8) || !$past(rst_n, 9) || !$past(rst_n, 10) || !$past(rst_n, 11) || !$past(rst_n, 12) || !$past(rst_n, 13) || !$past(rst_n, 14) || !$past(rst_n, 15)) |-> (trip_run == 6'd12)` |
| M1017 | after_reset | `(trip_ss == 6'd28) holds on the first 15 clocks after every reset release` | 183 (delay 15) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4) || !$past(rst_n, 5) || !$past(rst_n, 6) || !$past(rst_n, 7) || !$past(rst_n, 8) || !$past(rst_n, 9) || !$past(rst_n, 10) || !$past(rst_n, 11) || !$past(rst_n, 12) || !$past(rst_n, 13) || !$past(rst_n, 14) || !$past(rst_n, 15)) |-> (trip_ss == 6'd28)` |
| M1018 | after_reset | `(max_on_limit >= ADDR_MAX_ON - 1) holds on the first 15 clocks after every reset release` | 183 (delay 15) | not expressible: the checker has no ADDR_MAX_ON |
| M1019 | after_reset | `(max_on_limit >= ADDR_MAX_ON - 2) holds on the first 15 clocks after every reset release` | 183 (delay 15) | not expressible: the checker has no ADDR_MAX_ON |
| M1020 | after_reset | `(max_on_limit == 7'd83) holds on the first 15 clocks after every reset release` | 183 (delay 15) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4) || !$past(rst_n, 5) || !$past(rst_n, 6) || !$past(rst_n, 7) || !$past(rst_n, 8) || !$past(rst_n, 9) || !$past(rst_n, 10) || !$past(rst_n, 11) || !$past(rst_n, 12) || !$past(rst_n, 13) || !$past(rst_n, 14) || !$past(rst_n, 15)) |-> (max_on_limit == 7'd83)` |
| M1021 | after_reset | `!write_rejected holds on the first 13 clocks after every reset release` | 183 (delay 13) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4) || !$past(rst_n, 5) || !$past(rst_n, 6) || !$past(rst_n, 7) || !$past(rst_n, 8) || !$past(rst_n, 9) || !$past(rst_n, 10) || !$past(rst_n, 11) || !$past(rst_n, 12) || !$past(rst_n, 13)) |-> !dut_write_rejected` |
| M1022 | cond_step | `((max_on_limit == 7'd13) && unlock_armed) |=> arm_timer == $past(arm_timer) + 1` | 40358 | `$past(rst_n) && ((max_on_limit == 7'd13) && dut_unlock_armed) |=> ((dut_arm_timer == $past(dut_arm_timer) + 1'b1))` |
| M1023 | cond_step | `((trip_ss == 6'd1) && unlock_armed) |=> arm_timer == $past(arm_timer) + 1` | 36884 | `$past(rst_n) && ((trip_ss == 6'd1) && dut_unlock_armed) |=> ((dut_arm_timer == $past(dut_arm_timer) + 1'b1))` |
| M1024 | cond_step | `(txn_abort && !scratch_pending) |=> bus_err_count == $past(bus_err_count) + 1` | 924 | `$past(rst_n) && (txn_abort && !dut_scratch_pending) |=> ((dut_bus_err_count == $past(dut_bus_err_count) + 1'b1))` |
| M1025 | cond_step | `(txn_abort && write_rejected) |=> bus_err_count == $past(bus_err_count) + 1` | 689 | `$past(rst_n) && (txn_abort && dut_write_rejected) |=> ((dut_bus_err_count == $past(dut_bus_err_count) + 1'b1))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>3 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | next | `en_switch_rise |=> spi_enable` | 179 | `$past(rst_n) && en_switch_rise |=> spi_enable` | a_switch_wins | same text |
| L2 | changes_only_when | `bus_err_count changes only on the clock after txn_abort` | 1052 | `$past(rst_n) && !txn_abort |=> $stable(dut_bus_err_count)` | a_bus_err_moves_only_on_abort | same text |
| L3 | changes_only_when | `timestamp_snap changes only on the clock after rd_first` | 2356 | `$past(rst_n) && !rd_first |=> $stable(dut_timestamp_snap)` | a_snapshot_moves_only_on_rd_first | same text |

</details>

## Stimulus pace

Since: candidates that most likely say only how the stimulus is paced: the same rule holds on an input that drives the signal (its changes follow that input's), so the traces cannot tell the design's rule from the stimulus's pace. Listed apart and not judged; a shadow profile with a faster or slower input is what would tell them apart.

<details><summary>30 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Why |
|---|---|---|---:|---|---|
| P1 | bounded_response | `!threshold_reject |-> ##[1:5] (trip_ss == 6'd2)` | 50 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(!((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))), 5) && !$past((trip_ss == 6'd2)) && !$past((trip_ss == 6'd2), 2) && !$past((trip_ss == 6'd2), 3) && !$past((trip_ss == 6'd2), 4)) |-> (trip_ss == 6'd2)` | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P2 | eventually | `(trip_run == 6'd5) is followed by fault_reg_read_done within the run (longest wait 29550)` | 88590 | not expressible as drafted: the longest wait (29550 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P3 | eventually | `(trip_run == 6'd9) is followed by fault_reg_read_done within the run (longest wait 17050)` | 59842 | not expressible as drafted: the longest wait (17050 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P4 | eventually | `(trip_run == 6'd13) is followed by (trip_ss == 6'd4) within the run (longest wait 68506)` | 68506 | not expressible as drafted: the longest wait (68506 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P5 | eventually | `(trip_run == 6'd13) is followed by fault_reg_read_done within the run (longest wait 47710)` | 68506 | not expressible as drafted: the longest wait (47710 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P6 | eventually | `(trip_ss == 6'd20) is followed by fault_reg_read_done within the run (longest wait 17050)` | 32246 | not expressible as drafted: the longest wait (17050 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P7 | eventually | `(trip_ss == 6'd32) is followed by fault_reg_read_done within the run (longest wait 7361)` | 8955 | not expressible as drafted: the longest wait (7361 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P8 | eventually | `(max_strikes == 2'd1) is followed by (trip_run == 6'd1) within the run (longest wait 271894)` | 111033 | not expressible as drafted: the longest wait (271894 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_run changes only after a change of integrity_OK; the wait is the stimulus's |
| P9 | eventually | `(max_strikes == 2'd1) is followed by (trip_run == 6'd13) within the run (longest wait 203388)` | 111033 | not expressible as drafted: the longest wait (203388 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_run changes only after a change of integrity_OK; the wait is the stimulus's |
| P10 | eventually | `(max_strikes == 2'd1) is followed by (trip_ss == 6'd4) within the run (longest wait 271894)` | 111033 | not expressible as drafted: the longest wait (271894 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P11 | eventually | `(max_strikes == 2'd1) is followed by fault_reg_read_done within the run (longest wait 56180)` | 111033 | not expressible as drafted: the longest wait (56180 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P12 | eventually | `(max_strikes == 2'd2) is followed by fault_reg_read_done within the run (longest wait 17050)` | 24648 | not expressible as drafted: the longest wait (17050 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P13 | eventually | `(max_on_limit == 7'd12) is followed by fault_reg_read_done within the run (longest wait 2379)` | 2379 | not expressible as drafted: the longest wait (2379 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P14 | eventually | `(max_on_limit == 7'd60) is followed by fault_reg_read_done within the run (longest wait 17050)` | 24648 | not expressible as drafted: the longest wait (17050 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P15 | eventually | `(max_on_limit == 7'd65) is followed by (trip_ss == 6'd32) within the run (longest wait 15153)` | 18832 | not expressible as drafted: the longest wait (15153 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P16 | eventually | `(max_on_limit == 7'd65) is followed by (cycles_per_step == 7'd17) within the run (longest wait 7935)` | 18832 | not expressible as drafted: the longest wait (7935 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | cycles_per_step changes only after a change of integrity_OK; the wait is the stimulus's |
| P17 | eventually | `(max_on_limit == 7'd65) is followed by fault_reg_read_done within the run (longest wait 5951)` | 10760 | not expressible as drafted: the longest wait (5951 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P18 | eventually | `(cycles_per_step == 7'd1) is followed by (trip_run == 6'd5) within the run (longest wait 48808)` | 145312 | not expressible as drafted: the longest wait (48808 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_run changes only after a change of integrity_OK; the wait is the stimulus's |
| P19 | eventually | `(cycles_per_step == 7'd1) is followed by (trip_ss == 6'd32) within the run (longest wait 15153)` | 7935 | not expressible as drafted: the longest wait (15153 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P20 | eventually | `(cycles_per_step == 7'd1) is followed by fault_reg_read_done within the run (longest wait 47376)` | 145333 | not expressible as drafted: the longest wait (47376 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P21 | eventually | `(cycles_per_step == 7'd17) is followed by (trip_ss == 6'd32) within the run (longest wait 7218)` | 10897 | not expressible as drafted: the longest wait (7218 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P22 | eventually | `(cycles_per_step == 7'd17) is followed by fault_reg_read_done within the run (longest wait 2825)` | 2825 | not expressible as drafted: the longest wait (2825 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P23 | eventually | `wd_restored is followed by fault_reg_read_done within the run (longest wait 7961)` | 41466 | not expressible as drafted: the longest wait (7961 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P24 | eventually | `hiccup_all is followed by (trip_run == 6'd1) within the run (longest wait 233267)` | 14366 | not expressible as drafted: the longest wait (233267 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_run changes only after a change of integrity_OK; the wait is the stimulus's |
| P25 | eventually | `hiccup_all is followed by (trip_ss == 6'd4) within the run (longest wait 233267)` | 14366 | not expressible as drafted: the longest wait (233267 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P26 | eventually | `hiccup_all is followed by fault_reg_read_done within the run (longest wait 40403)` | 16670 | not expressible as drafted: the longest wait (40403 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |
| P27 | eventually | `clean_all is followed by (trip_run == 6'd1) within the run (longest wait 230067)` | 352 | not expressible as drafted: the longest wait (230067 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_run changes only after a change of integrity_OK; the wait is the stimulus's |
| P28 | eventually | `clean_all is followed by (trip_run == 6'd13) within the run (longest wait 161561)` | 352 | not expressible as drafted: the longest wait (161561 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_run changes only after a change of integrity_OK; the wait is the stimulus's |
| P29 | eventually | `clean_all is followed by (trip_ss == 6'd4) within the run (longest wait 230067)` | 352 | not expressible as drafted: the longest wait (230067 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | trip_ss changes only after a change of integrity_OK; the wait is the stimulus's |
| P30 | eventually | `clean_all is followed by fault_reg_read_done within the run (longest wait 37203)` | 481 | not expressible as drafted: the longest wait (37203 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | fault_reg_read_done changes only after a change of rd_byte_done; the wait is the stimulus's |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `wd_expired` | internal | 1 | M16, M17, M18, M19, M20, M37, M179, M180, M181, M192, M193, M194, M198, M203, M205, M206, M207, M208, M210, M211, M217, M226, M233, M249, M262, M304, M343, M346, M347, M348, M349, M350, M351, M352, M353, M354, M355, M372, M374, M536, M537, M567, M568, M616 | M46, M49, M201, M202, M243, M245, M248, M604 | no definition over the checker's ports was found |
| `temp_hiccup_1` | internal | 8 | M28, M525, M526, M556, M557, M717, M718, M748, M749, M788, M843, M844, M891, M892, M900, M926, M1002 | M592, M761, M762, M771, M772, M775, M776, M777, M778, M779, M794, M795, M803, M814, M858, M859, M876, M881, M882, M889, M890, M893, M894, M895, M896, M897, M898, M899, M901, M902, M903, M904, M914, M915, M937, M938, M948, M962 | no definition over the checker's ports was found |
| `temp_clean_0` | internal | 8 | M30, M531, M532, M560, M561, M723, M724, M752, M797, M847, M928, M933, M940, M1004 | M595, M765, M790, M791, M792, M793, M794, M795, M796, M798, M799, M862, M873, M886, M901, M902, M917, M931, M932, M934, M935, M936, M937, M938, M939, M941, M942, M951, M966 | no definition over the checker's ports was found |
| `temp_hiccup_0` | internal | 8 | M27, M523, M524, M554, M555, M715, M716, M747, M787, M842, M879, M885, M925, M1001 | M591, M760, M769, M770, M771, M772, M773, M774, M793, M802, M813, M857, M877, M878, M880, M881, M882, M883, M884, M886, M887, M888, M896, M897, M912, M913, M936, M947, M961 | no definition over the checker's ports was found |
| `temp_clean_1` | internal | 8 | M31, M533, M534, M562, M563, M725, M726, M753, M805, M848, M929, M945, M950, M1005 | M596, M766, M798, M800, M801, M802, M803, M804, M806, M863, M887, M903, M918, M941, M943, M944, M946, M947, M948, M949, M951, M952, M967 | no definition over the checker's ports was found |
| `temp_hiccup_2` | internal | 8 | M29, M527, M528, M558, M719, M720, M750, M789, M845, M907, M916, M927, M1003 | M593, M763, M773, M774, M778, M779, M780, M781, M782, M783, M784, M796, M804, M815, M816, M860, M867, M870, M872, M883, M884, M898, M899, M905, M906, M908, M909, M910, M911, M912, M913, M914, M915, M917, M918, M919, M920, M939, M949, M963, M964 | no definition over the checker's ports was found |
| `scratch_temp` | internal | 8 | M518, M705, M706, M744, M745, M764, M839, M840, M854, M855, M861, M924, N5 | M583, M755, M756, M757, M758, M759, M760, M761, M762, M763, M765, M766, M767, M850, M851, M852, M853, M856, M857, M858, M859, M860, M862, M863, M864, M875, M880, M893, M894, M908, M934, M946, M958 | no definition over the checker's ports was found |
| `strike_level` | input | 2 | M22, M24, M26, M45, M47, M48, M65, M80, M131, M244, M246, M247 | M46, M49, M245, M248, M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `temp_clean_2` | internal | 8 | M32, M535, M564, M727, M728, M754, M817, M849, M930, M957, M965, M1006 | M597, M767, M799, M806, M807, M808, M809, M810, M811, M812, M813, M814, M815, M816, M864, M868, M871, M888, M904, M919, M920, M942, M952, M953, M954, M955, M956, M958, M959, M960, M961, M962, M963, M964, M966, M967 | no definition over the checker's ports was found |
| `fault_time` | input | 24 | M818, M823, M826, M830, M968, M975, M982, M987 | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `otp_state` | input | 1 | M43, M52, M63, M78, M89, M100, M241 | M201, M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `pgood` | input | 1 | M38, M58, M73, M126, M234, M508, M574 | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `duty_count` | input | 8 | M740, M741, M785, M835, M836, M921 | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614, M755, M756, M769, M775, M780, M790, M800, M807, M808, M850, M851, M877, M889, M905, M931, M943, M953, M954 | no definition over the checker's ports was found |
| `prev_period` | input | 8 | M742, M743, M786, M837, M838, M922 | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614, M757, M758, M770, M776, M781, M791, M801, M809, M810, M852, M853, M878, M890, M906, M932, M944, M955, M956 | no definition over the checker's ports was found |
| `uvlo_state` | input | 1 | M44, M64, M79, M130, M242, M504 | M202, M243, M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `cp_state` | input | 1 | M42, M62, M77, M129, M240, M507 | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `temp_max_on` | internal | 8 | M522, M713, M714, M746, M841, M874 | M590, M759, M777, M856, M875, M876, M895 | no definition over the checker's ports was found |
| `en_switch` | input | 1 | M40, M60, M75, M128, M236 | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `latch_state` | input | 1 | M39, M59, M74, M127, M235 | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `temp_max_strk` | internal | 8 | M521, M711, M712, N7 | M589, M784, M792, M872, M873, M911, M935 | no definition over the checker's ports was found |
| `temp_trip_run` | internal | 8 | M519, M707, M708 | M587, M768, M782, M811, M866, M867, M868, M869, M909, M959 | no definition over the checker's ports was found |
| `temp_trip_ss` | internal | 8 | M520, M709, M710 | M588, M768, M783, M812, M866, M869, M870, M871, M910, M960 | no definition over the checker's ports was found |
| `fault_count_run` | input | 5 | - | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `fault_count_ss` | input | 6 | - | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |
| `fault_reg` | input | 5 | - | M576, M577, M578, M579, M580, M581, M582, M583, M584, M585, M586, M587, M588, M589, M590, M591, M592, M593, M594, M595, M596, M597, M598, M599, M600, M601, M602, M603, M604, M605, M606, M607, M608, M609, M610, M611, M612, M613, M614 | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- two values together on at most 2 counted clocks: `cp_state == 1 && wd_expired == 1` (1 clock, shadow_r2 clock 64664); `cycles_per_step == 17 && fault_reg_read_done == 1` (1 clock, shadow_r2 clock 173187); `cycles_per_step == 3 && en_switch_rise == 1` (1 clock, shadow_r2 clock 125287); `cycles_per_step == 6 && rd_byte_done == 1` (1 clock, shadow_r2 clock 6832); `cycles_per_step == 6 && rd_first == 1` (1 clock, shadow_r2 clock 6806); `cycles_per_step == 64 && en_switch_rise == 1` (1 clock, shadow_r2 clock 136786); `fault_reg_read_done == 1 && disable_armed == 1` (1 clock, shadow clock 125315); `fault_reg_read_done == 1 && rd_first == 1` (1 clock, shadow_r2 clock 173187); `fault_reg_read_done == 1 && threshold_reject == 0` (1 clock, shadow_r2 clock 66827); `max_on_limit == 12 && clean_all == 1` (1 clock, shadow clock 129077); `max_on_limit == 12 && fault_reg_read_done == 1` (1 clock, shadow clock 125315); `max_on_limit == 13 && en_switch_rise == 1` (1 clock, testbench_s2 clock 255389); `max_on_limit == 16 && en_switch_rise == 1` (1 clock, shadow_r2 clock 131183); `max_on_limit == 60 && integrity_OK == 1` (1 clock, testbench clock 913804); `max_strikes == 1 && txn_abort == 1` (1 clock, testbench_s2 clock 22091); `max_strikes == 2 && integrity_OK == 1` (1 clock, testbench clock 913804); `sup_state == 2 && wd_expired == 1` (1 clock, shadow_r2 clock 89893); `trip_run == 1 && integrity_OK == 1` (1 clock, testbench_s2 clock 285785); `trip_run == 1 && txn_abort == 1` (1 clock, testbench_s2 clock 280935); `trip_run == 13 && en_switch_rise == 1` (1 clock, testbench_s2 clock 255389); `trip_run == 13 && fault_reg_read_done == 1` (1 clock, testbench_s2 clock 245674); `trip_run == 5 && txn_abort == 1` (1 clock, testbench clock 189134); `trip_ss == 2 && en_switch_rise == 1` (1 clock, shadow_r2 clock 136786); `trip_ss == 20 && integrity_OK == 1` (1 clock, testbench clock 913804); `trip_ss == 32 && clean_all == 1` (1 clock, shadow clock 129077); `trip_ss == 32 && fault_reg_read_done == 1` (1 clock, shadow clock 125315); `trip_ss == 4 && integrity_OK == 1` (1 clock, testbench_s2 clock 285785); `trip_ss == 4 && txn_abort == 1` (1 clock, testbench_s2 clock 280935); `txn_abort == 1 && hiccup_all == 1` (1 clock, shadow_r2 clock 152158); `txn_abort == 1 && wd_expired == 1` (1 clock, testbench clock 772495); `unlock_armed == 1 && wd_expired == 1` (1 clock, shadow_r2 clock 64664); `wd_expired == 1 && threshold_reject == 0` (1 clock, shadow_r2 clock 64664); `latch_state == 1 && wd_expired == 1` (2 clocks, shadow clock 13512, shadow_r2 clock 64664); `max_on_limit == 60 && fault_reg_read_done == 1` (2 clocks, testbench clock 904353, testbench clock 921403); `max_on_limit == 60 && wr_en == 1` (2 clocks, testbench clock 913354, testbench clock 913754); `max_strikes == 1 && fault_reg_read_done == 1` (2 clocks, testbench_s2 clock 58042, testbench_s2 clock 100448); `max_strikes == 2 && fault_reg_read_done == 1` (2 clocks, testbench clock 904353, testbench clock 921403); `max_strikes == 2 && wr_en == 1` (2 clocks, testbench clock 913354, testbench clock 913754); `pgood == 1 && wd_expired == 1` (2 clocks, shadow clock 13512, shadow_r2 clock 89893); `rd_first == 1 && clean_all == 1` (2 clocks, shadow clock 117765, shadow clock 117832)

- two values together in only one kind of trace: `cycles_per_step == 1 && en_switch_rise == 1` (3 clocks, only in shadow); `cycles_per_step == 64 && integrity_OK == 1` (3 clocks, only in shadow); `en_switch == 1 && wd_expired == 1` (3 clocks, only in shadow); `fault_reg_read_done == 1 && wr_en == 1` (3 clocks, only in shadow); `integrity_OK == 1 && wd_expired == 1` (3 clocks, only in testbench); `max_on_limit == 65 && fault_reg_read_done == 1` (3 clocks, only in shadow); `rd_byte_done == 1 && clean_all == 1` (3 clocks, only in shadow); `scratch_pending == 1 && wd_expired == 1` (3 clocks, only in testbench); `trip_ss == 20 && fault_reg_read_done == 1` (3 clocks, only in testbench); `wd_expired == 1 && off_ok == 0` (3 clocks, only in shadow); `cycles_per_step == 17 && en_switch_rise == 1` (4 clocks, only in shadow); `cycles_per_step == 64 && txn_abort == 1` (4 clocks, only in shadow); `fault_reg_read_done == 1 && scratch_pending == 1` (4 clocks, only in shadow); `fault_reg_read_done == 1 && unlock_armed == 1` (4 clocks, only in shadow); `spi_enable == 0 && en_switch_rise == 1` (4 clocks, only in testbench); `trip_run == 5 && fault_reg_read_done == 1` (4 clocks, only in testbench); `write_rejected == 1 && wd_expired == 1` (4 clocks, only in shadow); `cycles_per_step == 3 && txn_abort == 1` (5 clocks, only in shadow); `en_switch_rise == 1 && wd_restored == 1` (5 clocks, only in shadow); `max_on_limit == 12 && en_switch_rise == 1` (5 clocks, only in shadow); `trip_run == 9 && fault_reg_read_done == 1` (5 clocks, only in testbench); `fault_reg_read_done == 1 && hiccup_any == 1` (6 clocks, only in shadow); `max_on_limit == 16 && txn_abort == 1` (6 clocks, only in shadow); `trip_ss == 2 && rd_byte_done == 1` (6 clocks, only in shadow); `trip_ss == 2 && rd_first == 1` (6 clocks, only in shadow); `cycles_per_step == 3 && integrity_OK == 1` (7 clocks, only in shadow); `max_on_limit == 13 && fault_reg_read_done == 1` (7 clocks, only in testbench); `max_on_limit == 13 && txn_abort == 1` (7 clocks, only in testbench); `max_on_limit == 65 && en_switch_rise == 1` (7 clocks, only in shadow); `max_strikes == 1 && integrity_OK == 1` (7 clocks, only in testbench); `rd_first == 1 && hiccup_all == 1` (7 clocks, only in shadow); `trip_run == 13 && integrity_OK == 1` (7 clocks, only in testbench); `trip_run == 9 && integrity_OK == 1` (7 clocks, only in testbench); `write_rejected == 0 && wd_expired == 1` (7 clocks, only in testbench); `max_on_limit == 16 && integrity_OK == 1` (8 clocks, only in shadow); `max_on_limit == 60 && rd_first == 1` (8 clocks, only in testbench); `max_strikes == 2 && rd_first == 1` (8 clocks, only in testbench); `rd_byte_done == 1 && hiccup_all == 1` (8 clocks, only in shadow); `trip_run == 1 && rd_first == 1` (8 clocks, only in testbench); `trip_run == 13 && rd_first == 1` (8 clocks, only in testbench)

- input combinations never reached: `txn_abort == 1 && en_switch_rise == 1`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: le `fault_count_run <= max_on_limit` (1327883; broken at shadow clock 45881); le `fault_count_run <= trip_ss` (1327883; broken at shadow clock 160); le `fault_count_ss <= max_on_limit` (1327883; broken at shadow clock 45801); le `fault_reg <= max_on_limit` (1327883; broken at shadow clock 45801); le `fault_reg <= trip_ss` (1327883; broken at shadow clock 29); le `strike_level <= cycles_per_step` (1327883; broken at shadow_r2 clock 162427); le `strike_level <= trip_ss` (1327883; broken at shadow clock 157795); le `temp_clean_0 <= temp_hiccup_full` (1327883; broken at shadow clock 10651); le `temp_clean_1 <= temp_hiccup_full` (1327883; broken at shadow clock 63); le `temp_clean_2 <= max_on_limit` (1327883; broken at shadow clock 8726); le `temp_clean_2 <= temp_clean_0` (1327883; broken at shadow clock 7669); le `temp_clean_2 <= temp_clean_1` (1327883; broken at shadow clock 8881); le `temp_clean_2 <= temp_hiccup_0` (1327883; broken at shadow clock 12119); le `temp_clean_2 <= temp_hiccup_1` (1327883; broken at shadow clock 8023); le `temp_clean_2 <= temp_hiccup_full` (1327883; broken at shadow clock 15612); le `temp_clean_2 <= temp_max_on` (1327883; broken at shadow clock 3263); le `temp_cyc_step <= temp_hiccup_0` (1327883; broken at shadow clock 132); le `temp_cyc_step <= temp_hiccup_1` (1327883; broken at shadow clock 132); le `temp_cyc_step <= temp_hiccup_full` (1327883; broken at shadow clock 132); le `temp_hiccup_2 <= temp_hiccup_0` (1327883; broken at shadow clock 1751); le `trip_ss <= max_on_limit` (1327883; broken at shadow clock 45801); neq `max_strikes != strike_level` (1327883; broken at shadow clock 188); neq `trip_run != fault_count_ss` (1327883; broken at shadow clock 101); neq `trip_ss != fault_count_ss` (1327883; broken at shadow clock 604); onehot_group `$onehot0({clean_all, disable_armed, en_pending, fault_reg_read_done, scratch_pending})` (1327883; broken at shadow clock 2190); onehot_group `$onehot0({clean_all, disable_armed, en_pending_val, fault_reg_read_done, scratch_pending})` (1327883; broken at shadow clock 2190); onehot_group `$onehot0({clean_all, disable_armed, wd_restored})` (1327883; broken at shadow_r2 clock 89964); onehot_group `$onehot0({clean_any, disable_armed, en_pending, fault_reg_read_done, scratch_pending})` (1327883; broken at shadow clock 107); onehot_group `$onehot0({clean_any, disable_armed, en_pending_val, fault_reg_read_done, scratch_pending})` (1327883; broken at shadow clock 107); onehot_group `$onehot0({clean_any, disable_armed, wd_restored})` (1327883; broken at shadow clock 5218)

- holds only on the shadow traces: constant `max_strikes is always 3` (415655; broken at testbench clock 896755); le `sup_state <= trip_run` (415655; broken at testbench_s2 clock 280386); onehot_group `$onehot0({clean_all, disable_armed, hiccup_all})` (415655; broken at testbench clock 138009); onehot_group `$onehot0({clean_all, fault_reg_read_done, hiccup_all})` (415655; broken at testbench clock 138009); onehot_group `$onehot0({clean_all, hiccup_all, unlock_armed})` (415655; broken at testbench clock 118951); next `off_ok |=> !hiccup_all` (112038; broken at testbench clock 118951); implies `hiccup_any -> off_change` (81059; broken at testbench clock 118951); implies `hiccup_any -> threshold_reject` (81059; broken at testbench clock 118951); next `hiccup_any |=> threshold_reject` (81035; broken at testbench clock 118951); implies `clean_any -> off_change` (79364; broken at testbench clock 138009); implies `clean_any -> threshold_reject` (79364; broken at testbench clock 138009); next `clean_any |=> threshold_reject` (79338; broken at testbench clock 138009); next `!write_rejected |=> !clean_all` (54902; broken at testbench clock 138009); next `!write_rejected |=> !hiccup_all` (54902; broken at testbench clock 136409); next `!write_rejected |=> !wd_restored` (54902; broken at testbench clock 669617); implies `scratch_pending -> spi_enable` (50457; broken at testbench clock 669567); next `unlock_armed |=> !clean_all` (35957; broken at testbench clock 138009); next `unlock_armed |=> !hiccup_all` (35957; broken at testbench clock 118951); implies `wd_restored -> write_rejected` (9218; broken at testbench clock 669617); sticky `wd_restored stays true until reset` (9218; broken at testbench clock 738612); next `wd_restored |=> spi_enable` (9214; broken at testbench clock 738612); next `wd_restored |=> write_rejected` (9214; broken at testbench clock 669618); implies `!spi_enable -> write_rejected` (1268; broken at testbench clock 652965); next `!spi_enable |=> !fault_reg_read_done` (1268; broken at testbench clock 551784); next `!spi_enable |=> !scratch_pending` (1268; broken at testbench clock 669567); next `!spi_enable |=> write_rejected` (1268; broken at testbench clock 652966); implies `hiccup_all -> write_rejected` (802; broken at testbench clock 136409); mutex `never hiccup_all and off_ok together` (802; broken at testbench clock 118951); next `hiccup_all |=> !clean_all` (802; broken at testbench clock 138009); next `hiccup_all |=> !off_ok` (802; broken at testbench clock 118952)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | changes_only_when | `off_change changes only on the clock after spi_enable` | 2258 (restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | 2 times | E31, E33 | `$past(rst_n) && !spi_enable |=> $stable(((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))))` |
| N2 | changes_only_when | `clean_any changes only on the clock after spi_enable` | 1046 (restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | 2 times | E31, E33 | `$past(rst_n) && !spi_enable |=> $stable((|(dut_temp_dirty[10:8])))` |
| N3 | changes_only_when | `off_ok changes only on the clock after spi_enable` | 609 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | 3 times | E32, E34, E37 | `$past(rst_n) && !spi_enable |=> $stable(((sup_state == 2'd0)))` |
| N4 | changes_with | `write_rejected changes only on a clock where spi_enable` | 194 | 1 time | E29 | `($past(rst_n) && $changed(dut_write_rejected)) |-> spi_enable` |
| N5 | changes_with | `scratch_temp changes only on a clock where scratch_pending` | 578 | 2 times | E16, E21 | not expressible: the checker has no scratch_temp |
| N6 | changes_with | `scratch_r changes only on a clock where spi_enable` | 207 | 2 times | E8, E36 | `($past(rst_n) && $changed(dut_scratch_r)) |-> spi_enable` |
| N7 | changes_with | `temp_max_strk changes only on a clock where spi_enable` | 872 | 3 times | E5, E30, E38 | not expressible: the checker has no temp_max_strk |
| N8 | changes_with | `off_ok changes only on a clock where spi_enable` | 609 (restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | 3 times | E32, E34, E37 | `($past(rst_n) && $changed(((sup_state == 2'd0)))) |-> spi_enable` |
| N9 | sticky | `(trip_run == 6'd16) stays true until reset` | 246027 (rises 11) | 1 time | E43 | `$past(rst_n) && (trip_run == 6'd16) |=> (trip_run == 6'd16)` |
| N10 | sticky | `wd_restored stays true until reset` | 88097 (rises 10) | 1 time | E3 | `$past(rst_n) && dut_wd_restored |=> dut_wd_restored` |
| N11 | sticky | `(trip_ss == 6'd32) stays true until reset` | 22426 (rises 6) | 1 time | E18 | `$past(rst_n) && (trip_ss == 6'd32) |=> (trip_ss == 6'd32)` |
| N12 | holds_until | `!off_ok, once true, ends only on the clock after spi_enable` | 648124 (ends 303; restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | 1 time | E32 | `$past(rst_n) && !((sup_state == 2'd0)) && !spi_enable |=> !((sup_state == 2'd0))` |
| N13 | holds_until | `off_change, once true, ends only on the clock after spi_enable` | 188582 (ends 1099; restated: off_change as ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) (off_change defined by its RTL expression, confirmed on every trace)) | 1 time | E33 | `$past(rst_n) && ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target))))) && !spi_enable |=> ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))))` |
| N14 | holds_until | `unlock_armed, once true, ends only on the clock after spi_enable` | 99985 (ends 549) | 1 time | E6 | `$past(rst_n) && dut_unlock_armed && !spi_enable |=> dut_unlock_armed` |
| N15 | holds_until | `clean_any, once true, ends only on the clock after spi_enable` | 86932 (ends 510; restated: clean_any as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression, confirmed on every trace)) | 1 time | E33 | `$past(rst_n) && (|(dut_temp_dirty[10:8])) && !spi_enable |=> (|(dut_temp_dirty[10:8]))` |
| N16 | holds_until | `!threshold_reject, once true, ends only on the clock after spi_enable` | 67176 (ends 384; restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | 1 time | E6 | `$past(rst_n) && !((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) && !spi_enable |=> !((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8])))))` |
| N17 | holds_until | `off_ok, once true, ends only on the clock after spi_enable` | 1095414 (ends 306; restated: off_ok as ((sup_state == 2'd0)) (off_ok defined on the value combinations the traces reached)) | 2 times | E34, E37 | `$past(rst_n) && ((sup_state == 2'd0)) && !spi_enable |=> ((sup_state == 2'd0))` |
| N18 | holds_until | `scratch_pending, once true, ends only on the clock after spi_enable` | 63621 (ends 351) | 2 times | E2, E4 | `$past(rst_n) && dut_scratch_pending && !spi_enable |=> dut_scratch_pending` |
| N19 | min_gap | `disable_armed stays low at least 4 clocks between pulses` | 237 (gaps 237) | 2 times | E20, E40 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $rose(dut_disable_armed)) |-> (!$past(dut_disable_armed, 2) && !$past(dut_disable_armed, 3) && !$past(dut_disable_armed, 4))` |
| N20 | min_gap | `threshold_reject stays low at least 2 clocks between pulses` | 384 (gaps 384; restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | 3 times | E9, E10, E17 | `($past(rst_n) && $past(rst_n, 2) && $rose(((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))))) |-> (!$past(((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))), 2))` |
| N21 | mutex | `never hiccup_all and txn_abort together` | 1054 (restated: hiccup_all as (&(dut_temp_dirty[6:4])) (hiccup_all defined by its RTL expression, confirmed on every trace)) | 1 time | E35 | `!((&(dut_temp_dirty[6:4])) && txn_abort)` |
| N22 | mutex | `never fault_reg_read_done and rd_first together` | 104 | 1 time | E39 | `!(fault_reg_read_done && rd_first)` |
| N23 | mutex | `never disable_armed and fault_reg_read_done together` | 104 | 1 time | E14 | `!(dut_disable_armed && fault_reg_read_done)` |
| N24 | mutex | `never clean_all and rd_first together` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | 2 times | E12, E13 | `!((&(dut_temp_dirty[10:8])) && rd_first)` |
| N25 | mutex | `never clean_all and txn_abort together` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | 2 times | E15, E25 | `!((&(dut_temp_dirty[10:8])) && txn_abort)` |
| N26 | mutex | `never clean_all and rd_byte_done together` | 718 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | 3 times | E11, E19, E24 | `!((&(dut_temp_dirty[10:8])) && rd_byte_done)` |
| N27 | next | `wd_restored |=> spi_enable` | 88088 | 1 time | E3 | `$past(rst_n) && dut_wd_restored |=> spi_enable` |
| N28 | next | `(trip_run == 6'd13) |=> (trip_ss == 6'd1)` | 68506 | 1 time | E46 | `$past(rst_n) && (trip_run == 6'd13) |=> (trip_ss == 6'd1)` |
| N29 | next | `!threshold_reject |=> !fault_reg_read_done` | 67172 (restated: threshold_reject as ((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) (threshold_reject defined by its RTL expression, confirmed on every trace)) | 1 time | E22 | `$past(rst_n) && !((((!(dut_unlock_armed) || ((((dut_temp_dirty[7] && (dut_temp_cyc_step != 8'(cycles_per_step))) || (|(dut_temp_dirty[6:4]) && (dut_temp_hiccup_full != 24'(hiccup_base)))) || (|(dut_temp_dirty[10:8]) && (dut_temp_clean_full != 24'(clean_run_target)))) && !((sup_state == pmic_types_pkg::S_OFF)))) || (|(dut_temp_dirty[6:4]) && !(&(dut_temp_dirty[6:4])))) || (|(dut_temp_dirty[10:8]) && !(&(dut_temp_dirty[10:8]))))) |=> !fault_reg_read_done` |
| N30 | next | `disable_armed |=> !fault_reg_read_done` | 24366 | 1 time | E14 | `$past(rst_n) && dut_disable_armed |=> !fault_reg_read_done` |
| N31 | next | `fault_reg_read_done |=> !disable_armed` | 104 | 1 time | E14 | `$past(rst_n) && fault_reg_read_done |=> !dut_disable_armed` |
| N32 | next | `(max_on_limit >= ADDR_MAX_ON - 1) |=> (max_strikes == 2'd3)` | 1370499 | 2 times | E6, E41 | not expressible: the checker has no ADDR_MAX_ON |
| N33 | next | `(max_on_limit >= ADDR_MAX_ON - 2) |=> (max_strikes == 2'd3)` | 1370499 | 2 times | E6, E41 | not expressible: the checker has no ADDR_MAX_ON |
| N34 | next | `(max_on_limit == 7'd83) |=> (max_strikes == 2'd3)` | 1370499 | 2 times | E6, E41 | `$past(rst_n) && (max_on_limit == 7'd83) |=> (max_strikes == 2'd3)` |
| N35 | next | `(trip_ss == 6'd28) |=> (max_strikes == 2'd3)` | 1361457 | 2 times | E6, E41 | `$past(rst_n) && (trip_ss == 6'd28) |=> (max_strikes == 2'd3)` |
| N36 | next | `(trip_run == 6'd12) |=> (max_strikes == 2'd3)` | 1203156 | 2 times | E6, E41 | `$past(rst_n) && (trip_run == 6'd12) |=> (max_strikes == 2'd3)` |
| N37 | next | `rd_first |=> !clean_all` | 4018 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | 2 times | E12, E13 | `$past(rst_n) && rd_first |=> !(&(dut_temp_dirty[10:8]))` |
| N38 | next | `rd_byte_done |=> !clean_all` | 5634 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | 3 times | E11, E19, E24 | `$past(rst_n) && rd_byte_done |=> !(&(dut_temp_dirty[10:8]))` |
| N39 | implies | `(max_on_limit == 7'd13) -> !en_switch_rise` | 308207 | 1 time | E45 | `(max_on_limit == 7'd13) |-> !en_switch_rise` |
| N40 | implies | `(max_strikes == 2'd1) -> !txn_abort` | 111033 | 1 time | E42 | `(max_strikes == 2'd1) |-> !txn_abort` |
| N41 | implies | `(trip_run == 6'd5) -> !txn_abort` | 96505 | 1 time | E1 | `(trip_run == 6'd5) |-> !txn_abort` |
| N42 | implies | `(trip_run == 6'd13) -> !en_switch_rise` | 68506 | 1 time | E45 | `(trip_run == 6'd13) |-> !en_switch_rise` |
| N43 | implies | `(trip_run == 6'd13) -> !fault_reg_read_done` | 68506 | 1 time | E44 | `(trip_run == 6'd13) |-> !fault_reg_read_done` |
| N44 | implies | `(trip_ss == 6'd20) -> !integrity_OK` | 48076 | 1 time | E7 | `(trip_ss == 6'd20) |-> !integrity_OK` |
| N45 | implies | `(trip_run == 6'd1) -> !integrity_OK` | 36313 | 1 time | E48 | `(trip_run == 6'd1) |-> !integrity_OK` |
| N46 | implies | `(trip_run == 6'd1) -> !txn_abort` | 36313 | 1 time | E47 | `(trip_run == 6'd1) |-> !txn_abort` |
| N47 | implies | `(trip_ss == 6'd4) -> !integrity_OK` | 36313 | 1 time | E48 | `(trip_ss == 6'd4) |-> !integrity_OK` |
| N48 | implies | `(trip_ss == 6'd4) -> !txn_abort` | 36313 | 1 time | E47 | `(trip_ss == 6'd4) |-> !txn_abort` |
| N49 | implies | `(max_strikes == 2'd2) -> !integrity_OK` | 32563 | 1 time | E7 | `(max_strikes == 2'd2) |-> !integrity_OK` |
| N50 | implies | `(max_on_limit == 7'd60) -> !integrity_OK` | 32563 | 1 time | E7 | `(max_on_limit == 7'd60) |-> !integrity_OK` |
| N51 | implies | `(trip_ss == 6'd32) -> !fault_reg_read_done` | 22426 | 1 time | E14 | `(trip_ss == 6'd32) |-> !fault_reg_read_done` |
| N52 | implies | `(trip_ss == 6'd32) -> !clean_all` | 22426 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | 1 time | E15 | `(trip_ss == 6'd32) |-> !(&(dut_temp_dirty[10:8]))` |
| N53 | implies | `(cycles_per_step == 7'd17) -> !fault_reg_read_done` | 10898 | 1 time | E39 | `(cycles_per_step == 7'd17) |-> !fault_reg_read_done` |
| N54 | implies | `(max_on_limit == 7'd12) -> !fault_reg_read_done` | 8671 | 1 time | E14 | `(max_on_limit == 7'd12) |-> !fault_reg_read_done` |
| N55 | implies | `(max_on_limit == 7'd12) -> !clean_all` | 8671 (restated: clean_all as (&(dut_temp_dirty[10:8])) (clean_all defined by its RTL expression, confirmed on every trace)) | 1 time | E15 | `(max_on_limit == 7'd12) |-> !(&(dut_temp_dirty[10:8]))` |
| N56 | implies | `(cycles_per_step == 7'd3) -> !en_switch_rise` | 3010 | 1 time | E23 | `(cycles_per_step == 7'd3) |-> !en_switch_rise` |
| N57 | implies | `(max_on_limit == 7'd16) -> !en_switch_rise` | 2907 | 1 time | E26 | `(max_on_limit == 7'd16) |-> !en_switch_rise` |
| N58 | implies | `(cycles_per_step == 7'd64) -> !en_switch_rise` | 1364 | 1 time | E28 | `(cycles_per_step == 7'd64) |-> !en_switch_rise` |
| N59 | implies | `(cycles_per_step == 7'd64) -> !disable_armed` | 1364 | 1 time | E27 | `(cycles_per_step == 7'd64) |-> !dut_disable_armed` |
| N60 | implies | `txn_abort -> (max_strikes == 2'd3)` | 1054 | 1 time | E42 | `txn_abort |-> (max_strikes == 2'd3)` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 189134 (VCD time 3782600011), 79928 clocks into its run of counted clocks after a reset; breaks N41.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             52  52  52  52  52  52  52  52  52  52  52  52  52  52  52  52  52
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           175 175 175 175 175 175 175 175 175 175 175 175 175 175 175 175 175
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E2** - trace `testbench`, clock 669617 (VCD time 13392110026), 18291 clocks into its run of counted clocks after a reset; breaks N18.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr              4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata            90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E3** - trace `testbench`, clock 738612 (VCD time 14771990028), 19093 clocks into its run of counted clocks after a reset; breaks N10, N27.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             67  67  67  67  67  67  67  67  67  67  67  67  67  67  67  67  67
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E4** - trace `testbench`, clock 772496 (VCD time 15449660029), 18291 clocks into its run of counted clocks after a reset; breaks N18.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr              4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata            90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E5** - trace `testbench`, clock 896305 (VCD time 17925800033), 21087 clocks into its run of counted clocks after a reset; breaks N7.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             82  82  82  82  82  82  82  82  83  83  83  83  83  83  83  83  83
wr_en             0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
wdata            20  20  20  20  20  20  20   2   2   2   2   2   2   2   2   2   2
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E6** - trace `testbench`, clock 896755 (VCD time 17934800033), 21537 clocks into its run of counted clocks after a reset; breaks N14, N16, N32, N33, N34, N35, N36.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             84  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata            60  60  60  60  60  60  60  60  60  60  60  60  60  60  60  60  60
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E7** - trace `testbench`, clock 913804 (VCD time 18275780033), 38586 clocks into its run of counted clocks after a reset; breaks N44, N49, N50.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             67  67  67  67  67  67  67  67  67  67  67  67  67  67  67  67  67
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E8** - trace `shadow`, clock 13487 (VCD time 134880000), 3085 clocks into its run of counted clocks after a reset; breaks N6.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             64  64  64  64  64  64  64  64  64  64  64  64  64  64  64  64  64
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   1   1   0   0   0
wdata            15  15  15  15  15  15  15  15  15  15  15  15  15  15  15  15  15
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood             1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0
latch_state       1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
otp_state         1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level      3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0   0
duty_count        1   1   1   1   1   1   1   1   1   1 243 243 243 243 243 243 243
prev_period     228 228 228 228 228 228 228 228 228 228 228 228 228 228 228 228 228
fault_count_run   2   2   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
fault_count_ss    2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
```

**E9** - trace `shadow`, clock 54916 (VCD time 549170000), 6833 clocks into its run of counted clocks after a reset; breaks N20.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79
wr_en             0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
wdata           167 167 167 167 167 167 167 167 167 167 167 167 167 167 167 167 167
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
otp_state         0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
duty_count       27  27  27  27  27  93  93  93  93  93  93  93  93  93  93  93  11
prev_period     255 255 255 255 255 255 255 255 255 255 255   0   0   0   0   0   0
fault_count_run   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3  31  31
fault_count_ss    3   3   3   3   3   3   3   3   3   3   2   2   2   2   2   2   2
```

**E10** - trace `shadow`, clock 78157 (VCD time 781580000), 1342 clocks into its run of counted clocks after a reset; breaks N20.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79
wr_en             0   0   0   0   0   0   1   1   0   0   0   0   0   0   0   0   0
wdata             1   1   1   1   1   1 167 127 127 127 127 127 127 127 127 127 127
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   1   0   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0
strike_level      2   2   2   3   3   3   3   3   3   3   3   3   3   3   3   0   0
duty_count      188 188 188 188 188 107 107 107 107 107 107 107 107 107 107  51 152
prev_period     122 122 122 122 122   0   0 196 196  45  45  45  45  45  45  45  45
fault_count_run  14  14  14  14  14  14  14  14  14  14  14  14  14  14  14  12  12
fault_count_ss   63  63  63  63  38  38  27  27  27   9   9   9   9   9   9   9   9
```

**E11** - trace `shadow`, clock 117731 (VCD time 1177320000), 721 clocks into its run of counted clocks after a reset; breaks N26, N38.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             83  83  83  83  83  83  83  83  83  83  83  83  83  83  83  83  79
wr_en             0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
wdata             0   0   0   0   0   0   0   0   0   0   0   0   0   0  33  33  33
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count       51  51  51  51  51  51  51 133 133 133 133  76  76  76  76  76  76
prev_period      33  33  33  33  33  33 179 233 233   6 255 255 255 255 255 255 255
fault_count_run   0   0   0   4   4   4   4   4   4   4   4   4   4   4   4   4   4
fault_count_ss   62  62   1   1   1   1   1   1   1   1   1   1  21  21  21  21  21
```

**E12** - trace `shadow`, clock 117765 (VCD time 1177660000), 755 clocks into its run of counted clocks after a reset; breaks N24, N37.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           167 167 167 167 167  12  12  12 254 254 254 166 166 167 166 166 166
rd_first          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             1   1   1   1   1   0   0   0   0   0   0   0   1   1   1   1   1
latch_state       0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level      0   0   0   0   0   0   0   2   2   2   2   2   1   1   1   1   1
duty_count      254 254 254 254 254 254 254 254 254 254 254 254 168   0 103 103 103
prev_period     254 254 254 254 254 254 145 145 145 145 145 145 145 145 145 145 145
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    2   2   2   2   2   2   2   2   2   2   2   2   2   2   2  18  18
```

**E13** - trace `shadow`, clock 117832 (VCD time 1178330000), 822 clocks into its run of counted clocks after a reset; breaks N24, N37.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr            115 115  64  64  64  64  64  64  64  64  64  64  64  64  64  64  64
wr_en             0   0   0   0   0   0   0   0   0   1   0   0   1   0   1   0   0
wdata            65  65  65  65  65  65  65  65  65  65  65  65  65  65  65  65  65
rd_first          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         1   1   1   1   0   0   0   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   0   0   0   0   0   0   0   0   0   1   1   0   0   0
otp_state         0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period     101 101 101 101 101 101 101 101 101 197 197 197 197 197 197 197 197
fault_count_run  22  22  22  22  22  22  22  22  22  22  22  22  29  25  25  25  25
fault_count_ss   62  62  62  62  62  62  62  62  62  62  62  20  20  20  20  20  20
```

**E14** - trace `shadow`, clock 125315 (VCD time 1253160000), 5291 clocks into its run of counted clocks after a reset; breaks N23, N30, N31, N51, N54.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             64  64  64  32  32  32  32  32  32  32  32  32  32  32  32  32  32
wr_en             0   0   0   1   0   1   0   0   0   0   0   1   0   0   0   0   0
wdata           209 209 209 209 209 209 209 209 209 209 209 209 209 167 167 167 167
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   1   1   1   0   0   0   0   1   1   1   1   1
en_switch         0   0   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
uvlo_state        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
strike_level      0   3   3   3   3   3   3   2   2   2   2   2   2   2   2   2   2
duty_count       79  79  79  79  79  79  79 191 191 255 255 255 255 255 255 255 255
prev_period     254 254 254 254 254 254 254 254 254 254 254 254 254 254 254 254 254
fault_count_run  31  31  31  31  31  31  31  30  30  30  30  30  30  30  30  30   0
fault_count_ss   37  37  37  37  25  25  25  25  35  35  35  35  35  35  35  35  35
```

**E15** - trace `shadow`, clock 129077 (VCD time 1290780000), 9053 clocks into its run of counted clocks after a reset; breaks N25, N52, N55.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90
wr_en             0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
wdata           208   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
rd_first          0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             1   1   1   1   0   0   0   0   0   0   0   0   0   1   1   1   1
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch         0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      1   1   1   1   1   1   1   1   1   3   3   3   3   3   3   3   3
duty_count      254 254 254 254 254 254 254 254 254 254 254 119 119 119 119 119 119
prev_period     249 249 249 249 249 249 249 249 249 249 249  99   1   1   1   1   1
fault_count_run  24  24  24  24  24  24  24  24  24  24  24  24  24  24  24  24  24
fault_count_ss    0   0   0   0   0   0   0   0  57  57  57  57  57  57  57  57  57
```

**E16** - trace `shadow`, clock 134729 (VCD time 1347300000), 683 clocks into its run of counted clocks after a reset; breaks N5.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             87  87  87  87  87  87  87   3   3   3 111 111 111 111 111 111 111
wr_en             0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
wdata           209 209 209 209 209 209 209 209 209 209 167 167 167 167 167 167 167
rd_first          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level      1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
duty_count      193 193 193 193  95  95  95  95 125 125 125 125 125 125 125 125 125
prev_period     143 143 143 143 143 143 143 143 143 143 143  32 254 254 216 216 216
fault_count_run  24  24  24  24  24  24  24  20  20  20   5   5   5   5   5   5   5
fault_count_ss   27  27  27  63  63  63  63  63  63  63  47  47  47  47  47  52  52
```

**E17** - trace `shadow`, clock 143883 (VCD time 1438840000), 3855 clocks into its run of counted clocks after a reset; breaks N20.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79
wr_en             0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
wdata             1   1   1   1   1   1 167 221 221 221 209 209 209 209 209 209 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   1   1   1   1   1   1   1   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
otp_state         0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      1   1   0   0   0   0   0   2   2   2   2   2   2   2   1   1   1
duty_count      182 182 182 182 182 182 182 182 182 182 182 183 183 183 183 183 183
prev_period     254 254 254 254 254 254 254 254 254 254 254 254 254 254 254 254 254
fault_count_run  21  21  31  31  31  31   4   4   4   4   4   4   4   4   4   4   4
fault_count_ss   46  46  46  46  46  46  46  46  46  46  46   0   0   0   0   0   0
```

**E18** - trace `shadow`, clock 157779 (VCD time 1577800000), 17751 clocks into its run of counted clocks after a reset; breaks N11.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             59  59  59  59  59  59  59  59  59  59  59  59  59 116 116 116 102
wr_en             1   0   0   1   0   0   1   0   0   0   0   1   1   0   1   0   0
wdata           209 209 209 209 209 209 209 167 167 167 167 167 167 167 167 167 167
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        1   1   1   1   1   1   1   1   1   1   0   0   0   0   1   1   0
strike_level      0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1
duty_count       80  80   1   1   1   1   1   1   1   1   1   1   1   1   1   1 163
prev_period      67  67 223 223 223 223   8   8   8   8   1   1   1   1   1   1   1
fault_count_run   5  10  10  10  29   1   1   1   1   1   1   1   1   1   1  13  13
fault_count_ss    7   7   7  32  32  32  32  32  32  16  16  25  25  25  25  25  25
```

**E19** - trace `shadow_r2`, clock 60300 (VCD time 603010000), 7667 clocks into its run of counted clocks after a reset; breaks N26, N38.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             45  45  45  45  45 127 127 127 127 127 127 127 127 127 127 127 127
wr_en             0   0   0   0   1   1   0   0   0   0   0   0   0   0   0   0   0
wdata           209 209 209 209 209 209 209 209 209 209  28  28  28  28  28  28   1
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
latch_state       0   0   0   0   1   1   1   1   1   1   1   0   0   0   0   0   0
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
otp_state         1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0 166   1   1   1   1   1   1   1   1   1
prev_period     105 105 105 105 105 105 105 105 105 105  36  36 249 249   1   1   0
fault_count_run  25  25  25  25  25  25  25  25  25  25  28  28  28  30  30  30  30
fault_count_ss    8   8   8   8   8   8   8   8   8   8   8   8   8   8   8  54  54
```

**E20** - trace `shadow_r2`, clock 61383 (VCD time 613840000), 8750 clocks into its run of counted clocks after a reset; breaks N19.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             64  64  64  64  64  64  64  64  64  64  90  90  90  90  90  90  90
wr_en             1   0   0   0   0   0   0   1   0   0   0   0   0   1   0   0   0
wdata           209 209 209 209 209 209 209 209 167 167 167 167 167 167 167 167 167
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0
en_switch         1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
strike_level      1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
duty_count      168 168 168 168 116 116 116 116 116 116 116 116 116 116 116 116 116
prev_period     254 254 254 254   2   2   2   2   2   2 168 168 254 254 254 254 254
fault_count_run   4   4   4   4  25  22  22   0   0   0   0   0   0   0   0  25  25
fault_count_ss   13  13  13  13  13  13  13  13  13  13  13   3   3   3   3   3   3
```

**E21** - trace `shadow_r2`, clock 62453 (VCD time 624540000), 9820 clocks into its run of counted clocks after a reset; breaks N5.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             77  77   3   3   3   3   3   3   3   3   3   3   3   3  96  96  96
wr_en             0   0   0   0   0   0   0   1   1   0   0   0   0   0   0   1   0
wdata           209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood             1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0
en_switch         1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level      0   0   0   2   2   2   2   2   2   2   2   2   2   2   2   2   2
duty_count      247 247 247 247 247 247 247 247 247 247 247 247 247 247 247 247 247
prev_period     246 246 246 246 246 246 246 246 246 246 246   4   4   4   4   4   4
fault_count_run   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
fault_count_ss   62  62  62  62  62  62  62  62  62  62  62  62  62  62  62  62  62
```

**E22** - trace `shadow_r2`, clock 66827 (VCD time 668280000), 2814 clocks into its run of counted clocks after a reset; breaks N29.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32
wr_en             1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           255 255 255 255 255 255 128 128 254  28  28  28  28  28  28  28  28
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
otp_state         1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0
strike_level      3   3   3   3   3   3   3   3   3   3   3   2   2   1   1   1   1
duty_count      255 255 255 255 255 234 234 234 234 234 234 234 234 234 234 234 234
prev_period       1 155 155 155 155 155 155 155   3   3   3   3   3   3   3   3   3
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   4   4   4   4
fault_count_ss   62  62  62  62  62  62  62  62  62  62  62  62  62  62  62  62  62
```

**E23** - trace `shadow_r2`, clock 125287 (VCD time 1252880000), 3088 clocks into its run of counted clocks after a reset; breaks N56.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr            118 118 118 118 118  90  90  90  90  90  90  90  90  90  90  90  90
wr_en             0   0   0   0   0   1   0   0   0   0   0   1   1   0   0   0   0
wdata            17  17  17  17  17  17  17   0   0   0   0   0   0   0   0   0   0
rd_first          0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
strike_level      2   2   2   2   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count      255 255 255 250 250 250 250 250 250 250 250 250 226   9   9   9   9
prev_period      46  46  46  46  46  46  46  46  24  24  24  24  24  24  24  25  25
fault_count_run   1   1   1   1   1   1   1  29  29  29   0   0   8   8   8  16  16
fault_count_ss   19  19  19  19  19  35  35  35  35  35  35  63  63  63  63  63  63
```

**E24** - trace `shadow_r2`, clock 126413 (VCD time 1264140000), 4214 clocks into its run of counted clocks after a reset; breaks N26, N38.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             89  89   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           209 209 209 209 209 209 209 167 167 167 167   1   1   1   1   1 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   0
en_switch         1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
otp_state         0   0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        1   1   1   0   0   0   0   1   0   0   0   0   0   0   0   0   0
strike_level      3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
duty_count      185 185 185 185 185 185 185 185 185 185 185 185 185 185 185 185 185
prev_period     254 254 254 254 254 254 254 231 231 231  20  20  20  20  20 113 113
fault_count_run  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16
fault_count_ss   47  47  47  47  47   2   2   2   2   2   2   2   2   2   2  37  63
```

**E25** - trace `shadow_r2`, clock 126417 (VCD time 1264180000), 4218 clocks into its run of counted clocks after a reset; breaks N25.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr              3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           209 209 209 167 167 167 167   1   1   1   1   1 209   2   2   2   2
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
latch_state       0   0   0   0   0   0   0   0   0   0   1   1   0   0   0   0   0
en_switch         1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   1   1
otp_state         1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      3   3   3   3   3   3   3   3   3   3   3   3   3   3   1   1   1
duty_count      185 185 185 185 185 185 185 185 185 185 185 185 185 255 255 255 255
prev_period     254 254 254 231 231 231  20  20  20  20  20 113 113 113 110 110 110
fault_count_run  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  17
fault_count_ss   47   2   2   2   2   2   2   2   2   2   2  37  63  63  63  63  63
```

**E26** - trace `shadow_r2`, clock 131183 (VCD time 1311840000), 3161 clocks into its run of counted clocks after a reset; breaks N57.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             65  65  65  65  65  65  87  87  87  87  87  87  87  87  87  87  87
wr_en             0   0   0   1   0   0   0   1   0   0   0   1   0   0   0   0   0
wdata             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             1   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
en_switch         1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   1   1   1   0   1   1   1   1   1   1   1   1
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
strike_level      0   0   0   0   0   3   3   3   3   3   3   3   3   3   3   3   3
duty_count      226 226 226 226 226 226 226 226 226 226   1   1   1   1  12  12  12
prev_period     216 216 216 216   0   0   0   0   0 254 254 254 254 254 254  59  59
fault_count_run  30  30  30  30  30  30  30  30  30  30   4   4   4   4   4   4   4
fault_count_ss   44  44  44  44  44  44  44  44  44  44  44  47  47  47  47  47  47
```

**E27** - trace `shadow_r2`, clock 136514 (VCD time 1365150000), 2472 clocks into its run of counted clocks after a reset; breaks N59.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             64  64  64  64  64  64  64  64  64  64  64  64  64  64  64  64  64
wr_en             0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
wdata           209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   1   1   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   3   3   3   0   0   0   0   0
duty_count       36  36  36  36  36  36  36  36  36  36  36  36  36  36  36  36  36
prev_period     229 229 229 229 229 229 229 229 229 229 229 229 229 229 229 229 229
fault_count_run  15  15  15  15  15  28  28  28  28  28  28  28  28  28  28  28  28
fault_count_ss   38  38  38  38  28  28  28  28  28   2   2   2  62  62  62  62  62
```

**E28** - trace `shadow_r2`, clock 136786 (VCD time 1367870000), 2744 clocks into its run of counted clocks after a reset; breaks N58.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             11  11  11  11  11  11  11  11  11  11  11  11  11  11  11  11  11
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           166 166 166 166 166 166 166 166 166 166 166 166 166 166 166 166 166
rd_first          0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
pgood             0   0   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
latch_state       1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1
otp_state         0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   3   3
duty_count      210 210 210 210 210 211 211 211 211 211 211 211 211 211 211 211 211
prev_period       1   1   1   1   1   1 106 106 106 106 106 106 106 106 106 106 255
fault_count_run  31  31  31  31  31  31  31  31  31  31   1   1   1   1   1   1   1
fault_count_ss   16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16
```

**E29** - trace `shadow_r2`, clock 137207 (VCD time 1372080000), 201 clocks into its run of counted clocks after a reset; breaks N4.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             80  80  80  80  80  80  80  80  80  80  80  71  71  71  26  26  26
wr_en             1   1   0   0   0   0   0   0   0   0   1   0   1   0   0   0   0
wdata           209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch         0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count       21  21  21  21   1   1   1 189 189 189 189 189 189 189 189 189 189
prev_period     253 253 253 253 253 253 253  45  45  45  45  45  45  45   0   0   0
fault_count_run  11  11  11  11  11  11  11  11  11  11  11  11  11  11  11  11  11
fault_count_ss   63  63  63  30  30  30  30  30  30  30  30  30  30  30  30  30  30
```

**E30** - trace `shadow_r2`, clock 137281 (VCD time 1372820000), 275 clocks into its run of counted clocks after a reset; breaks N7.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             80  80  80  80  80  79  79  82  82  82  82  82  82  82  82  82  82
wr_en             0   0   1   0   0   0   0   1   0   0   0   0   0   0   0   1   0
wdata            84  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
uvlo_state        1   1   1   1   1   0   1   1   1   1   1   1   1   1   1   1   1
strike_level      3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
duty_count      229 229  37  37  37  37  37  37  37  37 165 165 165 165 165 165 165
prev_period     193 193 193 193 193   8   8   8   8   8   8   8   8   8   8   8   8
fault_count_run  30   5   5   5   5   0   0   0   0   0  28  28  28   2   2   2   2
fault_count_ss   43  43  43  63  63  63  63  63  63  63  63  62  62  62  62  62  62
```

**E31** - trace `shadow_r2`, clock 137374 (VCD time 1373750000), 368 clocks into its run of counted clocks after a reset; breaks N1, N2.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90
wr_en             0   0   0   0   0   0   0   1   0   0   1   0   0   0   0   0   0
wdata           254  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   0   0   0   0   0   0   0   0   0   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count      254 254  15  33  33  33  33  33  33  33  33  33  33  33  33  33  33
prev_period       3   3   3   3   3   3   3   3   3   3   0   0   0  30  30  30  30
fault_count_run  31  31  23  23  23  23  23   2   2   2   2   2   2   2   2   2   2
fault_count_ss   17  17  17  17  17  17  17  17  17  17  49  49  49  49  49  49  49
```

**E32** - trace `shadow_r2`, clock 137459 (VCD time 1374600000), 453 clocks into its run of counted clocks after a reset; breaks N3, N8, N12.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             83  83  83  83  83  83  83  83  83  83  83  83  83  83  83  83  83
wr_en             1   1   0   1   1   0   0   1   0   0   0   0   0   0   0   0   0
wdata           209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
latch_state       0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level      3   3   3   3   3   3   3   3   2   2   2   2   2   2   2   2   2
duty_count      254 254 254 254 254 254 255 255 255 255 255 255 254   1   1   1   1
prev_period     151 151 151 151 151 151 151 151 151 151 151 151 151 151 151 151 254
fault_count_run   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
fault_count_ss   62  62  62  51  51  51  51  51  51  51  51  51  51  51  51  51  51
```

**E33** - trace `shadow_r2`, clock 137503 (VCD time 1375040000), 497 clocks into its run of counted clocks after a reset; breaks N1, N2, N13, N15.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             64  64  64  64  64  64  64  64  64  64  64  65  65  65  65  65  65
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
wdata             0 167 167 167 167 167 167 167 167 167 167 167 167 167 167 167 167
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
duty_count       58  58 158 158 158 158  92  92 228 228 228 228 228 228 228 228 228
prev_period      34  34  34  34  34  34  34  34  34  34  34  34  34  34  34 255 255
fault_count_run  30  30  30  30  30   1   1   1   1   1   5   5   5   5   5   5   5
fault_count_ss    0   7   7   7   7   7  63  63   8   8   8   8   8   8   8   8   8
```

**E34** - trace `shadow_r2`, clock 137655 (VCD time 1376560000), 649 clocks into its run of counted clocks after a reset; breaks N3, N8, N17.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79  79
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
wdata           167 167 167 167 167 167   0   0   0   0   0   0   0   0   0   0   0
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   3   3   3   3   3   3   3   3   3
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
strike_level      3   3   3   3   3   3   3   3   3   3   3   3   3   1   1   1   3
duty_count      224 224 224 224 224 224 224 224 224 224 224 224 224 224 224 224 224
prev_period     251 251 251 254 254 173 173 173 173 173 173 173 173 173 173 173 173
fault_count_run  16  16  16  16  16  16   8   8   0  24  24  24  24  24  24  24  24
fault_count_ss   62  62  62  62   5   5   5   5   5   5   5   5   5   5   5   5  28
```

**E35** - trace `shadow_r2`, clock 152158 (VCD time 1521590000), 5256 clocks into its run of counted clocks after a reset; breaks N21.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             87  87  87  87  87  87  87  24  81  81  65  65  65  65  65  82  82
wr_en             0   0   0   1   0   0   0   0   0   0   1   0   0   0   0   0   0
wdata           167 167 167 167 167 167 167 167 167  64  64  64  64  64  64  64  64
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
sup_state         2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       0   0   0   0   0   0   0   1   0   0   0   0   0   1   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
duty_count       35  35  35  35  35  35  35  35  35  35  35  35  35  35  35  35  35
prev_period       0   0   0  39  39  39  39  39  39  39  39  39  39 255 255 255 255
fault_count_run   4   4   4   4  18  18  18  18  18  18  18  18  18  18  18  18  18
fault_count_ss   63  63  63  63  63  63  63  63  63  63  63  39  39  39  39  39   5
```

**E36** - trace `shadow_r2`, clock 164464 (VCD time 1644650000), 2839 clocks into its run of counted clocks after a reset; breaks N6.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr            127 127 127 127 127 127 127 127 127 127 127 127 127 127 127 127 127
wr_en             0   0   0   1   1   0   0   0   0   0   0   0   0   0   0   0   0
wdata             1   1   1   1   1   1   1 208 208 208 208 167 167 167 167 167 167
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0
uvlo_state        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level      1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
duty_count        1   1 244 244 244 244 244 244 244 244 244 244 244 244 244 244 244
prev_period      32 254 170 170 178 178 181 181 181 181 181 181 181 181 181  95  95
fault_count_run  15  15  15  15  15   7   7   7   7  31  31  31  31  30  30  30  30
fault_count_ss   23  23  23  34  34  34  34  34  34  34  34  34  34  34  34  34  34
```

**E37** - trace `shadow_r2`, clock 164483 (VCD time 1644840000), 2858 clocks into its run of counted clocks after a reset; breaks N3, N8, N17.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr            127 127 127 127 127 127 127 127 127 127 127 127 127 127 127 127 127
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
wdata           167 167 167 195 195 195 195 195 195 195 195 195 195 255 255 255 255
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pgood             0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      2   2   2   1   1   1   1   1   1   3   1   1   1   1   1   3   3
duty_count      203 203 203 203 203 203 203 203  30  30  30  30  30  30  30  30  30
prev_period      95  95  95  95  95 160 160 160 160 255 255 255 255 255 255 255 255
fault_count_run  30  30  30  30  30  30  30  30  30  30  30  30  30  30  30  30  30
fault_count_ss   34  34  34  34  34  34  34  34  34  34  34  34  34  58  58  58  58
```

**E38** - trace `shadow_r2`, clock 164677 (VCD time 1646780000), 3052 clocks into its run of counted clocks after a reset; breaks N7.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             65  65  65  65  65  65  82  82  82  82  82  25  25  25  25  25  25
wr_en             0   1   0   0   0   1   0   1   0   0   0   0   1   0   0   0   0
wdata           208 221 221 221 209 209 209 209 209 209 209 209 209 209 209 209 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood             0   0   0   0   0   0   1   1   1   1   1   1   0   0   0   0   0
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
otp_state         1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      1   1   1   1   1   3   3   3   3   3   3   3   3   3   3   3   3
duty_count        3 244 244 244 244 244 244 244 173 173 173 173 173 173 173 173  49
prev_period     255 255 255 255 255 255 255 255 255 255 255 255 255 160 160 160 160
fault_count_run  30  30  30  30  30  30  30  30  30  30  30  30  30   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0  59  59
```

**E39** - trace `shadow_r2`, clock 173187 (VCD time 1731880000), 11562 clocks into its run of counted clocks after a reset; breaks N22, N53.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             64  64  64  64  64  64  64  64  32  32   7   7   7   7   7   7   7
wr_en             0   0   0   0   0   0   1   0   0   0   0   0   0   0   1   0   0
wdata           209  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32
rd_first          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood             1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   1   1   1   1   0   0   0   0   1   1   1   1   1   0   0   0
uvlo_state        1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count      123 123 123 123 123 123 123 123 123 123 123 123 123  75  75  75  89
prev_period     150 254 254 254 254 254 254  34  34  34  34  34 106 106 106 106 106
fault_count_run   1   1   1   1   1   1   0   0   0  18  18  18  18   0   0   0  23
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0  62
```

**E40** - trace `shadow_r2`, clock 192607 (VCD time 1926080000), 578 clocks into its run of counted clocks after a reset; breaks N19.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             64  64  64  64  64  64  64  64  64  64  64  64  64  64  64   2   2
wr_en             1   0   1   0   1   0   1   1   0   0   0   0   0   0   0   0   0
wdata           209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209 209
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_state       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0
en_switch         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      2   2   2   2   2   2   2   3   3   3   3   3   3   3   3   3   3
duty_count       16  16 248 248 248 248 248 248 248 248 248 248 248 248 248 248 248
prev_period       0   0   0   0   0   0   0  51  51  51 185 185 185 185  53  53  53
fault_count_run  30  30  30  30  30  30  30  30  30  30  30  30  30  30  30  30  30
fault_count_ss   63  48  48  48  48  48  48  48  48  48  48  48  48  48  48  48   0
```

**E41** - trace `testbench_s2`, clock 8492 (VCD time 169850000), 8487 clocks into its run of counted clocks after a reset; breaks N32, N33, N34, N35, N36.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             84  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84  84
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata            13  13  13  13  13  13  13  13  13  13  13  13  13  13  13  13  13
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E42** - trace `testbench_s2`, clock 22091 (VCD time 441830000), 22086 clocks into its run of counted clocks after a reset; breaks N40, N60.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             57  57  57  57  57  57  57  57  57  57  57  57  57  57  57  57  57
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
sup_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E43** - trace `testbench_s2`, clock 211880 (VCD time 4237610000), 211875 clocks into its run of counted clocks after a reset; breaks N9.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             82  82  82  82  82  82  82  82  82  82  82  82  82  82  82  82  82
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss   12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12
```

**E44** - trace `testbench_s2`, clock 245674 (VCD time 4913490000), 245669 clocks into its run of counted clocks after a reset; breaks N43.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             32  32  32  32  32  32  32  32  32  33  33  33  33  33  33  33  33
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           206 206 206 206 206 206 206 206 206 206 206 206 206 206 206 206 206
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss   12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12
```

**E45** - trace `testbench_s2`, clock 255389 (VCD time 5107790000), 255384 clocks into its run of counted clocks after a reset; breaks N39, N42.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr              4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           248 248 248 248 248 248 248 248 248 248 248 248 248 248 248 248 248
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss   12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12
```

**E46** - trace `testbench_s2`, clock 280386 (VCD time 5607730000), 280381 clocks into its run of counted clocks after a reset; breaks N28.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             82  82  82  82  82  82  82  82  82  82  82  82  82  82  82  82  82
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata             4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss   12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12
```

**E47** - trace `testbench_s2`, clock 280935 (VCD time 5618710000), 280930 clocks into its run of counted clocks after a reset; breaks N46, N48.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr            116 116 116 116 116 116 116 116 116 116 116 116 116 116 116 116 116
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata             4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss   12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12
```

**E48** - trace `testbench_s2`, clock 285785 (VCD time 5715710000), 285780 clocks into its run of counted clocks after a reset; breaks N45, N47.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
addr             89  89  89  89  89  89  89  89  89  89  89  89  89  89  89  89  89
wr_en             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
wdata           179 179 179 179 179 179 179 179 179 179 179 179 179 179 179 179 179
rd_first          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rd_byte_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
integrity_OK      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
txn_abort         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sup_state         3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
pgood             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
en_switch_rise    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
otp_state         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
uvlo_state        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
duty_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
prev_period       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss   12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12
```
