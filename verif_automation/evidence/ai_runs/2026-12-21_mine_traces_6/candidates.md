# Trace-mined candidates for `fault_arbiter` - 2026-12-21 - commit 889ffd8

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 24149 | 24146 | 3 | WINDOW_RUN=16, WINDOW_SS=32, BLANK_CLKS=5, FCNT_RUN_W=5, FCNT_SS_W=6 |
| shadow | shadow seeds 1-4 | 32015 | 31970 | 45 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r2 | shadow seeds 5-8 | 64007 | 63936 | 71 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r3 | shadow seeds 9-12 | 128016 | 127891 | 125 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `pwm_sync` (input, 1 bit), `cp_sync` (input, 1 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `trip_run` (input, 6 bit), `trip_ss` (input, 6 bit), `window_trip` (output, 1 bit), `window_trip_SS` (output, 1 bit), `fault_count_run_out` (output, 3 to 5 bit), `fault_count_ss_out` (output, 4 to 6 bit), `pwm_sync_d` (internal, 1 bit), `pwm_rise` (internal, 1 bit), `fault_shifter_SS` (internal, 10 to 32 bit), `fault_shifter_RUN` (internal, 6 to 16 bit), `cp_delay` (internal, 3 to 5 bit).

Left out as another name of the same value: `fault_count_run` = `fault_count_run_out`, `fault_count_ss` = `fault_count_ss_out`.

| Template | Candidates | Anomalies |
|---|---:|---:|
| le | 2 | 0 |
| past | 2 | 0 |
| implies | 14 | 27 |
| next | 14 | 27 |
| bounded_response | 1 | 2 |
| eventually | 4 | 0 |
| changes_only_when | 6 | 0 |
| changes_with | 4 | 0 |
| changes_need_input | 7 | 0 |
| counter_step | 2 | 0 |
| cond_const | 4 | 0 |
| change_follows | 2 | 0 |
| cond_step | 2 | 0 |
| **total** | 64 | 56 |

Not listed: 7 a contrapositive twin; 6 a next or bounded rule whose consequent is an input; 3 a weaker cause of a listed stability rule; 7 a weaker consequent of a listed implication; 9 an eventually rule from a configuration input's level; 10 follows from a past relation over an input and the stimulus; 45 implied through another listed implication; 4 over inputs alone (stimulus, not design); 2 the contrapositive of a listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | le | `fault_count_run_out <= fault_shifter_RUN` | 247943 (strict 31286) | not expressible: the checker has no fault_shifter_RUN |
| M2 | le | `fault_count_ss_out <= fault_shifter_SS` | 247943 (strict 78905) | not expressible: the checker has no fault_shifter_SS |
| M3 | past | `pwm_sync_d == $past(pwm_sync)` | 247855 | not expressible: the checker has no pwm_sync_d |
| M4 | past | `pwm_rise == $rose(pwm_sync)` | 247855 | not expressible: the checker has no pwm_rise |
| M5 | implies | `ss_active -> (fault_count_run_out < WINDOW_RUN - 2)` | 103569 | `ss_active |-> (fault_count_run_out < WINDOW_RUN - 2)` |
| M6 | implies | `run_active -> (fault_count_ss_out < WINDOW_SS - 1)` | 70628 | `run_active |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| M7 | implies | `(trip_run == BLANK_CLKS) -> (fault_count_run_out < WINDOW_RUN)` | 27920 | not expressible: the checker has no BLANK_CLKS |
| M8 | implies | `(trip_run == BLANK_CLKS) -> (fault_count_ss_out < WINDOW_SS)` | 27920 | not expressible: the checker has no BLANK_CLKS |
| M9 | implies | `(trip_run == 6'd2) -> (fault_count_run_out < WINDOW_RUN - 1)` | 37828 | `(trip_run == 6'd2) |-> (fault_count_run_out < WINDOW_RUN - 1)` |
| M10 | implies | `(trip_run == 6'd3) -> (fault_count_run_out < WINDOW_RUN)` | 27920 | `(trip_run == 6'd3) |-> (fault_count_run_out < WINDOW_RUN)` |
| M11 | implies | `(trip_run == 6'd3) -> (fault_count_ss_out < WINDOW_SS)` | 27920 | `(trip_run == 6'd3) |-> (fault_count_ss_out < WINDOW_SS)` |
| M12 | implies | `(trip_run == 6'd4) -> (fault_count_run_out < WINDOW_RUN)` | 25326 | `(trip_run == 6'd4) |-> (fault_count_run_out < WINDOW_RUN)` |
| M13 | implies | `(trip_run == 6'd5) -> (fault_count_run_out < WINDOW_RUN)` | 45560 | `(trip_run == 6'd5) |-> (fault_count_run_out < WINDOW_RUN)` |
| M14 | implies | `(trip_run == 6'd5) -> (fault_count_ss_out < WINDOW_SS - 1)` | 45560 | `(trip_run == 6'd5) |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| M15 | implies | `(fault_count_run_out >= WINDOW_RUN - 1) -> (fault_count_ss_out < WINDOW_SS - 2)` | 2403 | `(fault_count_run_out >= WINDOW_RUN - 1) |-> (fault_count_ss_out < WINDOW_SS - 2)` |
| M16 | implies | `(fault_count_run_out >= WINDOW_RUN - 2) -> (fault_count_ss_out < WINDOW_SS - 1)` | 6077 | `(fault_count_run_out >= WINDOW_RUN - 2) |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| M17 | implies | `(fault_count_ss_out >= WINDOW_SS - 1) -> (fault_count_run_out < WINDOW_RUN - 2)` | 362 | `(fault_count_ss_out >= WINDOW_SS - 1) |-> (fault_count_run_out < WINDOW_RUN - 2)` |
| M18 | implies | `(fault_count_ss_out >= WINDOW_SS - 2) -> (fault_count_run_out < WINDOW_RUN - 1)` | 905 | `(fault_count_ss_out >= WINDOW_SS - 2) |-> (fault_count_run_out < WINDOW_RUN - 1)` |
| M19 | next | `!ss_active |=> !window_trip_SS` | 144323 | `$past(rst_n) && !ss_active |=> !window_trip_SS` |
| M20 | next | `!ss_active |=> (fault_count_ss_out < WINDOW_SS - 1)` | 144323 | `$past(rst_n) && !ss_active |=> (fault_count_ss_out < WINDOW_SS - 1)` |
| M21 | next | `!run_active |=> !window_trip` | 177249 | `$past(rst_n) && !run_active |=> !window_trip` |
| M22 | next | `!run_active |=> (fault_count_run_out < WINDOW_RUN - 2)` | 177249 | `$past(rst_n) && !run_active |=> (fault_count_run_out < WINDOW_RUN - 2)` |
| M23 | next | `(trip_run == BLANK_CLKS) |=> (fault_count_run_out < WINDOW_RUN)` | 27909 | not expressible: the checker has no BLANK_CLKS |
| M24 | next | `(trip_run == BLANK_CLKS) |=> (fault_count_ss_out < WINDOW_SS)` | 27909 | not expressible: the checker has no BLANK_CLKS |
| M25 | next | `(trip_run == 6'd2) |=> (fault_count_run_out < WINDOW_RUN - 1)` | 37815 | `$past(rst_n) && (trip_run == 6'd2) |=> (fault_count_run_out < WINDOW_RUN - 1)` |
| M26 | next | `(trip_run == 6'd3) |=> (fault_count_run_out < WINDOW_RUN)` | 27909 | `$past(rst_n) && (trip_run == 6'd3) |=> (fault_count_run_out < WINDOW_RUN)` |
| M27 | next | `(trip_run == 6'd3) |=> (fault_count_ss_out < WINDOW_SS)` | 27909 | `$past(rst_n) && (trip_run == 6'd3) |=> (fault_count_ss_out < WINDOW_SS)` |
| M28 | next | `(trip_run == 6'd4) |=> (fault_count_run_out < WINDOW_RUN)` | 25310 | `$past(rst_n) && (trip_run == 6'd4) |=> (fault_count_run_out < WINDOW_RUN)` |
| M29 | next | `(trip_run == 6'd5) |=> (fault_count_run_out < WINDOW_RUN)` | 45545 | `$past(rst_n) && (trip_run == 6'd5) |=> (fault_count_run_out < WINDOW_RUN)` |
| M30 | next | `(trip_run == 6'd5) |=> (fault_count_ss_out < WINDOW_SS - 1)` | 45545 | `$past(rst_n) && (trip_run == 6'd5) |=> (fault_count_ss_out < WINDOW_SS - 1)` |
| M31 | next | `(fault_count_run_out >= WINDOW_RUN - 1) |=> (fault_count_ss_out < WINDOW_SS - 2)` | 2403 | `$past(rst_n) && (fault_count_run_out >= WINDOW_RUN - 1) |=> (fault_count_ss_out < WINDOW_SS - 2)` |
| M32 | next | `(fault_count_ss_out >= WINDOW_SS - 2) |=> (fault_count_run_out < WINDOW_RUN - 1)` | 905 | `$past(rst_n) && (fault_count_ss_out >= WINDOW_SS - 2) |=> (fault_count_run_out < WINDOW_RUN - 1)` |
| M33 | bounded_response | `(trip_run == 6'd12) |-> ##[1:8] pwm_sync_d` | 22003 (delay 8; open 1; restated: pwm_sync_d as $past(pwm_sync)) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past((trip_run == 6'd12), 8) && !$past($past(pwm_sync)) && !$past($past(pwm_sync), 2) && !$past($past(pwm_sync), 3) && !$past($past(pwm_sync), 4) && !$past($past(pwm_sync), 5) && !$past($past(pwm_sync), 6) && !$past($past(pwm_sync), 7)) |-> $past(pwm_sync)` |
| M34 | eventually | `(fault_count_run_out >= WINDOW_RUN - 1) is followed by window_trip within the run (longest wait 2490)` | 2371 (delay 2490; open 0) | not expressible as drafted: the longest wait (2490 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M35 | eventually | `(fault_count_run_out >= WINDOW_RUN - 1) is followed by window_trip_SS within the run (longest wait 10045)` | 2151 (delay 10045; open 0) | not expressible as drafted: the longest wait (10045 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M36 | eventually | `(fault_count_run_out >= WINDOW_RUN - 2) is followed by window_trip_SS within the run (longest wait 11167)` | 4774 (delay 11167; open 0) | not expressible as drafted: the longest wait (11167 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M37 | eventually | `(fault_count_ss_out >= WINDOW_SS - 2) is followed by window_trip_SS within the run (longest wait 2110)` | 819 (delay 2110; open 0) | not expressible as drafted: the longest wait (2110 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M38 | changes_only_when | `window_trip changes only on the clock after run_active` | 504 | `$past(rst_n) && !run_active |=> $stable(window_trip)` |
| M39 | changes_only_when | `window_trip_SS changes only on the clock after ss_active` | 685 | `$past(rst_n) && !ss_active |=> $stable(window_trip_SS)` |
| M40 | changes_only_when | `fault_count_run_out changes only on the clock after !ss_active` | 1866 | `$past(rst_n) && ss_active |=> $stable(fault_count_run_out)` |
| M41 | changes_only_when | `fault_count_ss_out changes only on the clock after !run_active` | 2831 | `$past(rst_n) && run_active |=> $stable(fault_count_ss_out)` |
| M42 | changes_only_when | `fault_shifter_SS changes only on the clock after !run_active` | 4672 | not expressible: the checker has no fault_shifter_SS |
| M43 | changes_only_when | `fault_shifter_RUN changes only on the clock after !ss_active` | 3030 | not expressible: the checker has no fault_shifter_RUN |
| M44 | changes_with | `window_trip changes only on a clock where !ss_active` | 504 | `($past(rst_n) && $changed(window_trip)) |-> !ss_active` |
| M45 | changes_with | `window_trip_SS changes only on a clock where !run_active` | 685 | `($past(rst_n) && $changed(window_trip_SS)) |-> !run_active` |
| M46 | changes_with | `fault_count_run_out changes only on a clock where !ss_active` | 1866 | `($past(rst_n) && $changed(fault_count_run_out)) |-> !ss_active` |
| M47 | changes_with | `fault_shifter_RUN changes only on a clock where !ss_active` | 3030 | not expressible: the checker has no fault_shifter_RUN |
| M48 | changes_need_input | `window_trip changes only within 1 clock of a change of an input` | 504 (delay 1) | not expressible: the checker has no cp_sync |
| M49 | changes_need_input | `window_trip_SS changes only within 1 clock of a change of an input` | 685 (delay 1) | not expressible: the checker has no cp_sync |
| M50 | changes_need_input | `fault_count_run_out changes only within 1 clock of a change of an input` | 1866 (delay 1) | not expressible: the checker has no cp_sync |
| M51 | changes_need_input | `fault_count_ss_out changes only within 1 clock of a change of an input` | 2831 (delay 1) | not expressible: the checker has no cp_sync |
| M52 | changes_need_input | `fault_shifter_SS changes only within 1 clock of a change of an input` | 4672 (delay 1) | not expressible: the checker has no cp_sync, fault_shifter_SS |
| M53 | changes_need_input | `fault_shifter_RUN changes only within 1 clock of a change of an input` | 3030 (delay 1) | not expressible: the checker has no cp_sync, fault_shifter_RUN |
| M54 | changes_need_input | `cp_delay changes only within 5 clocks of a change of an input` | 19289 (delay 5) | not expressible: the checker has no cp_delay, cp_sync |
| M55 | counter_step | `fault_count_run_out steps only by hold, +1, -1, clear to 0` | 1186 (steps hold 245989, inc 1186, dec 355, clear 325) | `$past(rst_n) |-> ((fault_count_run_out == $past(fault_count_run_out)) || (fault_count_run_out == $past(fault_count_run_out) + 1'b1) || (fault_count_run_out == $past(fault_count_run_out) - 1'b1) || (fault_count_run_out == '0))` |
| M56 | counter_step | `fault_count_ss_out steps only by hold, +1, -1, clear to 0` | 1877 (steps hold 245024, inc 1877, dec 423, clear 531) | `$past(rst_n) |-> ((fault_count_ss_out == $past(fault_count_ss_out)) || (fault_count_ss_out == $past(fault_count_ss_out) + 1'b1) || (fault_count_ss_out == $past(fault_count_ss_out) - 1'b1) || (fault_count_ss_out == '0))` |
| M57 | cond_const | `ss_active -> fault_count_run_out == 0` | 103569 | `ss_active |-> (fault_count_run_out == 0)` |
| M58 | cond_const | `(fault_count_ss_out >= WINDOW_SS - 1) -> fault_count_run_out == 0` | 362 | `(fault_count_ss_out >= WINDOW_SS - 1) |-> (fault_count_run_out == 0)` |
| M59 | cond_const | `ss_active -> fault_shifter_RUN == 0` | 103569 | not expressible: the checker has no fault_shifter_RUN |
| M60 | cond_const | `(fault_count_ss_out >= WINDOW_SS - 1) -> fault_shifter_RUN == 0` | 362 | not expressible: the checker has no fault_shifter_RUN |
| M61 | change_follows | `fault_count_run_out changes only 0 clocks after a change of fault_shifter_RUN` | 1866 (delay 0) | not expressible: the checker has no fault_shifter_RUN |
| M62 | change_follows | `fault_count_ss_out changes only 0 clocks after a change of fault_shifter_SS` | 2831 (delay 0) | not expressible: the checker has no fault_shifter_SS |
| M63 | cond_step | `((trip_run == 6'd1) && !window_trip) |=> fault_count_run_out == $past(fault_count_run_out) + 1 or 0` | 40160 | `$past(rst_n) && ((trip_run == 6'd1) && !window_trip) |=> ((fault_count_run_out == $past(fault_count_run_out) + 1'b1) || (fault_count_run_out == '0))` |
| M64 | cond_step | `((trip_run == 6'd1) && !window_trip) |=> fault_shifter_RUN == $past(fault_shifter_RUN) + 1 or 0` | 40160 | not expressible: the checker has no fault_shifter_RUN |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion.

<details><summary>7 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | range | `fault_count_run_out <= WINDOW_RUN` | 247943 | `fault_count_run_out <= WINDOW_RUN` | a_run_count_bounded | implied |
| L2 | range | `fault_count_ss_out <= WINDOW_SS` | 247943 | `fault_count_ss_out <= WINDOW_SS` | a_ss_count_bounded | implied |
| L3 | implies | `window_trip -> run_active` | 4788 | `window_trip |-> run_active` | a_trip_run_confined | implied |
| L4 | implies | `window_trip_SS -> ss_active` | 2136 | `window_trip_SS |-> ss_active` | a_trip_ss_confined | implied |
| L5 | mutex | `never ss_active and window_trip together` | 4788 | `!(ss_active && window_trip)` | a_active_signals_mutually_exclusive, a_trip_run_confined | implied |
| L6 | mutex | `never run_active and window_trip_SS together` | 2136 | `!(run_active && window_trip_SS)` | a_active_signals_mutually_exclusive, a_trip_ss_confined | implied |
| L7 | mutex | `never window_trip and window_trip_SS together` | 2136 | `!(window_trip && window_trip_SS)` | a_window_trip_decode, a_window_trip_ss_decode, a_active_signals_mutually_exclusive | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `fault_shifter_RUN` | internal | 16 | M1, M43, M47, M59, M60, M61, M64 | M53 | no definition over the checker's ports was found |
| `cp_sync` | input | 1 | M48, M49, M50, M51 | M52, M53, M54 | no definition over the checker's ports was found |
| `fault_shifter_SS` | internal | 32 | M2, M42, M62 | M52 | no definition over the checker's ports was found |
| `pwm_rise` | internal | 1 | M4 | - | no definition over the checker's ports was found |
| `pwm_sync_d` | internal | 1 | M3 | - | a registered copy is restated with $past |
| `cp_delay` | internal | 5 | - | M54 | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- input combinations never reached: `ss_active == 1 && run_active == 1`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: implies `!window_trip_SS -> (fault_count_ss_out < WINDOW_SS)` (22394; not tested: 'WINDOW_SS'); implies `!window_trip -> (fault_count_run_out < WINDOW_RUN)` (19630; not tested: 'WINDOW_RUN'); implies `!run_active -> (fault_count_run_out < WINDOW_RUN - 1)` (12290; not tested: 'WINDOW_RUN'); implies `!ss_active -> (fault_count_ss_out < WINDOW_SS - 2)` (11894; not tested: 'WINDOW_SS'); next `!ss_active |=> (fault_count_ss_out < WINDOW_SS - 2)` (11893; not tested: 'WINDOW_SS'); implies `run_active -> (fault_count_ss_out < WINDOW_SS - 2)` (11856; not tested: 'WINDOW_SS'); changes_only_when `fault_shifter_SS changes only on the clock after pwm_sync` (4672; broken at shadow clock 10222); changes_with `fault_shifter_SS changes only on a clock where pwm_sync` (4672; broken at shadow clock 5550); changes_with `fault_shifter_SS changes only on a clock where pwm_sync_d` (4672; broken at shadow clock 10222); changes_only_when `fault_shifter_RUN changes only on the clock after pwm_sync` (3030; broken at shadow clock 18509); changes_with `fault_shifter_RUN changes only on a clock where pwm_sync` (3030; broken at shadow clock 3975); changes_with `fault_shifter_RUN changes only on a clock where pwm_sync_d` (3030; broken at shadow clock 18509); changes_only_when `fault_count_ss_out changes only on the clock after pwm_sync` (2831; broken at shadow clock 10222); changes_with `fault_count_ss_out changes only on a clock where pwm_sync` (2831; broken at shadow clock 5550); changes_with `fault_count_ss_out changes only on a clock where pwm_sync_d` (2831; broken at shadow clock 10222); changes_only_when `fault_count_run_out changes only on the clock after pwm_sync` (1866; broken at shadow clock 18509); changes_with `fault_count_run_out changes only on a clock where pwm_sync` (1866; broken at shadow clock 3975); changes_with `fault_count_run_out changes only on a clock where pwm_sync_d` (1866; broken at shadow clock 18509); changes_only_when `window_trip_SS changes only on the clock after pwm_sync` (685; broken at shadow clock 1232); changes_with `window_trip_SS changes only on a clock where pwm_sync` (685; broken at shadow clock 1232); changes_with `window_trip_SS changes only on a clock where pwm_sync_d` (685; broken at shadow clock 1232); changes_only_when `window_trip changes only on the clock after pwm_sync` (504; broken at shadow clock 23355); changes_with `window_trip changes only on a clock where pwm_sync` (504; broken at shadow clock 18508); changes_with `window_trip changes only on a clock where pwm_sync_d` (504; broken at shadow clock 23355)

- holds only on the shadow traces: implies `!cp_sync -> (fault_count_ss_out < WINDOW_SS)` (150671; not tested: 'WINDOW_SS'); next `!cp_sync |=> (fault_count_ss_out < WINDOW_SS)` (150619; not tested: 'WINDOW_SS'); implies `!pwm_sync_d -> (fault_count_run_out < WINDOW_RUN)` (112293; not tested: 'WINDOW_RUN'); implies `!pwm_sync_d -> (fault_count_ss_out < WINDOW_SS)` (112293; not tested: 'WINDOW_SS'); implies `!pwm_sync -> (fault_count_run_out < WINDOW_RUN)` (112254; not tested: 'WINDOW_RUN'); implies `!pwm_sync -> (fault_count_ss_out < WINDOW_SS)` (112254; not tested: 'WINDOW_SS'); pulse_width `window_trip_SS is high at most 2 clocks at a time` (331; broken at testbench clock 658); pulse_width `window_trip is high at most 2 clocks at a time` (235; broken at testbench clock 51); counter_bound `fault_count_run_out tops out at WINDOW_RUN: from there it only holds or clears` (25; not tested: 'WINDOW_RUN')

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | next | `(trip_run == 6'd6) |=> (fault_count_ss_out < WINDOW_SS)` | 47179 | 1 time | E31 | `$past(rst_n) && (trip_run == 6'd6) |=> (fault_count_ss_out < WINDOW_SS)` |
| N2 | next | `(trip_run == 6'd5) |=> (fault_count_ss_out < WINDOW_SS - 2)` | 45545 | 1 time | E19 | `$past(rst_n) && (trip_run == 6'd5) |=> (fault_count_ss_out < WINDOW_SS - 2)` |
| N3 | next | `(trip_run == 6'd1) |=> (fault_count_run_out < WINDOW_RUN)` | 40420 | 1 time | E5 | `$past(rst_n) && (trip_run == 6'd1) |=> (fault_count_run_out < WINDOW_RUN)` |
| N4 | next | `(trip_run == 6'd1) |=> (fault_count_ss_out < WINDOW_SS)` | 40420 | 1 time | E21 | `$past(rst_n) && (trip_run == 6'd1) |=> (fault_count_ss_out < WINDOW_SS)` |
| N5 | next | `(trip_run == 6'd2) |=> (fault_count_run_out < WINDOW_RUN - 2)` | 37815 | 1 time | E15 | `$past(rst_n) && (trip_run == 6'd2) |=> (fault_count_run_out < WINDOW_RUN - 2)` |
| N6 | next | `(trip_run == BLANK_CLKS) |=> (fault_count_ss_out < WINDOW_SS - 1)` | 27909 | 1 time | E27 | not expressible: the checker has no BLANK_CLKS |
| N7 | next | `(trip_run == 6'd3) |=> (fault_count_ss_out < WINDOW_SS - 1)` | 27909 | 1 time | E27 | `$past(rst_n) && (trip_run == 6'd3) |=> (fault_count_ss_out < WINDOW_SS - 1)` |
| N8 | next | `(trip_run == 6'd4) |=> (fault_count_run_out < WINDOW_RUN - 1)` | 25310 | 1 time | E29 | `$past(rst_n) && (trip_run == 6'd4) |=> (fault_count_run_out < WINDOW_RUN - 1)` |
| N9 | next | `(trip_run == 6'd4) |=> (fault_count_ss_out < WINDOW_SS)` | 25310 | 1 time | E11 | `$past(rst_n) && (trip_run == 6'd4) |=> (fault_count_ss_out < WINDOW_SS)` |
| N10 | next | `(fault_count_run_out >= WINDOW_RUN - 2) |=> (fault_count_ss_out < WINDOW_SS - 2)` | 6076 | 1 time | E24 | `$past(rst_n) && (fault_count_run_out >= WINDOW_RUN - 2) |=> (fault_count_ss_out < WINDOW_SS - 2)` |
| N11 | next | `(trip_run == 6'd16) |=> !window_trip` | 1674 | 1 time | E4 | `$past(rst_n) && (trip_run == 6'd16) |=> !window_trip` |
| N12 | next | `(trip_run == 6'd16) |=> (fault_count_run_out < WINDOW_RUN)` | 1674 | 1 time | E4 | `$past(rst_n) && (trip_run == 6'd16) |=> (fault_count_run_out < WINDOW_RUN)` |
| N13 | next | `(trip_run == 6'd16) |=> (fault_count_run_out < WINDOW_RUN - 1)` | 1674 | 1 time | E3 | `$past(rst_n) && (trip_run == 6'd16) |=> (fault_count_run_out < WINDOW_RUN - 1)` |
| N14 | next | `(trip_run == 6'd16) |=> (fault_count_run_out < WINDOW_RUN - 2)` | 1674 | 1 time | E2 | `$past(rst_n) && (trip_run == 6'd16) |=> (fault_count_run_out < WINDOW_RUN - 2)` |
| N15 | next | `(trip_run == 6'd16) |=> (fault_count_ss_out < WINDOW_SS)` | 1674 | 1 time | E6 | `$past(rst_n) && (trip_run == 6'd16) |=> (fault_count_ss_out < WINDOW_SS)` |
| N16 | next | `(fault_count_ss_out >= WINDOW_SS - 2) |=> (fault_count_run_out < WINDOW_RUN - 2)` | 905 | 1 time | E24 | `$past(rst_n) && (fault_count_ss_out >= WINDOW_SS - 2) |=> (fault_count_run_out < WINDOW_RUN - 2)` |
| N17 | next | `(trip_run == WINDOW_RUN) |=> (fault_count_ss_out < WINDOW_SS)` | 48853 | 2 times | E6, E31 | `$past(rst_n) && (trip_run == WINDOW_RUN) |=> (fault_count_ss_out < WINDOW_SS)` |
| N18 | next | `(trip_run == 6'd6) |=> (fault_count_ss_out < WINDOW_SS - 1)` | 47179 | 2 times | E28, E30 | `$past(rst_n) && (trip_run == 6'd6) |=> (fault_count_ss_out < WINDOW_SS - 1)` |
| N19 | next | `(trip_run == 6'd1) |=> (fault_count_run_out < WINDOW_RUN - 1)` | 40420 | 2 times | E5, E26 | `$past(rst_n) && (trip_run == 6'd1) |=> (fault_count_run_out < WINDOW_RUN - 1)` |
| N20 | next | `(trip_run == 6'd1) |=> (fault_count_ss_out < WINDOW_SS - 1)` | 40420 | 2 times | E20, E32 | `$past(rst_n) && (trip_run == 6'd1) |=> (fault_count_ss_out < WINDOW_SS - 1)` |
| N21 | next | `(trip_run == 6'd2) |=> (fault_count_ss_out < WINDOW_SS)` | 37815 | 2 times | E14, E18 | `$past(rst_n) && (trip_run == 6'd2) |=> (fault_count_ss_out < WINDOW_SS)` |
| N22 | next | `(trip_run == 6'd2) |=> (fault_count_ss_out < WINDOW_SS - 1)` | 37815 | 2 times | E13, E16 | `$past(rst_n) && (trip_run == 6'd2) |=> (fault_count_ss_out < WINDOW_SS - 1)` |
| N23 | next | `(trip_run == BLANK_CLKS) |=> (fault_count_run_out < WINDOW_RUN - 1)` | 27909 | 2 times | E12, E23 | not expressible: the checker has no BLANK_CLKS |
| N24 | next | `(trip_run == 6'd3) |=> (fault_count_run_out < WINDOW_RUN - 1)` | 27909 | 2 times | E12, E23 | `$past(rst_n) && (trip_run == 6'd3) |=> (fault_count_run_out < WINDOW_RUN - 1)` |
| N25 | next | `window_trip |=> (fault_count_ss_out < WINDOW_SS - 2)` | 4788 | 2 times | E22, E24 | `$past(rst_n) && window_trip |=> (fault_count_ss_out < WINDOW_SS - 2)` |
| N26 | next | `(fault_count_ss_out >= WINDOW_SS - 2) |=> !window_trip` | 905 | 2 times | E22, E24 | `$past(rst_n) && (fault_count_ss_out >= WINDOW_SS - 2) |=> !window_trip` |
| N27 | next | `(trip_run == 6'd4) |=> (fault_count_ss_out < WINDOW_SS - 1)` | 25310 | 3 times | E9, E10, E25 | `$past(rst_n) && (trip_run == 6'd4) |=> (fault_count_ss_out < WINDOW_SS - 1)` |
| N28 | implies | `(trip_run == 6'd6) -> (fault_count_ss_out < WINDOW_SS)` | 47196 | 1 time | E31 | `(trip_run == 6'd6) |-> (fault_count_ss_out < WINDOW_SS)` |
| N29 | implies | `(trip_run == 6'd5) -> (fault_count_ss_out < WINDOW_SS - 2)` | 45560 | 1 time | E19 | `(trip_run == 6'd5) |-> (fault_count_ss_out < WINDOW_SS - 2)` |
| N30 | implies | `(trip_run == 6'd1) -> (fault_count_run_out < WINDOW_RUN)` | 40435 | 1 time | E5 | `(trip_run == 6'd1) |-> (fault_count_run_out < WINDOW_RUN)` |
| N31 | implies | `(trip_run == 6'd1) -> (fault_count_ss_out < WINDOW_SS)` | 40435 | 1 time | E21 | `(trip_run == 6'd1) |-> (fault_count_ss_out < WINDOW_SS)` |
| N32 | implies | `(trip_run == 6'd2) -> (fault_count_run_out < WINDOW_RUN - 2)` | 37828 | 1 time | E15 | `(trip_run == 6'd2) |-> (fault_count_run_out < WINDOW_RUN - 2)` |
| N33 | implies | `(trip_run == BLANK_CLKS) -> (fault_count_ss_out < WINDOW_SS - 1)` | 27920 | 1 time | E27 | not expressible: the checker has no BLANK_CLKS |
| N34 | implies | `(trip_run == 6'd3) -> (fault_count_ss_out < WINDOW_SS - 1)` | 27920 | 1 time | E27 | `(trip_run == 6'd3) |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| N35 | implies | `(trip_run == 6'd4) -> (fault_count_run_out < WINDOW_RUN - 1)` | 25326 | 1 time | E29 | `(trip_run == 6'd4) |-> (fault_count_run_out < WINDOW_RUN - 1)` |
| N36 | implies | `(trip_run == 6'd4) -> (fault_count_ss_out < WINDOW_SS)` | 25326 | 1 time | E11 | `(trip_run == 6'd4) |-> (fault_count_ss_out < WINDOW_SS)` |
| N37 | implies | `(fault_count_run_out >= WINDOW_RUN - 2) -> (fault_count_ss_out < WINDOW_SS - 2)` | 6077 | 1 time | E24 | `(fault_count_run_out >= WINDOW_RUN - 2) |-> (fault_count_ss_out < WINDOW_SS - 2)` |
| N38 | implies | `(trip_run == 6'd16) -> !window_trip` | 1674 | 1 time | E4 | `(trip_run == 6'd16) |-> !window_trip` |
| N39 | implies | `(trip_run == 6'd16) -> (fault_count_run_out < WINDOW_RUN)` | 1674 | 1 time | E4 | `(trip_run == 6'd16) |-> (fault_count_run_out < WINDOW_RUN)` |
| N40 | implies | `(trip_run == 6'd16) -> (fault_count_run_out < WINDOW_RUN - 1)` | 1674 | 1 time | E3 | `(trip_run == 6'd16) |-> (fault_count_run_out < WINDOW_RUN - 1)` |
| N41 | implies | `(trip_run == 6'd16) -> (fault_count_run_out < WINDOW_RUN - 2)` | 1674 | 1 time | E2 | `(trip_run == 6'd16) |-> (fault_count_run_out < WINDOW_RUN - 2)` |
| N42 | implies | `(trip_run == 6'd16) -> (fault_count_ss_out < WINDOW_SS)` | 1674 | 1 time | E6 | `(trip_run == 6'd16) |-> (fault_count_ss_out < WINDOW_SS)` |
| N43 | implies | `(fault_count_ss_out >= WINDOW_SS - 2) -> (fault_count_run_out < WINDOW_RUN - 2)` | 905 | 1 time | E24 | `(fault_count_ss_out >= WINDOW_SS - 2) |-> (fault_count_run_out < WINDOW_RUN - 2)` |
| N44 | implies | `(trip_run == WINDOW_RUN) -> (fault_count_ss_out < WINDOW_SS)` | 48870 | 2 times | E6, E31 | `(trip_run == WINDOW_RUN) |-> (fault_count_ss_out < WINDOW_SS)` |
| N45 | implies | `(trip_run == 6'd6) -> (fault_count_ss_out < WINDOW_SS - 1)` | 47196 | 2 times | E28, E30 | `(trip_run == 6'd6) |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| N46 | implies | `(trip_run == 6'd1) -> (fault_count_run_out < WINDOW_RUN - 1)` | 40435 | 2 times | E5, E26 | `(trip_run == 6'd1) |-> (fault_count_run_out < WINDOW_RUN - 1)` |
| N47 | implies | `(trip_run == 6'd1) -> (fault_count_ss_out < WINDOW_SS - 1)` | 40435 | 2 times | E20, E32 | `(trip_run == 6'd1) |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| N48 | implies | `(trip_run == 6'd2) -> (fault_count_ss_out < WINDOW_SS)` | 37828 | 2 times | E14, E18 | `(trip_run == 6'd2) |-> (fault_count_ss_out < WINDOW_SS)` |
| N49 | implies | `(trip_run == 6'd2) -> (fault_count_ss_out < WINDOW_SS - 1)` | 37828 | 2 times | E13, E16 | `(trip_run == 6'd2) |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| N50 | implies | `(trip_run == BLANK_CLKS) -> (fault_count_run_out < WINDOW_RUN - 1)` | 27920 | 2 times | E12, E23 | not expressible: the checker has no BLANK_CLKS |
| N51 | implies | `(trip_run == 6'd3) -> (fault_count_run_out < WINDOW_RUN - 1)` | 27920 | 2 times | E12, E23 | `(trip_run == 6'd3) |-> (fault_count_run_out < WINDOW_RUN - 1)` |
| N52 | implies | `window_trip -> (fault_count_ss_out < WINDOW_SS - 2)` | 4788 | 2 times | E22, E24 | `window_trip |-> (fault_count_ss_out < WINDOW_SS - 2)` |
| N53 | implies | `(fault_count_ss_out >= WINDOW_SS - 2) -> !window_trip` | 905 | 2 times | E22, E24 | `(fault_count_ss_out >= WINDOW_SS - 2) |-> !window_trip` |
| N54 | implies | `(trip_run == 6'd4) -> (fault_count_ss_out < WINDOW_SS - 1)` | 25326 | 3 times | E9, E10, E25 | `(trip_run == 6'd4) |-> (fault_count_ss_out < WINDOW_SS - 1)` |
| N55 | bounded_response | `(fault_count_ss_out >= WINDOW_SS - 1) |-> ##[1:8] pwm_sync_d` | 362 (delay 8; open 0; restated: pwm_sync_d as $past(pwm_sync)) | 1 time | E17 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past((fault_count_ss_out >= WINDOW_SS - 1), 8) && !$past($past(pwm_sync)) && !$past($past(pwm_sync), 2) && !$past($past(pwm_sync), 3) && !$past($past(pwm_sync), 4) && !$past($past(pwm_sync), 5) && !$past($past(pwm_sync), 6) && !$past($past(pwm_sync), 7)) |-> $past(pwm_sync)` |
| N56 | bounded_response | `(trip_run == 6'd16) |-> ##[1:8] pwm_sync_d` | 1674 (delay 8; open 0; restated: pwm_sync_d as $past(pwm_sync)) | 3 times | E1, E7, E8 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past((trip_run == 6'd16), 8) && !$past($past(pwm_sync)) && !$past($past(pwm_sync), 2) && !$past($past(pwm_sync), 3) && !$past($past(pwm_sync), 4) && !$past($past(pwm_sync), 5) && !$past($past(pwm_sync), 6) && !$past($past(pwm_sync), 7)) |-> $past(pwm_sync)` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 11 (VCD time 230000), 8 clocks into its run of counted clocks after a reset; breaks N56.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   0
cp_sync               0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            0   0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1
trip_run             16  16  16  16  16   4   4   4   4   4   4   4   4   4   4   4   4
trip_ss              32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
fault_count_ss_out    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
pwm_rise              0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0
fault_shifter_SS      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
cp_delay              0   0   0   0   0   0   1   3   7  15  31  31  31  31  31  31  31
```

**E2** - trace `testbench`, clock 379 (VCD time 7590000), 376 clocks into its run of counted clocks after a reset; breaks N14, N41.

```
                       -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                   .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync                0     0     0     0     0     0     0     1     1     1     1     0     0     0     0     0     0
cp_sync                 1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
ss_active               0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
run_active              1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
trip_run               16    16    16    16    16    16    16    16    16    16    16    16    16    16    16    16    16
trip_ss                32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32
window_trip             0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
window_trip_SS          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_count_run_out    13    13    13    13    13    13    13    13    14    14    14    14    14    14    14    14    14
fault_count_ss_out      0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d              1     0     0     0     0     0     0     0     1     1     1     1     0     0     0     0     0
pwm_rise                0     0     0     0     0     0     0     1     0     0     0     0     0     0     0     0     0
fault_shifter_SS        0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_shifter_RUN    8191  8191  8191  8191  8191  8191  8191  8191 16383 16383 16383 16383 16383 16383 16383 16383 16383
cp_delay               31    31    31    31    31    31    31    31    31    31    31    31    31    31    31    31    31
```

**E3** - trace `testbench`, clock 390 (VCD time 7810000), 387 clocks into its run of counted clocks after a reset; breaks N13, N40.

```
                       -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                   .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync                0     0     0     0     0     0     0     1     1     1     1     0     0     0     0     0     0
cp_sync                 1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
ss_active               0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
run_active              1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
trip_run               16    16    16    16    16    16    16    16    16    16    16    16    16    16    16    16    16
trip_ss                32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32
window_trip             0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
window_trip_SS          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_count_run_out    14    14    14    14    14    14    14    14    15    15    15    15    15    15    15    15    15
fault_count_ss_out      0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d              1     0     0     0     0     0     0     0     1     1     1     1     0     0     0     0     0
pwm_rise                0     0     0     0     0     0     0     1     0     0     0     0     0     0     0     0     0
fault_shifter_SS        0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_shifter_RUN   16383 16383 16383 16383 16383 16383 16383 16383 32767 32767 32767 32767 32767 32767 32767 32767 32767
cp_delay               31    31    31    31    31    31    31    31    31    31    31    31    31    31    31    31    31
```

**E4** - trace `testbench`, clock 401 (VCD time 8030000), 398 clocks into its run of counted clocks after a reset; breaks N11, N12, N38, N39.

```
                       -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                   .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync                0     0     0     0     0     0     0     1     1     1     1     0     0     0     0     0     0
cp_sync                 1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
ss_active               0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
run_active              1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
trip_run               16    16    16    16    16    16    16    16    16    16    16    16    16    16    16    16    16
trip_ss                32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32
window_trip             0     0     0     0     0     0     0     0     1     1     1     1     1     1     1     1     1
window_trip_SS          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_count_run_out    15    15    15    15    15    15    15    15    16    16    16    16    16    16    16    16    16
fault_count_ss_out      0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d              1     0     0     0     0     0     0     0     1     1     1     1     0     0     0     0     0
pwm_rise                0     0     0     0     0     0     0     1     0     0     0     0     0     0     0     0     0
fault_shifter_SS        0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_shifter_RUN   32767 32767 32767 32767 32767 32767 32767 32767 65535 65535 65535 65535 65535 65535 65535 65535 65535
cp_delay               31    31    31    31    31    31    31    31    31    31    31    31    31    31    31    31    31
```

**E5** - trace `testbench`, clock 427 (VCD time 8550000), 424 clocks into its run of counted clocks after a reset; breaks N3, N19, N30, N46.

```
                       -8    -7    -6    -5    -4    -3    -2    -1    *0     1     2     3     4     5     6     7     8
reset                   .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .     .
pwm_sync                0     0     0     1     1     1     1     0     0     0     0     0     0     0     1     1     1
cp_sync                 1     1     1     1     1     1     1     0     0     0     0     0     0     0     0     0     0
ss_active               0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
run_active              1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
trip_run               16    16    16    16    16    16    16     1     1     1     1     1     1     1     1     1     1
trip_ss                32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32    32
window_trip             1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1     1
window_trip_SS          0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_count_run_out    16    16    16    16    16    16    16    16    16    16    16    16    16    16    16    15    15
fault_count_ss_out      0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
pwm_sync_d              0     0     0     0     1     1     1     1     0     0     0     0     0     0     0     1     1
pwm_rise                0     0     0     1     0     0     0     0     0     0     0     0     0     0     1     0     0
fault_shifter_SS        0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0     0
fault_shifter_RUN   65535 65535 65535 65535 65535 65535 65535 65535 65535 65535 65535 65535 65535 65535 65535 65534 65534
cp_delay               31    31    31    31    31    31    31    31    30    28    24    16     0     0     0     0     0
```

**E6** - trace `testbench`, clock 1360 (VCD time 27210000), 1357 clocks into its run of counted clocks after a reset; breaks N15, N17, N42, N44.

```
                            -8         -7         -6         -5         -4         -3         -2         -1         *0          1          2          3          4          5          6          7          8
reset                        .          .          .          .          .          .          .          .          .          .          .          .          .          .          .          .          .
pwm_sync                     0          0          0          0          0          0          0          1          1          1          1          0          0          0          0          0          0
cp_sync                      1          1          1          1          1          1          1          1          1          1          1          1          1          1          1          1          1
ss_active                    1          1          1          1          1          1          1          1          1          1          1          1          1          1          1          1          1
run_active                   0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0
trip_run                    16         16         16         16         16         16         16         16         16         16         16         16         16         16         16         16         16
trip_ss                     32         32         32         32         32         32         32         32         32         32         32         32         32         32         32         32         32
window_trip                  0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0
window_trip_SS               0          0          0          0          0          0          0          0          1          1          1          1          1          1          1          1          1
fault_count_run_out          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0
fault_count_ss_out          31         31         31         31         31         31         31         31         32         32         32         32         32         32         32         32         32
pwm_sync_d                   1          0          0          0          0          0          0          0          1          1          1          1          0          0          0          0          0
pwm_rise                     0          0          0          0          0          0          0          1          0          0          0          0          0          0          0          0          0
fault_shifter_SS    2147483647 2147483647 2147483647 2147483647 2147483647 2147483647 2147483647 2147483647 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295
fault_shifter_RUN            0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0          0
cp_delay                    31         31         31         31         31         31         31         31         31         31         31         31         31         31         31         31         31
```

**E7** - trace `testbench`, clock 2077 (VCD time 41550000), 2074 clocks into its run of counted clocks after a reset; breaks N56.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   0   0   0   1   1   1   1   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   0   0   1   1   1   1   1   1   1   1
trip_run             16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16
trip_ss              32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d            1   0   0   0   0   0   0   0   0   0   0   1   1   1   1   0   0
pwm_rise              0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
fault_shifter_SS      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              0   1   3   7  15  31  31  31   0   0   1   3   7  15  31  30  28
```

**E8** - trace `testbench`, clock 2115 (VCD time 42310000), 2112 clocks into its run of counted clocks after a reset; breaks N56.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   0   0   0   1   1   1   1   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0
ss_active             1   1   1   1   1   1   1   0   0   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run             16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16
trip_ss              32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d            1   0   0   0   0   0   0   0   0   0   0   1   1   1   1   0   0
pwm_rise              0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
fault_shifter_SS      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              0   1   3   7  15  31  31  31   0   0   1   3   7  15  31  30  28
```

**E9** - trace `shadow`, clock 10678 (VCD time 106790000), 2039 clocks into its run of counted clocks after a reset; breaks N27, N54.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0   1
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
trip_ss               9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   9   9   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   1
fault_shifter_SS    495 495 495 495 495 495 495 495 991 991   0   0   0   0   0   0   0
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```

**E10** - trace `shadow`, clock 27795 (VCD time 277960000), 571 clocks into its run of counted clocks after a reset; breaks N27, N54.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               0    0    0    0    0    0    0    1    1    1    0    0    0    0    0    1    1
cp_sync                1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ss_active              1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               4    4    4    4    4    4    4    4    4    4    4    4    4    4    4    4    4
trip_ss               10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    1
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     8    8    8    8    8    8    8    8    9    9    9    9    9    9    9    9   10
pwm_sync_d             1    0    0    0    0    0    0    0    1    1    1    0    0    0    0    0    1
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    1    0
fault_shifter_SS     255  255  255  255  255  255  255  255  511  511  511  511  511  511  511  511 1023
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    7    7    7    7    7    7    7    7
```

**E11** - trace `shadow`, clock 27803 (VCD time 278040000), 579 clocks into its run of counted clocks after a reset; breaks N9, N36.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               1    1    0    0    0    0    0    1    1    1    1    1    1    1    0    0    0
cp_sync                1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ss_active              1    1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               4    4    4    4    4    4    4    4    4    4    4    4    4    4    4    4    4
trip_ss               10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     9    9    9    9    9    9    9    9   10   10    0    0    0    0    0    0    0
pwm_sync_d             1    1    1    0    0    0    0    0    1    1    1    1    1    1    1    0    0
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0
fault_shifter_SS     511  511  511  511  511  511  511  511 1023 1023    0    0    0    0    0    0    0
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    7    0    0    0    0    0    0    0
```

**E12** - trace `shadow_r2`, clock 23860 (VCD time 238610000), 3481 clocks into its run of counted clocks after a reset; breaks N23, N24, N50, N51.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
trip_run              5   5   5   5   5   5   5   3   3   3   3   3   3   3   3   3   3
trip_ss               2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
window_trip           0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   4   4   4   4   4   4   4   5   5   0   0   0   0   0   0   0   0
fault_count_ss_out    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   0
pwm_rise              0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
fault_shifter_SS      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_RUN    15  15  15  15  15  15  15  31  31   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0   0
```

**E13** - trace `shadow_r2`, clock 29123 (VCD time 291240000), 8744 clocks into its run of counted clocks after a reset; breaks N22, N49.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   9   9   9   9   9   9   9   9   9
pwm_sync_d            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    255 255 255 255 255 255 255 255 511 511 511 511 511 511 511 511 511
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
```

**E14** - trace `shadow_r2`, clock 29134 (VCD time 291350000), 8755 clocks into its run of counted clocks after a reset; breaks N21, N48.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               1    1    1    1    1    0    0    1    1    1    1    1    0    0    0    0    1
cp_sync                1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ss_active              1    1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               2    2    2    2    2    2    2    2    2    2    2    2    2    2    2    2    5
trip_ss               10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     9    9    9    9    9    9    9    9   10   10    0    0    0    0    0    0    0
pwm_sync_d             1    1    1    1    1    1    0    0    1    1    1    1    1    0    0    0    0
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    1
fault_shifter_SS     511  511  511  511  511  511  511  511 1023 1023    0    0    0    0    0    0    0
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    7    0    0    0    0    0    0    0
```

**E15** - trace `shadow_r2`, clock 30997 (VCD time 309980000), 987 clocks into its run of counted clocks after a reset; breaks N5, N32.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
trip_run              6   6   6   6   6   6   6   2   2   2   2   2   2   2   2   2   2
trip_ss               2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
window_trip           0   0   0   0   0   0   0   1   1   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   3   3   3   3   4   4   4   4   4   4   0   0   0   0   0   0   0
fault_count_ss_out    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1
pwm_rise              0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_SS      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_RUN     7   7   7   7  15  15  15  15  15  15   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```

**E16** - trace `shadow_r2`, clock 33957 (VCD time 339580000), 600 clocks into its run of counted clocks after a reset; breaks N22, N49.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              1   1   1   0   0   0   0   1   1   1   0   0   0   0   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   9   9   9   9   9   9   9   9   9
pwm_sync_d            1   1   1   1   0   0   0   0   1   1   1   0   0   0   0   0   0
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    383 383 383 383 383 383 383 383 767 767 767 767 767 767 767 767 767
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
```

**E17** - trace `shadow_r2`, clock 33967 (VCD time 339680000), 610 clocks into its run of counted clocks after a reset; breaks N55.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   0   0   0   1   1   1   1   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
pwm_sync_d            1   0   0   0   0   0   0   0   0   0   0   1   1   1   1   0   0
pwm_rise              0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
fault_shifter_SS    767 767 767 767 767 767 767 767 767 767 767 511 511 511 511 511 511
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
```

**E18** - trace `shadow_r2`, clock 33978 (VCD time 339790000), 621 clocks into its run of counted clocks after a reset; breaks N21, N48.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               1    1    1    0    0    0    0    1    1    1    1    1    1    1    0    0    0
cp_sync                1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ss_active              1    1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               2    2    2    2    2    2    2    2    2    2    2    2    2    2    2    2    2
trip_ss               10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     9    9    9    9    9    9    9    9   10   10    0    0    0    0    0    0    0
pwm_sync_d             1    1    1    1    0    0    0    0    1    1    1    1    1    1    1    0    0
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0
fault_shifter_SS     511  511  511  511  511  511  511  511 1023 1023    0    0    0    0    0    0    0
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    7    0    0    0    0    0    0    0
```

**E19** - trace `shadow_r2`, clock 48452 (VCD time 484530000), 445 clocks into its run of counted clocks after a reset; breaks N2, N29.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
trip_ss               8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    7   7   7   7   7   7   7   7   8   8   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    127 127 127 127 127 127 127 127 255 255   0   0   0   0   0   0   0
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```

**E20** - trace `shadow_r3`, clock 20263 (VCD time 202640000), 3553 clocks into its run of counted clocks after a reset; breaks N20, N47.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              1   1   0   0   0   0   0   1   1   1   1   1   1   0   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   9   9   9   9   9   9   9   9   9
pwm_sync_d            1   1   1   0   0   0   0   0   1   1   1   1   1   1   0   0   0
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    255 255 255 255 255 255 255 255 511 511 511 511 511 511 511 511 511
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
```

**E21** - trace `shadow_r3`, clock 20276 (VCD time 202770000), 3566 clocks into its run of counted clocks after a reset; breaks N4, N31.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               0    0    0    0    0    0    0    1    1    1    1    0    0    0    0    0    0
cp_sync                1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ss_active              1    1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
trip_ss               10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     9    9    9    9    9    9    9    9   10   10    0    0    0    0    0    0    0
pwm_sync_d             1    0    0    0    0    0    0    0    1    1    1    1    0    0    0    0    0
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0
fault_shifter_SS     511  511  511  511  511  511  511  511 1023 1023    0    0    0    0    0    0    0
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    7    0    0    0    0    0    0    0
```

**E22** - trace `shadow_r3`, clock 46930 (VCD time 469310000), 1951 clocks into its run of counted clocks after a reset; breaks N25, N26, N52, N53.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              1   0   0   0   0   0   1   1   1   1   0   0   0   0   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
trip_run              3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   2   2   2   2   2   2   2   3   3   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   8   0   0   0   0   0   0   0   0
pwm_sync_d            1   1   0   0   0   0   0   1   1   1   1   0   0   0   0   0   0
pwm_rise              0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
fault_shifter_SS    990 990 990 990 990 990 990 990 990   0   0   0   0   0   0   0   0
fault_shifter_RUN     3   3   3   3   3   3   3   7   7   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0   0
```

**E23** - trace `shadow_r3`, clock 60374 (VCD time 603750000), 896 clocks into its run of counted clocks after a reset; breaks N23, N24, N50, N51.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   1   1   1   1   1   1   1   1   0   0   0   1   1
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
trip_run              6   6   6   6   6   6   6   3   3   3   3   3   3   3   3   3   3
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   1   1   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   4   4   4   4   4   5   5   5   5   5   0   0   0   0   0   0   0
fault_count_ss_out    6   6   6   6   6   6   6   6   6   6   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   1   1   1   1   1   1   1   1   0   0   0   1
pwm_rise              0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   1   0
fault_shifter_SS     63  63  63  63  63  63  63  63  63  63   0   0   0   0   0   0   0
fault_shifter_RUN    15  15  15  15  15  31  31  31  31  31   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```

**E24** - trace `shadow_r3`, clock 67888 (VCD time 678890000), 891 clocks into its run of counted clocks after a reset; breaks N10, N16, N25, N26, N37, N43, N52, N53.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   1   1   1   1   1   1   0   0   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
trip_run              4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4   4
trip_ss               9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
window_trip           0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   3   3   3   3   3   3   3   4   4   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   8   0   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   0   0   1   1   1   1   1   1   0   0   0   0
pwm_rise              0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0
fault_shifter_SS    639 639 639 639 639 639 639 639 639   0   0   0   0   0   0   0   0
fault_shifter_RUN     7   7   7   7   7   7   7  15  15   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0   0
```

**E25** - trace `shadow_r3`, clock 73539 (VCD time 735400000), 4195 clocks into its run of counted clocks after a reset; breaks N27, N54.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               1    0    0    0    0    0    0    1    1    1    0    0    0    0    0    0    1
cp_sync                1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ss_active              1    1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               6    6    6    6    4    4    4    4    4    4    4    4    4    4    4    4    6
trip_ss                9    9    9    9    9    9    9    9    9    9    9    9    9    9    9    9    9
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     8    8    8    8    8    8    8    8    9    9    0    0    0    0    0    0    0
pwm_sync_d             1    1    0    0    0    0    0    0    1    1    1    0    0    0    0    0    0
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    1
fault_shifter_SS     507  507  507  507  507  507  507  507 1015 1015    0    0    0    0    0    0    0
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    7    0    0    0    0    0    0    0
```

**E26** - trace `shadow_r3`, clock 97181 (VCD time 971820000), 1165 clocks into its run of counted clocks after a reset; breaks N19, N46.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   1   1   1   1   1   1   1   1   0   0   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
trip_run              6   6   6   6   6   6   6   1   1   1   1   1   1   1   1   1   1
trip_ss               2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
window_trip           0   0   0   0   0   0   0   1   1   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   4   4   4   4   4   5   5   5   5   5   0   0   0   0   0   0   0
fault_count_ss_out    0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   1   1   1   1   1   1   1   1   0   0   0   0
pwm_rise              0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_SS      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_shifter_RUN    15  15  15  15  15  31  31  31  31  31   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```

**E27** - trace `shadow_r3`, clock 105451 (VCD time 1054520000), 2056 clocks into its run of counted clocks after a reset; breaks N6, N7, N33, N34.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
trip_ss               9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   9   9   0   0   0   0   0   0   0
pwm_sync_d            1   0   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    255 255 255 255 255 255 255 255 511 511   0   0   0   0   0   0   0
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```

**E28** - trace `shadow_r3`, clock 109322 (VCD time 1093230000), 2089 clocks into its run of counted clocks after a reset; breaks N18, N45.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               0    0    0    0    0    0    0    1    1    1    1    1    1    0    0    1    1
cp_sync                1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0    0
ss_active              1    1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               6    6    6    6    6    6    6    6    6    6    6    6    6    6    6    6    6
trip_ss                9    9    9    9    9    9    9    9    9    9    9    9    9    9    9    9    9
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     8    8    8    8    8    8    8    8    9    9    0    0    0    0    0    0    0
pwm_sync_d             1    0    0    0    0    0    0    0    1    1    1    1    1    1    0    0    1
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    1    0
fault_shifter_SS     509  509  509  509  509  509  509  509 1019 1019    0    0    0    0    0    0    0
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    6    0    0    0    0    0    0    0
```

**E29** - trace `shadow_r3`, clock 117113 (VCD time 1171140000), 4534 clocks into its run of counted clocks after a reset; breaks N8, N35.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1   0
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
trip_run              6   6   6   6   6   6   6   4   4   4   4   4   4   4   4   4   4
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   1   1   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   5   5   5   5   5   5   5   5   5   5   0   0   0   0   0   0   0
fault_count_ss_out    3   3   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0
pwm_sync_d            1   1   1   1   1   1   1   0   0   0   0   0   0   1   1   1   1
pwm_rise              0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0
fault_shifter_SS    896 896 896 896 896 896 896 896 896 896   0   0   0   0   0   0   0
fault_shifter_RUN    59  59  59  59  59  59  59  59  59  59   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```

**E30** - trace `shadow_r3`, clock 117361 (VCD time 1173620000), 4782 clocks into its run of counted clocks after a reset; breaks N18, N45.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
cp_sync               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ss_active             1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6
trip_ss              10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   9   9   9   9   9   9   9   9   9
pwm_sync_d            1   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    255 255 255 255 255 255 255 255 511 511 511 511 511 511 511 511 511
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7   7
```

**E31** - trace `shadow_r3`, clock 117375 (VCD time 1173760000), 4796 clocks into its run of counted clocks after a reset; breaks N1, N17, N28, N44.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
pwm_sync               1    1    1    1    0    0    0    1    1    1    1    1    1    1    1    1    1
cp_sync                1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ss_active              1    1    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
trip_run               6    6    6    6    6    6    6    6    6    6    6    6    6    6    6    6    6
trip_ss               10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10   10
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
fault_count_run_out    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_count_ss_out     9    9    9    9    9    9    9    9   10   10    0    0    0    0    0    0    0
pwm_sync_d             1    1    1    1    1    0    0    0    1    1    1    1    1    1    1    1    1
pwm_rise               0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0
fault_shifter_SS     511  511  511  511  511  511  511  511 1023 1023    0    0    0    0    0    0    0
fault_shifter_RUN      0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
cp_delay               7    7    7    7    7    7    7    7    7    7    0    0    0    0    0    0    0
```

**E32** - trace `shadow_r3`, clock 124045 (VCD time 1240460000), 727 clocks into its run of counted clocks after a reset; breaks N20, N47.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync              0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1   1
cp_sync               1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0
ss_active             1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
run_active            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
trip_run              1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
trip_ss               9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9   9
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
fault_count_run_out   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
fault_count_ss_out    8   8   8   8   8   8   8   8   9   9   0   0   0   0   0   0   0
pwm_sync_d            0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pwm_rise              0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
fault_shifter_SS    255 255 255 255 255 255 255 255 511 511   0   0   0   0   0   0   0
fault_shifter_RUN     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cp_delay              7   7   7   7   7   7   7   7   7   7   0   0   0   0   0   0   0
```
