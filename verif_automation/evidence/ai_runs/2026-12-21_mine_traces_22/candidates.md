# Trace-mined candidates for `timestamp` - 2026-12-21 - commit cc25acf

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 156 | 147 | 9 | PRESCALE_VAL=5, TIMESTAMP_W=4, PRESCALAR_W=3 |
| shadow | shadow seeds 1-4 | 16010 | 15983 | 27 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |
| shadow_r2 | shadow seeds 5-8 | 32012 | 31947 | 65 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |
| shadow_r3 | shadow seeds 9-12 | 64016 | 63947 | 69 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `timestamp_ms` (output, 4 to 6 bit), `prescalar` (internal, 3 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| counter_step | 1 | 0 |
| **total** | 1 | 0 |

Not listed: 5 a counter's value recurring (its steps say it).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | counter_step | `prescalar steps only by +1, clear to 0` | 89595 (steps hold 0, inc 89595, dec 0, clear 22365) | `$past(rst_n) |-> ((dut_prescalar == $past(dut_prescalar) + 1'b1) || (dut_prescalar == '0))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>10 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | range | `prescalar <= 4` | 112024 | `dut_prescalar <= 3'd4` | a_prescalar_in_range | implied |
| L2 | next | `(prescalar == 3'd0) |=> (prescalar == 3'd1)` | 22413 | `$past(rst_n) && (dut_prescalar == 3'd0) |=> (dut_prescalar == 3'd1)` | a_prescalar_advances_by_one | implied |
| L3 | next | `(prescalar == 3'd1) |=> (prescalar == 3'd2)` | 22409 | `$past(rst_n) && (dut_prescalar == 3'd1) |=> (dut_prescalar == 3'd2)` | a_prescalar_advances_by_one | implied |
| L4 | next | `(prescalar == 3'd2) |=> (prescalar == 3'd3)` | 22394 | `$past(rst_n) && (dut_prescalar == 3'd2) |=> (dut_prescalar == 3'd3)` | a_prescalar_advances_by_one | implied |
| L5 | next | `(prescalar == 3'd3) |=> (prescalar == 3'd4)` | 22379 | `$past(rst_n) && (dut_prescalar == 3'd3) |=> (dut_prescalar == 3'd4)` | a_prescalar_advances_by_one | implied |
| L6 | next | `(prescalar == 3'd4) |=> (prescalar == 3'd0)` | 22365 | `$past(rst_n) && (dut_prescalar == 3'd4) |=> (dut_prescalar == 3'd0)` | a_prescalar_wraps_to_zero | implied |
| L7 | changes_only_when | `timestamp_ms changes only on the clock after (prescalar == 3'd4)` | 22365 | `$past(rst_n) && !(dut_prescalar == 3'd4) |=> $stable(timestamp_ms)` | a_timestamp_stable_otherwise | implied |
| L8 | changes_with | `timestamp_ms changes only on a clock where (prescalar == 3'd0)` | 22365 | `($past(rst_n) && $changed(timestamp_ms)) |-> (dut_prescalar == 3'd0)` | a_prescalar_wraps_to_zero, a_timestamp_stable_otherwise, a_timestamp_counts_elapsed_ticks | implied |
| L9 | counter_step | `timestamp_ms steps only by hold, +1` | 22365 | `$past(rst_n) |-> ((timestamp_ms == $past(timestamp_ms)) || (timestamp_ms == $past(timestamp_ms) + 1'b1))` | a_timestamp_counts_elapsed_ticks, a_timestamp_increments_on_wrap, a_timestamp_stable_otherwise | implied |
| L10 | cond_step | `(prescalar == 3'd4) |=> timestamp_ms == $past(timestamp_ms) + 1 or 0` | 22365 | `$past(rst_n) && (dut_prescalar == 3'd4) |=> ((timestamp_ms == $past(timestamp_ms) + 1'b1) || (timestamp_ms == '0))` | a_timestamp_increments_on_wrap | implied |

</details>

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
