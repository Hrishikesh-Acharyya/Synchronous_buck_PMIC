# Trace-mined candidates for `strike_counter` - 2026-12-21 - commit 61fecae

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 90442 | 90400 | 42 | CLEAN_RUN_W=4, STRIKE_W=2 |
| shadow | shadow seeds 1-4 | 16017 | 15806 | 211 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r2 | shadow seeds 5-8 | 32011 | 31673 | 338 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r3 | shadow seeds 9-12 | 64013 | 63362 | 651 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r4 | shadow seeds 13-16 | 128012 | 126742 | 1270 | CLEAN_RUN_W=19, STRIKE_W=2 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 4). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `pwm_sync` (input, 1 bit), `hiccup_active` (input, 1 bit), `run_active` (input, 1 bit), `window_trip` (input, 1 bit), `max_strikes` (input, 2 bit), `clean_run_target` (input, 4 to 19 bit), `strike_level` (output, 2 bit), `latch_assert` (output, 1 bit), `hiccup_active_d` (internal, 1 bit), `hiccup_entry` (internal, 1 bit), `pwm_sync_d` (internal, 1 bit), `pwm_fall` (internal, 1 bit), `clean_counter` (internal, 4 to 19 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| le | 1 | 0 |
| past | 4 | 0 |
| implies | 1 | 4 |
| mutex | 4 | 1 |
| next | 1 | 3 |
| bounded_response | 1 | 4 |
| sticky | 1 | 1 |
| changes_only_when | 2 | 0 |
| changes_with | 3 | 0 |
| changes_need_input | 3 | 0 |
| counter_step | 2 | 0 |
| counter_bound | 1 | 0 |
| implies_and | 9 | 1 |
| next_and | 7 | 1 |
| cond_const | 1 | 0 |
| change_follows | 2 | 0 |
| cond_step | 2 | 0 |
| **total** | 46 | 15 |

Not listed: 2 a cause past max_causes; 9 a contrapositive twin; 2 a count's step already said by a cond_step rule; 1 a differential rule that holds on the other kind when tested directly; 10 a next or bounded rule whose consequent is an input; 1 a next rule implied by a same-clock rule and a sticky one; 5 a three-signal rule merged into one over a set of values; 5 a weaker cause of a listed stability rule; 3 an eventually rule from a configuration input's level; 22 follows from a past relation over an input and the stimulus; 7 implied through another listed implication; 8 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `clean_counter <= 8` | 327983 (distinct 9; numeric bound over traces built with different parameters) | `dut_clean_counter <= 8` |
| M2 | le | `clean_counter <= clean_run_target` | 327983 (strict 145983) | `dut_clean_counter <= clean_run_target` |
| M3 | past | `hiccup_active_d == $past(hiccup_active)` | 327003 | not expressible: the checker has no hiccup_active_d |
| M4 | past | `hiccup_entry == $rose(hiccup_active)` | 327003 | not expressible: the checker has no hiccup_entry |
| M5 | past | `pwm_sync_d == $past(pwm_sync)` | 327003 | `$past(rst_n) |-> (dut_pwm_sync_d == $past(pwm_sync))` |
| M6 | past | `pwm_fall == $fell(pwm_sync)` | 327003 | not expressible: the checker has no pwm_fall |
| M7 | implies | `(strike_level == 2'd3) -> latch_assert` | 10455 | `(strike_level == 2'd3) |-> latch_assert` |
| M8 | mutex | `never hiccup_active_d and run_active together` | 25385 (restated: hiccup_active_d as $past(hiccup_active)) | `$past(rst_n) |-> (!($past(hiccup_active) && run_active))` |
| M9 | mutex | `never latch_assert and window_trip together` | 626 | `!(latch_assert && window_trip)` |
| M10 | mutex | `never hiccup_active_d and window_trip together` | 626 (restated: hiccup_active_d as $past(hiccup_active)) | `$past(rst_n) |-> (!($past(hiccup_active) && window_trip))` |
| M11 | mutex | `never hiccup_entry and window_trip together` | 626 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) |-> (!($rose(hiccup_active) && window_trip))` |
| M12 | next | `window_trip |=> !latch_assert` | 624 | `$past(rst_n) && window_trip |=> !latch_assert` |
| M13 | bounded_response | `window_trip |-> ##[1:6] (strike_level == 2'd1)` | 605 (delay 6; open 0) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(window_trip, 6) && !$past((strike_level == 2'd1)) && !$past((strike_level == 2'd1), 2) && !$past((strike_level == 2'd1), 3) && !$past((strike_level == 2'd1), 4) && !$past((strike_level == 2'd1), 5)) |-> (strike_level == 2'd1)` |
| M14 | sticky | `latch_assert stays true until reset` | 44697 (rises 164) | `$past(rst_n) && latch_assert |=> latch_assert` |
| M15 | changes_only_when | `latch_assert changes only on the clock after hiccup_entry` | 164 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && !$rose(hiccup_active) |=> $stable(latch_assert)` |
| M16 | changes_only_when | `hiccup_active_d changes only on the clock after !run_active` | 1895 (restated: hiccup_active_d as $past(hiccup_active)) | `$past(rst_n) && run_active |=> $stable($past(hiccup_active))` |
| M17 | changes_with | `latch_assert changes only on a clock where hiccup_active_d` | 164 (restated: hiccup_active_d as $past(hiccup_active)) | `($past(rst_n) && $changed(latch_assert)) |-> $past(hiccup_active)` |
| M18 | changes_with | `latch_assert changes only on a clock where hiccup_active` | 164 | `($past(rst_n) && $changed(latch_assert)) |-> hiccup_active` |
| M19 | changes_with | `hiccup_active_d changes only on a clock where !run_active` | 1895 (restated: hiccup_active_d as $past(hiccup_active)) | `($past(rst_n) && $changed($past(hiccup_active))) |-> !run_active` |
| M20 | changes_need_input | `strike_level changes only within 2 clocks of a change of an input` | 1235 (delay 2) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $changed(strike_level)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)) || ($past(pwm_sync, 2) != $past(pwm_sync, 3)) || ($past(hiccup_active, 2) != $past(hiccup_active, 3)) || ($past(run_active, 2) != $past(run_active, 3)) || ($past(window_trip, 2) != $past(window_trip, 3)) || ($past(max_strikes, 2) != $past(max_strikes, 3)) || ($past(clean_run_target, 2) != $past(clean_run_target, 3)))` |
| M21 | changes_need_input | `latch_assert changes only within 1 clock of a change of an input` | 163 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(latch_assert)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)))` |
| M22 | changes_need_input | `clean_counter changes only within 1 clock of a change of an input` | 5257 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(dut_clean_counter)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)))` |
| M23 | counter_step | `strike_level steps only by hold, +1, clear to 0` | 1003 (steps hold 325661, inc 1003, dec 0, clear 339) | `$past(rst_n) |-> ((strike_level == $past(strike_level)) || (strike_level == $past(strike_level) + 1'b1) || (strike_level == '0))` |
| M24 | counter_step | `clean_counter steps only by hold, +1, clear to 0` | 4524 (steps hold 321746, inc 4524, dec 0, clear 733) | `$past(rst_n) |-> ((dut_clean_counter == $past(dut_clean_counter)) || (dut_clean_counter == $past(dut_clean_counter) + 1'b1) || (dut_clean_counter == '0))` |
| M25 | counter_bound | `clean_counter saturates at 8: from there it only holds or clears` | 99833 (held 99833; numeric bound over traces built with different parameters) | `($past(rst_n) && ($past(dut_clean_counter) == 8)) |-> ((dut_clean_counter == 8) || (dut_clean_counter == '0))` |
| M26 | implies_and | `(pwm_sync && (strike_level == 2'd0)) -> !latch_assert` | 111805 | `(pwm_sync && (strike_level == 2'd0)) |-> !latch_assert` |
| M27 | implies_and | `(window_trip && (max_strikes == 2'd1)) -> (strike_level == 2'd0)` | 49 | `(window_trip && (max_strikes == 2'd1)) |-> (strike_level == 2'd0)` |
| M28 | implies_and | `(run_active && (max_strikes inside {2'd1, 2'd2})) -> !latch_assert` | 39347 | `(run_active && (max_strikes inside {2'd1, 2'd2})) |-> !latch_assert` |
| M29 | implies_and | `((max_strikes == 2'd2) && (strike_level == 2'd0)) -> !latch_assert` | 28145 | `((max_strikes == 2'd2) && (strike_level == 2'd0)) |-> !latch_assert` |
| M30 | implies_and | `(run_active && (strike_level inside {2'd1, 2'd2})) -> !latch_assert` | 15642 | `(run_active && (strike_level inside {2'd1, 2'd2})) |-> !latch_assert` |
| M31 | implies_and | `(pwm_sync && hiccup_entry) -> !latch_assert` | 467 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && (pwm_sync && $rose(hiccup_active)) |-> !latch_assert` |
| M32 | implies_and | `(hiccup_entry && (strike_level inside {2'd1, 2'd2})) -> !latch_assert` | 234 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && ($rose(hiccup_active) && (strike_level inside {2'd1, 2'd2})) |-> !latch_assert` |
| M33 | implies_and | `((max_strikes == 2'd2) && hiccup_entry) -> !latch_assert` | 214 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && ((max_strikes == 2'd2) && $rose(hiccup_active)) |-> !latch_assert` |
| M34 | implies_and | `(hiccup_entry && pwm_fall) -> !latch_assert` | 86 (restated: hiccup_entry as $rose(hiccup_active), pwm_fall as $fell(pwm_sync)) | `$past(rst_n) && ($rose(hiccup_active) && $fell(pwm_sync)) |-> !latch_assert` |
| M35 | next_and | `(run_active && (max_strikes inside {2'd1, 2'd2})) |=> !latch_assert` | 39191 | `$past(rst_n) && (run_active && (max_strikes inside {2'd1, 2'd2})) |=> !latch_assert` |
| M36 | next_and | `(window_trip && (max_strikes == 2'd1)) |=> (strike_level == 2'd0)` | 49 | `$past(rst_n) && (window_trip && (max_strikes == 2'd1)) |=> (strike_level == 2'd0)` |
| M37 | next_and | `((max_strikes == 2'd2) && (strike_level == 2'd0)) |=> !latch_assert` | 28030 | `$past(rst_n) && ((max_strikes == 2'd2) && (strike_level == 2'd0)) |=> !latch_assert` |
| M38 | next_and | `(run_active && (strike_level inside {2'd1, 2'd2})) |=> !latch_assert` | 15571 | `$past(rst_n) && (run_active && (strike_level inside {2'd1, 2'd2})) |=> !latch_assert` |
| M39 | next_and | `((max_strikes == 2'd1) && hiccup_entry) |=> latch_assert` | 69 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && ((max_strikes == 2'd1) && $rose(hiccup_active)) |=> latch_assert` |
| M40 | next_and | `((strike_level == 2'd0) && hiccup_entry) |=> (strike_level == 2'd1)` | 766 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && ((strike_level == 2'd0) && $rose(hiccup_active)) |=> (strike_level == 2'd1)` |
| M41 | next_and | `((strike_level == 2'd2) && hiccup_entry) |=> latch_assert` | 48 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && ((strike_level == 2'd2) && $rose(hiccup_active)) |=> latch_assert` |
| M42 | cond_const | `hiccup_active_d -> clean_counter == 0` | 25385 (restated: hiccup_active_d as $past(hiccup_active)) | `$past(rst_n) && $past(hiccup_active) |-> (dut_clean_counter == 0)` |
| M43 | change_follows | `latch_assert changes only 0 clocks after a change of strike_level` | 164 (delay 0) | `($past(rst_n) && $changed(latch_assert)) |-> $changed(strike_level)` |
| M44 | change_follows | `latch_assert changes only 0 clocks after a change of hiccup_active_d` | 164 (delay 0; restated: hiccup_active_d as $past(hiccup_active)) | `($past(rst_n) && $changed(latch_assert)) |-> $changed($past(hiccup_active))` |
| M45 | cond_step | `(!latch_assert && hiccup_entry) |=> strike_level == $past(strike_level) + 1` | 998 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && (!latch_assert && $rose(hiccup_active)) |=> ((strike_level == $past(strike_level) + 1'b1))` |
| M46 | cond_step | `((strike_level == 2'd1) && pwm_fall) |=> clean_counter == $past(clean_counter) + 1 or 0` | 6943 (restated: pwm_fall as $fell(pwm_sync)) | `$past(rst_n) && ((strike_level == 2'd1) && $fell(pwm_sync)) |=> ((dut_clean_counter == $past(dut_clean_counter) + 1'b1) || (dut_clean_counter == '0))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion.

<details><summary>1 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | mutex | `never hiccup_entry and run_active together` | 1008 | `$past(rst_n) |-> (!($rose(hiccup_active) && run_active))` | a_contract_states_exclusive | implied |

</details>

## Stimulus pace

Since: candidates that most likely say only how the stimulus is paced: the same rule holds on an input that drives the signal (its changes follow that input's), so the traces cannot tell the design's rule from the stimulus's pace. Listed apart and not judged; a shadow profile with a faster or slower input is what would tell them apart.

<details><summary>4 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Why |
|---|---|---|---:|---|---|
| P1 | bounded_response | `(strike_level == 2'd3) |-> ##[1:3] hiccup_active_d` | 58 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past((strike_level == 2'd3), 3) && !$past($past(hiccup_active)) && !$past($past(hiccup_active), 2)) |-> $past(hiccup_active)` | hiccup_active_d changes only after a change of hiccup_active; the wait is the stimulus's |
| P2 | bounded_response | `(strike_level == 2'd3) |-> ##[1:6] hiccup_entry` | 12 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past((strike_level == 2'd3), 6) && !$past($rose(hiccup_active)) && !$past($rose(hiccup_active), 2) && !$past($rose(hiccup_active), 3) && !$past($rose(hiccup_active), 4) && !$past($rose(hiccup_active), 5)) |-> $rose(hiccup_active)` | hiccup_entry changes only after a change of hiccup_active; the wait is the stimulus's |
| P3 | bounded_response | `latch_assert |-> ##[1:3] hiccup_active_d` | 196 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(latch_assert, 3) && !$past($past(hiccup_active)) && !$past($past(hiccup_active), 2)) |-> $past(hiccup_active)` | hiccup_active_d changes only after a change of hiccup_active; the wait is the stimulus's |
| P4 | bounded_response | `latch_assert |-> ##[1:6] hiccup_entry` | 22 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(latch_assert, 6) && !$past($rose(hiccup_active)) && !$past($rose(hiccup_active), 2) && !$past($rose(hiccup_active), 3) && !$past($rose(hiccup_active), 4) && !$past($rose(hiccup_active), 5)) |-> $rose(hiccup_active)` | hiccup_entry changes only after a change of hiccup_active; the wait is the stimulus's |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `hiccup_active_d` | internal | 1 | M3 | - | a registered copy is restated with $past |
| `hiccup_entry` | internal | 1 | M4 | - | no definition over the checker's ports was found |
| `pwm_fall` | internal | 1 | M6 | - | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- two values together on at most 2 counted clocks: `strike_level == 3 && hiccup_entry == 1` (2 clocks, testbench clock 25, testbench clock 203)

- two values together in only one kind of trace: `latch_assert == 1 && hiccup_entry == 1` (4 clocks, only in testbench); `strike_level == 0 && hiccup_active_d == 1` (8 clocks, only in testbench); `strike_level == 3 && run_active == 1` (11 clocks, only in testbench); `latch_assert == 1 && run_active == 1` (13 clocks, only in testbench); `strike_level == 2 && window_trip == 1` (15 clocks, only in shadow); `strike_level == 0 && latch_assert == 1` (16 clocks, only in testbench); `window_trip == 1 && pwm_fall == 1` (61 clocks, only in shadow); `hiccup_entry == 1 && pwm_fall == 1` (86 clocks, only in shadow); `window_trip == 1 && pwm_sync_d == 1` (294 clocks, only in shadow); `hiccup_entry == 1 && pwm_sync_d == 1` (407 clocks, only in shadow); `pwm_sync == 1 && hiccup_entry == 1` (467 clocks, only in shadow); `strike_level == 0 && window_trip == 1` (553 clocks, only in shadow); `hiccup_active == 1 && pwm_fall == 1` (2487 clocks, only in shadow); `hiccup_active_d == 1 && pwm_fall == 1` (2489 clocks, only in shadow); `run_active == 0 && pwm_fall == 1` (10345 clocks, only in shadow); `hiccup_active == 1 && pwm_sync_d == 1` (12479 clocks, only in shadow); `hiccup_active_d == 1 && pwm_sync_d == 1` (12516 clocks, only in shadow); `pwm_sync == 1 && hiccup_active_d == 1` (12538 clocks, only in shadow); `run_active == 0 && pwm_sync_d == 1` (51853 clocks, only in shadow)

- input combinations never reached: `hiccup_active == 1 && run_active == 1`; `hiccup_active == 1 && window_trip == 1`; `run_active == 0 && window_trip == 1`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: onehot_group `$onehot0({hiccup_active_d, hiccup_entry, pwm_fall})` (90400; broken at shadow clock 162); onehot_group `$onehot0({hiccup_active_d, hiccup_entry, pwm_sync_d})` (90400; broken at shadow clock 159); counter_bound `clean_counter saturates at 5: from there it only holds or clears` (90005; broken at shadow clock 2571); implies `pwm_sync_d -> run_active` (45075; broken at shadow clock 8); changes_only_when `clean_counter changes only on the clock after !pwm_sync` (5257; broken at shadow clock 159); changes_with `clean_counter changes only on a clock where !pwm_sync_d` (5257; broken at shadow clock 159); changes_only_when `hiccup_entry changes only on the clock after !pwm_sync` (1906; broken at shadow clock 159); changes_only_when `strike_level changes only on the clock after !pwm_sync_d` (1342; broken at shadow clock 160); changes_with `strike_level changes only on a clock where !pwm_sync` (1342; broken at shadow clock 160); mutex `never hiccup_active and pwm_fall together` (118; broken at shadow clock 162); mutex `never hiccup_active and pwm_sync_d together` (118; broken at shadow clock 159); mutex `never hiccup_active_d and pwm_sync together` (117; broken at shadow clock 160); mutex `never hiccup_entry and pwm_sync together` (30; broken at shadow clock 159)

- holds only on the shadow traces: next `run_active |=> !latch_assert` (132813; broken at testbench clock 90368); mutex `never latch_assert and run_active together` (44636; broken at testbench clock 90367); changes_only_when `clean_counter changes only on the clock after !hiccup_active` (5257; broken at testbench clock 173); changes_only_when `clean_counter changes only on the clock after !latch_assert` (5257; broken at testbench clock 90369); changes_with `clean_counter changes only on a clock where !hiccup_active_d` (5257; broken at testbench clock 173); changes_with `clean_counter changes only on a clock where !latch_assert` (5257; broken at testbench clock 90369); changes_only_when `hiccup_entry changes only on the clock after !latch_assert` (1906; broken at testbench clock 25); changes_only_when `strike_level changes only on the clock after !latch_assert` (1342; broken at testbench clock 26); mutex `never hiccup_entry and latch_assert together` (978; broken at testbench clock 25); next `window_trip |=> hiccup_entry` (622; broken at testbench clock 117)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | sticky | `(strike_level == 2'd3) stays true until reset` | 10455 (rises 48) | 3 times | E1, E5, E7 | `$past(rst_n) && (strike_level == 2'd3) |=> (strike_level == 2'd3)` |
| N2 | mutex | `never latch_assert and run_active together` | 44697 | 1 time | E6 | `!(latch_assert && run_active)` |
| N3 | next | `run_active |=> !latch_assert` | 222977 | 1 time | E6 | `$past(rst_n) && run_active |=> !latch_assert` |
| N4 | next | `(strike_level == 2'd3) |=> !hiccup_entry` | 10410 (restated: hiccup_entry as $rose(hiccup_active)) | 2 times | E1, E5 | `$past(rst_n) && (strike_level == 2'd3) |=> !$rose(hiccup_active)` |
| N5 | next | `window_trip |=> hiccup_entry` | 624 (restated: hiccup_entry as $rose(hiccup_active)) | 2 times | E2, E8 | `$past(rst_n) && window_trip |=> $rose(hiccup_active)` |
| N6 | implies | `(strike_level == 2'd3) -> !run_active` | 10455 | 1 time | E6 | `(strike_level == 2'd3) |-> !run_active` |
| N7 | implies | `(strike_level == 2'd0) -> !hiccup_active_d` | 223811 (restated: hiccup_active_d as $past(hiccup_active)) | 2 times | E1, E5 | `$past(rst_n) && (strike_level == 2'd0) |-> !$past(hiccup_active)` |
| N8 | implies | `(strike_level == 2'd3) -> !hiccup_entry` | 10455 (restated: hiccup_entry as $rose(hiccup_active)) | 2 times | E1, E5 | `$past(rst_n) && (strike_level == 2'd3) |-> !$rose(hiccup_active)` |
| N9 | implies | `(strike_level == 2'd0) -> !latch_assert` | 223811 | 3 times | E1, E5, E7 | `(strike_level == 2'd0) |-> !latch_assert` |
| N10 | bounded_response | `window_trip |-> ##[1:5] hiccup_entry` | 624 (delay 5; open 0; restated: hiccup_entry as $rose(hiccup_active)) | 1 time | E3 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(window_trip, 5) && !$past($rose(hiccup_active)) && !$past($rose(hiccup_active), 2) && !$past($rose(hiccup_active), 3) && !$past($rose(hiccup_active), 4)) |-> $rose(hiccup_active)` |
| N11 | bounded_response | `window_trip |-> ##[1:6] hiccup_active_d` | 620 (delay 6; open 0; restated: hiccup_active_d as $past(hiccup_active)) | 1 time | E3 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(window_trip, 6) && !$past($past(hiccup_active)) && !$past($past(hiccup_active), 2) && !$past($past(hiccup_active), 3) && !$past($past(hiccup_active), 4) && !$past($past(hiccup_active), 5)) |-> $past(hiccup_active)` |
| N12 | bounded_response | `(max_strikes == 2'd1) |-> ##[1:2] (strike_level == 2'd3)` | 325 (delay 2; open 512) | 1 time | E9 | `($past(rst_n) && $past(rst_n, 2) && $past((max_strikes == 2'd1), 2) && !$past((strike_level == 2'd3))) |-> (strike_level == 2'd3)` |
| N13 | bounded_response | `latch_assert |-> ##[1:8] (strike_level == 2'd1)` | 19350 (delay 8; open 174) | 2 times | E1, E5 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(latch_assert, 8) && !$past((strike_level == 2'd1)) && !$past((strike_level == 2'd1), 2) && !$past((strike_level == 2'd1), 3) && !$past((strike_level == 2'd1), 4) && !$past((strike_level == 2'd1), 5) && !$past((strike_level == 2'd1), 6) && !$past((strike_level == 2'd1), 7)) |-> (strike_level == 2'd1)` |
| N14 | implies_and | `((max_strikes == 2'd1) && (strike_level == 2'd2)) -> latch_assert` | 243 | 1 time | E4 | `((max_strikes == 2'd1) && (strike_level == 2'd2)) |-> latch_assert` |
| N15 | next_and | `((max_strikes == 2'd1) && (strike_level == 2'd2)) |=> latch_assert` | 242 | 1 time | E4 | `$past(rst_n) && ((max_strikes == 2'd1) && (strike_level == 2'd2)) |=> latch_assert` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 26 (VCD time 530000), 23 clocks into its run of counted clocks after a reset; breaks N1, N4, N7, N8, N9, N13.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active      0   1   1   1   1   0   0   1   1   1   1   0   0   1   1   1   1
run_active         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       2   2   3   3   3   3   3   3   0   0   0   0   0   0   1   1   1
latch_assert       0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
hiccup_active_d    0   0   1   1   1   1   0   0   1   1   1   1   0   0   1   1   1
hiccup_entry       0   1   0   0   0   0   0   1   0   0   0   0   0   1   0   0   0
pwm_sync_d         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_fall           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
clean_counter      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E2** - trace `testbench`, clock 117 (VCD time 2350000), 46 clocks into its run of counted clocks after a reset; breaks N5.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   1   0   1   0   1   0   0   1   0   1   0   1   0   1   0   1
hiccup_active      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active         0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
window_trip        0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
latch_assert       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active_d    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_entry       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d         0   0   1   0   1   0   1   0   0   1   0   1   0   1   0   1   0
pwm_fall           0   0   1   0   1   0   1   0   0   1   0   1   0   1   0   1   0
clean_counter      0   0   0   1   1   2   2   3   0   0   1   1   2   2   3   3   4
```

**E3** - trace `testbench`, clock 124 (VCD time 2490000), 53 clocks into its run of counted clocks after a reset; breaks N10, N11.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   1   0   1   0   1   0   1   0   1   0   0   0   0   0   0   0
hiccup_active      0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
run_active         1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
window_trip        1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       1   1   1   1   1   1   1   1   1   1   1   1   0   0   1   1   1
latch_assert       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active_d    0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
hiccup_entry       0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
pwm_sync_d         0   0   1   0   1   0   1   0   1   0   1   0   0   0   0   0   0
pwm_fall           0   0   1   0   1   0   1   0   1   0   1   0   0   0   0   0   0
clean_counter      3   0   0   1   1   2   2   3   3   4   4   5   5   0   0   0   0
```

**E4** - trace `testbench`, clock 196 (VCD time 3930000), 16 clocks into its run of counted clocks after a reset; breaks N14, N15.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active      0   0   1   1   1   1   0   0   0   1   1   1   1   0   0   1   1
run_active         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   3   1   1   1   1   1   1   1   1   1
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       1   1   1   2   2   2   2   2   2   2   3   3   3   3   3   3   0
latch_assert       0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
hiccup_active_d    1   0   0   1   1   1   1   0   0   0   1   1   1   1   0   0   1
hiccup_entry       0   0   1   0   0   0   0   0   0   1   0   0   0   0   0   1   0
pwm_sync_d         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_fall           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
clean_counter      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E5** - trace `testbench`, clock 204 (VCD time 4090000), 24 clocks into its run of counted clocks after a reset; breaks N1, N4, N7, N8, N9, N13.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active      0   1   1   1   1   0   0   1   1   1   1   0   0   1   1   1   1
run_active         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       2   2   3   3   3   3   3   3   0   0   0   0   0   0   1   1   1
latch_assert       0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
hiccup_active_d    0   0   1   1   1   1   0   0   1   1   1   1   0   0   1   1   1
hiccup_entry       0   1   0   0   0   0   0   1   0   0   0   0   0   1   0   0   0
pwm_sync_d         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_fall           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
clean_counter      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E6** - trace `testbench`, clock 90367 (VCD time 1807350000), 23 clocks into its run of counted clocks after a reset; breaks N2, N3, N6.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   0   0   0   0   0   0   0   1   0   1   0   1   0   1   0   1
hiccup_active      0   0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0
run_active         0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
window_trip        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       2   2   2   3   3   3   3   3   3   3   3   3   3   3   3   3   3
latch_assert       0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1
hiccup_active_d    1   0   0   1   1   1   1   0   0   0   0   0   0   0   0   0   0
hiccup_entry       0   0   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d         0   0   0   0   0   0   0   0   0   1   0   1   0   1   0   1   0
pwm_fall           0   0   0   0   0   0   0   0   0   1   0   1   0   1   0   1   0
clean_counter      0   0   0   0   0   0   0   0   0   0   1   1   2   2   3   3   4
```

**E7** - trace `testbench`, clock 90378 (VCD time 1807570000), 34 clocks into its run of counted clocks after a reset; breaks N1, N9.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   R   R   R   .   .
pwm_sync           0   1   0   1   0   1   0   1   0   0   0   0   0   0   0   0   0
hiccup_active      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active         1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0
window_trip        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0   0
latch_assert       1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
hiccup_active_d    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_entry       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d         1   0   1   0   1   0   1   0   1   0   0   0   0   0   0   0   0
pwm_fall           1   0   1   0   1   0   1   0   1   0   0   0   0   0   0   0   0
clean_counter      1   2   2   3   3   4   4   5   5   5   5   0   0   0   0   0   0
```

**E8** - trace `testbench`, clock 90406 (VCD time 1808130000), 21 clocks into its run of counted clocks after a reset; breaks N5.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   R   R   .
pwm_sync           0   1   0   1   0   1   0   0   0   0   0   0   0   0   0   0   0
hiccup_active      0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
run_active         1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
window_trip        0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       1   1   1   1   1   1   1   1   0   0   0   0   0   1   0   0   0
latch_assert       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active_d    0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
hiccup_entry       0   0   0   0   0   0   0   0   0   0   0   0   1   0   1   1   1
pwm_sync_d         1   0   1   0   1   0   1   0   0   0   0   0   0   0   0   0   0
pwm_fall           1   0   1   0   1   0   1   0   0   0   0   0   0   0   0   0   0
clean_counter      1   2   2   3   3   4   4   5   0   0   0   0   0   0   0   0   0
```

**E9** - trace `shadow_r3`, clock 4809 (VCD time 48100000), 8 clocks into its run of counted clocks after a reset; breaks N12.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   0   1   1   1   1   0   0   0   0   0   1   1   1   1   1   0
hiccup_active      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
clean_run_target   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6
strike_level       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active_d    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_entry       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d         0   0   0   1   1   1   1   0   0   0   0   0   1   1   1   1   1
pwm_fall           0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   1
clean_counter      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```
