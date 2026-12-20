# Trace-mined candidates for `pwm_stats` - 2026-12-20 - commit b3c4758

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 345 | 339 | 6 | CNT_W=6 |
| shadow | shadow seeds 1-4 | 16010 | 15965 | 45 | CNT_W=5 |
| shadow_r2 | shadow seeds 5-8 | 32012 | 31948 | 64 | CNT_W=5 |
| shadow_r3 | shadow seeds 9-12 | 64016 | 63848 | 168 | CNT_W=5 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `pwm_sync` (input, 1 bit), `duty_count` (output, 6 bit), `prev_period` (output, 6 bit), `pwm_fall` (internal, 1 bit), `pwm_rise` (internal, 1 bit), `pwm_sync_d` (internal, 1 bit), `period_counter` (internal, 6 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| past | 3 | 0 |
| changes_only_when | 2 | 0 |
| changes_with | 2 | 0 |
| changes_need_input | 2 | 0 |
| counter_step | 1 | 0 |
| **total** | 10 | 0 |

Not listed: 5 a contrapositive twin; 6 a weaker cause of a listed stability rule; 16 follows from a past relation over an input and the stimulus; 4 implied through another listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | past | `pwm_fall == $fell(pwm_sync)` | 111986 | not expressible: the checker has no pwm_fall |
| M2 | past | `pwm_rise == $rose(pwm_sync)` | 111986 | not expressible: the checker has no pwm_rise |
| M3 | past | `pwm_sync_d == $past(pwm_sync)` | 111986 | not expressible: the checker has no pwm_sync_d |
| M4 | changes_only_when | `duty_count changes only on the clock after pwm_fall` | 4137 | not expressible: the checker has no pwm_fall |
| M5 | changes_only_when | `prev_period changes only on the clock after pwm_rise` | 3703 | not expressible: the checker has no pwm_rise |
| M6 | changes_with | `duty_count changes only on a clock where !pwm_sync_d` | 4137 (restated: pwm_sync_d as $past(pwm_sync)) | `($past(rst_n) && $changed(duty_count)) |-> !$past(pwm_sync)` |
| M7 | changes_with | `prev_period changes only on a clock where pwm_sync_d` | 3703 (restated: pwm_sync_d as $past(pwm_sync)) | `($past(rst_n) && $changed(prev_period)) |-> $past(pwm_sync)` |
| M8 | changes_need_input | `duty_count changes only within 1 clock of a change of an input` | 4137 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(duty_count)) |-> ($changed(pwm_sync) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)))` |
| M9 | changes_need_input | `prev_period changes only within 1 clock of a change of an input` | 3703 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(prev_period)) |-> ($changed(pwm_sync) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)))` |
| M10 | counter_step | `period_counter steps only by hold, +1, clear to 0` | 96824 (steps hold 12373, inc 96824, dec 0, clear 2789) | `$past(rst_n) |-> ((dut_period_counter == $past(dut_period_counter)) || (dut_period_counter == $past(dut_period_counter) + 1'b1) || (dut_period_counter == '0))` |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
