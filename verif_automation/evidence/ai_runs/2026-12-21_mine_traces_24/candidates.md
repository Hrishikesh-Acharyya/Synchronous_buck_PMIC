# Trace-mined candidates for `strike_counter` - 2026-12-21 - commit 686ab6c

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 90442 | 90400 | 42 | CLEAN_RUN_W=4, STRIKE_W=2 |
| testbench_dut_pkg | testbench seeds 1 | 90442 | 90400 | 42 | CLEAN_RUN_W=19, STRIKE_W=2 |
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
| past | 3 | 0 |
| implies | 1 | 2 |
| mutex | 3 | 1 |
| next | 0 | 1 |
| bounded_response | 0 | 5 |
| changes_only_when | 1 | 0 |
| changes_with | 2 | 0 |
| changes_need_input | 2 | 0 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| implies_and | 12 | 0 |
| next_and | 8 | 1 |
| cond_const | 1 | 0 |
| cond_step | 1 | 0 |
| **total** | 38 | 10 |

Not listed: 2 a cause past max_causes; 8 a contrapositive twin; 1 a count's step already said by a cond_step rule; 1 a differential rule that holds on the other kind when tested directly; 8 a next or bounded rule whose consequent is an input; 1 a next rule implied by a same-clock rule and a sticky one; 8 a three-signal rule merged into one over a set of values; 5 a weaker cause of a listed stability rule; 2 an eventually rule from a configuration input's level; 22 follows from a past relation over an input and the stimulus; 6 implied through another listed implication; 8 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `clean_counter <= 45000` | 418383 (distinct 45001; numeric bound over traces built with different parameters) | `dut_clean_counter <= 45000` |
| M2 | le | `clean_counter <= clean_run_target` | 418383 (strict 236377) | `dut_clean_counter <= clean_run_target` |
| M3 | past | `hiccup_active_d == $past(hiccup_active)` | 417389 | `$past(rst_n) |-> (hiccup_active_q == $past(hiccup_active))` |
| M4 | past | `hiccup_entry == $rose(hiccup_active)` | 417389 | not expressible: the checker has no hiccup_entry |
| M5 | past | `pwm_fall == $fell(pwm_sync)` | 417389 | not expressible: the checker has no pwm_fall |
| M6 | implies | `(strike_level == 2'd3) -> latch_assert` | 10512 | `(strike_level == 2'd3) |-> latch_assert` |
| M7 | mutex | `never hiccup_active_d and run_active together` | 25502 | `!(hiccup_active_q && run_active)` |
| M8 | mutex | `never hiccup_active_d and window_trip together` | 628 | `!(hiccup_active_q && window_trip)` |
| M9 | mutex | `never hiccup_entry and window_trip together` | 628 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && out_of_reset |-> (!($rose(hiccup_active) && window_trip))` |
| M10 | changes_only_when | `hiccup_active_d changes only on the clock after !run_active` | 1950 | `$past(rst_n) && run_active |=> $stable(hiccup_active_q)` |
| M11 | changes_with | `latch_assert changes only on a clock where hiccup_active` | 170 | `($past(rst_n) && $changed(latch_assert)) |-> hiccup_active` |
| M12 | changes_with | `hiccup_active_d changes only on a clock where !run_active` | 1950 | `($past(rst_n) && $changed(hiccup_active_q)) |-> !run_active` |
| M13 | changes_need_input | `strike_level changes only within 2 clocks of a change of an input` | 1264 (delay 2) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $changed(strike_level)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)) || ($past(pwm_sync, 2) != $past(pwm_sync, 3)) || ($past(hiccup_active, 2) != $past(hiccup_active, 3)) || ($past(run_active, 2) != $past(run_active, 3)) || ($past(window_trip, 2) != $past(window_trip, 3)) || ($past(max_strikes, 2) != $past(max_strikes, 3)) || ($past(clean_run_target, 2) != $past(clean_run_target, 3)))` |
| M14 | changes_need_input | `clean_counter changes only within 1 clock of a change of an input` | 50319 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(dut_clean_counter)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)))` |
| M15 | counter_step | `clean_counter steps only by hold, +1, clear to 0` | 49576 (steps hold 367070, inc 49576, dec 0, clear 743) | `$past(rst_n) |-> ((dut_clean_counter == $past(dut_clean_counter)) || (dut_clean_counter == $past(dut_clean_counter) + 1'b1) || (dut_clean_counter == '0))` |
| M16 | counter_bound | `clean_counter saturates at 45000: from there it only holds or clears` | 99838 (held 99838; numeric bound over traces built with different parameters) | `($past(rst_n) && ($past(dut_clean_counter) == 45000)) |-> ((dut_clean_counter == 45000) || (dut_clean_counter == '0))` |
| M17 | implies_and | `(run_active && (max_strikes inside {2'd1, 2'd2})) -> !latch_assert` | 39347 | `(run_active && (max_strikes inside {2'd1, 2'd2})) |-> !latch_assert` |
| M18 | implies_and | `(window_trip && (max_strikes == 2'd1)) -> (strike_level == 2'd0)` | 49 | `(window_trip && (max_strikes == 2'd1)) |-> (strike_level == 2'd0)` |
| M19 | implies_and | `((max_strikes == 2'd2) && (strike_level == 2'd0)) -> !latch_assert` | 28151 | `((max_strikes == 2'd2) && (strike_level == 2'd0)) |-> !latch_assert` |
| M20 | implies_and | `(run_active && (strike_level == 2'd2)) -> !latch_assert` | 2788 | `(run_active && (strike_level == 2'd2)) |-> !latch_assert` |
| M21 | implies_and | `(window_trip && (strike_level inside {2'd0, 2'd1, 2'd2})) -> !latch_assert` | 627 | `(window_trip && (strike_level inside {2'd0, 2'd1, 2'd2})) |-> !latch_assert` |
| M22 | implies_and | `(pwm_sync && window_trip) -> !latch_assert` | 302 | `(pwm_sync && window_trip) |-> !latch_assert` |
| M23 | implies_and | `(window_trip && (max_strikes inside {2'd1, 2'd2})) -> !latch_assert` | 183 | `(window_trip && (max_strikes inside {2'd1, 2'd2})) |-> !latch_assert` |
| M24 | implies_and | `(pwm_sync && hiccup_entry) -> !latch_assert` | 467 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && out_of_reset && (pwm_sync && $rose(hiccup_active)) |-> !latch_assert` |
| M25 | implies_and | `((max_strikes == 2'd2) && hiccup_entry) -> !latch_assert` | 216 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && out_of_reset && ((max_strikes == 2'd2) && $rose(hiccup_active)) |-> !latch_assert` |
| M26 | implies_and | `(window_trip && pwm_fall) -> !latch_assert` | 61 (restated: pwm_fall as $fell(pwm_sync)) | `$past(rst_n) && out_of_reset && (window_trip && $fell(pwm_sync)) |-> !latch_assert` |
| M27 | implies_and | `((strike_level == 2'd2) && hiccup_entry) -> !latch_assert` | 52 (restated: hiccup_entry as $rose(hiccup_active)) | `$past(rst_n) && out_of_reset && ((strike_level == 2'd2) && $rose(hiccup_active)) |-> !latch_assert` |
| M28 | implies_and | `(hiccup_entry && pwm_fall) -> !latch_assert` | 86 (restated: hiccup_entry as $rose(hiccup_active), pwm_fall as $fell(pwm_sync)) | `$past(rst_n) && out_of_reset && ($rose(hiccup_active) && $fell(pwm_sync)) |-> !latch_assert` |
| M29 | next_and | `(run_active && (max_strikes inside {2'd1, 2'd2})) |=> !latch_assert` | 39191 | `$past(rst_n) && (run_active && (max_strikes inside {2'd1, 2'd2})) |=> !latch_assert` |
| M30 | next_and | `(window_trip && (max_strikes == 2'd1)) |=> (strike_level == 2'd0)` | 49 | `$past(rst_n) && (window_trip && (max_strikes == 2'd1)) |=> (strike_level == 2'd0)` |
| M31 | next_and | `((max_strikes == 2'd2) && (strike_level == 2'd0)) |=> !latch_assert` | 28036 | `$past(rst_n) && ((max_strikes == 2'd2) && (strike_level == 2'd0)) |=> !latch_assert` |
| M32 | next_and | `(run_active && (strike_level == 2'd2)) |=> !latch_assert` | 2774 | `$past(rst_n) && (run_active && (strike_level == 2'd2)) |=> !latch_assert` |
| M33 | next_and | `(window_trip && (strike_level inside {2'd0, 2'd1, 2'd2})) |=> !latch_assert` | 625 | `$past(rst_n) && (window_trip && (strike_level inside {2'd0, 2'd1, 2'd2})) |=> !latch_assert` |
| M34 | next_and | `(pwm_sync && window_trip) |=> !latch_assert` | 302 | `$past(rst_n) && (pwm_sync && window_trip) |=> !latch_assert` |
| M35 | next_and | `(window_trip && (max_strikes inside {2'd1, 2'd2})) |=> !latch_assert` | 182 | `$past(rst_n) && (window_trip && (max_strikes inside {2'd1, 2'd2})) |=> !latch_assert` |
| M36 | next_and | `(window_trip && pwm_fall) |=> !latch_assert` | 61 (restated: pwm_fall as $fell(pwm_sync)) | `out_of_reset && $past(out_of_reset) && $past(rst_n) && (window_trip && $fell(pwm_sync)) |=> (!(out_of_reset) || (!latch_assert))` |
| M37 | cond_const | `hiccup_active_d -> clean_counter == 0` | 25502 | `hiccup_active_q |-> (dut_clean_counter == 0)` |
| M38 | cond_step | `((strike_level == 2'd1) && pwm_fall) |=> clean_counter == $past(clean_counter) + 1 or 0` | 51964 (restated: pwm_fall as $fell(pwm_sync)) | `out_of_reset && $past(out_of_reset) && $past(rst_n) && ((strike_level == 2'd1) && $fell(pwm_sync)) |=> (!(out_of_reset && $past(out_of_reset)) || (((dut_clean_counter == $past(dut_clean_counter) + 1'b1) || (dut_clean_counter == '0))))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>14 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | past | `pwm_sync_d == $past(pwm_sync)` | 417389 | `$past(rst_n) |-> (dut_pwm_sync_d == $past(pwm_sync))` | a_pwm_sync_d_is_last_pwm_sync | implied but after an unsampled reset pulse |
| L2 | mutex | `never hiccup_entry and run_active together` | 1038 | `$past(rst_n) && out_of_reset |-> (!($rose(hiccup_active) && run_active))` | a_contract_states_exclusive | implied |
| L3 | sticky | `latch_assert stays true until reset` | 44830 | `$past(rst_n) && latch_assert |=> latch_assert` | a_latch_held | implied but after an unsampled reset pulse |
| L4 | changes_only_when | `latch_assert changes only on the clock after hiccup_entry` | 170 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && !$rose(hiccup_active) |=> (!(out_of_reset && $past(out_of_reset)) || ($stable(latch_assert)))` | a_latch_held, a_latch_earned | implied |
| L5 | changes_with | `latch_assert changes only on a clock where hiccup_active_d` | 170 | `($past(rst_n) && $changed(latch_assert)) |-> hiccup_active_q` | a_latch_held, a_latch_earned | implied but after an unsampled reset pulse |
| L6 | changes_need_input | `latch_assert changes only within 1 clock of a change of an input` | 169 | `($past(rst_n) && $past(rst_n, 2) && $changed(latch_assert)) |-> ($changed(pwm_sync) || $changed(hiccup_active) || $changed(run_active) || $changed(window_trip) || $changed(max_strikes) || $changed(clean_run_target) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(hiccup_active, 1) != $past(hiccup_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(max_strikes, 1) != $past(max_strikes, 2)) || ($past(clean_run_target, 1) != $past(clean_run_target, 2)))` | a_latch_held, a_latch_earned | implied but after an unsampled reset pulse |
| L7 | counter_step | `strike_level steps only by hold, +1, clear to 0` | 1033 | `$past(rst_n) |-> ((strike_level == $past(strike_level)) || (strike_level == $past(strike_level) + 1'b1) || (strike_level == '0))` | a_level_moves_by_known_path | implied |
| L8 | next_and | `((max_strikes == 2'd1) && hiccup_entry) |=> latch_assert` | 73 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && ((max_strikes == 2'd1) && $rose(hiccup_active)) |=> (!(out_of_reset) || (latch_assert))` | a_last_strike_trips | implied |
| L9 | next_and | `((strike_level == 2'd0) && hiccup_entry) |=> (strike_level == 2'd1)` | 782 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && ((strike_level == 2'd0) && $rose(hiccup_active)) |=> (!(out_of_reset) || ((strike_level == 2'd1)))` | a_strike_per_entry | implied |
| L10 | next_and | `((strike_level == 2'd1) && hiccup_entry) |=> (strike_level == 2'd2)` | 193 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && ((strike_level == 2'd1) && $rose(hiccup_active)) |=> (!(out_of_reset) || ((strike_level == 2'd2)))` | a_strike_per_entry | implied |
| L11 | next_and | `((strike_level == 2'd2) && hiccup_entry) |=> latch_assert` | 52 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && ((strike_level == 2'd2) && $rose(hiccup_active)) |=> (!(out_of_reset) || (latch_assert))` | a_last_strike_trips | implied |
| L12 | change_follows | `latch_assert changes only 0 clocks after a change of strike_level` | 170 | `($past(rst_n) && $changed(latch_assert)) |-> $changed(strike_level)` | a_latch_held, a_latch_earned, a_strike_per_entry | implied but after an unsampled reset pulse |
| L13 | change_follows | `latch_assert changes only 0 clocks after a change of hiccup_active_d` | 170 | `($past(rst_n) && $changed(latch_assert)) |-> $changed(hiccup_active_q)` | a_latch_held, a_latch_earned | implied but after an unsampled reset pulse |
| L14 | cond_step | `(!latch_assert && hiccup_entry) |=> strike_level == $past(strike_level) + 1` | 1021 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && (!latch_assert && $rose(hiccup_active)) |=> (!(out_of_reset && $past(out_of_reset)) || (((strike_level == $past(strike_level) + 1'b1))))` | a_strike_per_entry | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `hiccup_entry` | internal | 1 | M4 | - | no definition over the checker's ports was found |
| `pwm_fall` | internal | 1 | M5 | - | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- two values together on at most 2 counted clocks: `latch_assert == 1 && window_trip == 1` (1 clock, testbench_dut_pkg clock 116); `strike_level == 3 && window_trip == 1` (1 clock, testbench_dut_pkg clock 116)

- two values together in only one kind of trace: `strike_level == 3 && hiccup_entry == 1` (5 clocks, only in testbench); `latch_assert == 1 && hiccup_entry == 1` (11 clocks, only in testbench); `strike_level == 2 && window_trip == 1` (15 clocks, only in shadow); `strike_level == 0 && hiccup_active_d == 1` (20 clocks, only in testbench); `strike_level == 3 && run_active == 1` (42 clocks, only in testbench); `strike_level == 0 && latch_assert == 1` (55 clocks, only in testbench); `window_trip == 1 && pwm_fall == 1` (61 clocks, only in shadow); `latch_assert == 1 && run_active == 1` (72 clocks, only in testbench); `hiccup_entry == 1 && pwm_fall == 1` (86 clocks, only in shadow); `window_trip == 1 && pwm_sync_d == 1` (294 clocks, only in shadow); `hiccup_entry == 1 && pwm_sync_d == 1` (407 clocks, only in shadow); `pwm_sync == 1 && hiccup_entry == 1` (467 clocks, only in shadow); `strike_level == 0 && window_trip == 1` (553 clocks, only in shadow); `hiccup_active == 1 && pwm_fall == 1` (2487 clocks, only in shadow); `hiccup_active_d == 1 && pwm_fall == 1` (2489 clocks, only in shadow); `run_active == 0 && pwm_fall == 1` (10345 clocks, only in shadow); `hiccup_active == 1 && pwm_sync_d == 1` (12479 clocks, only in shadow); `hiccup_active_d == 1 && pwm_sync_d == 1` (12516 clocks, only in shadow); `pwm_sync == 1 && hiccup_active_d == 1` (12538 clocks, only in shadow); `run_active == 0 && pwm_sync_d == 1` (51853 clocks, only in shadow)

- input combinations never reached: `hiccup_active == 1 && run_active == 1`; `hiccup_active == 1 && window_trip == 1`; `run_active == 0 && window_trip == 1`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: le `strike_level <= clean_run_target` (180800; broken at shadow clock 6676); onehot_group `$onehot0({hiccup_active_d, hiccup_entry, pwm_fall})` (180800; broken at shadow clock 162); onehot_group `$onehot0({hiccup_active_d, hiccup_entry, pwm_sync_d})` (180800; broken at shadow clock 159); implies `pwm_sync_d -> run_active` (90150; broken at shadow clock 8); changes_only_when `clean_counter changes only on the clock after !pwm_sync` (50319; broken at shadow clock 159); changes_with `clean_counter changes only on a clock where !pwm_sync_d` (50319; broken at shadow clock 159); changes_only_when `hiccup_entry changes only on the clock after !pwm_sync` (1964; broken at shadow clock 159); changes_only_when `strike_level changes only on the clock after !pwm_sync_d` (1373; broken at shadow clock 160); changes_with `strike_level changes only on a clock where !pwm_sync` (1373; broken at shadow clock 160); mutex `never hiccup_active and pwm_fall together` (236; broken at shadow clock 162); mutex `never hiccup_active and pwm_sync_d together` (236; broken at shadow clock 159); mutex `never hiccup_active_d and pwm_sync together` (234; broken at shadow clock 160); mutex `never hiccup_entry and pwm_sync together` (60; broken at shadow clock 159)

- holds only on the shadow traces: next `run_active |=> !latch_assert` (132813; broken at testbench clock 90368); changes_only_when `clean_counter changes only on the clock after !hiccup_active` (50319; broken at testbench clock 173); changes_only_when `clean_counter changes only on the clock after !latch_assert` (50319; broken at testbench clock 90369); changes_with `clean_counter changes only on a clock where !hiccup_active_d` (50319; broken at testbench clock 173); changes_with `clean_counter changes only on a clock where !latch_assert` (50319; broken at testbench clock 90369); mutex `never latch_assert and run_active together` (44636; broken at testbench clock 90367); counter_bound `clean_counter saturates at 8: from there it only holds or clears` (9828; broken at testbench_dut_pkg clock 312); changes_only_when `hiccup_entry changes only on the clock after !latch_assert` (1964; broken at testbench clock 25); changes_only_when `strike_level changes only on the clock after !latch_assert` (1373; broken at testbench clock 26); mutex `never hiccup_entry and latch_assert together` (978; broken at testbench clock 25); mutex `never latch_assert and window_trip together` (624; broken at testbench_dut_pkg clock 116); next `window_trip |=> hiccup_entry` (622; broken at testbench clock 117)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | mutex | `never latch_assert and window_trip together` | 628 | 1 time | E6 | `!(latch_assert && window_trip)` |
| N2 | next | `window_trip |=> !latch_assert` | 626 | 1 time | E6 | `$past(rst_n) && window_trip |=> !latch_assert` |
| N3 | implies | `(strike_level == 2'd3) -> !window_trip` | 10512 | 1 time | E6 | `(strike_level == 2'd3) |-> !window_trip` |
| N4 | implies | `(strike_level == 2'd3) -> !run_active` | 10512 | 3 times | E3, E5, E11 | `(strike_level == 2'd3) |-> !run_active` |
| N5 | bounded_response | `window_trip |-> ##[1:6] (strike_level == 2'd1)` | 607 (delay 6; open 0) | 1 time | E7 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(window_trip, 6) && !$past((strike_level == 2'd1)) && !$past((strike_level == 2'd1), 2) && !$past((strike_level == 2'd1), 3) && !$past((strike_level == 2'd1), 4) && !$past((strike_level == 2'd1), 5)) |-> (strike_level == 2'd1)` |
| N6 | bounded_response | `(max_strikes == 2'd1) |-> ##[1:2] (strike_level == 2'd3)` | 332 (delay 2; open 512) | 1 time | E4 | `($past(rst_n) && $past(rst_n, 2) && $past((max_strikes == 2'd1), 2) && !$past((strike_level == 2'd3))) |-> (strike_level == 2'd3)` |
| N7 | bounded_response | `window_trip |-> ##[1:5] hiccup_entry` | 626 (delay 5; open 0; restated: hiccup_entry as $rose(hiccup_active)) | 2 times | E1, E7 | `out_of_reset && $past(out_of_reset) && $past(out_of_reset, 2) && $past(out_of_reset, 3) && $past(out_of_reset, 4) && $past(out_of_reset, 5) && ($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(window_trip, 5) && !$past($rose(hiccup_active)) && !$past($rose(hiccup_active), 2) && !$past($rose(hiccup_active), 3) && !$past($rose(hiccup_active), 4)) |-> $rose(hiccup_active)` |
| N8 | bounded_response | `window_trip |-> ##[1:6] hiccup_active_d` | 622 (delay 6; open 0) | 2 times | E1, E7 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(window_trip, 6) && !$past(hiccup_active_q) && !$past(hiccup_active_q, 2) && !$past(hiccup_active_q, 3) && !$past(hiccup_active_q, 4) && !$past(hiccup_active_q, 5)) |-> hiccup_active_q` |
| N9 | bounded_response | `latch_assert |-> ##[1:8] hiccup_active_d` | 306 (delay 8; open 489) | 3 times | E6, E8, E9 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(latch_assert, 8) && !$past(hiccup_active_q) && !$past(hiccup_active_q, 2) && !$past(hiccup_active_q, 3) && !$past(hiccup_active_q, 4) && !$past(hiccup_active_q, 5) && !$past(hiccup_active_q, 6) && !$past(hiccup_active_q, 7)) |-> hiccup_active_q` |
| N10 | next_and | `((max_strikes == 2'd1) && (strike_level == 2'd2)) |=> latch_assert` | 244 | 2 times | E2, E10 | `$past(rst_n) && ((max_strikes == 2'd1) && (strike_level == 2'd2)) |=> latch_assert` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 124 (VCD time 2490000), 53 clocks into its run of counted clocks after a reset; breaks N7, N8.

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

**E2** - trace `testbench`, clock 197 (VCD time 3950000), 17 clocks into its run of counted clocks after a reset; breaks N10.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
hiccup_active      0   1   1   1   1   0   0   0   1   1   1   1   0   0   1   1   1
run_active         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
max_strikes        3   3   3   3   3   3   3   1   1   1   1   1   1   1   1   1   1
clean_run_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
strike_level       1   1   2   2   2   2   2   2   2   3   3   3   3   3   3   0   0
latch_assert       0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
hiccup_active_d    0   0   1   1   1   1   0   0   0   1   1   1   1   0   0   1   1
hiccup_entry       0   1   0   0   0   0   0   0   1   0   0   0   0   0   1   0   0
pwm_sync_d         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_fall           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
clean_counter      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E3** - trace `testbench`, clock 90367 (VCD time 1807350000), 23 clocks into its run of counted clocks after a reset; breaks N4.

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

**E4** - trace `shadow_r3`, clock 4809 (VCD time 48100000), 8 clocks into its run of counted clocks after a reset; breaks N6.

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

**E5** - trace `testbench_dut_pkg`, clock 110 (VCD time 2210000), 39 clocks into its run of counted clocks after a reset; breaks N4.

```
                    -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync             0     0     0     0     0     0     0     0     1     0     1     0     1     0     0     1     0
hiccup_active        0     0     1     1     1     1     0     0     0     0     0     0     0     0     0     0     0
run_active           1     0     0     0     0     0     0     0     1     1     1     1     1     1     1     1     1
window_trip          0     0     0     0     0     0     0     0     0     0     0     0     0     0     1     0     0
max_strikes          3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3
clean_run_target 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000
strike_level         2     2     2     3     3     3     3     3     3     3     3     3     3     3     3     3     3
latch_assert         0     0     0     1     1     1     1     1     1     1     1     1     1     1     1     1     1
hiccup_active_d      0     0     0     1     1     1     1     0     0     0     0     0     0     0     0     0     0
hiccup_entry         0     0     1     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d           0     0     0     0     0     0     0     0     0     1     0     1     0     1     0     0     1
pwm_fall             0     0     0     0     0     0     0     0     0     1     0     1     0     1     0     0     1
clean_counter        7     7     0     0     0     0     0     0     0     0     1     1     2     2     3     0     0
```

**E6** - trace `testbench_dut_pkg`, clock 116 (VCD time 2330000), 45 clocks into its run of counted clocks after a reset; breaks N1, N2, N3, N9.

```
                    -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync             0     0     1     0     1     0     1     0     0     1     0     1     0     1     0     1     0
hiccup_active        0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
run_active           0     0     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
window_trip          0     0     0     0     0     0     0     0     1     0     0     0     0     0     0     0     0
max_strikes          3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3
clean_run_target 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000
strike_level         3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3
latch_assert         1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
hiccup_active_d      1     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
hiccup_entry         0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d           0     0     0     1     0     1     0     1     0     0     1     0     1     0     1     0     1
pwm_fall             0     0     0     1     0     1     0     1     0     0     1     0     1     0     1     0     1
clean_counter        0     0     0     0     1     1     2     2     3     0     0     1     1     2     2     3     3
```

**E7** - trace `testbench_dut_pkg`, clock 124 (VCD time 2490000), 53 clocks into its run of counted clocks after a reset; breaks N5, N7, N8.

```
                    -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync             0     1     0     1     0     1     0     1     0     1     0     0     0     0     0     0     0
hiccup_active        0     0     0     0     0     0     0     0     0     0     0     0     0     1     1     1     1
run_active           1     1     1     1     1     1     1     1     1     1     1     1     0     0     0     0     0
window_trip          1     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
max_strikes          3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3
clean_run_target 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000
strike_level         3     3     3     3     3     3     3     3     3     3     3     3     3     3     0     0     0
latch_assert         1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
hiccup_active_d      0     0     0     0     0     0     0     0     0     0     0     0     0     0     1     1     1
hiccup_entry         0     0     0     0     0     0     0     0     0     0     0     0     0     1     0     0     0
pwm_sync_d           0     0     1     0     1     0     1     0     1     0     1     0     0     0     0     0     0
pwm_fall             0     0     1     0     1     0     1     0     1     0     1     0     0     0     0     0     0
clean_counter        3     0     0     1     1     2     2     3     3     4     4     5     5     0     0     0     0
```

**E8** - trace `testbench_dut_pkg`, clock 141 (VCD time 2830000), 70 clocks into its run of counted clocks after a reset; breaks N9.

```
                    -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync             0     0     1     0     1     0     1     0     0     0     0     1     0     1     0     1     0
hiccup_active        0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
run_active           0     0     1     1     1     1     1     1     1     0     0     1     1     1     1     1     1
window_trip          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
max_strikes          3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3
clean_run_target 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000
strike_level         0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
latch_assert         1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
hiccup_active_d      1     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
hiccup_entry         0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d           0     0     0     1     0     1     0     1     0     0     0     0     1     0     1     0     1
pwm_fall             0     0     0     1     0     1     0     1     0     0     0     0     1     0     1     0     1
clean_counter        0     0     0     0     1     1     2     2     3     3     0     0     0     1     1     2     2
```

**E9** - trace `testbench_dut_pkg`, clock 168 (VCD time 3370000), 97 clocks into its run of counted clocks after a reset; breaks N9.

```
                    -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync             0     0     1     0     1     0     1     0     1     0     1     0     0     0     0     0     0
hiccup_active        0     0     0     0     0     0     0     0     0     0     0     0     1     1     1     1     0
run_active           0     0     1     1     1     1     1     1     1     1     1     1     0     0     0     0     0
window_trip          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
max_strikes          3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3
clean_run_target 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000
strike_level         1     1     1     1     1     1     1     1     1     1     1     1     1     2     2     2     2
latch_assert         1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
hiccup_active_d      1     0     0     0     0     0     0     0     0     0     0     0     0     1     1     1     1
hiccup_entry         0     0     0     0     0     0     0     0     0     0     0     0     1     0     0     0     0
pwm_sync_d           0     0     0     1     0     1     0     1     0     1     0     1     0     0     0     0     0
pwm_fall             0     0     0     1     0     1     0     1     0     1     0     1     0     0     0     0     0
clean_counter        0     0     0     0     1     1     2     2     3     3     4     4     5     0     0     0     0
```

**E10** - trace `testbench_dut_pkg`, clock 197 (VCD time 3950000), 17 clocks into its run of counted clocks after a reset; breaks N10.

```
                    -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync             0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
hiccup_active        0     1     1     1     1     0     0     0     1     1     1     1     0     0     1     1     1
run_active           0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
window_trip          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
max_strikes          3     3     3     3     3     3     3     1     1     1     1     1     1     1     1     1     1
clean_run_target 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000
strike_level         1     1     2     2     2     2     2     2     2     3     3     3     3     3     3     0     0
latch_assert         0     0     0     0     0     0     0     0     0     1     1     1     1     1     1     1     1
hiccup_active_d      0     0     1     1     1     1     0     0     0     1     1     1     1     0     0     1     1
hiccup_entry         0     1     0     0     0     0     0     0     1     0     0     0     0     0     1     0     0
pwm_sync_d           0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_fall             0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
clean_counter        0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
```

**E11** - trace `testbench_dut_pkg`, clock 90367 (VCD time 1807350000), 23 clocks into its run of counted clocks after a reset; breaks N4.

```
                    -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync             0     0     0     0     0     0     0     0     1     0     1     0     1     0     1     0     1
hiccup_active        0     0     1     1     1     1     0     0     0     0     0     0     0     0     0     0     0
run_active           0     0     0     0     0     0     0     0     1     1     1     1     1     1     1     1     1
window_trip          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
max_strikes          3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3     3
clean_run_target 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000 45000
strike_level         2     2     2     3     3     3     3     3     3     3     3     3     3     3     3     3     3
latch_assert         0     0     0     1     1     1     1     1     1     1     1     1     1     1     1     1     1
hiccup_active_d      1     0     0     1     1     1     1     0     0     0     0     0     0     0     0     0     0
hiccup_entry         0     0     1     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d           0     0     0     0     0     0     0     0     0     1     0     1     0     1     0     1     0
pwm_fall             0     0     0     0     0     0     0     0     0     1     0     1     0     1     0     1     0
clean_counter        0     0     0     0     0     0     0     0     0     0     1     1     2     2     3     3     4
```
