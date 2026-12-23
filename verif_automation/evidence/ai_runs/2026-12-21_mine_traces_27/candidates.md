# Trace-mined candidates for `pwm_stats` - 2026-12-21 - commit 1bd7734

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 345 | 339 | 6 | CNT_W=6 |
| shadow | shadow seeds 1-4 | 16010 | 15965 | 45 | CNT_W=5 |
| shadow_r2 | shadow seeds 5-8 | 32012 | 31948 | 64 | CNT_W=5 |
| shadow_r3 | shadow seeds 9-12 | 64016 | 63848 | 168 | CNT_W=5 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `pwm_sync` (input, 1 bit), `duty_count` (output, 5 to 6 bit), `prev_period` (output, 5 to 6 bit), `pwm_fall` (internal, 1 bit), `pwm_rise` (internal, 1 bit), `pwm_sync_d` (internal, 1 bit), `period_counter` (internal, 5 to 6 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| past | 3 | 0 |
| changes_with | 2 | 0 |
| counter_step | 1 | 0 |
| change_follows | 4 | 0 |
| **total** | 10 | 0 |

Not listed: 2 a cause past max_causes; 5 a contrapositive twin; 6 a weaker cause of a listed stability rule; 16 follows from a past relation over an input and the stimulus; 4 implied through another listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | past | `pwm_fall == $fell(pwm_sync)` | 111986 | not expressible: the checker has no pwm_fall |
| M2 | past | `pwm_rise == $rose(pwm_sync)` | 111986 | not expressible: the checker has no pwm_rise |
| M3 | past | `pwm_sync_d == $past(pwm_sync)` | 111986 | `$past(rst_n) |-> (pwm_sync_q == $past(pwm_sync))` |
| M4 | changes_with | `duty_count changes only on a clock where !pwm_sync_d` | 4137 | `($past(rst_n) && $changed(duty_count)) |-> !pwm_sync_q` |
| M5 | changes_with | `prev_period changes only on a clock where pwm_sync_d` | 3703 | `($past(rst_n) && $changed(prev_period)) |-> pwm_sync_q` |
| M6 | counter_step | `period_counter steps only by hold, +1, clear to 0` | 96824 (steps hold 12373, inc 96824, dec 0, clear 2789) | `$past(rst_n) |-> ((dut_period_counter == $past(dut_period_counter)) || (dut_period_counter == $past(dut_period_counter) + 1'b1) || (dut_period_counter == '0))` |
| M7 | change_follows | `duty_count changes only 0 clocks after a change of pwm_fall` | 4137 (delay 0; restated: pwm_fall as ((pwm_sync_q & ~(pwm_sync))) (pwm_fall defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(duty_count)) |-> $changed(((pwm_sync_q & ~(pwm_sync))))` |
| M8 | change_follows | `duty_count changes only 0 clocks after a change of pwm_sync_d` | 4137 (delay 0) | `($past(rst_n) && $changed(duty_count)) |-> $changed(pwm_sync_q)` |
| M9 | change_follows | `prev_period changes only 0 clocks after a change of pwm_sync_d` | 3703 (delay 0) | `($past(rst_n) && $changed(prev_period)) |-> $changed(pwm_sync_q)` |
| M10 | change_follows | `prev_period changes only 0 clocks after a change of pwm_rise` | 3703 (delay 0; restated: pwm_rise as ((~(pwm_sync_q) & pwm_sync)) (pwm_rise defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(prev_period)) |-> $changed(((~(pwm_sync_q) & pwm_sync)))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>6 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | changes_only_when | `duty_count changes only on the clock after pwm_fall` | 4137 | `$past(rst_n) && !((pwm_sync_q & ~(pwm_sync))) |=> $stable(duty_count)` | a_duty_count_stable_otherwise, a_duty_count_captures_on_fall | implied |
| L2 | changes_only_when | `prev_period changes only on the clock after pwm_rise` | 3703 | `$past(rst_n) && !((~(pwm_sync_q) & pwm_sync)) |=> $stable(prev_period)` | a_prev_period_stable_otherwise | implied |
| L3 | changes_need_input | `duty_count changes only within 1 clock of a change of an input` | 4137 | `($past(rst_n) && $past(rst_n, 2) && $changed(duty_count)) |-> ($changed(pwm_sync) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)))` | a_duty_count_stable_otherwise | implied |
| L4 | changes_need_input | `prev_period changes only within 1 clock of a change of an input` | 3703 | `($past(rst_n) && $past(rst_n, 2) && $changed(prev_period)) |-> ($changed(pwm_sync) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)))` | a_prev_period_stable_otherwise | implied |
| L5 | cond_load | `pwm_fall |=> duty_count == $past(period_counter)` | 4333 | `$past(rst_n) && ((pwm_sync_q & ~(pwm_sync))) |=> (duty_count == $past(dut_period_counter))` | a_duty_count_captures_on_fall | implied |
| L6 | cond_load | `pwm_rise |=> prev_period == $past(period_counter)` | 4398 | `$past(rst_n) && ((~(pwm_sync_q) & pwm_sync)) |=> (prev_period == $past(dut_period_counter))` | a_prev_period_captures_on_rise, a_prev_period_stable_otherwise | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `pwm_fall` | internal | 1 | M1 | - | no definition over the checker's ports was found |
| `pwm_rise` | internal | 1 | M2 | - | no definition over the checker's ports was found |

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_with `duty_count changes only on a clock where !pwm_sync` (4137; broken at shadow clock 1131)

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
