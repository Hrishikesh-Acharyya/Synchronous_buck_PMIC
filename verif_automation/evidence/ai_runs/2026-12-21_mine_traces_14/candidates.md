# Trace-mined candidates for `hiccup_timer` - 2026-12-21 - commit 2775bfb

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 100311 | 100302 | 9 | STRIKE_W=2, TIMER_W=6 |
| shadow | shadow seeds 1-4 | 16015 | 15967 | 48 | STRIKE_W=2, TIMER_W=22 |
| shadow_r2 | shadow seeds 5-8 | 32010 | 31893 | 117 | STRIKE_W=2, TIMER_W=22 |
| shadow_r3 | shadow seeds 9-12 | 64013 | 63851 | 162 | STRIKE_W=2, TIMER_W=22 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `hiccup_active` (input, 1 bit), `strike_level` (input, 2 bit), `base_clks` (input, 20 bit), `hiccup_done` (output, 1 bit), `cool_down_target` (internal, 6 to 22 bit), `cool_counter` (internal, 6 to 22 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| le | 3 | 0 |
| implies | 0 | 1 |
| next | 1 | 1 |
| holds_until | 2 | 0 |
| changes_with | 2 | 0 |
| changes_need_input | 1 | 0 |
| pulse_width | 0 | 1 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| cond_eq | 1 | 0 |
| after_reset | 1 | 0 |
| **total** | 14 | 3 |

Not listed: 2 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `cool_down_target >= 1` | 212013 (distinct 61; numeric bound over traces built with different parameters) | not expressible: the checker has no cool_down_target |
| M2 | le | `strike_level <= cool_down_target` | 212013 (strict 212013) | not expressible: the checker has no cool_down_target |
| M3 | le | `base_clks <= cool_down_target` | 212013 (strict 204857) | not expressible: the checker has no cool_down_target |
| M4 | le | `cool_counter <= cool_down_target` | 212013 (strict 109795) | not expressible: the checker has no cool_counter, cool_down_target |
| M5 | next | `!hiccup_active |=> !hiccup_done` | 66155 | `$past(rst_n) && !hiccup_active |=> !hiccup_done` |
| M6 | holds_until | `hiccup_done, once true, ends only on the clock after !hiccup_active` | 101476 (ends 738) | `$past(rst_n) && hiccup_done && hiccup_active |=> hiccup_done` |
| M7 | holds_until | `!hiccup_done, once true, ends only on the clock after hiccup_active` | 110537 (ends 739) | `$past(rst_n) && !hiccup_done && !hiccup_active |=> !hiccup_done` |
| M8 | changes_with | `cool_down_target changes only on a clock where !hiccup_done` | 1929 | not expressible: the checker has no cool_down_target |
| M9 | changes_with | `cool_counter changes only on a clock where !hiccup_done` | 45066 | not expressible: the checker has no cool_counter |
| M10 | changes_need_input | `cool_down_target changes only within 0 clocks of a change of an input` | 1929 (delay 0) | not expressible: the checker has no cool_down_target |
| M11 | counter_step | `cool_counter steps only by hold, +1, clear to 0` | 44253 (steps hold 166817, inc 44253, dec 0, clear 813) | not expressible: the checker has no cool_counter |
| M12 | counter_bound | `cool_counter tops out at 192: from there it only holds or clears` | 34 (held 34; numeric bound over traces built with different parameters) | not expressible: the checker has no cool_counter |
| M13 | cond_eq | `hiccup_done -> cool_counter == cool_down_target` | 101476 | not expressible: the checker has no cool_counter, cool_down_target |
| M14 | after_reset | `!hiccup_done holds on the first 6 clocks after every reset release` | 130 (delay 6) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4) || !$past(rst_n, 5) || !$past(rst_n, 6)) |-> !hiccup_done` |

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `cool_down_target` | internal | 22 | M1, M2, M3, M8, M10 | M4, M13 | no definition over the checker's ports was found |
| `cool_counter` | internal | 22 | M9, M11, M12 | M4, M13 | no definition over the checker's ports was found |

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `cool_down_target changes only on the clock after !hiccup_done` (1929; broken at shadow clock 11843)

- holds only on the shadow traces: pulse_width `hiccup_done is high at most 2 clocks at a time` (730; broken at testbench clock 15); counter_bound `cool_counter saturates at 192: from there it only holds or clears` (28; never exercised)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | pulse_width | `hiccup_done is high at most 2 clocks at a time` | 739 (pulses 739) | 3 times | E1, E2, E3 | `($past(rst_n) && $past(rst_n, 2) && $past(hiccup_done) && $past(hiccup_done, 2)) |-> !hiccup_done` |
| N2 | next | `(strike_level == 2'd0) |=> !hiccup_done` | 7146 | 2 times | E1, E2 | `$past(rst_n) && (strike_level == 2'd0) |=> !hiccup_done` |
| N3 | implies | `(strike_level == 2'd0) -> !hiccup_done` | 7156 | 2 times | E1, E2 | `(strike_level == 2'd0) |-> !hiccup_done` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 15 (VCD time 310000), 12 clocks into its run of counted clocks after a reset; breaks N1, N2, N3.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   1
strike_level       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
base_clks          5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
hiccup_done        0   0   0   0   0   0   1   1   1   1   1   1   1   1   0   0   0
cool_down_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
cool_counter       0   1   2   3   4   5   5   5   5   5   5   5   5   5   0   0   0
```

**E2** - trace `testbench`, clock 275 (VCD time 5510000), 91 clocks into its run of counted clocks after a reset; breaks N1, N2, N3.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   1
strike_level       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
base_clks         63  63  63  63  63  63  63  63  63  63  63  63  63  63   5   5   5
hiccup_done        0   0   0   0   0   0   1   1   1   1   1   1   0   0   0   0   0
cool_down_target  63  63  63  63  63  63  63  63  63  63  63  63  63  63   5   5   5
cool_counter      58  59  60  61  62  63  63  63  63  63  63  63   0   0   0   0   0
```

**E3** - trace `testbench`, clock 296 (VCD time 5930000), 112 clocks into its run of counted clocks after a reset; breaks N1.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
base_clks          5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
hiccup_done        0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1
cool_down_target  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
cool_counter       5   6   7   8   9  10  10  10  10  10  10  10  10  10  10  10  10
```
