# Trace-mined candidates for `pwm_mask` - 2026-12-21 - commit d5a3141

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 294 | 285 | 9 | ON_TIME_W=7 |
| shadow | shadow seeds 1-4 | 16014 | 15962 | 52 | ON_TIME_W=7 |
| shadow_r2 | shadow seeds 5-8 | 32013 | 31926 | 87 | ON_TIME_W=7 |
| shadow_r3 | shadow seeds 9-12 | 64017 | 63856 | 161 | ON_TIME_W=7 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `pwm_sync` (input, 1 bit), `max_on_counts` (input, 7 bit), `pwm_out` (output, 1 bit), `run_counter` (internal, 7 bit), `pulse_allowed` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| next | 2 | 0 |
| holds_until | 2 | 0 |
| changes_with | 1 | 0 |
| counter_bound | 1 | 0 |
| **total** | 7 | 0 |

Not listed: 1 over inputs alone (stimulus, not design).

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `pulse_allowed == $past((pwm_sync ? ((run_counter < max_on_counts) ? 1 : 0) : 1))` (since: its RTL expression, confirmed on every counted clock).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `run_counter <= 96` | 112029 (distinct 97) | `dut_run_counter <= 7'd96` |
| M2 | next | `!pwm_sync |=> pulse_allowed` | 55288 (restated: pulse_allowed as $past((pwm_sync ? ((dut_run_counter < max_on_counts) ? 1 : 0) : 1)) (pulse_allowed defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M3 | next | `!pulse_allowed |=> !pwm_out` | 19028 (restated: pulse_allowed as $past((pwm_sync ? ((dut_run_counter < max_on_counts) ? 1 : 0) : 1)) (pulse_allowed defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M4 | holds_until | `!pwm_out, once true, ends only on the clock after pulse_allowed` | 72411 (ends 4790; restated: pulse_allowed as $past((pwm_sync ? ((dut_run_counter < max_on_counts) ? 1 : 0) : 1)) (pulse_allowed defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M5 | holds_until | `pulse_allowed, once true, ends only on the clock after pwm_sync` | 92979 (ends 2100; restated: pulse_allowed as $past((pwm_sync ? ((dut_run_counter < max_on_counts) ? 1 : 0) : 1)) (pulse_allowed defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M6 | changes_with | `run_counter changes only on a clock where pulse_allowed` | 42256 (restated: pulse_allowed as $past((pwm_sync ? ((dut_run_counter < max_on_counts) ? 1 : 0) : 1)) (pulse_allowed defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M7 | counter_bound | `run_counter saturates at 96: from there it only holds or clears` | 48 (held 48) | `($past(rst_n) && ($past(dut_run_counter) == 7'd96)) |-> ((dut_run_counter == 7'd96) || (dut_run_counter == '0))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>3 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | next | `!pwm_sync |=> !pwm_out` | 55288 | `$past(rst_n) && !pwm_sync |=> !pwm_out` | a_mask_doesnt_produce_pwm | implied |
| L2 | holds_until | `!pwm_out, once true, ends only on the clock after pwm_sync` | 72411 | `$past(rst_n) && !pwm_out && !pwm_sync |=> !pwm_out` | a_mask_doesnt_produce_pwm | implied |
| L3 | counter_step | `run_counter steps only by hold, +1, clear to 0` | 37567 | `$past(rst_n) |-> ((dut_run_counter == $past(dut_run_counter)) || (dut_run_counter == $past(dut_run_counter) + 1'b1) || (dut_run_counter == '0))` | a_run_counter_steps | implied |

</details>

## Stimulus pace

Since: candidates that most likely say only how the stimulus is paced: the same rule holds on an input that drives the signal (its changes follow that input's), so the traces cannot tell the design's rule from the stimulus's pace. Listed apart and not judged; a shadow profile with a faster or slower input is what would tell them apart.

<details><summary>1 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Why |
|---|---|---|---:|---|---|
| P1 | after_reset | `pulse_allowed holds on the first 2 clocks after every reset release` | 124 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined | no input moved in the first 2 clocks after any reset release |

</details>

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: pulse_width `pwm_out is high at least 3 clocks at a time` (13; broken at shadow clock 6); min_gap `pwm_out stays low at least 4 clocks between pulses` (10; broken at shadow clock 574)

- holds only on the shadow traces: range `run_counter <= 30` (111744; broken at testbench clock 185)

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
