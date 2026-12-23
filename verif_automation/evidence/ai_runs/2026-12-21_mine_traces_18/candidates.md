# Trace-mined candidates for `reset_sync` - 2026-12-21 - commit e10c238

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with no reset or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 48 | 48 | 0 | - |
| shadow | shadow seeds 1-4 | 15999 | 15999 | 0 | - |
| shadow_r2 | shadow seeds 5-8 | 31999 | 31999 | 0 | - |

Pulses no clock edge sampled - an input or the reset that moved and came back between two rising edges, which every rule here, sampled at the edges, cannot see; a break within 8 clocks after one is marked: `rst_n_enter` to 1 in testbench at 53000-54000 (before clock 3); `rst_n_enter` to 1 in testbench at 733000-734000 (before clock 37); `rst_n_enter` to 0 in testbench at 875000-875100 (before clock 44).

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 2). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `rst_n_enter` (input, 1 bit), `rst_n_exit` (output, 1 bit), `meta_ff` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| implies | 2 | 0 |
| next | 2 | 0 |
| changes_only_when | 2 | 0 |
| changes_with | 1 | 0 |
| changes_need_input | 1 | 0 |
| min_gap | 0 | 2 |
| **total** | 8 | 2 |

Not listed: 3 a contrapositive twin; 1 a weaker cause of a listed stability rule; 2 implied through another listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | implies | `rst_n_exit -> meta_ff` | 34925 | not expressible: the checker has no meta_ff |
| M2 | implies | `meta_ff -> rst_n_enter` | 35652 | not expressible: the checker has no meta_ff |
| M3 | next | `!rst_n_enter |=> !meta_ff` | 11655 | not expressible: the checker has no meta_ff |
| M4 | next | `!meta_ff |=> !rst_n_exit` | 12394 | not expressible: the checker has no meta_ff |
| M5 | changes_only_when | `rst_n_exit changes only on the clock after meta_ff` | 1423 | not expressible: the checker has no meta_ff |
| M6 | changes_only_when | `meta_ff changes only on the clock after rst_n_enter` | 1449 | not expressible: the checker has no meta_ff |
| M7 | changes_with | `meta_ff changes only on a clock where !rst_n_exit` | 1449 | not expressible: the checker has no meta_ff |
| M8 | changes_need_input | `meta_ff changes only within 5 clocks of a change of an input` | 1448 (delay 5) | not expressible: the checker has no meta_ff |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>2 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | changes_need_input | `rst_n_exit changes only within 6 clocks of a change of an input` | 1420 | `($changed(rst_n_exit)) |-> ($changed(rst_n_enter) || ($past(rst_n_enter, 1) != $past(rst_n_enter, 2)) || ($past(rst_n_enter, 2) != $past(rst_n_enter, 3)) || ($past(rst_n_enter, 3) != $past(rst_n_enter, 4)) || ($past(rst_n_enter, 4) != $past(rst_n_enter, 5)) || ($past(rst_n_enter, 5) != $past(rst_n_enter, 6)) || ($past(rst_n_enter, 6) != $past(rst_n_enter, 7)))` | a_exit_low_in_reset, a_release_on_time | implied but after an unsampled reset pulse |
| L2 | min_gap | `rst_n_exit stays low at least 2 clocks between pulses` | 710 | `($rose(rst_n_exit)) |-> (!$past(rst_n_exit, 2))` | a_exit_low_in_reset, a_release_on_time, a_no_early_release | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `meta_ff` | internal | 1 | M1, M2, M3, M4, M5, M6, M7, M8, N1 | - | no definition over the checker's ports was found |

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the shadow traces: min_gap `meta_ff stays low at least 2 clocks between pulses` (719; broken at testbench clock 45); min_gap `rst_n_exit stays low at least 3 clocks between pulses` (705; broken at testbench clock 46)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | min_gap | `meta_ff stays low at least 2 clocks between pulses` | 724 (gaps 724) | 1 time, only after an unsampled pulse | E1 | not expressible: the checker has no meta_ff |
| N2 | min_gap | `rst_n_exit stays low at least 3 clocks between pulses` | 710 (gaps 710) | 1 time, only after an unsampled pulse | E1 | `($rose(rst_n_exit)) |-> (!$past(rst_n_exit, 2) && !$past(rst_n_exit, 3))` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 45 (VCD time 910000), 45 clocks into its run of counted clocks, after an unsampled pulse on rst_n_enter at VCD time 875000; breaks N1, N2.

```
             -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2
reset         .   .   .   .   .   .   .   .   .   .   .
rst_n_enter   0   0   0   1   1   1   1   1   1   1   1
rst_n_exit    0   0   0   0   0   1   1   0   0   1   1
meta_ff       0   0   0   0   1   1   1   0   1   1   1
```
