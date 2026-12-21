# Trace-mined candidates for `input_sync` - 2026-12-21 - commit 79ea931

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 29 | 22 | 7 | RESET_VALUE=1 |
| shadow | shadow seeds 1-4 | 16010 | 15799 | 211 | RESET_VALUE=1 |
| shadow_r2 | shadow seeds 5-8 | 32015 | 31602 | 413 | RESET_VALUE=1 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 2). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `async_in` (input, 1 bit), `sync_out` (output, 1 bit), `meta_ff` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| past | 3 | 0 |
| **total** | 3 | 0 |

Not listed: 11 follows from a past relation over an input and the stimulus.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | past | `sync_out == $past(async_in, 2)` | 46928 | `$past(rst_n) && $past(rst_n, 2) |-> (sync_out == $past(async_in, 2))` |
| M2 | past | `sync_out == $past(meta_ff)` | 47175 | not expressible: the checker has no meta_ff |
| M3 | past | `meta_ff == $past(async_in)` | 47175 | not expressible: the checker has no meta_ff |

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `meta_ff` | internal | 1 | M2, M3 | - | a registered copy is restated with $past |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
