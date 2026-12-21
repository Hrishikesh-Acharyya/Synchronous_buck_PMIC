# Trace-mined candidates for `soft_start` - 2026-12-21 - commit 784694e

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 765 | 734 | 31 | MIN_ON_COUNTS=2, ON_TIME_W=3, MIN_ON_CNT=2 |
| shadow | shadow seeds 1-4 | 16015 | 15966 | 49 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r2 | shadow seeds 5-8 | 32007 | 31904 | 103 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r3 | shadow seeds 9-12 | 64011 | 63839 | 172 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r4 | shadow seeds 13-16 | 128014 | 127704 | 310 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r5 | shadow seeds 17-20 | 128013 | 127650 | 363 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r6 | shadow seeds 21-24 | 128010 | 127706 | 304 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r7 | shadow seeds 25-28 | 128011 | 127727 | 284 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |

Capture: the clock cap: 624846 clocks captured, max_clocks 600000. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `pwm_sync` (input, 1 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `cycles_per_step` (input, 7 bit), `max_on_limit` (input, 3 to 7 bit), `max_on_counts` (output, 3 to 7 bit), `SS_done` (output, 1 bit), `pwm_sync_d` (internal, 1 bit), `pwm_fall` (internal, 1 bit), `cycle_counter` (internal, 7 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 2 | 0 |
| neq | 2 | 0 |
| le | 1 | 0 |
| past | 2 | 0 |
| implies | 6 | 0 |
| next | 3 | 0 |
| bounded_response | 1 | 0 |
| holds_until | 2 | 0 |
| changes_only_when | 3 | 0 |
| changes_with | 2 | 0 |
| changes_need_input | 3 | 0 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| implies_and | 0 | 2 |
| next_and | 3 | 0 |
| after_reset | 2 | 0 |
| cond_step | 1 | 0 |
| **total** | 35 | 2 |

Not listed: 3 a contrapositive twin; 6 a next or bounded rule whose consequent is an input; 3 a response whose consequent recurs within the bound on its own (the antecedent plays no part); 1 a weaker cause of a listed stability rule; 9 follows from a past relation over an input and the stimulus; 3 implied through another listed implication; 5 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `max_on_counts >= MIN_ON_CNT` | 623230 (distinct 19) | `max_on_counts >= MIN_ON_COUNTS` |
| M2 | range | `cycle_counter <= 3` | 623230 (distinct 4; numeric bound over traces built with different parameters) | not expressible: the checker has no cycle_counter |
| M3 | neq | `cycles_per_step != cycle_counter` | 623230 | not expressible: the checker has no cycle_counter |
| M4 | neq | `max_on_limit != cycle_counter` | 623230 | not expressible: the checker has no cycle_counter |
| M5 | le | `cycle_counter <= max_on_counts` | 623230 (strict 623218) | not expressible: the checker has no cycle_counter |
| M6 | past | `pwm_sync_d == $past(pwm_sync)` | 622595 | not expressible: the checker has no pwm_sync_d |
| M7 | past | `pwm_fall == $fell(pwm_sync)` | 622595 | not expressible: the checker has no pwm_fall |
| M8 | implies | `run_active -> SS_done` | 438242 (broken inside reset on 431 of 1616 in-reset clocks) | `run_active |-> SS_done` |
| M9 | implies | `(cycles_per_step == MIN_ON_COUNTS) -> !SS_done` | 35 | `(cycles_per_step == MIN_ON_COUNTS) |-> !SS_done` |
| M10 | implies | `(cycles_per_step == 7'd1) -> (cycle_counter == 7'd0)` | 157136 | not expressible: the checker has no cycle_counter |
| M11 | implies | `(cycle_counter == MIN_ON_COUNTS) -> (cycles_per_step == 7'd3)` | 20 | not expressible: the checker has no cycle_counter |
| M12 | implies | `(cycle_counter == MIN_ON_COUNTS) -> !SS_done` | 20 | not expressible: the checker has no cycle_counter |
| M13 | implies | `(cycle_counter == 7'd3) -> (cycles_per_step == 7'd4)` | 13639 | not expressible: the checker has no cycle_counter |
| M14 | next | `run_active |=> SS_done` | 437792 | `$past(rst_n) && run_active |=> SS_done` |
| M15 | next | `(cycles_per_step == MIN_ON_COUNTS) |=> !SS_done` | 34 | `$past(rst_n) && (cycles_per_step == MIN_ON_COUNTS) |=> !SS_done` |
| M16 | next | `(cycles_per_step == 7'd1) |=> (cycle_counter == 7'd0)` | 156986 | not expressible: the checker has no cycle_counter |
| M17 | bounded_response | `(cycles_per_step == MIN_ON_COUNTS) |-> ##[1:6] (cycle_counter == 7'd1)` | 24 (delay 6; open 0) | not expressible: the checker has no cycle_counter |
| M18 | holds_until | `SS_done, once true, ends only on the clock after !ss_active` | 439719 (ends 364) | `$past(rst_n) && SS_done && ss_active |=> SS_done` |
| M19 | holds_until | `!SS_done, once true, ends only on the clock after ss_active` | 183511 (ends 815) | `$past(rst_n) && !SS_done && !ss_active |=> !SS_done` |
| M20 | changes_only_when | `max_on_counts changes only on the clock after !run_active` | 5186 | `$past(rst_n) && run_active |=> $stable(max_on_counts)` |
| M21 | changes_only_when | `SS_done changes only on the clock after !run_active` | 1179 | `$past(rst_n) && run_active |=> $stable(SS_done)` |
| M22 | changes_only_when | `cycle_counter changes only on the clock after !run_active` | 10566 | not expressible: the checker has no cycle_counter |
| M23 | changes_with | `max_on_counts changes only on a clock where !run_active` | 5186 | `($past(rst_n) && $changed(max_on_counts)) |-> !run_active` |
| M24 | changes_with | `SS_done changes only on a clock where !run_active` | 1179 | `($past(rst_n) && $changed(SS_done)) |-> !run_active` |
| M25 | changes_need_input | `max_on_counts changes only within 1 clock of a change of an input` | 5186 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(max_on_counts)) |-> ($changed(pwm_sync) || $changed(ss_active) || $changed(run_active) || $changed(cycles_per_step) || $changed(max_on_limit) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(cycles_per_step, 1) != $past(cycles_per_step, 2)) || ($past(max_on_limit, 1) != $past(max_on_limit, 2)))` |
| M26 | changes_need_input | `SS_done changes only within 1 clock of a change of an input` | 1179 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(SS_done)) |-> ($changed(pwm_sync) || $changed(ss_active) || $changed(run_active) || $changed(cycles_per_step) || $changed(max_on_limit) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(cycles_per_step, 1) != $past(cycles_per_step, 2)) || ($past(max_on_limit, 1) != $past(max_on_limit, 2)))` |
| M27 | changes_need_input | `cycle_counter changes only within 1 clock of a change of an input` | 10566 (delay 1) | not expressible: the checker has no cycle_counter |
| M28 | counter_step | `cycle_counter steps only by hold, +1, clear to 0` | 7105 (steps hold 612029, inc 7105, dec 0, clear 3461) | not expressible: the checker has no cycle_counter |
| M29 | counter_bound | `cycle_counter wraps at 3: from there it only holds or steps to 0` | 12446 (held 12446; numeric bound over traces built with different parameters) | not expressible: the checker has no cycle_counter |
| M30 | next_and | `(!ss_active && !run_active) |=> !SS_done` | 67252 | `$past(rst_n) && (!ss_active && !run_active) |=> !SS_done` |
| M31 | next_and | `(!ss_active && !run_active) |=> (cycle_counter == 7'd0)` | 67252 | not expressible: the checker has no cycle_counter |
| M32 | next_and | `(!ss_active && !SS_done) |=> (cycle_counter == 7'd0)` | 66888 | not expressible: the checker has no cycle_counter |
| M33 | after_reset | `!SS_done holds on the first 2 clocks after every reset release` | 635 (delay 2) | `(!$past(rst_n) || !$past(rst_n, 2)) |-> !SS_done` |
| M34 | after_reset | `(cycle_counter == 7'd0) holds on the first 2 clocks after every reset release` | 635 (delay 2) | not expressible: the checker has no cycle_counter |
| M35 | cond_step | `(!run_active && pwm_fall) |=> cycle_counter == $past(cycle_counter) + 1 or 0` | 18664 (restated: pwm_fall as $fell(pwm_sync)) | not expressible: the checker has no cycle_counter |

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `cycle_counter` | internal | 7 | M2, M3, M4, M5, M10, M11, M12, M13, M16, M17, M22, M27, M28, M29, M31, M32, M34, M35, N1, N2 | - | no definition over the checker's ports was found |
| `pwm_fall` | internal | 1 | M7 | - | no definition over the checker's ports was found |
| `pwm_sync_d` | internal | 1 | M6 | - | a registered copy is restated with $past |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- input combinations never reached: `ss_active == 1 && run_active == 1`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `cycle_counter changes only on the clock after !SS_done` (10566; broken at shadow clock 11191); changes_only_when `cycle_counter changes only on the clock after !pwm_sync` (10566; broken at shadow clock 4348); changes_with `cycle_counter changes only on a clock where !pwm_sync` (10566; broken at shadow clock 4199); changes_with `cycle_counter changes only on a clock where !pwm_sync_d` (10566; broken at shadow clock 4348); changes_only_when `max_on_counts changes only on the clock after !pwm_sync` (5186; broken at shadow clock 191); changes_with `max_on_counts changes only on a clock where !pwm_sync` (5186; broken at shadow clock 191); changes_with `max_on_counts changes only on a clock where !pwm_sync_d` (5186; broken at shadow clock 191); changes_only_when `SS_done changes only on the clock after !pwm_sync` (1179; broken at shadow clock 7152); changes_with `SS_done changes only on a clock where !pwm_sync` (1179; broken at shadow clock 7152); changes_with `SS_done changes only on a clock where !pwm_sync_d` (1179; broken at shadow clock 7152); onehot0 `$onehot0(cycle_counter)` (734; broken at shadow clock 3183); range `cycle_counter <= MIN_ON_CNT` (734; not tested: 'MIN_ON_CNT'); next `SS_done |=> (cycle_counter < MIN_ON_COUNTS - 1)` (349; not tested: 'MIN_ON_COUNTS'); next `!ss_active |=> (cycle_counter < MIN_ON_COUNTS - 1)` (140; not tested: 'MIN_ON_COUNTS'); counter_bound `cycle_counter wraps at MIN_ON_CNT: from there it only holds or steps to 0` (14; not tested: 'MIN_ON_CNT')

- holds only on the shadow traces: neq `max_on_counts != cycle_counter` (622496; broken at testbench clock 17); neq `max_on_counts != cycles_per_step` (622496; broken at testbench clock 21)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | implies_and | `(ss_active && (cycle_counter == 7'd3)) -> !SS_done` | 12045 | 2 times | E1, E2 | not expressible: the checker has no cycle_counter |
| N2 | implies_and | `(!run_active && (cycle_counter == 7'd3)) -> !SS_done` | 12050 | 3 times | E1, E2, E3 | not expressible: the checker has no cycle_counter |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `shadow_r4`, clock 31297 (VCD time 312980000), 158 clocks into its run of counted clocks after a reset; breaks N1, N2.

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

**E2** - trace `shadow_r7`, clock 50360 (VCD time 503610000), 380 clocks into its run of counted clocks after a reset; breaks N1, N2.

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

**E3** - trace `shadow_r7`, clock 51248 (VCD time 512490000), 1268 clocks into its run of counted clocks after a reset; breaks N2.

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
