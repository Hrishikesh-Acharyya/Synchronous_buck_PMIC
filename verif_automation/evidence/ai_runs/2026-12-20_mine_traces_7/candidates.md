# Trace-mined candidates for `timestamp` - 2026-12-20 - commit b7a9621

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 156 | 147 | 9 | PRESCALE_VAL=5, TIMESTAMP_W=4, PRESCALAR_W=3 |
| shadow | shadow seeds 1-4 | 16010 | 15983 | 27 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |
| shadow_r2 | shadow seeds 5-8 | 32012 | 31947 | 65 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |
| shadow_r3 | shadow seeds 9-12 | 64016 | 63947 | 69 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `timestamp_ms` (output, 4 bit), `prescalar` (internal, 3 bit).

State and small registers: `timestamp_ms` (small), `prescalar` (small).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| next | 5 | 0 |
| changes_only_when | 1 | 0 |
| changes_with | 1 | 0 |
| counter_step | 2 | 0 |
| **total** | 10 | 0 |

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `prescalar <= 4` | 112024 (distinct 5; numeric bound over traces built with different parameters) | `dut_prescalar <= 3'd4` |
| M2 | next | `(prescalar == 3'd0) |=> (prescalar == 3'd1)` | 22413 | `$past(rst_n) && (dut_prescalar == 3'd0) |=> (dut_prescalar == 3'd1)` |
| M3 | next | `(prescalar == 3'd1) |=> (prescalar == 3'd2)` | 22409 | `$past(rst_n) && (dut_prescalar == 3'd1) |=> (dut_prescalar == 3'd2)` |
| M4 | next | `(prescalar == 3'd2) |=> (prescalar == 3'd3)` | 22394 | `$past(rst_n) && (dut_prescalar == 3'd2) |=> (dut_prescalar == 3'd3)` |
| M5 | next | `(prescalar == 3'd3) |=> (prescalar == 3'd4)` | 22379 | `$past(rst_n) && (dut_prescalar == 3'd3) |=> (dut_prescalar == 3'd4)` |
| M6 | next | `(prescalar == 3'd4) |=> (prescalar == 3'd0)` | 22365 | `$past(rst_n) && (dut_prescalar == 3'd4) |=> (dut_prescalar == 3'd0)` |
| M7 | changes_only_when | `timestamp_ms changes only on the clock after (prescalar == 3'd4)` | 22365 | `$past(rst_n) && !(dut_prescalar == 3'd4) |=> $stable(timestamp_ms)` |
| M8 | changes_with | `timestamp_ms changes only on a clock where (prescalar == 3'd0)` | 22365 | `($past(rst_n) && $changed(timestamp_ms)) |-> (dut_prescalar == 3'd0)` |
| M9 | counter_step | `timestamp_ms steps only by hold, +1` | 22365 (steps hold 89595, inc 22365, dec 0, clear 0) | `$past(rst_n) |-> ((timestamp_ms == $past(timestamp_ms)) || (timestamp_ms == $past(timestamp_ms) + 1'b1))` |
| M10 | counter_step | `prescalar steps only by +1, clear to 0` | 89595 (steps hold 0, inc 89595, dec 0, clear 22365) | `$past(rst_n) |-> ((dut_prescalar == $past(dut_prescalar) + 1'b1) || (dut_prescalar == '0))` |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
