# Trace-mined candidates for `input_sync` - 2026-12-20 - commit 18f61a9

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 29 | 22 | 7 | RESET_VALUE=1 |
| shadow | shadow seeds 1-4 | 16010 | 15799 | 211 | RESET_VALUE=1 |
| shadow_r2 | shadow seeds 5-8 | 32015 | 31602 | 413 | RESET_VALUE=1 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 2). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `async_in` (input, 1 bit), `sync_out` (output, 1 bit), `meta_ff` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| past | 2 | 0 |
| next | 2 | 0 |
| bounded_response | 1 | 0 |
| holds_until | 2 | 0 |
| changes_need_input | 1 | 0 |
| **total** | 8 | 0 |

Not listed: 5 follows from a past relation over an input and the stimulus.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | past | `sync_out == $past(meta_ff)` | 47175 | not expressible: the checker has no meta_ff |
| M2 | past | `meta_ff == $past(async_in)` | 47175 | not expressible: the checker has no meta_ff |
| M3 | next | `meta_ff |=> sync_out` | 24357 (restated: meta_ff as $past(async_in)) | `$past(rst_n) && $past(async_in) |=> sync_out` |
| M4 | next | `!meta_ff |=> !sync_out` | 22818 (restated: meta_ff as $past(async_in)) | `$past(rst_n) && !$past(async_in) |=> !sync_out` |
| M5 | bounded_response | `!async_in |-> ##[1:2] !sync_out` | 22935 (delay 2; open 1) | `($past(rst_n) && $past(rst_n, 2) && $past(!async_in, 2) && !$past(!sync_out)) |-> !sync_out` |
| M6 | holds_until | `sync_out, once true, ends only on the clock after !meta_ff` | 24605 (ends 2462; restated: meta_ff as $past(async_in)) | `$past(rst_n) && sync_out && $past(async_in) |=> sync_out` |
| M7 | holds_until | `!sync_out, once true, ends only on the clock after meta_ff` | 22818 (ends 2330; restated: meta_ff as $past(async_in)) | `$past(rst_n) && !sync_out && !$past(async_in) |=> !sync_out` |
| M8 | changes_need_input | `sync_out changes only within 2 clocks of a change of an input` | 4664 (delay 2) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $changed(sync_out)) |-> ($changed(async_in) || ($past(async_in, 1) != $past(async_in, 2)) || ($past(async_in, 2) != $past(async_in, 3)))` |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
