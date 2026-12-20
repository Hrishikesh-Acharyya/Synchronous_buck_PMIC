# Trace-mined candidates for `pwm_mask` - 2026-12-20 - commit 92ef47a

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 294 | 285 | 9 | ON_TIME_W=7 |
| shadow | shadow seeds 1-4 | 16014 | 15962 | 52 | ON_TIME_W=7 |
| shadow_r2 | shadow seeds 5-8 | 32013 | 31926 | 87 | ON_TIME_W=7 |
| shadow_r3 | shadow seeds 9-12 | 64017 | 63856 | 161 | ON_TIME_W=7 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `pwm_sync` (input, 1 bit), `max_on_counts` (input, 7 bit), `pwm_out` (output, 1 bit), `run_counter` (internal, 7 bit), `pulse_allowed` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| next | 3 | 0 |
| holds_until | 3 | 0 |
| changes_with | 1 | 0 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| **total** | 10 | 0 |

Not listed: 1 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `run_counter <= 96` | 112029 (distinct 97) | `dut_run_counter <= 7'd96` |
| M2 | next | `!pwm_sync |=> !pwm_out` | 55288 | `$past(rst_n) && !pwm_sync |=> !pwm_out` |
| M3 | next | `!pwm_sync |=> pulse_allowed` | 55288 | not expressible: the checker has no pulse_allowed |
| M4 | next | `!pulse_allowed |=> !pwm_out` | 19028 | not expressible: the checker has no pulse_allowed |
| M5 | holds_until | `!pwm_out, once true, ends only on the clock after pwm_sync` | 72411 (ends 4790) | `$past(rst_n) && !pwm_out && !pwm_sync |=> !pwm_out` |
| M6 | holds_until | `!pwm_out, once true, ends only on the clock after pulse_allowed` | 72411 (ends 4790) | not expressible: the checker has no pulse_allowed |
| M7 | holds_until | `pulse_allowed, once true, ends only on the clock after pwm_sync` | 92979 (ends 2100) | not expressible: the checker has no pulse_allowed |
| M8 | changes_with | `run_counter changes only on a clock where pulse_allowed` | 42256 | not expressible: the checker has no pulse_allowed |
| M9 | counter_step | `run_counter steps only by hold, +1, clear to 0` | 37567 (steps hold 69649, inc 37567, dec 0, clear 4689) | `$past(rst_n) |-> ((dut_run_counter == $past(dut_run_counter)) || (dut_run_counter == $past(dut_run_counter) + 1'b1) || (dut_run_counter == '0))` |
| M10 | counter_bound | `run_counter saturates at 96: from there it only holds or clears` | 48 (held 48) | `($past(rst_n) && ($past(dut_run_counter) == 7'd96)) |-> ((dut_run_counter == 7'd96) || (dut_run_counter == '0))` |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
