# Trace-mined candidates for `input_sync` - 2026-12-21 - commit 9bbbfb3

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 29 | 22 | 7 | RESET_VALUE=1 |
| testbench_u_dut_lo | testbench seeds 1 | 29 | 22 | 7 | RESET_VALUE=0 |
| shadow | shadow seeds 1-4 | 16010 | 15799 | 211 | RESET_VALUE=1 |
| shadow_r2 | shadow seeds 5-8 | 32015 | 31602 | 413 | RESET_VALUE=1 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 2). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `async_in` (input, 1 bit), `sync_out` (output, 1 bit), `meta_ff` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| past | 2 | 0 |
| **total** | 2 | 0 |

Not listed: 11 follows from a past relation over an input and the stimulus.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | past | `sync_out == $past(meta_ff)` | 47194 | not expressible: the checker has no meta_ff |
| M2 | past | `meta_ff == $past(async_in)` | 47194 | not expressible: the checker has no meta_ff |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>1 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | past | `sync_out == $past(async_in, 2)` | 46944 | `$past(rst_n) && $past(rst_n, 2) |-> (sync_out == $past(async_in, 2))` | a_two_clock_latency | implied but after an unsampled reset pulse |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `meta_ff` | internal | 1 | M1, M2 | - | a registered copy is restated with $past |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
