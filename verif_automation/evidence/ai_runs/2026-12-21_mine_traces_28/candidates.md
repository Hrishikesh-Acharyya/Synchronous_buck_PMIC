# Trace-mined candidates for `hiccup_timer` - 2026-12-21 - commit e7cbbda

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 100311 | 100302 | 9 | STRIKE_W=2, TIMER_W=6 |
| testbench_dut_pkg | testbench seeds 1 | 100311 | 100302 | 9 | STRIKE_W=2, TIMER_W=22 |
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
| changes_with | 2 | 0 |
| changes_need_input | 1 | 0 |
| pulse_width | 0 | 1 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| cond_eq | 1 | 0 |
| after_reset | 1 | 0 |
| **total** | 11 | 2 |

Not listed: 1 a next-clock near-rule whose same-clock twin shows the same breaks; 2 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `cool_down_target >= 1` | 312315 (distinct 67; numeric bound over traces built with different parameters) | not expressible: the checker has no cool_down_target |
| M2 | le | `strike_level <= cool_down_target` | 312315 (strict 312315) | not expressible: the checker has no cool_down_target |
| M3 | le | `base_clks <= cool_down_target` | 312315 (strict 305059) | not expressible: the checker has no cool_down_target |
| M4 | le | `cool_counter <= cool_down_target` | 312315 (strict 210093) | not expressible: the checker has no cool_counter, cool_down_target |
| M5 | changes_with | `cool_down_target changes only on a clock where !hiccup_done` | 1937 | not expressible: the checker has no cool_down_target |
| M6 | changes_with | `cool_counter changes only on a clock where !hiccup_done` | 145328 | not expressible: the checker has no cool_counter |
| M7 | changes_need_input | `cool_down_target changes only within 0 clocks of a change of an input` | 1937 (delay 0) | not expressible: the checker has no cool_down_target |
| M8 | counter_step | `cool_counter steps only by hold, +1, clear to 0` | 144503 (steps hold 166854, inc 144503, dec 0, clear 825) | not expressible: the checker has no cool_counter |
| M9 | counter_bound | `cool_counter tops out at 100000: from there it only holds or clears` | 37 (held 37; numeric bound over traces built with different parameters) | not expressible: the checker has no cool_counter |
| M10 | cond_eq | `hiccup_done -> cool_counter == cool_down_target` | 101479 | not expressible: the checker has no cool_counter, cool_down_target |
| M11 | after_reset | `!hiccup_done holds on the first 6 clocks after every reset release` | 133 (delay 6) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4) || !$past(rst_n, 5) || !$past(rst_n, 6)) |-> !hiccup_done` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>3 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | next | `!hiccup_active |=> !hiccup_done` | 66201 | `$past(rst_n) && !hiccup_active |=> !hiccup_done` | a_done_cleared_outside | implied |
| L2 | holds_until | `hiccup_done, once true, ends only on the clock after !hiccup_active` | 101479 | `$past(rst_n) && hiccup_done && hiccup_active |=> hiccup_done` | a_done_held | implied but after an unsampled reset pulse |
| L3 | holds_until | `!hiccup_done, once true, ends only on the clock after hiccup_active` | 210836 | `$past(rst_n) && !hiccup_done && !hiccup_active |=> !hiccup_done` | a_done_cleared_outside | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `cool_down_target` | internal | 22 | M1, M2, M3, M5, M7 | M4, M10 | no definition over the checker's ports was found |
| `cool_counter` | internal | 22 | M6, M8, M9 | M4, M10 | no definition over the checker's ports was found |

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `cool_down_target changes only on the clock after !hiccup_done` (1937; broken at shadow clock 11843); pulse_width `hiccup_done is high at least 2 clocks at a time` (10; broken at shadow clock 11843)

- holds only on the shadow traces: pulse_width `hiccup_done is high at most 2 clocks at a time` (730; broken at testbench clock 15); counter_bound `cool_counter saturates at 192: from there it only holds or clears` (28; broken at testbench_dut_pkg clock 476)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | pulse_width | `hiccup_done is high at most 3 clocks at a time` | 740 (pulses 740) | 3 times | E2, E4, E5 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(hiccup_done) && $past(hiccup_done, 2) && $past(hiccup_done, 3)) |-> !hiccup_done` |
| N2 | implies | `(strike_level == 2'd0) -> !hiccup_done` | 7256 | 2 times | E1, E3 | `(strike_level == 2'd0) |-> !hiccup_done` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 13 (VCD time 270000), 10 clocks into its run of counted clocks after a reset; breaks N2.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0
strike_level       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
base_clks          5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
hiccup_done        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   0
cool_down_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
cool_counter       0   0   0   1   2   3   4   5   5   5   5   5   5   5   5   5   0
```

**E2** - trace `testbench`, clock 16 (VCD time 330000), 13 clocks into its run of counted clocks after a reset; breaks N1.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   1   1
strike_level       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
base_clks          5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
hiccup_done        0   0   0   0   0   1   1   1   1   1   1   1   1   0   0   0   0
cool_down_target   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5  10
cool_counter       1   2   3   4   5   5   5   5   5   5   5   5   5   0   0   0   1
```

**E3** - trace `testbench`, clock 273 (VCD time 5470000), 89 clocks into its run of counted clocks after a reset; breaks N2.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
strike_level       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
base_clks         63  63  63  63  63  63  63  63  63  63  63  63  63  63  63  63   5
hiccup_done        0   0   0   0   0   0   0   0   1   1   1   1   1   1   0   0   0
cool_down_target  63  63  63  63  63  63  63  63  63  63  63  63  63  63  63  63   5
cool_counter      56  57  58  59  60  61  62  63  63  63  63  63  63  63   0   0   0
```

**E4** - trace `testbench`, clock 276 (VCD time 5530000), 92 clocks into its run of counted clocks after a reset; breaks N1.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   1   1
strike_level       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
base_clks         63  63  63  63  63  63  63  63  63  63  63  63  63   5   5   5   5
hiccup_done        0   0   0   0   0   1   1   1   1   1   1   0   0   0   0   0   0
cool_down_target  63  63  63  63  63  63  63  63  63  63  63  63  63   5   5   5  10
cool_counter      59  60  61  62  63  63  63  63  63  63  63   0   0   0   0   0   1
```

**E5** - trace `testbench`, clock 297 (VCD time 5950000), 113 clocks into its run of counted clocks after a reset; breaks N1.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
hiccup_active      1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
strike_level       1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
base_clks          5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
hiccup_done        0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
cool_down_target  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
cool_counter       6   7   8   9  10  10  10  10  10  10  10  10  10  10  10  10  10
```
