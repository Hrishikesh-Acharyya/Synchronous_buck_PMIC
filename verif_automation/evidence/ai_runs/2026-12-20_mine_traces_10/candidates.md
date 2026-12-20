# Trace-mined candidates for `fault_cause` - 2026-12-20 - commit 3d2780c

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 504 | 498 | 6 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow | shadow seeds 1-4 | 16016 | 15963 | 53 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r2 | shadow seeds 5-8 | 32014 | 31931 | 83 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r3 | shadow seeds 9-12 | 64010 | 63834 | 176 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r4 | shadow seeds 13-16 | 128014 | 127690 | 324 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 4). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `otp_state` (input, 1 bit), `uvlo_state` (input, 1 bit), `latch_state` (input, 1 bit), `latch_assert` (input, 1 bit), `window_trip` (input, 1 bit), `window_trip_SS` (input, 1 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `fault_reg_read_done` (input, 1 bit), `timestamp_ms` (input, 24 bit), `fault_time` (output, 24 bit), `fault_reg` (output, 5 bit), `convertor_running` (internal, 1 bit), `ovp` (internal, 1 bit), `episode_start` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| implies | 4 | 0 |
| mutex | 1 | 0 |
| changes_need_input | 5 | 0 |
| pulse_width | 1 | 0 |
| **total** | 11 | 0 |

Not listed: 5 a contrapositive twin; 1 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | implies | `ss_active -> convertor_running` | 81414 | not expressible: the checker has no convertor_running |
| M2 | implies | `run_active -> convertor_running` | 80495 | not expressible: the checker has no convertor_running |
| M3 | implies | `ovp -> latch_state` | 20719 | not expressible: the checker has no ovp |
| M4 | implies | `episode_start -> convertor_running` | 3109 | not expressible: the checker has no convertor_running, episode_start |
| M5 | mutex | `never latch_assert and ovp together` | 20719 | not expressible: the checker has no ovp |
| M6 | changes_need_input | `fault_time changes only within 1 clock of a change of an input` | 5547 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(fault_time)) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(window_trip) || $changed(window_trip_SS) || $changed(ss_active) || $changed(run_active) || $changed(fault_reg_read_done) || $changed(timestamp_ms) || ($past(otp_state, 1) != $past(otp_state, 2)) || ($past(uvlo_state, 1) != $past(uvlo_state, 2)) || ($past(latch_state, 1) != $past(latch_state, 2)) || ($past(latch_assert, 1) != $past(latch_assert, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(window_trip_SS, 1) != $past(window_trip_SS, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(fault_reg_read_done, 1) != $past(fault_reg_read_done, 2)) || ($past(timestamp_ms, 1) != $past(timestamp_ms, 2)))` |
| M7 | changes_need_input | `fault_reg changes only within 1 clock of a change of an input` | 6917 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(fault_reg)) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(window_trip) || $changed(window_trip_SS) || $changed(ss_active) || $changed(run_active) || $changed(fault_reg_read_done) || $changed(timestamp_ms) || ($past(otp_state, 1) != $past(otp_state, 2)) || ($past(uvlo_state, 1) != $past(uvlo_state, 2)) || ($past(latch_state, 1) != $past(latch_state, 2)) || ($past(latch_assert, 1) != $past(latch_assert, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(window_trip_SS, 1) != $past(window_trip_SS, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(fault_reg_read_done, 1) != $past(fault_reg_read_done, 2)) || ($past(timestamp_ms, 1) != $past(timestamp_ms, 2)))` |
| M8 | changes_need_input | `convertor_running changes only within 0 clocks of a change of an input` | 4316 (delay 0) | not expressible: the checker has no convertor_running |
| M9 | changes_need_input | `ovp changes only within 0 clocks of a change of an input` | 1336 (delay 0) | not expressible: the checker has no ovp |
| M10 | changes_need_input | `episode_start changes only within 1 clock of a change of an input` | 5934 (delay 1) | not expressible: the checker has no episode_start |
| M11 | pulse_width | `episode_start is high at most 2 clocks at a time` | 3050 (pulses 3050) | not expressible: the checker has no episode_start |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
