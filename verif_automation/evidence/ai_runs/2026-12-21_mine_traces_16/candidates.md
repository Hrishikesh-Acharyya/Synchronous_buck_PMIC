# Trace-mined candidates for `fault_LED` - 2026-12-21 - commit 1f9be6e

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 446 | 434 | 12 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow | shadow seeds 1-4 | 16012 | 15937 | 75 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow_r2 | shadow seeds 5-8 | 32011 | 31898 | 113 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow_r3 | shadow seeds 9-12 | 64009 | 63866 | 143 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `otp_state` (input, 1 bit), `uvlo_state` (input, 1 bit), `latch_state` (input, 1 bit), `latch_assert` (input, 1 bit), `strike_level` (input, 2 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `pgood` (input, 1 bit), `Green_LED` (output, 1 bit), `pgood_LED` (output, 1 bit), `Red_LED1` (output, 1 bit), `Red_LED2` (output, 1 bit), `Red_LED3` (output, 1 bit), `blink_counter` (internal, 3 bit), `blink` (internal, 1 bit), `currently_faulted` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| mutex | 0 | 2 |
| next | 0 | 1 |
| bounded_response | 1 | 0 |
| holds_until | 0 | 3 |
| changes_only_when | 0 | 1 |
| changes_with | 1 | 1 |
| pulse_width | 1 | 0 |
| min_gap | 1 | 0 |
| counter_step | 1 | 0 |
| recurs | 1 | 0 |
| implies_and | 6 | 3 |
| after_reset | 1 | 0 |
| **total** | 13 | 11 |

Not listed: 6 a contrapositive twin; 4 a counter's value recurring (its steps say it); 2 a next or bounded rule whose consequent is an input; 85 a response whose consequent recurs within the bound on its own (the antecedent plays no part); 2 a three-signal rule merged into one over a set of values; 4 a weaker cause of a listed stability rule; 14 follows from a past relation over an input and the stimulus; 6 implied through another listed implication; 3 over inputs alone (stimulus, not design).

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `currently_faulted == (latch_assert || latch_state || uvlo_state || otp_state)` (14 combinations seen).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | bounded_response | `(blink_counter == 3'd0) |-> ##[1:4] blink` | 28004 (delay 4; open 3) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past((dut_blink_counter == 3'd0), 4) && !$past(dut_blink) && !$past(dut_blink, 2) && !$past(dut_blink, 3)) |-> dut_blink` |
| M2 | changes_with | `blink changes only on a clock where (blink_counter == 3'd0)` | 27960 | `($past(rst_n) && $changed(dut_blink)) |-> (dut_blink_counter == 3'd0)` |
| M3 | pulse_width | `blink is high at least 4 clocks at a time` | 14014 (pulses 14014) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $fell(dut_blink)) |-> ($past(dut_blink, 2) && $past(dut_blink, 3) && $past(dut_blink, 4))` |
| M4 | min_gap | `Green_LED stays low at least 2 clocks between pulses` | 554 (gaps 554) | `($past(rst_n) && $past(rst_n, 2) && $rose(Green_LED)) |-> (!$past(Green_LED, 2))` |
| M5 | counter_step | `blink_counter steps only by +1, clear to 0` | 84043 (steps hold 0, inc 84043, dec 0, clear 27960) | `$past(rst_n) |-> ((dut_blink_counter == $past(dut_blink_counter) + 1'b1) || (dut_blink_counter == '0))` |
| M6 | recurs | `blink holds at least once in every 5 consecutive clocks` | 111861 (delay 5) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && !$past(dut_blink) && !$past(dut_blink, 2) && !$past(dut_blink, 3) && !$past(dut_blink, 4)) |-> dut_blink` |
| M7 | implies_and | `(otp_state && latch_state) -> !Green_LED` | 1695 | `(otp_state && latch_state) |-> !Green_LED` |
| M8 | implies_and | `(latch_assert && ss_active) -> Green_LED` | 85 | `(latch_assert && ss_active) |-> Green_LED` |
| M9 | implies_and | `(latch_state && latch_assert) -> Red_LED1` | 1031 | `(latch_state && latch_assert) |-> Red_LED1` |
| M10 | implies_and | `(latch_state && latch_assert) -> !Green_LED` | 1031 | `(latch_state && latch_assert) |-> !Green_LED` |
| M11 | implies_and | `(uvlo_state && latch_assert) -> !Green_LED` | 909 | `(uvlo_state && latch_assert) |-> !Green_LED` |
| M12 | implies_and | `(uvlo_state && latch_state) -> !Green_LED` | 771 | `(uvlo_state && latch_state) |-> !Green_LED` |
| M13 | after_reset | `!blink holds on the first 4 clocks after every reset release` | 132 (delay 4) | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3) || !$past(rst_n, 4)) |-> !dut_blink` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>32 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | range | `blink_counter <= 3` | 112135 | `dut_blink_counter <= 3'd3` | a_blink_counter_in_range | implied |
| L2 | past | `pgood_LED == $past(pgood)` | 112003 | `$past(rst_n) |-> (pgood_LED == $past(pgood))` | a_pgood_led_follows_pgood | implied |
| L3 | past | `Red_LED2 == $past(otp_state)` | 112003 | `$past(rst_n) |-> (Red_LED2 == $past(otp_state))` | a_red2_follows_otp | implied |
| L4 | past | `Red_LED3 == $past(uvlo_state)` | 112003 | `$past(rst_n) |-> (Red_LED3 == $past(uvlo_state))` | a_red3_follows_uvlo | implied |
| L5 | implies | `otp_state -> currently_faulted` | 11891 | `otp_state |-> (latch_assert || latch_state || uvlo_state || otp_state)` | no assertion | true by construction |
| L6 | implies | `uvlo_state -> currently_faulted` | 10262 | `uvlo_state |-> (latch_assert || latch_state || uvlo_state || otp_state)` | no assertion | true by construction |
| L7 | implies | `latch_state -> currently_faulted` | 11346 | `latch_state |-> (latch_assert || latch_state || uvlo_state || otp_state)` | no assertion | true by construction |
| L8 | implies | `latch_assert -> currently_faulted` | 11248 | `latch_assert |-> (latch_assert || latch_state || uvlo_state || otp_state)` | no assertion | true by construction |
| L9 | mutex | `never Green_LED and Red_LED2 together` | 11878 | `!(Green_LED && Red_LED2)` | a_red2_follows_otp, a_green_shows_healthy_running | implied |
| L10 | mutex | `never Green_LED and Red_LED3 together` | 10246 | `!(Green_LED && Red_LED3)` | a_red3_follows_uvlo, a_green_shows_healthy_running | implied |
| L11 | next | `latch_state |=> Red_LED1` | 11334 | `$past(rst_n) && latch_state |=> Red_LED1` | a_red1_solid_on_latch | implied |
| L12 | next | `latch_assert |=> Red_LED1` | 11231 | `$past(rst_n) && latch_assert |=> Red_LED1` | a_red1_solid_on_latch | implied |
| L13 | next | `(blink_counter == 3'd0) |=> (blink_counter == 3'd1)` | 28045 | `$past(rst_n) && (dut_blink_counter == 3'd0) |=> (dut_blink_counter == 3'd1)` | a_blink_counter_advances | implied |
| L14 | next | `(blink_counter == 3'd1) |=> (blink_counter == 3'd2)` | 28017 | `$past(rst_n) && (dut_blink_counter == 3'd1) |=> (dut_blink_counter == 3'd2)` | a_blink_counter_advances | implied |
| L15 | next | `(blink_counter == 3'd2) |=> (blink_counter == 3'd3)` | 27981 | `$past(rst_n) && (dut_blink_counter == 3'd2) |=> (dut_blink_counter == 3'd3)` | a_blink_counter_advances | implied |
| L16 | next | `(blink_counter == 3'd3) |=> (blink_counter == 3'd0)` | 27960 | `$past(rst_n) && (dut_blink_counter == 3'd3) |=> (dut_blink_counter == 3'd0)` | a_blink_counter_wraps | implied |
| L17 | next | `currently_faulted |=> !Green_LED` | 38720 | `$past(rst_n) && (latch_assert || latch_state || uvlo_state || otp_state) |=> !Green_LED` | a_green_shows_healthy_running | implied |
| L18 | bounded_response | `(blink_counter == 3'd1) |-> ##[1:3] blink` | 27991 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past((dut_blink_counter == 3'd1), 3) && !$past(dut_blink) && !$past(dut_blink, 2)) |-> dut_blink` | a_blink_counter_advances, a_blink_toggles_on_wrap | implied |
| L19 | bounded_response | `(blink_counter == 3'd2) |-> ##[1:2] blink` | 27970 | `($past(rst_n) && $past(rst_n, 2) && $past((dut_blink_counter == 3'd2), 2) && !$past(dut_blink)) |-> dut_blink` | a_blink_counter_advances, a_blink_toggles_on_wrap | implied |
| L20 | holds_until | `!Green_LED, once true, ends only on the clock after !currently_faulted` | 51667 | `$past(rst_n) && !Green_LED && (latch_assert || latch_state || uvlo_state || otp_state) |=> !Green_LED` | a_green_shows_healthy_running | implied |
| L21 | holds_until | `Red_LED1, once true, ends only on the clock after !latch_state` | 43939 | `$past(rst_n) && Red_LED1 && latch_state |=> Red_LED1` | a_red1_solid_on_latch | implied |
| L22 | holds_until | `Red_LED1, once true, ends only on the clock after !latch_assert` | 43939 | `$past(rst_n) && Red_LED1 && latch_assert |=> Red_LED1` | a_red1_solid_on_latch | implied |
| L23 | changes_only_when | `blink changes only on the clock after (blink_counter == 3'd3)` | 27960 | `$past(rst_n) && !(dut_blink_counter == 3'd3) |=> $stable(dut_blink)` | a_blink_stable_otherwise | implied |
| L24 | changes_need_input | `Green_LED changes only within 1 clock of a change of an input` | 1287 | `($past(rst_n) && $past(rst_n, 2) && $changed(Green_LED)) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(strike_level) || $changed(ss_active) || $changed(run_active) || $changed(pgood) || ($past(otp_state, 1) != $past(otp_state, 2)) || ($past(uvlo_state, 1) != $past(uvlo_state, 2)) || ($past(latch_state, 1) != $past(latch_state, 2)) || ($past(latch_assert, 1) != $past(latch_assert, 2)) || ($past(strike_level, 1) != $past(strike_level, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(pgood, 1) != $past(pgood, 2)))` | a_green_shows_healthy_running | implied |
| L25 | changes_need_input | `currently_faulted changes only within 0 clocks of a change of an input` | 1247 | `($past(rst_n) && $changed((latch_assert || latch_state || uvlo_state || otp_state))) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(strike_level) || $changed(ss_active) || $changed(run_active) || $changed(pgood))` | no assertion | true by construction |
| L26 | pulse_width | `blink is high at most 4 clocks at a time` | 14014 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(dut_blink) && $past(dut_blink, 2) && $past(dut_blink, 3) && $past(dut_blink, 4)) |-> !dut_blink` | a_blink_toggles_on_wrap, a_blink_counter_advances, a_blink_counter_in_range | implied |
| L27 | min_gap | `blink stays low at least 4 clocks between pulses` | 13882 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $rose(dut_blink)) |-> (!$past(dut_blink, 2) && !$past(dut_blink, 3) && !$past(dut_blink, 4))` | a_blink_stable_otherwise, a_blink_counter_advances, a_blink_counter_wraps | implied |
| L28 | next_and | `(!ss_active && !run_active) |=> !Green_LED` | 50910 | `$past(rst_n) && (!ss_active && !run_active) |=> !Green_LED` | a_green_shows_healthy_running | implied |
| L29 | next_and | `(blink && (strike_level inside {2'd1, 2'd2, 2'd3})) |=> Red_LED1` | 27616 | `$past(rst_n) && (dut_blink && (strike_level inside {2'd1, 2'd2, 2'd3})) |=> Red_LED1` | a_red1_blinks_on_strikes, a_red1_solid_on_latch | implied |
| L30 | next_and | `((blink_counter == 3'd3) && blink) |=> !blink` | 13946 | `$past(rst_n) && ((dut_blink_counter == 3'd3) && dut_blink) |=> !dut_blink` | a_blink_toggles_on_wrap | implied |
| L31 | next_and | `((blink_counter == 3'd3) && !blink) |=> blink` | 14014 | `$past(rst_n) && ((dut_blink_counter == 3'd3) && !dut_blink) |=> dut_blink` | a_blink_toggles_on_wrap | implied |
| L32 | cond_step | `!Red_LED3 |=> blink_counter == $past(blink_counter) + 1 or 0` | 101773 | `$past(rst_n) && !Red_LED3 |=> ((dut_blink_counter == $past(dut_blink_counter) + 1'b1) || (dut_blink_counter == '0))` | a_blink_counter_advances, a_blink_counter_wraps | implied |

</details>

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- two values together in only one kind of trace: `Red_LED2 == 1 && ss_active == 1` (4 clocks, only in testbench); `Red_LED3 == 1 && ss_active == 1` (5 clocks, only in testbench); `Red_LED3 == 1 && run_active == 1` (46 clocks, only in testbench); `Red_LED2 == 1 && run_active == 1` (51 clocks, only in testbench); `Green_LED == 0 && run_active == 1` (122 clocks, only in testbench)

- input combinations never reached: `ss_active == 1 && run_active == 1`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `pgood_LED changes only on the clock after !Red_LED1` (1749; broken at shadow clock 13); implies `(strike_level == 2'd3) -> pgood_LED` (24; broken at shadow clock 499); pulse_width `currently_faulted is high at least 2 clocks at a time` (24; broken at shadow clock 2027)

- holds only on the shadow traces: implies `run_active -> Green_LED` (19005; broken at testbench clock 31); mutex `never Red_LED2 and run_active together` (11796; broken at testbench clock 31); mutex `never Red_LED2 and ss_active together` (11796; broken at testbench clock 286); next `Red_LED2 |=> !Green_LED` (11784; broken at testbench clock 152); mutex `never Red_LED3 and run_active together` (10180; broken at testbench clock 35); mutex `never Red_LED3 and ss_active together` (10180; broken at testbench clock 287); next `Red_LED3 |=> !Green_LED` (10165; broken at testbench clock 43); changes_only_when `Green_LED changes only on the clock after !Red_LED2` (1289; broken at testbench clock 152); changes_with `Green_LED changes only on a clock where !run_active` (1289; broken at testbench clock 31); min_gap `Green_LED stays low at least 5 clocks between pulses` (534; broken at testbench clock 176); changes_with `Red_LED2 changes only on a clock where !Green_LED` (485; broken at testbench clock 152); changes_with `Red_LED3 changes only on a clock where !Green_LED` (444; broken at testbench clock 43)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | changes_only_when | `Green_LED changes only on the clock after !Red_LED2` | 1289 | 2 times | E2, E6 | `$past(rst_n) && Red_LED2 |=> $stable(Green_LED)` |
| N2 | changes_with | `Red_LED2 changes only on a clock where !Green_LED` | 485 | 2 times | E2, E6 | `($past(rst_n) && $changed(Red_LED2)) |-> !Green_LED` |
| N3 | holds_until | `Red_LED3, once true, ends only on the clock after !ss_active` | 10246 (ends 214) | 1 time | E5 | `$past(rst_n) && Red_LED3 && ss_active |=> Red_LED3` |
| N4 | holds_until | `!currently_faulted, once true, ends only on the clock after !Red_LED2` | 73364 (ends 621; restated: currently_faulted as (latch_assert || latch_state || uvlo_state || otp_state) (currently_faulted defined on the value combinations the traces reached)) | 2 times | E11, E12 | `$past(rst_n) && !(latch_assert || latch_state || uvlo_state || otp_state) && Red_LED2 |=> !(latch_assert || latch_state || uvlo_state || otp_state)` |
| N5 | holds_until | `currently_faulted, once true, ends only on the clock after !ss_active` | 38771 (ends 626; restated: currently_faulted as (latch_assert || latch_state || uvlo_state || otp_state) (currently_faulted defined on the value combinations the traces reached)) | 3 times | E6, E13, E14 | `$past(rst_n) && (latch_assert || latch_state || uvlo_state || otp_state) && ss_active |=> (latch_assert || latch_state || uvlo_state || otp_state)` |
| N6 | mutex | `never Red_LED2 and ss_active together` | 11878 | 2 times | E4, E5 | `!(Red_LED2 && ss_active)` |
| N7 | mutex | `never Red_LED3 and ss_active together` | 10246 | 2 times | E4, E10 | `!(Red_LED3 && ss_active)` |
| N8 | next | `Red_LED2 |=> !Green_LED` | 11865 | 2 times | E2, E6 | `$past(rst_n) && Red_LED2 |=> !Green_LED` |
| N9 | implies_and | `(otp_state && uvlo_state) -> !Green_LED` | 1011 | 1 time | E1 | `(otp_state && uvlo_state) |-> !Green_LED` |
| N10 | implies_and | `(otp_state && latch_assert) -> !Green_LED` | 927 | 1 time | E3 | `(otp_state && latch_assert) |-> !Green_LED` |
| N11 | implies_and | `(run_active && !pgood) -> Green_LED` | 10442 | 3 times | E7, E8, E9 | `(run_active && !pgood) |-> Green_LED` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 134 (VCD time 2690000), 11 clocks into its run of counted clocks after a reset; breaks N9.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   R   R   R   .   .   .
otp_state           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
uvlo_state          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
ss_active           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Green_LED           1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
pgood_LED           1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   1   1
Red_LED1            0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
Red_LED2            0   0   0   0   0   0   0   0   0   1   1   0   0   0   0   1   1
Red_LED3            0   0   0   0   0   0   0   0   0   1   1   0   0   0   0   1   1
blink_counter       3   0   1   2   3   0   1   2   3   0   1   0   0   0   0   1   2
blink               0   1   1   1   1   0   0   0   0   1   1   0   0   0   0   0   0
currently_faulted   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
```

**E2** - trace `testbench`, clock 152 (VCD time 3050000), 12 clocks into its run of counted clocks after a reset; breaks N1, N2, N8.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   R   R   R   .   .   .
otp_state           1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
uvlo_state          1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
ss_active           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Green_LED           0   0   0   0   0   0   0   0   1   1   1   0   0   0   0   1   1
pgood_LED           1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   1   1
Red_LED1            0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED2            1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
Red_LED3            1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
blink_counter       0   1   2   3   0   1   2   3   0   1   2   0   0   0   0   1   2
blink               1   1   1   1   0   0   0   0   1   1   1   0   0   0   0   0   0
currently_faulted   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
```

**E3** - trace `testbench`, clock 187 (VCD time 3750000), 29 clocks into its run of counted clocks after a reset; breaks N10.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   0
uvlo_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
latch_state         1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1   0
latch_assert        0   0   0   0   0   0   0   0   1   1   1   1   0   0   0   0   1
strike_level        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
pgood               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Green_LED           1   0   0   0   0   1   1   1   1   0   0   0   0   0   0   0   0
pgood_LED           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Red_LED1            0   1   1   1   1   0   0   0   0   1   1   1   1   1   1   1   1
Red_LED2            0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
Red_LED3            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
blink_counter       1   2   3   0   1   2   3   0   1   2   3   0   1   2   3   0   1
blink               1   1   1   0   0   0   0   1   1   1   1   0   0   0   0   1   1
currently_faulted   1   1   1   1   0   0   0   0   1   1   1   1   1   1   1   1   1
```

**E4** - trace `testbench`, clock 286 (VCD time 5730000), 128 clocks into its run of counted clocks after a reset; breaks N6, N7.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           1   1   1   1   1   1   1   1   0   0   0   1   1   1   0   0   0
uvlo_state          0   0   0   0   0   0   0   0   1   1   1   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        2   2   2   2   2   2   2   2   0   0   0   0   0   0   0   0   0
ss_active           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
run_active          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Green_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1
pgood_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED1            1   0   0   0   0   1   1   1   1   0   0   0   0   0   0   0   0
Red_LED2            1   1   1   1   1   1   1   1   1   0   0   0   1   1   1   0   0
Red_LED3            0   0   0   0   0   0   0   0   0   1   1   1   0   0   0   0   0
blink_counter       0   1   2   3   0   1   2   3   0   1   2   3   0   1   2   3   0
blink               0   0   0   0   1   1   1   1   0   0   0   0   1   1   1   1   0
currently_faulted   1   1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0
```

**E5** - trace `testbench`, clock 290 (VCD time 5810000), 132 clocks into its run of counted clocks after a reset; breaks N3, N6.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           1   1   1   1   0   0   0   1   1   1   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        2   2   2   2   0   0   0   0   0   0   0   0   0   1   1   1   1
ss_active           0   0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   0
run_active          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
pgood               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Green_LED           0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
pgood_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED1            0   1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED2            1   1   1   1   1   0   0   0   1   1   1   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
blink_counter       0   1   2   3   0   1   2   3   0   1   2   3   0   1   2   3   0
blink               1   1   1   1   0   0   0   0   1   1   1   1   0   0   0   0   1
currently_faulted   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0
```

**E6** - trace `testbench`, clock 293 (VCD time 5870000), 135 clocks into its run of counted clocks after a reset; breaks N1, N2, N5, N8.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           1   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        2   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
ss_active           0   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
run_active          0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   0
pgood               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Green_LED           0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pgood_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED1            1   1   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
Red_LED2            1   1   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
blink_counter       3   0   1   2   3   0   1   2   3   0   1   2   3   0   1   2   3
blink               1   0   0   0   0   1   1   1   1   0   0   0   0   1   1   1   1
currently_faulted   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
```

**E7** - trace `testbench`, clock 304 (VCD time 6090000), 146 clocks into its run of counted clocks after a reset; breaks N11.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
ss_active           1   1   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1
run_active          0   0   1   1   1   0   0   0   1   1   1   0   0   0   0   0   0
pgood               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Green_LED           1   1   1   1   1   1   0   0   0   1   1   1   0   0   0   1   1
pgood_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED1            0   0   0   1   1   1   1   0   0   0   0   0   0   0   0   0   0
Red_LED2            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
blink_counter       2   3   0   1   2   3   0   1   2   3   0   1   2   3   0   1   2
blink               0   0   1   1   1   1   0   0   0   0   1   1   1   1   0   0   0
currently_faulted   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
```

**E8** - trace `testbench`, clock 316 (VCD time 6330000), 158 clocks into its run of counted clocks after a reset; breaks N11.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   1   1   1   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active           0   0   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
run_active          0   0   0   0   0   0   0   0   1   1   1   0   0   0   0   0   0
pgood               0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Green_LED           0   0   0   1   1   1   0   0   0   1   1   1   0   0   0   0   0
pgood_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED1            0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   0   0
Red_LED2            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
blink_counter       2   3   0   1   2   3   0   1   2   3   0   1   2   3   0   1   2
blink               1   1   0   0   0   0   1   1   1   1   0   0   0   0   1   1   1
currently_faulted   0   0   0   0   0   0   0   0   0   0   0   1   1   1   0   0   0
```

**E9** - trace `testbench`, clock 325 (VCD time 6510000), 167 clocks into its run of counted clocks after a reset; breaks N11.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state         0   0   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active          1   1   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
pgood               0   0   0   0   0   0   0   0   0   0   0   1   1   1   0   0   0
Green_LED           1   1   1   0   0   0   0   0   0   1   1   1   1   1   1   1   1
pgood_LED           0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   0   0
Red_LED1            0   0   0   1   1   1   0   0   0   0   0   0   0   0   0   0   0
Red_LED2            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
blink_counter       3   0   1   2   3   0   1   2   3   0   1   2   3   0   1   2   3
blink               1   0   0   0   0   1   1   1   1   0   0   0   0   1   1   1   1
currently_faulted   0   0   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
```

**E10** - trace `testbench`, clock 424 (VCD time 8490000), 266 clocks into its run of counted clocks after a reset; breaks N7.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   1   1   1   0   0   0   1   1   1   1   1   1   1   1   1   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   0
latch_assert        0   0   0   0   0   0   0   0   0   0   1   1   1   0   0   0   0
strike_level        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active           0   0   0   0   0   0   0   1   1   1   0   0   0   0   0   0   0
run_active          1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood               1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Green_LED           0   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood_LED           1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED1            0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
Red_LED2            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED3            1   0   1   1   1   0   0   0   1   1   1   1   1   1   1   1   1
blink_counter       2   3   0   1   2   3   0   1   2   3   0   1   2   3   0   1   2
blink               0   0   1   1   1   1   0   0   0   0   1   1   1   1   0   0   0
currently_faulted   0   1   1   1   0   0   0   1   1   1   1   1   1   1   1   1   0
```

**E11** - trace `shadow_r2`, clock 10505 (VCD time 105060000), 1011 clocks into its run of counted clocks after a reset; breaks N4.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active           0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
run_active          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood               1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Green_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood_LED           1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED1            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED2            1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
blink_counter       3   0   1   2   3   0   1   2   3   0   1   2   3   0   1   2   3
blink               0   1   1   1   1   0   0   0   0   1   1   1   1   0   0   0   0
currently_faulted   1   1   1   1   1   1   1   0   1   1   1   1   1   1   1   1   1
```

**E12** - trace `shadow_r2`, clock 11735 (VCD time 117360000), 868 clocks into its run of counted clocks after a reset; breaks N4.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
strike_level        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active           0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
run_active          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Green_LED           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood_LED           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Red_LED1            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED2            1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
blink_counter       0   1   2   3   0   1   2   3   0   1   2   3   0   1   2   3   0
blink               1   1   1   1   0   0   0   0   1   1   1   1   0   0   0   0   1
currently_faulted   1   1   1   1   1   1   1   0   1   1   1   1   1   1   1   1   1
```

**E13** - trace `shadow_r2`, clock 14018 (VCD time 140190000), 66 clocks into its run of counted clocks after a reset; breaks N5.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
strike_level        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
run_active          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Green_LED           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pgood_LED           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Red_LED1            0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1
Red_LED2            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
blink_counter       2   3   0   1   2   3   0   1   2   3   0   1   2   3   0   1   2
blink               0   0   1   1   1   1   0   0   0   0   1   1   1   1   0   0   0
currently_faulted   0   0   0   0   0   0   0   1   0   1   1   1   1   1   1   1   1
```

**E14** - trace `shadow_r3`, clock 29316 (VCD time 293170000), 376 clocks into its run of counted clocks after a reset; breaks N5.

```
                   -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset               .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state         0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert        0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   1   1
strike_level        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
ss_active           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
run_active          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pgood               1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Green_LED           1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pgood_LED           1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
Red_LED1            1   0   0   0   0   1   1   1   1   0   0   0   0   1   1   1   1
Red_LED2            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
Red_LED3            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
blink_counter       0   1   2   3   0   1   2   3   0   1   2   3   0   1   2   3   0
blink               0   0   0   0   1   1   1   1   0   0   0   0   1   1   1   1   0
currently_faulted   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   1   1
```
