# Trace-mined candidates for `strike_counter` - 2026-12-20 - commit b823da9

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 90442 | 90400 | 42 | CLEAN_RUN_W=4, STRIKE_W=2 |
| shadow | shadow seeds 1-4 | 12010 | 11911 | 99 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r2 | shadow seeds 5-8 | 24012 | 23869 | 143 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r3 | shadow seeds 9-12 | 48012 | 47652 | 360 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r4 | shadow seeds 13-16 | 96014 | 95305 | 709 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r5 | shadow seeds 17-20 | 128013 | 127074 | 939 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r6 | shadow seeds 21-24 | 128012 | 127148 | 864 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r7 | shadow seeds 25-28 | 128012 | 127037 | 975 | CLEAN_RUN_W=19, STRIKE_W=2 |

Capture: the clock cap: 654527 clocks captured, max_clocks 600000. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `pwm_sync` (input, 1 bit), `hiccup_active` (input, 1 bit), `run_active` (input, 1 bit), `window_trip` (input, 1 bit), `max_strikes` (input, 2 bit), `clean_run_target` (input, 4 bit), `strike_level` (output, 2 bit), `latch_assert` (output, 1 bit), `hiccup_active_d` (internal, 1 bit), `hiccup_entry` (internal, 1 bit), `pwm_sync_d` (internal, 1 bit), `pwm_fall` (internal, 1 bit), `clean_counter` (internal, 4 bit).

State and small registers: `strike_level` (small), `clean_counter` (small).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| past | 4 | 0 |
| implies | 1 | 0 |
| eventually | 5 | 0 |
| sticky | 1 | 0 |
| changes_only_when | 1 | 0 |
| changes_with | 1 | 0 |
| changes_need_input | 3 | 0 |
| counter_step | 2 | 0 |
| counter_bound | 1 | 0 |
| **total** | 20 | 0 |

Not listed: 4 a contrapositive twin; 1 a next rule implied by a same-clock rule and a sticky one; 4 a weaker cause of a listed stability rule; 19 follows from a past relation over an input and the stimulus; 4 implied through another listed implication; 2 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `clean_counter <= 74` | 650396 (distinct 75; numeric bound over traces built with different parameters) | `dut_clean_counter <= 4'd74` |
| M2 | past | `hiccup_active_d == $past(hiccup_active)` | 648760 | not expressible: the checker has no hiccup_active_d |
| M3 | past | `hiccup_entry == $rose(hiccup_active)` | 648760 | not expressible: the checker has no hiccup_entry |
| M4 | past | `pwm_sync_d == $past(pwm_sync)` | 648760 | `$past(rst_n) |-> (dut_pwm_sync_d == $past(pwm_sync))` |
| M5 | past | `pwm_fall == $fell(pwm_sync)` | 648760 | not expressible: the checker has no pwm_fall |
| M6 | implies | `(strike_level == 2'd3) -> latch_assert` | 27847 | `(strike_level == 2'd3) |-> latch_assert` |
| M7 | eventually | `(max_strikes == 2'd1) is followed by (strike_level == 2'd2) within the run (longest wait 1318)` | 76227 (delay 1318; open 0) | not expressible as drafted: the longest wait (1318 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M8 | eventually | `(max_strikes == 2'd1) is followed by (strike_level == 2'd3) within the run (longest wait 1368)` | 46476 (delay 1368; open 0) | not expressible as drafted: the longest wait (1368 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M9 | eventually | `(clean_run_target == 4'd6) is followed by (strike_level == 2'd2) within the run (longest wait 864)` | 26238 (delay 864; open 0) | not expressible as drafted: the longest wait (864 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M10 | eventually | `(clean_run_target == 4'd8) is followed by (strike_level == 2'd2) within the run (longest wait 1033)` | 30163 (delay 1033; open 0) | not expressible as drafted: the longest wait (1033 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M11 | eventually | `(clean_run_target == 4'd8) is followed by (strike_level == 2'd3) within the run (longest wait 1168)` | 19089 (delay 1168; open 0) | not expressible as drafted: the longest wait (1168 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M12 | sticky | `latch_assert stays true until reset` | 243690 (rises 742) | `$past(rst_n) && latch_assert |=> latch_assert` |
| M13 | changes_only_when | `latch_assert changes only on the clock after hiccup_entry` | 742 | not expressible: the checker has no hiccup_entry |
| M14 | changes_with | `latch_assert changes only on a clock where hiccup_active_d` | 742 (restated: hiccup_active_d as $past(hiccup_active)) | `($past(rst_n) && $changed(latch_assert)) |-> $past(hiccup_active)` |
| M15 | changes_need_input | `strike_level changes only within 2 clocks of a change of an input` | 4753 (delay 2) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $changed(strike_level)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)) || ($past(pwm_sync, 2) != $past(pwm_sync, 3)) || ($past(hiccup_active, 2) != $past(hiccup_active, 3)) || ($past(run_active, 2) != $past(run_active, 3)) || ($past(window_trip, 2) != $past(window_trip, 3)) || ($past(max_strikes, 2) != $past(max_strikes, 3)) || ($past(clean_run_target, 2) != $past(clean_run_target, 3)))` |
| M16 | changes_need_input | `latch_assert changes only within 1 clock of a change of an input` | 625 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(latch_assert)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)))` |
| M17 | changes_need_input | `clean_counter changes only within 1 clock of a change of an input` | 10395 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(dut_clean_counter)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)))` |
| M18 | counter_step | `strike_level steps only by hold, +1, clear to 0` | 3644 (steps hold 643584, inc 3644, dec 0, clear 1532) | `$past(rst_n) |-> ((strike_level == $past(strike_level)) || (strike_level == $past(strike_level) + 1'b1) || (strike_level == '0))` |
| M19 | counter_step | `clean_counter steps only by hold, +1, clear to 0` | 8916 (steps hold 638365, inc 8916, dec 0, clear 1479) | `$past(rst_n) |-> ((dut_clean_counter == $past(dut_clean_counter)) || (dut_clean_counter == $past(dut_clean_counter) + 1'b1) || (dut_clean_counter == '0))` |
| M20 | counter_bound | `clean_counter saturates at 74: from there it only holds or clears` | 90036 (held 90036; numeric bound over traces built with different parameters) | `($past(rst_n) && ($past(dut_clean_counter) == 4'd74)) |-> ((dut_clean_counter == 4'd74) || (dut_clean_counter == '0))` |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
