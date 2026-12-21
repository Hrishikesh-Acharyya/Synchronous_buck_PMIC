# Trace-mined candidates for `soft_start` - 2026-12-21 - commit 42d1830

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 765 | 734 | 31 | MIN_ON_COUNTS=2, ON_TIME_W=3, MIN_ON_CNT=2 |
| testbench_dut_pkg | testbench seeds 1 | 765 | 734 | 31 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow | shadow seeds 1-4 | 16015 | 15966 | 49 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r2 | shadow seeds 5-8 | 32007 | 31904 | 103 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r3 | shadow seeds 9-12 | 64011 | 63839 | 172 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r4 | shadow seeds 13-16 | 128014 | 127704 | 310 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r5 | shadow seeds 17-20 | 128013 | 127650 | 363 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r6 | shadow seeds 21-24 | 128010 | 127706 | 304 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r7 | shadow seeds 25-28 | 128011 | 127727 | 284 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |

Capture: the clock cap: 625611 clocks captured, max_clocks 600000. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `pwm_sync` (input, 1 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `cycles_per_step` (input, 7 bit), `max_on_limit` (input, 3 to 7 bit), `max_on_counts` (output, 3 to 7 bit), `SS_done` (output, 1 bit), `pwm_sync_d` (internal, 1 bit), `pwm_fall` (internal, 1 bit), `cycle_counter` (internal, 7 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 2 | 0 |
| neq | 2 | 0 |
| le | 1 | 0 |
| past | 2 | 0 |
| implies | 2 | 1 |
| next | 1 | 0 |
| changes_only_when | 1 | 0 |
| changes_with | 2 | 0 |
| changes_need_input | 2 | 0 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| implies_and | 2 | 2 |
| next_and | 4 | 0 |
| after_reset | 2 | 0 |
| cond_step | 1 | 0 |
| **total** | 26 | 3 |

Not listed: 2 a contrapositive twin; 2 a next or bounded rule whose consequent is an input; 1 a next-clock near-rule whose same-clock twin shows the same breaks; 2 a response whose consequent recurs within the bound on its own (the antecedent plays no part); 4 a three-signal rule merged into one over a set of values; 1 a weaker cause of a listed stability rule; 9 follows from a past relation over an input and the stimulus; 2 implied through another listed implication; 4 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `max_on_counts >= MIN_ON_CNT` | 623964 (distinct 78) | not expressible: the checker has no MIN_ON_CNT |
| M2 | range | `cycle_counter <= 3` | 623964 (distinct 4; numeric bound over traces built with different parameters) | not expressible: the checker has no cycle_counter |
| M3 | neq | `cycles_per_step != cycle_counter` | 623964 | not expressible: the checker has no cycle_counter |
| M4 | neq | `max_on_limit != cycle_counter` | 623964 | not expressible: the checker has no cycle_counter |
| M5 | le | `cycle_counter <= max_on_counts` | 623964 (strict 623952) | not expressible: the checker has no cycle_counter |
| M6 | past | `pwm_sync_d == $past(pwm_sync)` | 623319 | `$past(rst_n) |-> (pwm_sync_q == $past(pwm_sync))` |
| M7 | past | `pwm_fall == $fell(pwm_sync)` | 623319 | not expressible: the checker has no pwm_fall |
| M8 | implies | `(cycles_per_step == 7'd1) -> (cycle_counter == 7'd0)` | 157674 | not expressible: the checker has no cycle_counter |
| M9 | implies | `(cycle_counter == 7'd3) -> (cycles_per_step == 7'd4)` | 13639 | not expressible: the checker has no cycle_counter |
| M10 | next | `(cycles_per_step == 7'd1) |=> (cycle_counter == 7'd0)` | 157518 | not expressible: the checker has no cycle_counter |
| M11 | changes_only_when | `cycle_counter changes only on the clock after !run_active` | 10594 | not expressible: the checker has no cycle_counter |
| M12 | changes_with | `max_on_counts changes only on a clock where !run_active` | 5300 | `($past(rst_n) && $changed(max_on_counts)) |-> !run_active` |
| M13 | changes_with | `SS_done changes only on a clock where !run_active` | 1181 | `($past(rst_n) && $changed(SS_done)) |-> !run_active` |
| M14 | changes_need_input | `max_on_counts changes only within 1 clock of a change of an input` | 5300 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(max_on_counts)) |-> ($changed(pwm_sync) || $changed(ss_active) || $changed(run_active) || $changed(cycles_per_step) || $changed(max_on_limit) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(cycles_per_step, 1) != $past(cycles_per_step, 2)) || ($past(max_on_limit, 1) != $past(max_on_limit, 2)))` |
| M15 | changes_need_input | `cycle_counter changes only within 1 clock of a change of an input` | 10594 (delay 1) | not expressible: the checker has no cycle_counter |
| M16 | counter_step | `cycle_counter steps only by hold, +1, clear to 0` | 7123 (steps hold 612725, inc 7123, dec 0, clear 3471) | not expressible: the checker has no cycle_counter |
| M17 | counter_bound | `cycle_counter wraps at 3: from there it only holds or steps to 0` | 12460 (held 12460; numeric bound over traces built with different parameters) | not expressible: the checker has no cycle_counter |
| M18 | implies_and | `(run_active && (cycle_counter inside {7'd1, 7'd2, 7'd3})) -> SS_done` | 28745 | not expressible: the checker has no cycle_counter |
| M19 | implies_and | `(run_active && !SS_done) -> (cycle_counter == 7'd0)` | 28 | not expressible: the checker has no cycle_counter |
| M20 | next_and | `(run_active && (cycle_counter inside {7'd1, 7'd2, 7'd3})) |=> SS_done` | 28719 | not expressible: the checker has no cycle_counter |
| M21 | next_and | `(!ss_active && !run_active) |=> (cycle_counter == 7'd0)` | 67354 | not expressible: the checker has no cycle_counter |
| M22 | next_and | `(!ss_active && !SS_done) |=> (cycle_counter == 7'd0)` | 67017 | not expressible: the checker has no cycle_counter |
| M23 | next_and | `(run_active && !SS_done) |=> (cycle_counter == 7'd0)` | 28 | not expressible: the checker has no cycle_counter |
| M24 | after_reset | `!SS_done holds on the first 2 clocks after every reset release` | 645 (delay 2) | `(!$past(rst_n) || !$past(rst_n, 2)) |-> !SS_done` |
| M25 | after_reset | `(cycle_counter == 7'd0) holds on the first 2 clocks after every reset release` | 645 (delay 2) | not expressible: the checker has no cycle_counter |
| M26 | cond_step | `(!run_active && pwm_fall) |=> cycle_counter == $past(cycle_counter) + 1 or 0` | 18787 (restated: pwm_fall as $fell(pwm_sync)) | not expressible: the checker has no cycle_counter |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>6 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | holds_until | `SS_done, once true, ends only on the clock after !ss_active` | 439732 | `$past(rst_n) && SS_done && ss_active |=> SS_done` | a_done_falls_on_exit | implied but after an unsampled reset pulse |
| L2 | holds_until | `!SS_done, once true, ends only on the clock after ss_active` | 184232 | `$past(rst_n) && !SS_done && !ss_active |=> !SS_done` | a_done_rises_at_target | implied |
| L3 | changes_only_when | `max_on_counts changes only on the clock after !run_active` | 5300 | `$past(rst_n) && run_active |=> $stable(max_on_counts)` | a_hold_in_run | implied but after an unsampled reset pulse |
| L4 | changes_only_when | `SS_done changes only on the clock after !run_active` | 1181 | `$past(rst_n) && run_active |=> $stable(SS_done)` | a_hold_in_run | implied but after an unsampled reset pulse |
| L5 | changes_need_input | `SS_done changes only within 1 clock of a change of an input` | 1181 | `($past(rst_n) && $past(rst_n, 2) && $changed(SS_done)) |-> ($changed(pwm_sync) || $changed(ss_active) || $changed(run_active) || $changed(cycles_per_step) || $changed(max_on_limit) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(cycles_per_step, 1) != $past(cycles_per_step, 2)) || ($past(max_on_limit, 1) != $past(max_on_limit, 2)))` | a_done_falls_on_exit, a_done_follows_target, a_done_rises_at_target, a_done_with_last_step, a_floor_when_idle, a_ceiling_moves_by_known_path, a_step_waits_whole_window | implied but after an unsampled reset pulse |
| L6 | next_and | `(!ss_active && !run_active) |=> !SS_done` | 67354 | `$past(rst_n) && (!ss_active && !run_active) |=> !SS_done` | a_floor_when_idle | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `cycle_counter` | internal | 7 | M2, M3, M4, M5, M8, M9, M10, M11, M15, M16, M17, M18, M19, M20, M21, M22, M23, M25, M26, N2, N3 | - | no definition over the checker's ports was found |
| `pwm_fall` | internal | 1 | M7 | - | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- two values together in only one kind of trace: `SS_done == 0 && run_active == 1` (28 clocks, only in testbench)

- input combinations never reached: `ss_active == 1 && run_active == 1`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `cycle_counter changes only on the clock after !SS_done` (10594; broken at shadow clock 11191); changes_only_when `cycle_counter changes only on the clock after !pwm_sync` (10594; broken at shadow clock 4348); changes_with `cycle_counter changes only on a clock where !pwm_sync` (10594; broken at shadow clock 4199); changes_with `cycle_counter changes only on a clock where !pwm_sync_d` (10594; broken at shadow clock 4348); changes_only_when `max_on_counts changes only on the clock after !pwm_sync` (5300; broken at shadow clock 191); changes_with `max_on_counts changes only on a clock where !pwm_sync` (5300; broken at shadow clock 191); changes_with `max_on_counts changes only on a clock where !pwm_sync_d` (5300; broken at shadow clock 191); onehot0 `$onehot0(cycle_counter)` (1468; broken at shadow clock 3183); changes_only_when `SS_done changes only on the clock after !pwm_sync` (1181; broken at shadow clock 7152); changes_with `SS_done changes only on a clock where !pwm_sync` (1181; broken at shadow clock 7152); changes_with `SS_done changes only on a clock where !pwm_sync_d` (1181; broken at shadow clock 7152); counter_bound `cycle_counter wraps at 2: from there it only holds or steps to 0` (28; broken at shadow clock 3183)

- holds only on the shadow traces: neq `max_on_counts != cycle_counter` (622496; broken at testbench clock 17); neq `max_on_counts != cycles_per_step` (622496; broken at testbench clock 21); implies `run_active -> SS_done` (438204; broken at testbench_dut_pkg clock 65); next `run_active |=> SS_done` (437754; broken at testbench_dut_pkg clock 66)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | implies | `run_active -> SS_done` | 438280 | 1 time | E4 | `run_active |-> SS_done` |
| N2 | implies_and | `(ss_active && (cycle_counter == 7'd3)) -> !SS_done` | 12045 | 2 times | E1, E2 | not expressible: the checker has no cycle_counter |
| N3 | implies_and | `(!run_active && (cycle_counter == 7'd3)) -> !SS_done` | 12050 | 3 times | E1, E2, E3 | not expressible: the checker has no cycle_counter |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `shadow_r4`, clock 31297 (VCD time 312980000), 158 clocks into its run of counted clocks after a reset; breaks N2, N3.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   1   1   1   1   1   1   1   0   0   0   0
ss_active         1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
run_active        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     23  23  23  23  23  23  23  12  12  12  12  12  12  12  12  12  12
max_on_counts    14  14  14  14  14  14  14  14  12  12  12  12  12  12  12  12  12
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        0   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
cycle_counter     3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
```

**E2** - trace `shadow_r7`, clock 50360 (VCD time 503610000), 380 clocks into its run of counted clocks after a reset; breaks N2, N3.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   0   0   0   1   1   1   1   1   1   1   0
ss_active         1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
run_active        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     24  24  24  24  24  24  24  12  12  12  12  12  12  12  12  12  12
max_on_counts    19  19  19  19  19  19  19  19  12  12  12  12  12  12  12  12  12
SS_done           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_sync_d        1   1   1   1   1   1   1   0   0   0   1   1   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   1
cycle_counter     2   2   2   2   2   2   2   3   3   3   3   3   3   3   3   3   3
```

**E3** - trace `shadow_r7`, clock 51248 (VCD time 512490000), 1268 clocks into its run of counted clocks after a reset; breaks N3.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   1   1   1   1   1   0   0   1   1   1   1   1   1   0
ss_active         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
cycles_per_step   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
max_on_limit     13  13  13  13  13  13  13  13  13  13  13  13  13  13  13  13  13
max_on_counts    12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12  12
SS_done           1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
pwm_sync_d        0   0   0   0   1   1   1   1   1   0   0   1   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   1
cycle_counter     3   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0
```

**E4** - trace `testbench_dut_pkg`, clock 65 (VCD time 1310000), 62 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   1   1   0   0   0   0   1   1   0   0   1   1   0   0
ss_active         1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
run_active        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
cycles_per_step   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
max_on_limit     83  83  83  83  83  83  83  83  83  83  83  83  83  83  83  83  83
max_on_counts    14  14  14  14  14  14  15  15  15  15  15  15  15  15  15  15  15
SS_done           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   1   0   0   1   1   0   0   0   0   1   1   0   0   1   1   0
pwm_fall          0   1   0   0   0   1   0   0   0   0   0   1   0   0   0   1   0
cycle_counter     1   1   2   2   2   2   0   0   0   0   0   0   0   0   0   0   0
```
