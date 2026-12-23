# Trace-mined candidates for `fault_arbiter` - 2026-12-20 - commit c2db321

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 24149 | 24146 | 3 | WINDOW_RUN=16, WINDOW_SS=32, BLANK_CLKS=5, FCNT_RUN_W=5, FCNT_SS_W=6 |
| shadow | shadow seeds 1-4 | 32010 | 31975 | 35 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r2 | shadow seeds 5-8 | 64012 | 63952 | 60 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r3 | shadow seeds 9-12 | 128012 | 127927 | 85 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `pwm_sync` (input, 1 bit), `cp_sync` (input, 1 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `trip_run` (input, 6 bit), `trip_ss` (input, 6 bit), `window_trip` (output, 1 bit), `window_trip_SS` (output, 1 bit), `fault_count_run_out` (output, 5 bit), `fault_count_ss_out` (output, 6 bit), `pwm_sync_d` (internal, 1 bit), `pwm_rise` (internal, 1 bit), `fault_shifter_SS` (internal, 32 bit), `fault_shifter_RUN` (internal, 16 bit), `cp_delay` (internal, 5 bit).

Left out as another name of the same value: `fault_count_run` = `fault_count_run_out`, `fault_count_ss` = `fault_count_ss_out`.

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 2 | 0 |
| le | 2 | 0 |
| past | 2 | 0 |
| implies | 2 | 0 |
| eventually | 2 | 0 |
| changes_only_when | 2 | 0 |
| changes_with | 1 | 3 |
| changes_need_input | 7 | 0 |
| pulse_width | 1 | 0 |
| min_gap | 2 | 1 |
| counter_step | 2 | 0 |
| **total** | 25 | 4 |

Not listed: 4 a contrapositive twin; 3 a weaker cause of a listed stability rule; 10 follows from a past relation over an input and the stimulus; 2 implied through another listed implication; 2 over inputs alone (stimulus, not design).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `fault_count_run_out <= WINDOW_RUN` | 248000 (distinct 17) | `fault_count_run_out <= WINDOW_RUN` |
| M2 | range | `fault_count_ss_out <= WINDOW_SS` | 248000 (distinct 33) | `fault_count_ss_out <= WINDOW_SS` |
| M3 | le | `fault_count_run_out <= fault_shifter_RUN` | 248000 (strict 100290) | not expressible: the checker has no fault_shifter_RUN |
| M4 | le | `fault_count_ss_out <= fault_shifter_SS` | 248000 (strict 47543) | not expressible: the checker has no fault_shifter_SS |
| M5 | past | `pwm_sync_d == $past(pwm_sync)` | 247927 | not expressible: the checker has no pwm_sync_d |
| M6 | past | `pwm_rise == $rose(pwm_sync)` | 247927 | not expressible: the checker has no pwm_rise |
| M7 | implies | `window_trip -> run_active` | 53589 | `window_trip |-> run_active` |
| M8 | implies | `window_trip_SS -> ss_active` | 18258 | `window_trip_SS |-> ss_active` |
| M9 | eventually | `(fault_count_ss_out >= WINDOW_SS - 1) is followed by window_trip_SS within the run (longest wait 7030)` | 2685 (delay 7030; open 0) | not expressible as drafted: the longest wait (7030 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M10 | eventually | `(fault_count_ss_out >= WINDOW_SS - 2) is followed by window_trip_SS within the run (longest wait 7045)` | 5111 (delay 7045; open 0) | not expressible as drafted: the longest wait (7045 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M11 | changes_only_when | `fault_count_ss_out changes only on the clock after !run_active` | 1568 | `$past(rst_n) && run_active |=> $stable(fault_count_ss_out)` |
| M12 | changes_only_when | `fault_shifter_SS changes only on the clock after !run_active` | 2526 | not expressible: the checker has no fault_shifter_SS |
| M13 | changes_with | `fault_count_ss_out changes only on a clock where !window_trip` | 1568 | `($past(rst_n) && $changed(fault_count_ss_out)) |-> !window_trip` |
| M14 | changes_need_input | `window_trip changes only within 1 clock of a change of an input` | 680 (delay 1) | not expressible: the checker has no cp_sync |
| M15 | changes_need_input | `window_trip_SS changes only within 1 clock of a change of an input` | 242 (delay 1) | not expressible: the checker has no cp_sync |
| M16 | changes_need_input | `fault_count_run_out changes only within 1 clock of a change of an input` | 3883 (delay 1) | not expressible: the checker has no cp_sync |
| M17 | changes_need_input | `fault_count_ss_out changes only within 1 clock of a change of an input` | 1568 (delay 1) | not expressible: the checker has no cp_sync |
| M18 | changes_need_input | `fault_shifter_SS changes only within 1 clock of a change of an input` | 2526 (delay 1) | not expressible: the checker has no cp_sync, fault_shifter_SS |
| M19 | changes_need_input | `fault_shifter_RUN changes only within 1 clock of a change of an input` | 5982 (delay 1) | not expressible: the checker has no cp_sync, fault_shifter_RUN |
| M20 | changes_need_input | `cp_delay changes only within 5 clocks of a change of an input` | 18981 (delay 5) | not expressible: the checker has no cp_delay, cp_sync |
| M21 | pulse_width | `window_trip_SS is high at least 2 clocks at a time` | 125 (pulses 125) | `($past(rst_n) && $past(rst_n, 2) && $fell(window_trip_SS)) |-> ($past(window_trip_SS, 2))` |
| M22 | min_gap | `window_trip stays low at least 3 clocks between pulses` | 288 (gaps 288) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $rose(window_trip)) |-> (!$past(window_trip, 2) && !$past(window_trip, 3))` |
| M23 | min_gap | `window_trip_SS stays low at least 8 clocks between pulses` | 75 (gaps 75) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $rose(window_trip_SS)) |-> (!$past(window_trip_SS, 2) && !$past(window_trip_SS, 3) && !$past(window_trip_SS, 4) && !$past(window_trip_SS, 5) && !$past(window_trip_SS, 6) && !$past(window_trip_SS, 7) && !$past(window_trip_SS, 8))` |
| M24 | counter_step | `fault_count_run_out steps only by hold, +1, -1, clear to 0` | 2173 (steps hold 244044, inc 2173, dec 1368, clear 342) | `$past(rst_n) |-> ((fault_count_run_out == $past(fault_count_run_out)) || (fault_count_run_out == $past(fault_count_run_out) + 1'b1) || (fault_count_run_out == $past(fault_count_run_out) - 1'b1) || (fault_count_run_out == '0))` |
| M25 | counter_step | `fault_count_ss_out steps only by hold, +1, -1, clear to 0` | 973 (steps hold 246359, inc 973, dec 494, clear 101) | `$past(rst_n) |-> ((fault_count_ss_out == $past(fault_count_ss_out)) || (fault_count_ss_out == $past(fault_count_ss_out) + 1'b1) || (fault_count_ss_out == $past(fault_count_ss_out) - 1'b1) || (fault_count_ss_out == '0))` |

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | changes_with | `fault_shifter_SS changes only on a clock where !window_trip` | 2526 | 1 time | E3 | not expressible: the checker has no fault_shifter_SS |
| N2 | changes_with | `fault_count_ss_out changes only on a clock where !run_active` | 1568 | 1 time | E1 | `($past(rst_n) && $changed(fault_count_ss_out)) |-> !run_active` |
| N3 | changes_with | `fault_shifter_SS changes only on a clock where !run_active` | 2526 | 3 times | E1, E3, E4 | not expressible: the checker has no fault_shifter_SS |
| N4 | min_gap | `window_trip stays low at least 5 clocks between pulses` | 288 (gaps 288) | 1 time | E2 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $rose(window_trip)) |-> (!$past(window_trip, 2) && !$past(window_trip, 3) && !$past(window_trip, 4) && !$past(window_trip, 5))` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 2020 (VCD time 40410000), 2017 clocks into its run of counted clocks after a reset; breaks N2, N3.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   0   0   0   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0
ss_active             1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
run_active            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
trip_run             16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16
trip_ss               3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    2   2   2   2   2   2   2   2   3   3   3   3   3   3   3   3   3
pwm_sync_d            1   0   0   0   0   0   0   0   1   1   1   1   0   0   0   0   0
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS      3   3   3   3   3   3   3   3   7   7   7   7   7   7   7   7   7
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay             31  31  31  31  31  31  31  31  31  31  31  31  30  28  24  16   0
```

**E2** - trace `shadow`, clock 3450 (VCD time 34510000), 3448 clocks into its run of counted clocks after a reset; breaks N4.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              1   1   1   1   1   0   0   1   1   1   1   1   1   1   1   1   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
trip_run              1   1   1   1   1   6   6   6   6   6   6   6   6   6   6   6   6
trip_ss               9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
window_trip           1   1   1   1   1   0   0   0   1   1   1   1   1   1   1   1   1
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   5   5   5   5   5   5   5   5   6   6   6   6   6   6   6   6   6
fault_count_ss_out    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d            1   1   1   1   1   1   0   0   1   1   1   1   1   1   1   1   1
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_RUN    31  31  31  31  31  31  31  31  63  63  63  63  63  63  63  63  63
cp_delay              7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
```

**E3** - trace `shadow`, clock 10199 (VCD time 102000000), 2193 clocks into its run of counted clocks after a reset; breaks N1, N3.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   0   0   0   0   0   1
cp_sync               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
trip_run              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_ss               9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
window_trip           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
pwm_sync_d            0   0   0   0   0   0   0   0   1   1   1   1   0   0   0   0   0
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   1
fault_shifter_SS     30  30  30  30  30  30  30  30  60  60  60  60  60  60  60  60  60
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E4** - trace `shadow_r3`, clock 76516 (VCD time 765170000), 2957 clocks into its run of counted clocks after a reset; breaks N3.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   1   0   0   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
trip_run              0   0   0   0   0   0   0   6   6   6   6   6   6   6   6   6   6
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
fault_count_ss_out    7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
pwm_sync_d            0   0   0   0   0   0   0   0   1   1   1   1   1   0   0   0   0
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    671 671 671 671 671 671 671 671 319 319 319 319 319 319 319 319 319
fault_shifter_RUN    24  24  24  24  24  24  24  24  24  24  24  24  24  24  24  24  24
cp_delay              7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
```
