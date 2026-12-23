# Trace-mined candidates for `reset_sync` - 2026-12-20 - commit 9d00810

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with no reset or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 48 | 48 | 0 | - |
| shadow | shadow seeds 1-4 | 15999 | 15999 | 0 | - |
| shadow_r2 | shadow seeds 5-8 | 31999 | 31999 | 0 | - |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 2). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `rst_n_enter` (input, 1 bit), `rst_n_exit` (output, 1 bit), `meta_ff` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| implies | 2 | 0 |
| next | 2 | 0 |
| changes_only_when | 2 | 0 |
| changes_with | 1 | 0 |
| changes_need_input | 2 | 0 |
| min_gap | 1 | 2 |
| **total** | 10 | 2 |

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
| M8 | changes_need_input | `rst_n_exit changes only within 6 clocks of a change of an input` | 1420 (delay 6) | `($changed(rst_n_exit)) |-> ($changed(rst_n_enter) || ($past(rst_n_enter, 1) != $past(rst_n_enter, 2)) || ($past(rst_n_enter, 2) != $past(rst_n_enter, 3)) || ($past(rst_n_enter, 3) != $past(rst_n_enter, 4)) || ($past(rst_n_enter, 4) != $past(rst_n_enter, 5)) || ($past(rst_n_enter, 5) != $past(rst_n_enter, 6)) || ($past(rst_n_enter, 6) != $past(rst_n_enter, 7)))` |
| M9 | changes_need_input | `meta_ff changes only within 5 clocks of a change of an input` | 1448 (delay 5) | not expressible: the checker has no meta_ff |
| M10 | min_gap | `rst_n_exit stays low at least 2 clocks between pulses` | 710 (gaps 710) | `($rose(rst_n_exit)) |-> (!$past(rst_n_exit, 2))` |

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | min_gap | `meta_ff stays low at least 2 clocks between pulses` | 724 (gaps 724) | 1 time | E1 | not expressible: the checker has no meta_ff |
| N2 | min_gap | `rst_n_exit stays low at least 3 clocks between pulses` | 710 (gaps 710) | 1 time | E1 | `($rose(rst_n_exit)) |-> (!$past(rst_n_exit, 2) && !$past(rst_n_exit, 3))` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 45 (VCD time 910000), 45 clocks into its run of counted clocks; breaks N1, N2.

```
             -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2
reset         .   .   .   .   .   .   .   .   .   .   .
rst_n_enter   0   0   0   1   1   1   1   1   1   1   1
rst_n_exit    0   0   0   0   0   1   1   0   0   1   1
meta_ff       0   0   0   0   1   1   1   0   1   1   1
```
