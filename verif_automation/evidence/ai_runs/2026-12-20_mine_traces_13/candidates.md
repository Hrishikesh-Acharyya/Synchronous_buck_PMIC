# Trace-mined candidates for `hiccup_timer` - 2026-12-20 - commit 997f321

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 100311 | 100302 | 9 | STRIKE_W=2, TIMER_W=6 |
| shadow | shadow seeds 1-4 | 12015 | 11977 | 38 | STRIKE_W=2, TIMER_W=22 |
| shadow_r2 | shadow seeds 5-8 | 24010 | 23935 | 75 | STRIKE_W=2, TIMER_W=22 |
| shadow_r3 | shadow seeds 9-12 | 48014 | 47902 | 112 | STRIKE_W=2, TIMER_W=22 |
| shadow_r4 | shadow seeds 13-16 | 96010 | 95795 | 215 | STRIKE_W=2, TIMER_W=22 |
| shadow_r5 | shadow seeds 17-20 | 128015 | 127707 | 308 | STRIKE_W=2, TIMER_W=22 |
| shadow_r6 | shadow seeds 21-24 | 128014 | 127697 | 317 | STRIKE_W=2, TIMER_W=22 |
| shadow_r7 | shadow seeds 25-28 | 128016 | 127693 | 323 | STRIKE_W=2, TIMER_W=22 |

Capture: the clock cap: 664405 clocks captured, max_clocks 600000. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `hiccup_active` (input, 1 bit), `strike_level` (input, 2 bit), `base_clks` (input, 20 bit), `hiccup_done` (output, 1 bit), `cool_down_target` (internal, 6 bit), `cool_counter` (internal, 6 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| le | 2 | 0 |
| next | 1 | 0 |
| holds_until | 2 | 0 |
| changes_need_input | 1 | 0 |
| min_gap | 1 | 0 |
| counter_step | 1 | 0 |
| **total** | 9 | 0 |

Not listed: 2 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `cool_down_target >= 1` | 663008 (distinct 61; numeric bound over traces built with different parameters) | not expressible: the checker has no cool_down_target |
| M2 | le | `strike_level <= cool_down_target` | 663008 (strict 663008) | not expressible: the checker has no cool_down_target |
| M3 | le | `base_clks <= cool_down_target` | 663008 (strict 529638) | not expressible: the checker has no cool_down_target |
| M4 | next | `!hiccup_active |=> !hiccup_done` | 287489 | `$past(rst_n) && !hiccup_active |=> !hiccup_done` |
| M5 | holds_until | `hiccup_done, once true, ends only on the clock after !hiccup_active` | 301131 (ends 1045) | `$past(rst_n) && hiccup_done && hiccup_active |=> hiccup_done` |
| M6 | holds_until | `!hiccup_done, once true, ends only on the clock after hiccup_active` | 361877 (ends 1245) | `$past(rst_n) && !hiccup_done && !hiccup_active |=> !hiccup_done` |
| M7 | changes_need_input | `cool_down_target changes only within 0 clocks of a change of an input` | 1935 (delay 0) | not expressible: the checker has no cool_down_target |
| M8 | min_gap | `hiccup_done stays low at least 5 clocks between pulses` | 792 (gaps 792) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $rose(hiccup_done)) |-> (!$past(hiccup_done, 2) && !$past(hiccup_done, 3) && !$past(hiccup_done, 4) && !$past(hiccup_done, 5))` |
| M9 | counter_step | `cool_counter steps only by hold, +1, clear to 0` | 125767 (steps hold 535273, inc 125767, dec 0, clear 1401) | not expressible: the checker has no cool_counter |

## Anomalies

No near-rule: no rule with enough support was broken on only a few clocks.
