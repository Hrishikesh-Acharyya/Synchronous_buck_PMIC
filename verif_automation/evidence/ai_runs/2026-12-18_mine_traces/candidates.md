# Trace-mined candidates for `pgood_gen` - 2026-12-18 - commit 10443fa

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 359 | 353 | 6 | PGOOD_DELAY_CYCLES=5, PGOOD_DELAY_W=3, TARGET=5 |
| shadow | shadow seeds 1-4 | 8012 | 7986 | 26 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r2 | shadow seeds 5-8 | 16010 | 15946 | 64 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r3 | shadow seeds 9-12 | 32011 | 31947 | 64 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r4 | shadow seeds 13-16 | 64014 | 63853 | 161 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 4). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `pwm_sync` (input, 1 bit), `pgood_comp` (input, 1 bit), `run_active` (input, 1 bit), `PGOOD` (output, 1 bit), `pwm_sync_d` (internal, 1 bit), `pwm_fall` (internal, 1 bit), `qualify_counter` (internal, 3 bit).

State and small registers: `qualify_counter` (small).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| past | 2 | 0 |
| implies | 3 | 1 |
| next | 3 | 0 |
| holds_until | 2 | 0 |
| changes_only_when | 3 | 0 |
| changes_with | 1 | 0 |
| changes_need_input | 2 | 0 |
| counter_step | 1 | 0 |
| counter_bound | 1 | 0 |
| **total** | 19 | 1 |

Not listed: 1 a cause past max_causes; 4 a contrapositive twin; 7 a weaker cause of a listed stability rule; 2 a weaker consequent of a listed implication; 9 follows from a past relation over an input and the stimulus; 23 implied through another listed implication; 1 the contrapositive of a listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `qualify_counter <= PGOOD_DELAY_CYCLES` | 120085 (distinct 6) | `dut_qualify_counter <= QUAL_CYCLES` |
| M2 | past | `pwm_sync_d == $past(pwm_sync)` | 119958 | not expressible: the checker has no pwm_sync_d |
| M3 | past | `pwm_fall == $fell(pwm_sync)` | 119958 | `$past(rst_n) |-> (dut_pwm_fall == $fell(pwm_sync))` |
| M4 | implies | `PGOOD -> pgood_comp` | 18084 | `PGOOD |-> pgood_comp` |
| M5 | implies | `PGOOD -> run_active` | 18084 | `PGOOD |-> run_active` |
| M6 | implies | `PGOOD -> (qualify_counter == PGOOD_DELAY_CYCLES)` | 18084 | `PGOOD |-> (dut_qualify_counter == QUAL_CYCLES)` |
| M7 | next | `!pgood_comp |=> (qualify_counter == 3'd0)` | 61329 | `$past(rst_n) && !pgood_comp |=> (dut_qualify_counter == 3'd0)` |
| M8 | next | `!run_active |=> (qualify_counter == 3'd0)` | 63762 | `$past(rst_n) && !run_active |=> (dut_qualify_counter == 3'd0)` |
| M9 | next | `PGOOD |=> (qualify_counter == PGOOD_DELAY_CYCLES)` | 18070 | `$past(rst_n) && PGOOD |=> (dut_qualify_counter == QUAL_CYCLES)` |
| M10 | holds_until | `!PGOOD, once true, ends only on the clock after pwm_fall` | 102001 (ends 149) | `$past(rst_n) && !PGOOD && !dut_pwm_fall |=> !PGOOD` |
| M11 | holds_until | `!PGOOD, once true, ends only on the clock after pgood_comp` | 102001 (ends 149) | `$past(rst_n) && !PGOOD && !pgood_comp |=> !PGOOD` |
| M12 | changes_only_when | `PGOOD changes only on the clock after (qualify_counter >= PGOOD_DELAY_CYCLES - 1)` | 284 | `$past(rst_n) && !(dut_qualify_counter >= QUAL_CYCLES - 1) |=> $stable(PGOOD)` |
| M13 | changes_only_when | `PGOOD changes only on the clock after run_active` | 284 | `$past(rst_n) && !run_active |=> $stable(PGOOD)` |
| M14 | changes_only_when | `qualify_counter changes only on the clock after !PGOOD` | 964 | `$past(rst_n) && PGOOD |=> $stable(dut_qualify_counter)` |
| M15 | changes_with | `PGOOD changes only on a clock where (qualify_counter == PGOOD_DELAY_CYCLES)` | 284 | `($past(rst_n) && $changed(PGOOD)) |-> (dut_qualify_counter == QUAL_CYCLES)` |
| M16 | changes_need_input | `PGOOD changes only within 1 clock of a change of an input` | 284 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(PGOOD)) |-> ($changed(pwm_sync) || $changed(pgood_comp) || $changed(run_active) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(pgood_comp, 1) != $past(pgood_comp, 2)) || ($past(run_active, 1) != $past(run_active, 2)))` |
| M17 | changes_need_input | `qualify_counter changes only within 1 clock of a change of an input` | 964 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(dut_qualify_counter)) |-> ($changed(pwm_sync) || $changed(pgood_comp) || $changed(run_active) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(pgood_comp, 1) != $past(pgood_comp, 2)) || ($past(run_active, 1) != $past(run_active, 2)))` |
| M18 | counter_step | `qualify_counter steps only by hold, +1, clear to 0` | 754 (steps hold 118994, inc 754, dec 0, clear 210) | `$past(rst_n) |-> ((dut_qualify_counter == $past(dut_qualify_counter)) || (dut_qualify_counter == $past(dut_qualify_counter) + 1'b1) || (dut_qualify_counter == '0))` |
| M19 | counter_bound | `qualify_counter saturates at PGOOD_DELAY_CYCLES: from there it only holds or clears` | 18070 (held 18070) | `($past(rst_n) && ($past(dut_qualify_counter) == QUAL_CYCLES)) |-> ((dut_qualify_counter == QUAL_CYCLES) || (dut_qualify_counter == '0))` |

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | implies | `(qualify_counter == 3'd3) -> run_active` | 2003 | 3 times | E1, E2, E3 | `(dut_qualify_counter == 3'd3) |-> run_active` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `shadow_r2`, clock 7891 (VCD time 78920000), 2580 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   0
pgood_comp        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
PGOOD             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   1   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
pwm_fall          0   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
qualify_counter   2   2   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0
```

**E2** - trace `shadow_r4`, clock 39317 (VCD time 393180000), 3677 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
pgood_comp        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
PGOOD             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1
pwm_fall          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
qualify_counter   3   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0
```

**E3** - trace `shadow_r4`, clock 51123 (VCD time 511240000), 1111 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
pgood_comp        1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
PGOOD             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
pwm_fall          1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
qualify_counter   2   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0
```
