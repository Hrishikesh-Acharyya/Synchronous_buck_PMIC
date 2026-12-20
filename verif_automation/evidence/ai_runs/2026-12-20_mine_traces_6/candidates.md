# Trace-mined candidates for `soft_start` - 2026-12-20 - commit 348a765

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 765 | 734 | 31 | MIN_ON_COUNTS=2, ON_TIME_W=3, MIN_ON_CNT=2 |
| shadow | shadow seeds 1-4 | 16012 | 15952 | 60 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r2 | shadow seeds 5-8 | 32011 | 31902 | 109 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r3 | shadow seeds 9-12 | 64014 | 63837 | 177 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r4 | shadow seeds 13-16 | 128013 | 127685 | 328 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r5 | shadow seeds 17-20 | 128013 | 127681 | 332 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r6 | shadow seeds 21-24 | 128015 | 127674 | 341 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r7 | shadow seeds 25-28 | 128014 | 127722 | 292 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |

Capture: the clock cap: 624857 clocks captured, max_clocks 600000. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `pwm_sync` (input, 1 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `cycles_per_step` (input, 7 bit), `max_on_limit` (input, 3 bit), `max_on_counts` (output, 3 bit), `SS_done` (output, 1 bit), `pwm_sync_d` (internal, 1 bit), `pwm_fall` (internal, 1 bit), `cycle_counter` (internal, 7 bit).

State and small registers: `max_on_counts` (small).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| encoding | 1 | 0 |
| past | 2 | 0 |
| implies | 1 | 0 |
| next | 1 | 0 |
| holds_until | 3 | 0 |
| changes_need_input | 3 | 0 |
| pulse_width | 1 | 0 |
| min_gap | 1 | 0 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| transitions | 0 | 44 |
| **total** | 16 | 44 |

Not listed: 2 a contrapositive twin; 1 a next or bounded rule whose consequent is an input; 1 a weaker cause of a listed stability rule; 10 follows from a past relation over an input and the stimulus; 2 implied through another listed implication; 3 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `max_on_counts >= MIN_ON_CNT` | 623187 (distinct 19) | `max_on_counts >= MIN_ON_COUNTS` |
| M2 | encoding | `max_on_counts takes only 2, 3, 4, 5, 6, 7, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24` | 623187 | not expressible: the checker has no inside |
| M3 | past | `pwm_sync_d == $past(pwm_sync)` | 622519 | not expressible: the checker has no pwm_sync_d |
| M4 | past | `pwm_fall == $fell(pwm_sync)` | 622519 | not expressible: the checker has no pwm_fall |
| M5 | implies | `(cycles_per_step == MIN_ON_COUNTS) -> !SS_done` | 35 | `(cycles_per_step == MIN_ON_COUNTS) |-> !SS_done` |
| M6 | next | `(cycles_per_step == MIN_ON_COUNTS) |=> !SS_done` | 34 | `$past(rst_n) && (cycles_per_step == MIN_ON_COUNTS) |=> !SS_done` |
| M7 | holds_until | `SS_done, once true, ends only on the clock after !ss_active` | 246325 (ends 351) | `$past(rst_n) && SS_done && ss_active |=> SS_done` |
| M8 | holds_until | `SS_done, once true, ends only on the clock after !run_active` | 246325 (ends 351) | `$past(rst_n) && SS_done && run_active |=> SS_done` |
| M9 | holds_until | `!SS_done, once true, ends only on the clock after ss_active` | 376862 (ends 593) | `$past(rst_n) && !SS_done && !ss_active |=> !SS_done` |
| M10 | changes_need_input | `max_on_counts changes only within 1 clock of a change of an input` | 5457 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(max_on_counts)) |-> ($changed(pwm_sync) || $changed(ss_active) || $changed(run_active) || $changed(cycles_per_step) || $changed(max_on_limit) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(cycles_per_step, 1) != $past(cycles_per_step, 2)) || ($past(max_on_limit, 1) != $past(max_on_limit, 2)))` |
| M11 | changes_need_input | `SS_done changes only within 1 clock of a change of an input` | 944 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(SS_done)) |-> ($changed(pwm_sync) || $changed(ss_active) || $changed(run_active) || $changed(cycles_per_step) || $changed(max_on_limit) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(cycles_per_step, 1) != $past(cycles_per_step, 2)) || ($past(max_on_limit, 1) != $past(max_on_limit, 2)))` |
| M12 | changes_need_input | `cycle_counter changes only within 1 clock of a change of an input` | 26446 (delay 1) | not expressible: the checker has no cycle_counter |
| M13 | pulse_width | `SS_done is high at least 2 clocks at a time` | 593 (pulses 593) | `($past(rst_n) && $past(rst_n, 2) && $fell(SS_done)) |-> ($past(SS_done, 2))` |
| M14 | min_gap | `SS_done stays low at least 3 clocks between pulses` | 172 (gaps 172) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $rose(SS_done)) |-> (!$past(SS_done, 2) && !$past(SS_done, 3))` |
| M15 | counter_step | `cycle_counter steps only by hold, +1, clear to 0` | 18015 (steps hold 596073, inc 18015, dec 0, clear 8431) | not expressible: the checker has no cycle_counter |
| M16 | counter_bound | `cycle_counter saturates at 127: from there it only holds or clears` | 115 (held 115; numeric bound over traces built with different parameters) | not expressible: the checker has no cycle_counter |

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | transitions | `max_on_counts never steps 5 -> 2` | 5457 | 1 time | E2 | `($past(rst_n) && ($past(max_on_counts) == 3'd5)) |-> (max_on_counts != 3'd2)` |
| N2 | transitions | `max_on_counts never steps 6 -> 2` | 5457 | 1 time | E8 | `($past(rst_n) && ($past(max_on_counts) == 3'd6)) |-> (max_on_counts != 3'd2)` |
| N3 | transitions | `max_on_counts never steps 6 -> 3` | 5457 | 1 time | E6 | `($past(rst_n) && ($past(max_on_counts) == 3'd6)) |-> (max_on_counts != 3'd3)` |
| N4 | transitions | `max_on_counts never steps 18 -> 14` | 5457 | 1 time | E29 | `($past(rst_n) && ($past(max_on_counts) == 3'd18)) |-> (max_on_counts != 3'd14)` |
| N5 | transitions | `max_on_counts never steps 19 -> 17` | 5457 | 1 time | E71 | `($past(rst_n) && ($past(max_on_counts) == 3'd19)) |-> (max_on_counts != 3'd17)` |
| N6 | transitions | `max_on_counts never steps 21 -> 16` | 5457 | 1 time | E68 | `($past(rst_n) && ($past(max_on_counts) == 3'd21)) |-> (max_on_counts != 3'd16)` |
| N7 | transitions | `max_on_counts never steps 21 -> 19` | 5457 | 1 time | E18 | `($past(rst_n) && ($past(max_on_counts) == 3'd21)) |-> (max_on_counts != 3'd19)` |
| N8 | transitions | `max_on_counts never steps 21 -> 20` | 5457 | 1 time | E39 | `($past(rst_n) && ($past(max_on_counts) == 3'd21)) |-> (max_on_counts != 3'd20)` |
| N9 | transitions | `max_on_counts never steps 22 -> 14` | 5457 | 1 time | E64 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd14)` |
| N10 | transitions | `max_on_counts never steps 22 -> 15` | 5457 | 1 time | E53 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd15)` |
| N11 | transitions | `max_on_counts never steps 22 -> 17` | 5457 | 1 time | E73 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd17)` |
| N12 | transitions | `max_on_counts never steps 23 -> 15` | 5457 | 1 time | E63 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd15)` |
| N13 | transitions | `max_on_counts never steps 24 -> 19` | 5457 | 1 time | E74 | `($past(rst_n) && ($past(max_on_counts) == 3'd24)) |-> (max_on_counts != 3'd19)` |
| N14 | transitions | `max_on_counts never steps 24 -> 20` | 5457 | 1 time | E72 | `($past(rst_n) && ($past(max_on_counts) == 3'd24)) |-> (max_on_counts != 3'd20)` |
| N15 | transitions | `max_on_counts never steps 4 -> 2` | 5457 | 2 times | E9, E12 | `($past(rst_n) && ($past(max_on_counts) == 3'd4)) |-> (max_on_counts != 3'd2)` |
| N16 | transitions | `max_on_counts never steps 6 -> 7` | 5457 | 2 times | E3, E10 | `($past(rst_n) && ($past(max_on_counts) == 3'd6)) |-> (max_on_counts != 3'd7)` |
| N17 | transitions | `max_on_counts never steps 7 -> 2` | 5457 | 2 times | E4, E11 | `($past(rst_n) && ($past(max_on_counts) == 3'd7)) |-> (max_on_counts != 3'd2)` |
| N18 | transitions | `max_on_counts never steps 15 -> 14` | 5457 | 2 times | E20, E21 | `($past(rst_n) && ($past(max_on_counts) == 3'd15)) |-> (max_on_counts != 3'd14)` |
| N19 | transitions | `max_on_counts never steps 16 -> 15` | 5457 | 2 times | E44, E50 | `($past(rst_n) && ($past(max_on_counts) == 3'd16)) |-> (max_on_counts != 3'd15)` |
| N20 | transitions | `max_on_counts never steps 17 -> 14` | 5457 | 2 times | E35, E59 | `($past(rst_n) && ($past(max_on_counts) == 3'd17)) |-> (max_on_counts != 3'd14)` |
| N21 | transitions | `max_on_counts never steps 19 -> 13` | 5457 | 2 times | E33, E78 | `($past(rst_n) && ($past(max_on_counts) == 3'd19)) |-> (max_on_counts != 3'd13)` |
| N22 | transitions | `max_on_counts never steps 19 -> 16` | 5457 | 2 times | E19, E28 | `($past(rst_n) && ($past(max_on_counts) == 3'd19)) |-> (max_on_counts != 3'd16)` |
| N23 | transitions | `max_on_counts never steps 19 -> 18` | 5457 | 2 times | E54, E82 | `($past(rst_n) && ($past(max_on_counts) == 3'd19)) |-> (max_on_counts != 3'd18)` |
| N24 | transitions | `max_on_counts never steps 20 -> 14` | 5457 | 2 times | E42, E70 | `($past(rst_n) && ($past(max_on_counts) == 3'd20)) |-> (max_on_counts != 3'd14)` |
| N25 | transitions | `max_on_counts never steps 20 -> 16` | 5457 | 2 times | E40, E80 | `($past(rst_n) && ($past(max_on_counts) == 3'd20)) |-> (max_on_counts != 3'd16)` |
| N26 | transitions | `max_on_counts never steps 21 -> 13` | 5457 | 2 times | E27, E38 | `($past(rst_n) && ($past(max_on_counts) == 3'd21)) |-> (max_on_counts != 3'd13)` |
| N27 | transitions | `max_on_counts never steps 22 -> 13` | 5457 | 2 times | E57, E77 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd13)` |
| N28 | transitions | `max_on_counts never steps 22 -> 16` | 5457 | 2 times | E34, E67 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd16)` |
| N29 | transitions | `max_on_counts never steps 22 -> 19` | 5457 | 2 times | E47, E65 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd19)` |
| N30 | transitions | `max_on_counts never steps 22 -> 20` | 5457 | 2 times | E41, E62 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd20)` |
| N31 | transitions | `max_on_counts never steps 22 -> 21` | 5457 | 2 times | E26, E51 | `($past(rst_n) && ($past(max_on_counts) == 3'd22)) |-> (max_on_counts != 3'd21)` |
| N32 | transitions | `max_on_counts never steps 23 -> 17` | 5457 | 2 times | E16, E55 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd17)` |
| N33 | transitions | `max_on_counts never steps 23 -> 19` | 5457 | 2 times | E37, E81 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd19)` |
| N34 | transitions | `max_on_counts never steps 23 -> 20` | 5457 | 2 times | E56, E75 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd20)` |
| N35 | transitions | `max_on_counts never steps 23 -> 22` | 5457 | 2 times | E25, E43 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd22)` |
| N36 | transitions | `max_on_counts never steps 24 -> 23` | 5457 | 2 times | E36, E60 | `($past(rst_n) && ($past(max_on_counts) == 3'd24)) |-> (max_on_counts != 3'd23)` |
| N37 | transitions | `max_on_counts never steps 3 -> 2` | 5457 | 3 times | E1, E5, E7 | `($past(rst_n) && ($past(max_on_counts) == 3'd3)) |-> (max_on_counts != 3'd2)` |
| N38 | transitions | `max_on_counts never steps 20 -> 13` | 5457 | 3 times | E49, E52, E69 | `($past(rst_n) && ($past(max_on_counts) == 3'd20)) |-> (max_on_counts != 3'd13)` |
| N39 | transitions | `max_on_counts never steps 20 -> 19` | 5457 | 3 times | E24, E46, E79 | `($past(rst_n) && ($past(max_on_counts) == 3'd20)) |-> (max_on_counts != 3'd19)` |
| N40 | transitions | `max_on_counts never steps 23 -> 13` | 5457 | 3 times | E14, E31, E76 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd13)` |
| N41 | transitions | `max_on_counts never steps 23 -> 14` | 5457 | 3 times | E32, E45, E66 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd14)` |
| N42 | transitions | `max_on_counts never steps 23 -> 18` | 5457 | 3 times | E13, E15, E23 | `($past(rst_n) && ($past(max_on_counts) == 3'd23)) |-> (max_on_counts != 3'd18)` |
| N43 | transitions | `max_on_counts never steps 24 -> 13` | 5457 | 3 times | E17, E30, E48 | `($past(rst_n) && ($past(max_on_counts) == 3'd24)) |-> (max_on_counts != 3'd13)` |
| N44 | transitions | `max_on_counts never steps 24 -> 22` | 5457 | 3 times | E22, E58, E61 | `($past(rst_n) && ($past(max_on_counts) == 3'd24)) |-> (max_on_counts != 3'd22)` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 24 (VCD time 490000), 21 clocks into its run of counted clocks after a reset; breaks N37.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   1   1   0   0   1
ss_active         1   1   1   1   1   1   1   0   0   0   0   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit      5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
max_on_counts     2   2   2   2   2   3   3   3   2   2   2   2   2   2   2   2   2
SS_done           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   1   1   0   0
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   1   0   0
cycle_counter     1   2   2   2   2   0   0   0   0   0   0   0   0   0   0   1   1
```

**E2** - trace `testbench`, clock 94 (VCD time 1890000), 91 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1   0
ss_active         0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
run_active        1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   1   1   1   1   1   1
max_on_limit      7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
max_on_counts     5   5   5   5   5   5   5   5   2   2   2   2   2   2   2   2   2
SS_done           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E3** - trace `testbench`, clock 119 (VCD time 2390000), 116 clocks into its run of counted clocks after a reset; breaks N16.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   1   1   0   0   1   1   0   0   1   1   0   0   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit      7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
max_on_counts     5   5   5   5   6   6   6   6   7   7   7   7   7   7   7   7   7
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   1   1   0   0   1   1   0   0   1   1   0   0   1   1   0
pwm_fall          0   0   0   1   0   0   0   1   0   0   0   1   0   0   0   1   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E4** - trace `testbench`, clock 134 (VCD time 2690000), 131 clocks into its run of counted clocks after a reset; breaks N17.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1   0
ss_active         1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   2   2   2   2   2   2
max_on_limit      7   7   7   7   7   7   7   7   7   7   7   6   6   6   6   6   6
max_on_counts     7   7   7   7   7   7   7   7   2   2   2   2   2   2   2   2   2
SS_done           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E5** - trace `testbench`, clock 154 (VCD time 3090000), 151 clocks into its run of counted clocks after a reset; breaks N37.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active         1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   3   3   3   3   3   3
max_on_limit      6   6   6   6   6   6   6   6   6   6   6   2   2   2   2   2   2
max_on_counts     2   3   3   3   3   3   3   3   2   2   2   2   2   2   2   2   2
SS_done           0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   0   0
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     1   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
```

**E6** - trace `testbench`, clock 188 (VCD time 3770000), 185 clocks into its run of counted clocks after a reset; breaks N3.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   1   1   0   0   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit      7   7   7   7   7   7   7   3   3   3   3   3   3   3   3   3   3
max_on_counts     4   5   5   5   5   6   6   6   3   3   3   3   3   3   3   3   3
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   1   1   0   0   1   1   0
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   1   0   0   0   1   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E7** - trace `testbench`, clock 207 (VCD time 4150000), 204 clocks into its run of counted clocks after a reset; breaks N37.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1   0
ss_active         1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit      3   3   3   3   3   3   3   3   3   3   3   4   4   4   4   4   4
max_on_counts     3   3   3   3   3   3   3   3   2   2   2   2   2   2   2   2   2
SS_done           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E8** - trace `testbench`, clock 232 (VCD time 4650000), 229 clocks into its run of counted clocks after a reset; breaks N2.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active         1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit      6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6
max_on_counts     4   5   5   5   5   6   6   6   2   2   2   2   2   2   2   2   2
SS_done           0   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   0   0
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E9** - trace `testbench`, clock 304 (VCD time 6090000), 13 clocks into its run of counted clocks after a reset; breaks N15.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1   0
ss_active         1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit      6   6   6   6   6   6   6   6   6   6   6   7   7   7   7   7   7
max_on_counts     2   3   3   3   3   4   4   4   2   2   2   2   2   2   2   2   2
SS_done           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E10** - trace `testbench`, clock 329 (VCD time 6590000), 38 clocks into its run of counted clocks after a reset; breaks N16.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   1   1   0   0   1   1   0   0   1   1   0   0   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit      7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
max_on_counts     5   5   5   5   6   6   6   6   7   7   7   7   7   7   7   7   7
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   1   1   0   0   1   1   0   0   1   1   0   0   1   1   0
pwm_fall          0   0   0   1   0   0   0   1   0   0   0   1   0   0   0   1   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E11** - trace `testbench`, clock 606 (VCD time 12130000), 315 clocks into its run of counted clocks after a reset; breaks N17.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1   0
ss_active         0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
run_active        1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   3   3   3   3   3   3
max_on_limit      7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
max_on_counts     7   7   7   7   7   7   7   7   2   2   2   2   2   2   2   2   2
SS_done           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E12** - trace `testbench`, clock 678 (VCD time 13570000), 13 clocks into its run of counted clocks after a reset; breaks N15.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1   0
ss_active         1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   3   3   3   3   3   3
max_on_limit      7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
max_on_counts     2   3   3   3   3   4   4   4   2   2   2   2   2   2   2   2   2
SS_done           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   1   1
pwm_fall          1   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E13** - trace `shadow_r2`, clock 4697 (VCD time 46980000), 186 clocks into its run of counted clocks after a reset; breaks N42.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  18  18  18  18  18  18  18  18  18  18
max_on_counts    23  23  23  23  23  23  23  23  18  18  18  18  18  18  18  18  18
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   1
pwm_fall          0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E14** - trace `shadow_r2`, clock 6175 (VCD time 61760000), 393 clocks into its run of counted clocks after a reset; breaks N40.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   1   1   1   1   0   0   0   1   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13  13
max_on_counts    23  23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   1   1   1   1   1   1   0   0   0   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   1
cycle_counter     1   1   1   1   1   1   1   1   1   1   1   2   2   2   2   2   2
```

**E15** - trace `shadow_r2`, clock 19688 (VCD time 196890000), 1052 clocks into its run of counted clocks after a reset; breaks N42.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   1   1   1   1   1   0   0   0   0   0   0   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  18  18  18  18  18  18  18  18  18  18
max_on_counts    23  23  23  23  23  23  23  23  18  18  18  18  18  18  18  18  18
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   1   1   1   1   1   0   0   0   0   0   0   1   1
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E16** - trace `shadow_r3`, clock 14288 (VCD time 142890000), 839 clocks into its run of counted clocks after a reset; breaks N32.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   0   0   0   0   0   0   0   0   0   0   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     24  24  24  24  24  24  24  17  17  17  17  17  17  17  17  17  17
max_on_counts    22  22  22  22  22  23  23  23  17  17  17  17  17  17  17  17  17
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   1   1
pwm_fall          0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E17** - trace `shadow_r3`, clock 17893 (VCD time 178940000), 524 clocks into its run of counted clocks after a reset; breaks N43.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   1   1   1   1   1   1   1   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     24  24  24  24  24  24  24  13  13  13  13  13  13  13  13  13  13
max_on_counts    24  24  24  24  24  24  24  24  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0   0
pwm_fall          1   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     3   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
```

**E18** - trace `shadow_r3`, clock 19525 (VCD time 195260000), 549 clocks into its run of counted clocks after a reset; breaks N7.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     24  24  24  24  24  24  24  19  19  19  19  19  19  19  19  19  19
max_on_counts    21  21  21  21  21  21  21  21  19  19  19  19  19  19  19  19  19
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
cycle_counter     1   1   1   1   1   1   1   2   2   2   2   2   2   2   2   2   2
```

**E19** - trace `shadow_r3`, clock 22957 (VCD time 229580000), 726 clocks into its run of counted clocks after a reset; breaks N22.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   0   0   0   1   1   1   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     19  19  19  19  19  19  19  16  16  16  16  16  16  16  16  16  16
max_on_counts    19  19  19  19  19  19  19  19  16  16  16  16  16  16  16  16  16
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   0   0   0   0   0   1   1   1   0   0   0   1   1   1   1
pwm_fall          0   1   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0
cycle_counter     0   0   1   1   1   1   1   1   1   1   2   2   2   2   2   2   2
```

**E20** - trace `shadow_r3`, clock 25410 (VCD time 254110000), 2201 clocks into its run of counted clocks after a reset; breaks N18.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   1   1   1   1   0   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14  14
max_on_counts    15  15  15  15  15  15  15  15  14  14  14  14  14  14  14  14  14
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   1   1   1   1   1   1   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E21** - trace `shadow_r3`, clock 36297 (VCD time 362980000), 125 clocks into its run of counted clocks after a reset; breaks N18.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   0   0   0   0   0   0   0   0   1   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     22  22  22  22  22  22  22  14  14  14  14  14  14  14  14  14  14
max_on_counts    15  15  15  15  15  15  15  15  14  14  14  14  14  14  14  14  14
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1   1
pwm_fall          0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1
```

**E22** - trace `shadow_r3`, clock 46616 (VCD time 466170000), 3394 clocks into its run of counted clocks after a reset; breaks N44.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   1   0   0   0   1   1   1   1   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     24  24  24  24  24  24  24  22  22  22  22  22  22  22  22  22  22
max_on_counts    24  24  24  24  24  24  24  24  22  22  22  22  22  22  22  22  22
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   1   1   1   1   1   1   1   0   0   0   1   1   1   1   0   0
pwm_fall          0   0   0   0   0   0   0   1   0   0   0   0   0   0   1   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E23** - trace `shadow_r3`, clock 53558 (VCD time 535590000), 1914 clocks into its run of counted clocks after a reset; breaks N42.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   0   0   0   0   0   0   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     23  23  23  23  23  23  23  18  18  18  18  18  18  18  18  18  18
max_on_counts    23  23  23  23  23  23  23  23  18  18  18  18  18  18  18  18  18
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   0   0   0   0   0   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1
```

**E24** - trace `shadow_r4`, clock 8648 (VCD time 86490000), 720 clocks into its run of counted clocks after a reset; breaks N39.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   0   0   0   0   0   0   0   1   1   1   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     20  20  20  20  20  20  20  19  19  19  19  19  19  19  19  19  19
max_on_counts    20  20  20  20  20  20  20  20  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   0   0   0   0   0   0   0   1   1   1   0   0   0
pwm_fall          0   0   0   1   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     0   0   0   0   1   1   1   1   1   1   1   1   1   1   2   2   2
```

**E25** - trace `shadow_r4`, clock 10790 (VCD time 107910000), 694 clocks into its run of counted clocks after a reset; breaks N35.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   1   1   1   1   1   1   1   1   0   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     23  23  23  23  23  23  23  22  22  22  22  22  22  22  22  22  22
max_on_counts    23  23  23  23  23  23  23  23  22  22  22  22  22  22  22  22  22
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   1   1   1   1   1   1   1   1   1   1   0   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
```

**E26** - trace `shadow_r4`, clock 13214 (VCD time 132150000), 279 clocks into its run of counted clocks after a reset; breaks N31.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   1   1   0   0   0   1   1   1   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     22  22  22  22  22  22  22  21  21  21  21  21  21  21  21  21  21
max_on_counts    22  22  22  22  22  22  22  22  21  21  21  21  21  21  21  21  21
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   1   1   0   0   0   1   1   1   0   0
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   1   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   0   0
```

**E27** - trace `shadow_r4`, clock 13236 (VCD time 132370000), 301 clocks into its run of counted clocks after a reset; breaks N26.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   1   1   0   0   0   0   0   0   0   0   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     21  21  21  21  21  21  21  13  13  13  13  13  13  13  13  13  13
max_on_counts    21  21  21  21  21  21  21  21  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   1   1   1   1   0   0   0   0   0   0   0   0   1   1
pwm_fall          0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
```

**E28** - trace `shadow_r4`, clock 18624 (VCD time 186250000), 1191 clocks into its run of counted clocks after a reset; breaks N22.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   0   0   0   1   1   1   1   1   1   1   1   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     18  18  24  24  24  24  24  16  16  16  16  16  16  16  16  16  16
max_on_counts    18  18  18  19  19  19  19  19  16  16  16  16  16  16  16  16  16
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   0   0   0   1   1   1   1   1   1   1   1   0   0   0
pwm_fall          0   0   1   0   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     2   2   2   0   0   0   0   0   0   0   0   0   0   0   1   1   1
```

**E29** - trace `shadow_r4`, clock 43202 (VCD time 432030000), 525 clocks into its run of counted clocks after a reset; breaks N4.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   1   1   1   1   1   0   0   0   0   0   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     18  18  18  18  18  18  18  14  14  14  14  14  14  14  14  14  14
max_on_counts    18  18  18  18  18  18  18  18  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   1   1   1   1   1   0   0   0   0   0   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
```

**E30** - trace `shadow_r4`, clock 57160 (VCD time 571610000), 734 clocks into its run of counted clocks after a reset; breaks N43.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   1   1   1   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     24  24  24  24  24  24  24  13  13  13  13  13  13  13  13  13  13
max_on_counts    24  24  24  24  24  24  24  24  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   1   1   1   1   1   1   1   1   1   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
```

**E31** - trace `shadow_r4`, clock 62887 (VCD time 628880000), 2593 clocks into its run of counted clocks after a reset; breaks N40.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   1   0   0   0   0   0   0   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     24  24  24  24  24  24  24  13  13  13  13  13  13  13  13  13  13
max_on_counts    23  23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   1   1   1   0   0   0   0   0   0   1   1   1
pwm_fall          0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
cycle_counter     2   2   2   2   2   2   2   2   3   3   3   3   3   3   3   3   3
```

**E32** - trace `shadow_r4`, clock 66466 (VCD time 664670000), 2458 clocks into its run of counted clocks after a reset; breaks N41.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14  14
max_on_counts    23  23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
```

**E33** - trace `shadow_r4`, clock 68814 (VCD time 688150000), 152 clocks into its run of counted clocks after a reset; breaks N21.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   1   1   1   1   1   1   1   1   1   0   0   0   0   0   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13  13
max_on_counts    19  19  19  19  19  19  19  19  13  13  13  13  13  13  13  13  13
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   1   1   1   1   1   1   1   1   1   0   0   0   0   0   1
pwm_fall          0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter     1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0
```

**E34** - trace `shadow_r4`, clock 75576 (VCD time 755770000), 373 clocks into its run of counted clocks after a reset; breaks N28.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   1   1   1   0   0   0   0   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     22  22  22  22  22  22  22  16  16  16  16  16  16  16  16  16  16
max_on_counts    22  22  22  22  22  22  22  22  16  16  16  16  16  16  16  16  16
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   1   1   1   1   1   0   0   0   0   1   1   0
pwm_fall          0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   1   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   2
```

**E35** - trace `shadow_r4`, clock 90531 (VCD time 905320000), 208 clocks into its run of counted clocks after a reset; breaks N20.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     18  18  18  18  18  18  18  14  14  14  14  14  14  14  14  14  14
max_on_counts    16  16  17  17  17  17  17  17  14  14  14  14  14  14  14  14  14
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
pwm_fall          0   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     3   3   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E36** - trace `shadow_r4`, clock 110840 (VCD time 1108410000), 403 clocks into its run of counted clocks after a reset; breaks N36.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   1   1   1   0   0   0   0   0   0   0   1   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     24  24  24  24  24  24  24  23  23  23  23  23  23  23  23  23  23
max_on_counts    24  24  24  24  24  24  24  24  23  23  23  23  23  23  23  23  23
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   0   0   1   1   1   0   0   0   0   0   0   0   1   1   1
pwm_fall          0   1   0   0   0   0   1   0   0   0   0   0   0   0   0   0   1
cycle_counter     1   1   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
```

**E37** - trace `shadow_r5`, clock 2355 (VCD time 23560000), 1877 clocks into its run of counted clocks after a reset; breaks N33.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   1   1   1   1   0   0   0   0   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     23  23  23  23  23  23  23  19  19  19  19  19  19  19  19  19  19
max_on_counts    23  23  23  23  23  23  23  23  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   1   1   1   1   0   0   0   0   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
```

**E38** - trace `shadow_r5`, clock 14234 (VCD time 142350000), 1580 clocks into its run of counted clocks after a reset; breaks N26.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   1   0   0   0   0   1   1   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     21  21  21  21  21  21  21  13  13  13  13  13  13  13  13  13  13
max_on_counts    21  21  21  21  21  21  21  21  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   1   0   0   0   0   1   1   1   1   0
pwm_fall          0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   1   0
cycle_counter     2   2   2   2   2   2   2   2   0   0   0   0   0   0   0   0   1
```

**E39** - trace `shadow_r5`, clock 36358 (VCD time 363590000), 527 clocks into its run of counted clocks after a reset; breaks N8.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   0   1   1   1   1   1   1   0   0   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     21  21  21  21  21  21  21  20  20  20  20  20  20  20  20  20  20
max_on_counts    21  21  21  21  21  21  21  21  20  20  20  20  20  20  20  20  20
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   0   0   1   1   1   1   1   1   0   0   1
pwm_fall          0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     2   2   2   2   2   2   2   2   2   2   2   2   2   2   3   3   3
```

**E40** - trace `shadow_r5`, clock 42946 (VCD time 429470000), 1134 clocks into its run of counted clocks after a reset; breaks N25.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   0   0   1   1   1   1   1   1   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     20  20  20  20  20  20  20  16  16  16  16  16  16  16  16  16  16
max_on_counts    20  20  20  20  20  20  20  20  16  16  16  16  16  16  16  16  16
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   0   0   1   1   1   1   1   1   0   0   1   1   1   1
pwm_fall          0   0   1   0   0   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter     3   3   3   0   0   0   0   0   0   0   0   1   1   1   1   1   1
```

**E41** - trace `shadow_r5`, clock 47579 (VCD time 475800000), 553 clocks into its run of counted clocks after a reset; breaks N30.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   0   0   0   1   1   1   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     22  22  22  22  22  22  22  20  20  20  20  20  20  20  20  20  20
max_on_counts    22  22  22  22  22  22  22  22  20  20  20  20  20  20  20  20  20
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   0   0   0   1   1   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
cycle_counter     1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
```

**E42** - trace `shadow_r5`, clock 47686 (VCD time 476870000), 660 clocks into its run of counted clocks after a reset; breaks N24.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   0   0   0   1   1   1   1   1   1   1   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     20  20  20  20  20  20  20  14  14  14  14  14  14  14  14  14  14
max_on_counts    20  20  20  20  20  20  20  20  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   0   0   0   1   1   1   1   1   1   1   0   0   0
pwm_fall          0   0   0   1   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     0   0   0   0   1   1   1   1   1   1   1   1   1   1   0   0   0
```

**E43** - trace `shadow_r5`, clock 57845 (VCD time 578460000), 125 clocks into its run of counted clocks after a reset; breaks N35.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   0   0   0   0   1   1   1   1   0   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  22  22  22  22  22  22  22  22  22  22
max_on_counts    23  23  23  23  23  23  23  23  22  22  22  22  22  22  22  22  22
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   1   1   0   0   0   0   1   1   1   1   0   0   0   0
pwm_fall          0   0   0   0   1   0   0   0   0   0   0   0   1   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E44** - trace `shadow_r5`, clock 79709 (VCD time 797100000), 2211 clocks into its run of counted clocks after a reset; breaks N19.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   0   0   0   0   1   1   1   1   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     24  24  24  24  24  24  24  15  15  15  15  15  15  15  15  15  15
max_on_counts    16  16  16  16  16  16  16  16  15  15  15  15  15  15  15  15  15
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   0   0   0   0   1   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
```

**E45** - trace `shadow_r5`, clock 82169 (VCD time 821700000), 230 clocks into its run of counted clocks after a reset; breaks N41.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14  14
max_on_counts    23  23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
```

**E46** - trace `shadow_r5`, clock 92695 (VCD time 926960000), 1455 clocks into its run of counted clocks after a reset; breaks N39.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     20  20  20  20  20  20  20  19  19  19  19  19  19  19  19  19  19
max_on_counts    20  20  20  20  20  20  20  20  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   1   1   1   1   1   1   1   0   0   0   0   0   0   1   1
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
```

**E47** - trace `shadow_r5`, clock 101193 (VCD time 1011940000), 859 clocks into its run of counted clocks after a reset; breaks N29.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   0   0   1   1   1   0   0   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     22  22  22  22  22  22  22  19  19  19  19  19  19  19  19  19  19
max_on_counts    22  22  22  22  22  22  22  22  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   0   0   0   1   1   1   0   0   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
```

**E48** - trace `shadow_r5`, clock 103802 (VCD time 1038030000), 380 clocks into its run of counted clocks after a reset; breaks N43.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   0   0   0   0   0   0   0   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     24  24  24  24  24  24  24  13  13  13  13  13  13  13  13  13  13
max_on_counts    24  24  24  24  24  24  24  24  13  13  13  13  13  13  12  12  12
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0
pwm_sync_d        1   0   0   0   0   1   1   0   0   0   0   0   0   0   1   1   1
pwm_fall          1   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
cycle_counter     1   2   2   2   2   2   2   0   0   0   0   0   0   0   0   0   0
```

**E49** - trace `shadow_r6`, clock 9640 (VCD time 96410000), 437 clocks into its run of counted clocks after a reset; breaks N38.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   1   1   1   1   1   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     22  22  22  22  22  22  22  13  13  13  13  13  13  13  13  13  13
max_on_counts    20  20  20  20  20  20  20  20  13  13  13  13  13  13  13  13  13
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   1   1   1   1   1   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E50** - trace `shadow_r6`, clock 12834 (VCD time 128350000), 1627 clocks into its run of counted clocks after a reset; breaks N19.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   0   0   0   0   0   0   0   1   1   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     24  24  24  24  24  24  24  15  15  15  15  15  15  15  15  15  15
max_on_counts    16  16  16  16  16  16  16  16  15  15  15  15  15  15  15  15  15
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   0   0   0   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   1
cycle_counter     2   2   2   2   2   2   3   3   3   3   3   3   3   3   3   3   3
```

**E51** - trace `shadow_r6`, clock 15649 (VCD time 156500000), 210 clocks into its run of counted clocks after a reset; breaks N31.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   1   1   0   0   0   0   0   0   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     22  22  22  22  22  22  22  21  21  21  21  21  21  21  21  21  21
max_on_counts    22  22  22  22  22  22  22  22  21  21  21  21  21  21  21  21  21
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   1   1   0   0   0   0   0   0   1   1   1
pwm_fall          0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
```

**E52** - trace `shadow_r6`, clock 27227 (VCD time 272280000), 75 clocks into its run of counted clocks after a reset; breaks N38.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   0   0   0   0   1   1   1   1   1   0   0   0   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13  13
max_on_counts    19  19  19  20  20  20  20  20  13  13  13  13  13  13  13  13  13
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   0   0   0   0   1   1   1   1   1   0   0   0   1   1
pwm_fall          0   0   1   0   0   0   0   0   0   0   0   1   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E53** - trace `shadow_r6`, clock 29749 (VCD time 297500000), 181 clocks into its run of counted clocks after a reset; breaks N10.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   0   0   0   0   0   0   1   1   0   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     22  22  22  22  22  22  22  15  15  15  15  15  15  15  15  15  15
max_on_counts    22  22  22  22  22  22  22  22  15  15  15  15  15  15  15  15  15
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   0   0   0   0   0   0   1   1   0   0   0   0
pwm_fall          0   0   0   0   1   0   0   0   0   0   0   0   1   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E54** - trace `shadow_r6`, clock 34020 (VCD time 340210000), 777 clocks into its run of counted clocks after a reset; breaks N23.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   0   0   0   0   1   1   1   1   0   0   0   0   0   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     20  20  20  20  20  20  20  18  18  18  18  18  18  18  18  18  18
max_on_counts    19  19  19  19  19  19  19  19  18  18  18  18  18  18  18  18  18
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   0   0   0   0   1   1   1   1   0   0   0   0   0   1
pwm_fall          0   0   1   0   0   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter    12  12  12  13  13  13  13  13  13  13  13  14  14  14  14  14  14
```

**E55** - trace `shadow_r6`, clock 40360 (VCD time 403610000), 908 clocks into its run of counted clocks after a reset; breaks N32.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   0   0   1   1   1   1   0   0   1   1   1   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     23  23  23  23  23  23  23  17  17  17  17  17  17  17  17  17  17
max_on_counts    23  23  23  23  23  23  23  23  17  17  17  17  17  17  17  17  17
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   0   0   1   1   1   1   0   0   1   1   1   0   0
pwm_fall          0   0   0   1   0   0   0   0   0   1   0   0   0   0   1   0   0
cycle_counter     1   1   1   1   2   2   2   2   2   2   0   0   0   0   0   1   1
```

**E56** - trace `shadow_r6`, clock 44045 (VCD time 440460000), 116 clocks into its run of counted clocks after a reset; breaks N34.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   0   0   0   0   1   1   1   1   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  20  20  20  20  20  20  20  20  20  20
max_on_counts    23  23  23  23  23  23  23  23  20  20  20  20  20  20  20  20  20
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   0   0   0   0   1   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   1
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E57** - trace `shadow_r6`, clock 47068 (VCD time 470690000), 313 clocks into its run of counted clocks after a reset; breaks N27.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   1   1   0   0   0   1   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     22  22  22  22  22  22  22  13  13  13  13  13  13  13  13  13  13
max_on_counts    22  22  22  22  22  22  22  22  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   1   1   1   1   0   0   0   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E58** - trace `shadow_r6`, clock 52814 (VCD time 528150000), 381 clocks into its run of counted clocks after a reset; breaks N44.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     24  24  24  24  24  24  24  22  22  22  22  22  22  22  22  22  22
max_on_counts    24  24  24  24  24  24  24  24  22  22  22  22  22  22  22  22  22
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   1
pwm_fall          0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1
```

**E59** - trace `shadow_r6`, clock 61993 (VCD time 619940000), 266 clocks into its run of counted clocks after a reset; breaks N20.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   1   0   0   0   0   1   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     17  17  17  17  17  17  17  14  14  14  14  14  14  14  14  14  14
max_on_counts    17  17  17  17  17  17  17  17  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   0   0   0   0   1   1   1   0   0   0   0   1   1   1   1   1
pwm_fall          1   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
cycle_counter     1   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
```

**E60** - trace `shadow_r6`, clock 66885 (VCD time 668860000), 666 clocks into its run of counted clocks after a reset; breaks N36.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   1   1   1   1   0   0   1   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     24  24  24  24  24  24  24  23  23  23  23  23  23  23  23  23  23
max_on_counts    24  24  24  24  24  24  24  24  23  23  23  23  23  23  23  23  23
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   0   0   0   0   0   0   1   1   1   1   0   0   1   1   1   0
pwm_fall          1   0   0   0   0   0   0   0   0   0   1   0   0   0   0   1   0
cycle_counter     0   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   1
```

**E61** - trace `shadow_r6`, clock 68484 (VCD time 684850000), 1473 clocks into its run of counted clocks after a reset; breaks N44.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   0   0   0   1   1   1   1   0   0   0   0   0   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     24  24  24  24  24  24  24  22  22  22  22  22  22  22  22  22  22
max_on_counts    24  24  24  24  24  24  24  24  22  22  22  22  22  22  22  22  22
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   0   0   0   0   0   1   1   1   1   0   0   0   0   0   1
pwm_fall          0   1   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter     1   1   2   2   2   2   2   2   2   2   2   3   3   3   3   3   3
```

**E62** - trace `shadow_r6`, clock 73072 (VCD time 730730000), 1006 clocks into its run of counted clocks after a reset; breaks N30.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   0   0   0   0   0   1   1   1   0   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     22  22  22  22  22  22  22  20  20  20  20  20  20  20  20  20  20
max_on_counts    22  22  22  22  22  22  22  22  20  20  20  20  20  20  20  20  20
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   0   0   0   0   0   1   1   1   0   0   0   0
pwm_fall          0   0   0   0   1   0   0   0   0   0   0   0   1   0   0   0   0
cycle_counter     0   0   0   0   0   1   1   1   1   1   1   1   1   2   2   2   2
```

**E63** - trace `shadow_r6`, clock 81945 (VCD time 819460000), 1050 clocks into its run of counted clocks after a reset; breaks N12.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   1   1   1   1   0   0   1   1   1   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  15  15  15  15  15  15  15  15  15  15
max_on_counts    23  23  23  23  23  23  23  23  15  15  15  15  15  15  15  15  15
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   1   1   1   1   1   1   0   0   1   1   1   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   1   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E64** - trace `shadow_r6`, clock 85613 (VCD time 856140000), 115 clocks into its run of counted clocks after a reset; breaks N9.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   0   0   0   1   1   0   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     22  22  22  22  22  22  22  14  14  14  14  14  14  14  14  14  14
max_on_counts    22  22  22  22  22  22  22  22  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   0   0   0   1   1   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   1   0   0   0   0   1   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E65** - trace `shadow_r6`, clock 88923 (VCD time 889240000), 1154 clocks into its run of counted clocks after a reset; breaks N29.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   0   0   0   1   1   1   1   1   1   0   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     22  22  22  22  22  22  22  19  19  19  19  19  19  19  19  19  19
max_on_counts    22  22  22  22  22  22  22  22  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   0   0   0   0   0   1   1   1   1   1   1   0   0   0   0
pwm_fall          0   1   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0
cycle_counter     1   1   2   2   2   2   2   2   2   2   2   2   2   3   3   3   3
```

**E66** - trace `shadow_r6`, clock 105945 (VCD time 1059460000), 600 clocks into its run of counted clocks after a reset; breaks N41.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   1   1   1   0   0   0   0   0   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14  14
max_on_counts    23  23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   1   1   1   1   1   0   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E67** - trace `shadow_r6`, clock 118362 (VCD time 1183630000), 408 clocks into its run of counted clocks after a reset; breaks N28.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   1   1   1   1   0   0   1   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     23  23  23  23  23  23  23  16  16  16  16  16  16  16  16  16  16
max_on_counts    22  22  22  22  22  22  22  22  16  16  16  16  16  16  16  16  16
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   0   0   0   0   0   0   1   1   1   1   0   0   1   1   1   0
pwm_fall          1   0   0   0   0   0   0   0   0   0   1   0   0   0   0   1   0
cycle_counter     2   3   3   3   3   3   3   3   3   3   3   0   0   0   0   0   1
```

**E68** - trace `shadow_r6`, clock 122283 (VCD time 1222840000), 750 clocks into its run of counted clocks after a reset; breaks N6.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   0   1   1   1   0   0   0   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     21  21  21  21  21  21  21  16  16  16  16  16  16  16  16  16  16
max_on_counts    21  21  21  21  21  21  21  21  16  16  16  16  16  16  16  16  16
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   0   0   1   1   1   0   0   0   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E69** - trace `shadow_r7`, clock 7323 (VCD time 73240000), 942 clocks into its run of counted clocks after a reset; breaks N38.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   1   1   1   1   1   1   1   1   0   0   0   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     20  20  20  20  20  20  20  13  13  13  13  13  13  13  13  13  13
max_on_counts    20  20  20  20  20  20  20  20  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   1   1   1   1   1   1   1   1   0   0   0   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
```

**E70** - trace `shadow_r7`, clock 10066 (VCD time 100670000), 822 clocks into its run of counted clocks after a reset; breaks N24.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   1   0   0   0   1   1   1   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     23  23  23  23  23  23  23  14  14  14  14  14  14  14  14  14  14
max_on_counts    20  20  20  20  20  20  20  20  14  14  14  14  14  14  14  14  14
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   1   0   0   0   1   1   1   0   0   0
pwm_fall          0   0   0   0   0   0   0   1   0   0   0   0   0   1   0   0   0
cycle_counter     3   3   3   3   3   3   3   3   0   0   0   0   0   0   1   1   1
```

**E71** - trace `shadow_r7`, clock 23906 (VCD time 239070000), 1404 clocks into its run of counted clocks after a reset; breaks N5.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   0   0   1   1   1   1   1   0   0   0   0   0   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     19  19  19  19  19  19  19  17  17  17  17  17  17  17  17  17  17
max_on_counts    19  19  19  19  19  19  19  19  17  17  17  17  17  17  17  17  17
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   0   0   1   1   1   1   1   0   0   0   0   0   1   1
pwm_fall          0   0   1   0   0   0   0   0   0   1   0   0   0   0   0   0   0
cycle_counter     3   3   3   0   0   0   0   0   0   0   1   1   1   1   1   1   1
```

**E72** - trace `shadow_r7`, clock 35613 (VCD time 356140000), 826 clocks into its run of counted clocks after a reset; breaks N14.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   1   1   1   1   1   1   1   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     24  24  24  24  24  24  24  20  20  20  20  20  20  20  20  20  20
max_on_counts    24  24  24  24  24  24  24  24  20  20  20  20  20  20  20  20  20
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   0   0   0   0   1   1   1   1   1   1   1   1   1   0   0   0
pwm_fall          1   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E73** - trace `shadow_r7`, clock 48846 (VCD time 488470000), 616 clocks into its run of counted clocks after a reset; breaks N11.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   0   0   1   1   1   0   0   0   0   0   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     22  22  22  22  22  22  22  17  17  17  17  17  17  17  17  17  17
max_on_counts    22  22  22  22  22  22  22  22  17  17  17  17  17  17  17  17  17
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   0   0   1   1   1   0   0   0   0   0   0   0   0
pwm_fall          0   0   0   1   0   0   0   0   1   0   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E74** - trace `shadow_r7`, clock 56927 (VCD time 569280000), 558 clocks into its run of counted clocks after a reset; breaks N13.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   0   0   1   1   1   1   1   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     24  24  24  24  24  24  24  19  19  19  19  19  19  19  19  19  19
max_on_counts    24  24  24  24  24  24  24  24  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   0   0   0   1   1   1   1   1   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
```

**E75** - trace `shadow_r7`, clock 58793 (VCD time 587940000), 228 clocks into its run of counted clocks after a reset; breaks N34.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   0   0   1   1   1   1   0   0   0   0   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     24  24  24  24  24  24  24  20  20  20  20  20  20  20  20  20  20
max_on_counts    23  23  23  23  23  23  23  23  20  20  20  20  20  20  20  20  20
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   0   0   1   1   1   1   0   0   0   0   1   1
pwm_fall          0   0   0   0   1   0   0   0   0   0   1   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   1   1   1   1   1   1   0   0   0   0   0   0
```

**E76** - trace `shadow_r7`, clock 69791 (VCD time 697920000), 702 clocks into its run of counted clocks after a reset; breaks N40.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   1   1   0   0   0   0   0   1   1   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13  13
max_on_counts    23  23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   1   1   0   0   0   0   0   1   1   1   1   0
pwm_fall          0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   1   0
cycle_counter     2   2   2   2   2   2   2   3   3   3   3   3   3   3   3   3   0
```

**E77** - trace `shadow_r7`, clock 70914 (VCD time 709150000), 1825 clocks into its run of counted clocks after a reset; breaks N27.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   1   1   1   0   0   0   1   1   1   1   1
ss_active         0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     13  13  13  13  13  13  13  13  13  13  13  13  13  13  13  13  13
max_on_counts    22  22  22  22  22  22  22  22  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   1   1   1   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0
cycle_counter     1   1   1   1   1   1   1   1   1   1   2   2   2   2   2   2   2
```

**E78** - trace `shadow_r7`, clock 78908 (VCD time 789090000), 3878 clocks into its run of counted clocks after a reset; breaks N21.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   1   1   1   1   0   0   1   1   1   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     23  23  23  23  23  23  23  13  13  13  13  13  13  13  13  13  13
max_on_counts    19  19  19  19  19  19  19  19  13  13  13  13  13  13  13  13  13
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   1   1   1   1   0   0   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0
cycle_counter     1   1   1   1   1   1   1   1   1   1   2   2   2   2   2   2   2
```

**E79** - trace `shadow_r7`, clock 93470 (VCD time 934710000), 2087 clocks into its run of counted clocks after a reset; breaks N39.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   0   1   1   1   1   1   1   1   1   1   1   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     20  20  20  20  20  20  20  19  19  19  19  19  19  19  19  19  19
max_on_counts    20  20  20  20  20  20  20  20  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   0   0   0   1   1   1   1   1   1   1   1   1   1   0   0
pwm_fall          0   1   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0
cycle_counter     1   1   2   2   2   2   2   2   2   2   2   2   2   2   2   0   0
```

**E80** - trace `shadow_r7`, clock 98981 (VCD time 989820000), 649 clocks into its run of counted clocks after a reset; breaks N25.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   0   0   0   1   1   1   1   0   0   0   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     21  21  21  21  21  21  21  16  16  16  16  16  16  16  16  16  16
max_on_counts    20  20  20  20  20  20  20  20  16  16  16  16  16  16  16  16  16
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   0   0   0   0   0   0   0   0   0   1   1   1   1   0   0   0
pwm_fall          1   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     0   1   1   1   1   1   1   1   1   1   1   1   1   1   2   2   2
```

**E81** - trace `shadow_r7`, clock 107089 (VCD time 1070900000), 521 clocks into its run of counted clocks after a reset; breaks N33.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   0   0   0   1   1   0   0   0   0   0   1   1   1
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
max_on_limit     23  23  23  23  23  23  23  19  19  19  19  19  19  19  19  19  19
max_on_counts    23  23  23  23  23  23  23  23  19  19  19  19  19  19  19  19  19
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   0   0   0   1   1   0   0   0   0   0   1   1
pwm_fall          0   0   0   0   1   0   0   0   0   1   0   0   0   0   0   0   0
cycle_counter     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E82** - trace `shadow_r7`, clock 109359 (VCD time 1093600000), 219 clocks into its run of counted clocks after a reset; breaks N23.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   1   1   1   1   1   0   0   1   1   1   1   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cycles_per_step   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
max_on_limit     19  19  19  19  19  19  19  18  18  18  18  18  18  18  18  18  18
max_on_counts    19  19  19  19  19  19  19  19  18  18  18  18  18  18  18  18  18
SS_done           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   1   1   1   1   1   0   0   1   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   1
cycle_counter     1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
```
