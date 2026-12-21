# Trace-mined candidates for `fault_cause` - 2026-12-21 - commit 4422d23

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 504 | 498 | 6 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow | shadow seeds 1-4 | 16014 | 15807 | 207 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r2 | shadow seeds 5-8 | 32012 | 31655 | 357 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r3 | shadow seeds 9-12 | 64010 | 63168 | 842 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r4 | shadow seeds 13-16 | 128014 | 126449 | 1565 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r5 | shadow seeds 17-20 | 128011 | 126427 | 1584 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r6 | shadow seeds 21-24 | 128010 | 126477 | 1533 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r7 | shadow seeds 25-28 | 128013 | 126439 | 1574 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 7). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `otp_state` (input, 1 bit), `uvlo_state` (input, 1 bit), `latch_state` (input, 1 bit), `latch_assert` (input, 1 bit), `window_trip` (input, 1 bit), `window_trip_SS` (input, 1 bit), `ss_active` (input, 1 bit), `run_active` (input, 1 bit), `fault_reg_read_done` (input, 1 bit), `timestamp_ms` (input, 24 bit), `fault_time` (output, 24 bit), `fault_reg` (output, 5 bit), `convertor_running` (internal, 1 bit), `ovp` (internal, 1 bit), `episode_start` (internal, 1 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 1 | 0 |
| implies | 1 | 1 |
| mutex | 0 | 2 |
| next | 5 | 4 |
| bounded_response | 1 | 0 |
| eventually | 1 | 0 |
| holds_until | 1 | 1 |
| changes_need_input | 1 | 0 |
| pulse_width | 1 | 0 |
| min_gap | 1 | 1 |
| cond_const | 1 | 0 |
| change_follows | 1 | 0 |
| **total** | 15 | 9 |

Not listed: 6 a contrapositive twin; 1 a differential rule that holds on the other kind when tested directly; 10 a next or bounded rule whose consequent is an input; 1 implied through another listed implication; 9 over inputs alone (stimulus, not design).

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `convertor_running == (run_active || ss_active)` (3 combinations seen); `episode_start == ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` (since: its RTL expression, confirmed on every counted clock); `ovp == (latch_state && !latch_assert)` (4 combinations seen).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `fault_reg <= 24` | 616920 (distinct 19) | `fault_reg <= 5'd24` |
| M2 | implies | `window_trip_SS -> convertor_running` | 2076 (restated: convertor_running as (run_active || ss_active) (convertor_running defined on the value combinations the traces reached)) | `window_trip_SS |-> (run_active || ss_active)` |
| M3 | next | `uvlo_state |=> !episode_start` | 57921 (restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && uvlo_state |=> !((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` |
| M4 | next | `latch_state |=> !episode_start` | 54378 (restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && latch_state |=> !((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` |
| M5 | next | `latch_assert |=> !episode_start` | 65082 (restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && latch_assert |=> !((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` |
| M6 | next | `window_trip |=> !episode_start` | 1058 (restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && window_trip |=> !((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` |
| M7 | next | `window_trip_SS |=> !episode_start` | 2068 (restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && window_trip_SS |=> !((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` |
| M8 | bounded_response | `ovp |-> ##[1:8] convertor_running` | 29 (delay 8; open 148; restated: convertor_running as (run_active || ss_active), ovp as (latch_state && !latch_assert) (convertor_running, ovp defined on the value combinations the traces reached)) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past((latch_state && !latch_assert), 8) && !$past((run_active || ss_active)) && !$past((run_active || ss_active), 2) && !$past((run_active || ss_active), 3) && !$past((run_active || ss_active), 4) && !$past((run_active || ss_active), 5) && !$past((run_active || ss_active), 6) && !$past((run_active || ss_active), 7)) |-> (run_active || ss_active)` |
| M9 | eventually | `window_trip_SS is followed by episode_start within the run (longest wait 418)` | 1151 (delay 418; open 0; restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the longest wait (418 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M10 | holds_until | `!convertor_running, once true, ends only on the clock after !latch_assert` | 367298 (ends 6564; restated: convertor_running as (run_active || ss_active) (convertor_running defined on the value combinations the traces reached)) | `$past(rst_n) && !(run_active || ss_active) && latch_assert |=> !(run_active || ss_active)` |
| M11 | changes_need_input | `fault_time changes only within 1 clock of a change of an input` | 7196 (delay 1) | `($past(rst_n) && $past(rst_n, 2) && $changed(fault_time)) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(window_trip) || $changed(window_trip_SS) || $changed(ss_active) || $changed(run_active) || $changed(fault_reg_read_done) || $changed(timestamp_ms) || ($past(otp_state, 1) != $past(otp_state, 2)) || ($past(uvlo_state, 1) != $past(uvlo_state, 2)) || ($past(latch_state, 1) != $past(latch_state, 2)) || ($past(latch_assert, 1) != $past(latch_assert, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(window_trip_SS, 1) != $past(window_trip_SS, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(fault_reg_read_done, 1) != $past(fault_reg_read_done, 2)) || ($past(timestamp_ms, 1) != $past(timestamp_ms, 2)))` |
| M12 | pulse_width | `episode_start is high at most 1 clock at a time` | 4309 (pulses 4309; restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $past(((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))))) |-> !((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` |
| M13 | min_gap | `ovp stays low at least 4 clocks between pulses` | 18 (gaps 18; restated: ovp as (latch_state && !latch_assert) (ovp defined on the value combinations the traces reached)) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $rose((latch_state && !latch_assert))) |-> (!$past((latch_state && !latch_assert), 2) && !$past((latch_state && !latch_assert), 3) && !$past((latch_state && !latch_assert), 4))` |
| M14 | cond_const | `episode_start -> fault_time == 0` | 4309 (restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | `((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) |-> (fault_time == 24'd0)` |
| M15 | change_follows | `fault_time changes only 0 clocks after a change of fault_reg` | 7196 (delay 0) | `($past(rst_n) && $changed(fault_time)) |-> $changed(fault_reg)` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>12 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | implies | `ss_active -> convertor_running` | 167098 | `ss_active |-> (run_active || ss_active)` | no assertion | true by construction |
| L2 | implies | `run_active -> convertor_running` | 82524 | `run_active |-> (run_active || ss_active)` | no assertion | true by construction |
| L3 | implies | `ovp -> latch_state` | 44281 | `(latch_state && !latch_assert) |-> latch_state` | no assertion | true by construction |
| L4 | implies | `episode_start -> convertor_running` | 4309 | `((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) |-> (run_active || ss_active)` | no assertion | true by construction |
| L5 | mutex | `never latch_assert and ovp together` | 44281 | `!(latch_assert && (latch_state && !latch_assert))` | no assertion | true by construction |
| L6 | next | `latch_assert |=> !ovp` | 65082 | `$past(rst_n) && latch_assert |=> !(latch_state && !latch_assert)` | a_contract_latch_clears_with_trip | implied but after an unsampled reset pulse |
| L7 | changes_only_when | `ovp changes only on the clock after !latch_assert` | 290 | `$past(rst_n) && latch_assert |=> $stable((latch_state && !latch_assert))` | a_contract_latch_clears_with_trip | implied but after an unsampled reset pulse |
| L8 | changes_need_input | `fault_reg changes only within 1 clock of a change of an input` | 7959 | `($past(rst_n) && $past(rst_n, 2) && $changed(fault_reg)) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(window_trip) || $changed(window_trip_SS) || $changed(ss_active) || $changed(run_active) || $changed(fault_reg_read_done) || $changed(timestamp_ms) || ($past(otp_state, 1) != $past(otp_state, 2)) || ($past(uvlo_state, 1) != $past(uvlo_state, 2)) || ($past(latch_state, 1) != $past(latch_state, 2)) || ($past(latch_assert, 1) != $past(latch_assert, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(window_trip_SS, 1) != $past(window_trip_SS, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(fault_reg_read_done, 1) != $past(fault_reg_read_done, 2)) || ($past(timestamp_ms, 1) != $past(timestamp_ms, 2)))` | a_hold_when_stopped, a_read_clears, a_capture_while_running | implied but after an unsampled reset pulse |
| L9 | changes_need_input | `convertor_running changes only within 0 clocks of a change of an input` | 11849 | `($past(rst_n) && $changed((run_active || ss_active))) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(window_trip) || $changed(window_trip_SS) || $changed(ss_active) || $changed(run_active) || $changed(fault_reg_read_done) || $changed(timestamp_ms))` | no assertion | true by construction |
| L10 | changes_need_input | `ovp changes only within 0 clocks of a change of an input` | 290 | `($past(rst_n) && $changed((latch_state && !latch_assert))) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(window_trip) || $changed(window_trip_SS) || $changed(ss_active) || $changed(run_active) || $changed(fault_reg_read_done) || $changed(timestamp_ms))` | no assertion | true by construction |
| L11 | changes_need_input | `episode_start changes only within 1 clock of a change of an input` | 8596 | `($past(rst_n) && $past(rst_n, 2) && $changed(((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))))) |-> ($changed(otp_state) || $changed(uvlo_state) || $changed(latch_state) || $changed(latch_assert) || $changed(window_trip) || $changed(window_trip_SS) || $changed(ss_active) || $changed(run_active) || $changed(fault_reg_read_done) || $changed(timestamp_ms) || ($past(otp_state, 1) != $past(otp_state, 2)) || ($past(uvlo_state, 1) != $past(uvlo_state, 2)) || ($past(latch_state, 1) != $past(latch_state, 2)) || ($past(latch_assert, 1) != $past(latch_assert, 2)) || ($past(window_trip, 1) != $past(window_trip, 2)) || ($past(window_trip_SS, 1) != $past(window_trip_SS, 2)) || ($past(ss_active, 1) != $past(ss_active, 2)) || ($past(run_active, 1) != $past(run_active, 2)) || ($past(fault_reg_read_done, 1) != $past(fault_reg_read_done, 2)) || ($past(timestamp_ms, 1) != $past(timestamp_ms, 2)))` | a_read_clears, a_capture_while_running | implied but after an unsampled reset pulse |
| L12 | cond_const | `episode_start -> fault_reg == 0` | 4309 | `((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) |-> (fault_reg == 5'd0)` | no assertion | true by construction |

</details>

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- two values together on at most 2 counted clocks: `window_trip_SS == 1 && ovp == 1` (1 clock, shadow_r5 clock 67914)

- two values together in only one kind of trace: `window_trip == 1 && ovp == 1` (3 clocks, only in testbench); `window_trip == 1 && convertor_running == 0` (5 clocks, only in testbench)

- input combinations never reached: `ss_active == 1 && run_active == 1`; `window_trip == 1 && window_trip_SS == 1`; `window_trip_SS == 1 && run_active == 1`; `window_trip_SS == 1 && ss_active == 0`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `convertor_running changes only on the clock after !episode_start` (11849; broken at shadow clock 192); changes_only_when `convertor_running changes only on the clock after !fault_reg_read_done` (11849; broken at shadow clock 34); changes_with `convertor_running changes only on a clock where !episode_start` (11849; broken at shadow clock 5264); changes_with `convertor_running changes only on a clock where !fault_reg_read_done` (11849; broken at shadow clock 3534); changes_only_when `episode_start changes only on the clock after convertor_running` (8596; broken at shadow clock 5264); changes_with `episode_start changes only on a clock where convertor_running` (8596; broken at shadow clock 192); changes_with `fault_reg changes only on a clock where !fault_reg_read_done` (7959; broken at shadow clock 194); changes_with `fault_time changes only on a clock where !fault_reg_read_done` (7196; broken at shadow clock 194); le `fault_reg <= fault_time` (498; broken at shadow clock 991); le `fault_reg <= timestamp_ms` (498; broken at shadow clock 192); le `fault_time <= timestamp_ms` (498; broken at shadow clock 192); range `fault_time <= 5000` (498; broken at shadow clock 192); next `!convertor_running |=> !episode_start` (99; broken at shadow clock 5264); next `episode_start |=> convertor_running` (60; broken at shadow clock 192); pulse_width `ovp is high at most 7 clocks at a time` (20; broken at shadow clock 1446); pulse_width `convertor_running is high at least 4 clocks at a time` (11; broken at shadow clock 1034)

- holds only on the shadow traces: range `fault_reg <= 20` (616422; broken at testbench clock 150); next `otp_state |=> !convertor_running` (66377; broken at testbench clock 24); next `latch_assert |=> !convertor_running` (65053; broken at testbench clock 60); next `uvlo_state |=> !convertor_running` (57891; broken at testbench clock 19); next `latch_state |=> !convertor_running` (54322; broken at testbench clock 67); changes_with `convertor_running changes only on a clock where !run_active` (11849; broken at testbench clock 16); next `episode_start |=> !convertor_running` (4227; broken at testbench clock 19); min_gap `convertor_running stays low at least 5 clocks between pulses` (3950; broken at testbench clock 102); next `window_trip_SS |=> !convertor_running` (2066; broken at testbench clock 52); implies `window_trip -> convertor_running` (1037; broken at testbench clock 380); mutex `never ovp and window_trip together` (1037; broken at testbench clock 119); next `window_trip |=> !convertor_running` (1032; broken at testbench clock 44); changes_with `ovp changes only on a clock where latch_state` (290; broken at testbench clock 68); pulse_width `ovp is high at least 2 clocks at a time` (227; broken at testbench clock 120)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | holds_until | `ovp, once true, ends only on the clock after !ss_active` | 44281 (ends 43; restated: ovp as (latch_state && !latch_assert) (ovp defined on the value combinations the traces reached)) | 3 times | E6, E7, E8 | `$past(rst_n) && (latch_state && !latch_assert) && ss_active |=> (latch_state && !latch_assert)` |
| N2 | min_gap | `convertor_running stays low at least 5 clocks between pulses` | 3959 (gaps 3959; restated: convertor_running as (run_active || ss_active) (convertor_running defined on the value combinations the traces reached)) | 2 times | E3, E12 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $rose((run_active || ss_active))) |-> (!$past((run_active || ss_active), 2) && !$past((run_active || ss_active), 3) && !$past((run_active || ss_active), 4) && !$past((run_active || ss_active), 5))` |
| N3 | mutex | `never ovp and window_trip_SS together` | 2076 (restated: ovp as (latch_state && !latch_assert) (ovp defined on the value combinations the traces reached)) | 1 time | E14 | `!((latch_state && !latch_assert) && window_trip_SS)` |
| N4 | mutex | `never ovp and window_trip together` | 1063 (restated: ovp as (latch_state && !latch_assert) (ovp defined on the value combinations the traces reached)) | 3 times | E4, E5, E11 | `!((latch_state && !latch_assert) && window_trip)` |
| N5 | next | `otp_state |=> !episode_start` | 66423 (restated: episode_start as ((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS))) (episode_start defined by its RTL expression, confirmed on every trace)) | 1 time | E1 | `$past(rst_n) && otp_state |=> !((((ss_active || run_active) && (fault_reg == '0)) && (((((otp_state || uvlo_state) || ((latch_state & ~(latch_assert)) ? 1'd1 : 1'd0)) || latch_assert) || window_trip) || window_trip_SS)))` |
| N6 | next | `window_trip_SS |=> !convertor_running` | 2068 (restated: convertor_running as (run_active || ss_active) (convertor_running defined on the value combinations the traces reached)) | 1 time | E2 | `$past(rst_n) && window_trip_SS |=> !(run_active || ss_active)` |
| N7 | next | `window_trip |=> !ovp` | 1058 (restated: ovp as (latch_state && !latch_assert) (ovp defined on the value combinations the traces reached)) | 1 time | E13 | `$past(rst_n) && window_trip |=> !(latch_state && !latch_assert)` |
| N8 | next | `window_trip_SS |=> !ovp` | 2068 (restated: ovp as (latch_state && !latch_assert) (ovp defined on the value combinations the traces reached)) | 2 times | E14, E15 | `$past(rst_n) && window_trip_SS |=> !(latch_state && !latch_assert)` |
| N9 | implies | `window_trip -> convertor_running` | 1063 (restated: convertor_running as (run_active || ss_active) (convertor_running defined on the value combinations the traces reached)) | 3 times | E9, E10, E11 | `window_trip |-> (run_active || ss_active)` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 36 (VCD time 730000), 33 clocks into its run of counted clocks after a reset; breaks N5.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state             0   0   0   0   1   1   1   1   1   1   1   0   0   0   0   0   0
uvlo_state            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
fault_reg_read_done   0   0   0   0   0   0   0   1   0   0   0   0   1   0   0   0   0
timestamp_ms        200 200 200 300 300 300 300 300 300 310 310 310 310 310 400 400 400
fault_time            0   0   0   0   0 300 300 300   0 300 300 300 300   0   0   0 400
fault_reg             0   0   0   0   0   4   4   4   0   4   4   4   4   0   0   0   1
convertor_running     1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ovp                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
episode_start         0   0   0   0   1   0   0   0   1   0   0   0   0   0   0   1   0
```

**E2** - trace `testbench`, clock 52 (VCD time 1050000), 49 clocks into its run of counted clocks after a reset; breaks N6.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
uvlo_state            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1
window_trip           1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   1   1   0   0   0   0   0   0   0   0
ss_active             0   0   0   0   0   1   1   1   1   1   1   1   1   0   0   0   0
run_active            1   1   1   1   1   0   0   0   0   0   0   0   0   1   1   1   1
fault_reg_read_done   0   0   0   1   0   0   0   0   0   0   0   1   0   0   0   0   0
timestamp_ms        400 400 400 400 400 400 410 410 410 410 410 410 410 410 420 420 420
fault_time          400 400 400 400   0   0   0   0 410 410 410 410   0   0   0   0 420
fault_reg             1   1   1   1   0   0   0   0   1   1   1   1   0   0   0   0   8
convertor_running     1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ovp                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
episode_start         0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   1   0
```

**E3** - trace `testbench`, clock 102 (VCD time 2050000), 7 clocks into its run of counted clocks after a reset; breaks N2.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 R   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   0
uvlo_state            0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
latch_state           0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip           0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   1   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   0   0   0   1   1   1   1   1   1   1   1   1
fault_reg_read_done   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0   0
timestamp_ms        600 600 600 600 600 600 600 600 600 700 700 700 700 700 701 701 701
fault_time            0   0   0   0   0   0   0   0   0   0   0 700 700   0   0   0 701
fault_reg             0   0   0   0   0   0   0   0   0   0   0   3   3   0   0   0   5
convertor_running     1   1   1   1   1   0   0   0   1   1   1   1   1   1   1   1   1
ovp                   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
episode_start         0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   1   0
```

**E4** - trace `testbench`, clock 119 (VCD time 2390000), 24 clocks into its run of counted clocks after a reset; breaks N4.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state             0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
uvlo_state            0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
latch_state           0   0   0   1   0   0   0   0   1   0   0   0   0   0   0   0   0
latch_assert          0   0   0   1   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip           0   0   0   1   0   0   0   0   1   0   0   0   0   0   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
fault_reg_read_done   1   0   0   0   0   1   0   0   0   0   1   0   0   0   0   1   0
timestamp_ms        701 701 702 702 702 702 702 703 703 703 703 703 704 704 704 704 704
fault_time          701   0   0   0 702 702   0   0   0 703 703   0   0   0 704 704   0
fault_reg             5   0   0   0   9   9   0   0   0  17  17   0   0   0   6   6   0
convertor_running     1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ovp                   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
episode_start         0   0   0   1   0   0   0   0   1   0   0   0   0   1   0   0   0
```

**E5** - trace `testbench`, clock 149 (VCD time 2990000), 54 clocks into its run of counted clocks after a reset; breaks N4.

```
                     -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset                 .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
otp_state             0   0   0   1   0   0   0   0   1   0   0   0   0   1   0   0   0
uvlo_state            0   0   0   0   0   0   0   0   1   0   0   0   0   1   0   0   0
latch_state           0   0   0   1   0   0   0   0   1   0   0   0   0   1   0   0   0
latch_assert          0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0   0
window_trip           0   0   0   0   0   0   0   0   1   0   0   0   0   1   0   0   0
window_trip_SS        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
ss_active             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
run_active            1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
fault_reg_read_done   1   0   0   0   0   1   0   0   0   0   1   0   0   0   0   1   0
timestamp_ms        707 707 708 708 708 708 708 709 709 709 709 709 710 710 710 710 710
fault_time          707   0   0   0 708 708   0   0   0 709 709   0   0   0 710 710   0
fault_reg            12   0   0   0  20  20   0   0   0  23  23   0   0   0  15  15   0
convertor_running     1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
ovp                   0   0   0   1   0   0   0   0   1   0   0   0   0   0   0   0   0
episode_start         0   0   0   1   0   0   0   0   1   0   0   0   0   1   0   0   0
```

**E6** - trace `testbench`, clock 341 (VCD time 6830000), 246 clocks into its run of counted clocks after a reset; breaks N1.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
otp_state              0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    1    0
uvlo_state             0    0    0    0    0    0    0    0    0    0    0    0    1    0    0    0    0
latch_state            0    0    1    0    0    0    0    1    0    0    0    0    0    0    0    0    0
latch_assert           0    0    1    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
ss_active              1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_reg_read_done    0    0    0    0    1    0    0    0    0    1    0    0    0    0    0    0    0
timestamp_ms        2002 2003 2003 2003 2003 2003 2004 2004 2004 2004 2004 2100 2100 2100 2101 2101 2101
fault_time             0    0    0 2003 2003    0    0    0 2004 2004    0    0    0 2100 2100 2100 2100
fault_reg              0    0    0    8    8    0    0    0   16   16    0    0    0    2    2    2    6
convertor_running      1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ovp                    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0
episode_start          0    0    1    0    0    0    0    1    0    0    0    0    1    0    0    0    0
```

**E7** - trace `testbench`, clock 357 (VCD time 7150000), 262 clocks into its run of counted clocks after a reset; breaks N1.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
otp_state              0    0    0    0    1    0    0    0    0    0    0    0    0    0    0    0    0
uvlo_state             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    1    0
latch_state            0    0    0    0    0    0    0    1    0    0    0    0    1    0    0    0    0
latch_assert           0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
ss_active              1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_reg_read_done    0    1    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0
timestamp_ms        2101 2101 2101 2104 2104 2104 2105 2105 2105 2105 2105 2108 2108 2108 2109 2109 2109
fault_time          2100 2100    0    0    0 2104 2104 2104 2104 2104    0    0    0 2108 2108 2108 2108
fault_reg              6    6    0    0    0    4    4    4   20   20    0    0    0   16   16   16   18
convertor_running      1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ovp                    0    0    0    0    0    0    0    1    0    0    0    0    1    0    0    0    0
episode_start          0    0    0    0    1    0    0    0    0    0    0    0    1    0    0    0    0
```

**E8** - trace `testbench`, clock 362 (VCD time 7250000), 267 clocks into its run of counted clocks after a reset; breaks N1.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
otp_state              0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
uvlo_state             0    0    0    0    0    0    0    0    0    0    1    0    0    0    0    0    1
latch_state            0    0    1    0    0    0    0    1    0    0    0    0    0    0    0    0    0
latch_assert           0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
ss_active              1    1    1    1    1    1    1    1    1    1    1    1    1    1    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    1    1    1
fault_reg_read_done    0    0    0    0    1    0    0    0    0    0    0    0    1    0    0    0    0
timestamp_ms        2104 2105 2105 2105 2105 2105 2108 2108 2108 2109 2109 2109 2109 2109 2109 2200 2200
fault_time          2104 2104 2104 2104 2104    0    0    0 2108 2108 2108 2108 2108    0    0    0    0
fault_reg              4    4    4   20   20    0    0    0   16   16   16   18   18    0    0    0    0
convertor_running      1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    1
ovp                    0    0    1    0    0    0    0    1    0    0    0    0    0    0    0    0    0
episode_start          0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    1
```

**E9** - trace `testbench`, clock 380 (VCD time 7610000), 285 clocks into its run of counted clocks after a reset; breaks N9.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
otp_state              0    0    1    0    0    0    0    0    0    0    0    0    0    0    0    0    0
uvlo_state             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    1    1
latch_state            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
latch_assert           0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip            0    0    0    0    0    0    0    0    1    1    1    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
ss_active              1    1    1    1    1    1    0    0    0    0    0    0    0    0    0    0    0
run_active             0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
fault_reg_read_done    0    0    0    0    1    0    0    0    0    0    0    0    1    0    0    0    0
timestamp_ms        2200 2201 2201 2201 2201 2201 2201 3000 3000 3000 3000 3000 3000 3000 3001 3001 3001
fault_time          2200 2200 2200 2200 2200    0    0    0    0    0    0    0    0    0    0    0    0
fault_reg              2    2    2    6    6    0    0    0    0    0    0    0    0    0    0    0    0
convertor_running      1    1    1    1    1    1    0    0    0    0    0    0    0    0    0    0    0
ovp                    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
episode_start          0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
```

**E10** - trace `testbench`, clock 453 (VCD time 9070000), 358 clocks into its run of counted clocks after a reset; breaks N9.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
otp_state              0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0
uvlo_state             0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0    0
latch_state            0    0    1    1    1    1    1    1    1    0    0    0    0    0    1    1    1
latch_assert           0    0    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
window_trip            0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
ss_active              0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
run_active             1    1    1    1    1    0    0    0    0    0    0    0    1    1    1    1    1
fault_reg_read_done    0    0    0    0    0    0    0    0    0    0    1    0    0    0    0    0    0
timestamp_ms        3200 3300 3300 3300 3300 3300 3300 3300 3300 3300 3300 3300 3300 3310 3310 3310 3310
fault_time             0    0    0 3300 3300 3300 3300 3300 3300 3300 3300    0    0    0    0 3310 3310
fault_reg              0    0    0    8    8    8    8    8    8    8    8    0    0    0    0   16   16
convertor_running      1    1    1    1    1    0    0    0    0    0    0    0    1    1    1    1    1
ovp                    0    0    0    0    0    0    0    0    0    0    0    0    0    0    1    1    1
episode_start          0    0    1    0    0    0    0    0    0    0    0    0    0    0    1    0    0
```

**E11** - trace `testbench`, clock 465 (VCD time 9310000), 370 clocks into its run of counted clocks after a reset; breaks N4, N9.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
otp_state              0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0
uvlo_state             0    0    0    0    0    0    1    0    0    0    0    0    0    0    0    0    1
latch_state            0    0    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
latch_assert           0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip            0    0    0    0    0    0    0    0    1    0    0    0    0    0    1    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
ss_active              0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
run_active             1    1    1    1    1    0    0    0    0    0    0    0    1    1    1    1    1
fault_reg_read_done    0    0    0    0    0    0    0    0    0    0    1    0    0    0    1    0    1
timestamp_ms        3300 3310 3310 3310 3310 3310 3310 3310 3310 3310 3310 3310 3310 4000 4000 4000 4000
fault_time             0    0    0 3310 3310 3310 3310 3310 3310 3310 3310    0    0    0    0    0    0
fault_reg              0    0    0   16   16   16   16   16   16   16   16    0    0    0    0    0    0
convertor_running      1    1    1    1    1    0    0    0    0    0    0    0    1    1    1    1    1
ovp                    0    0    1    1    1    1    1    1    1    0    0    0    0    0    0    0    0
episode_start          0    0    1    0    0    0    0    0    0    0    0    0    0    0    1    0    1
```

**E12** - trace `testbench`, clock 494 (VCD time 9890000), 399 clocks into its run of counted clocks after a reset; breaks N2.

```
                      -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
otp_state              0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
uvlo_state             0    0    0    0    0    1    0    0    0    0    0    0    0    0    0    0    0
latch_state            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
latch_assert           0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip            0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
ss_active              0    0    0    0    0    0    0    0    1    1    1    1    0    0    0    0    0
run_active             0    0    0    1    1    1    1    0    0    0    0    0    1    1    1    1    1
fault_reg_read_done    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    1    0
timestamp_ms        4100 4100 4100 4100 5000 5000 5000 5000 5000 5000 5000 5000 5000 5000 5000 5000 5000
fault_time             0    0    0    0    0    0 5000 5000 5000 5000 5000 5000 5000 5000 5000 5000    0
fault_reg              0    0    0    0    0    0    2    2    2    2    2    2    2    2    2    2    0
convertor_running      0    0    0    1    1    1    1    0    1    1    1    1    1    1    1    1    1
ovp                    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
episode_start          0    0    0    0    0    1    0    0    0    0    0    0    0    0    0    0    0
```

**E13** - trace `shadow_r4`, clock 81520 (VCD time 815210000), 147 clocks into its run of counted clocks after a reset; breaks N7.

```
                          -8       -7       -6       -5       -4       -3       -2       -1       *0        1        2        3        4        5        6        7        8
reset                      .        .        .        .        .        .        .        .        .        .        .        .        .        .        .        .        .
otp_state                  0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
uvlo_state                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
latch_state                0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
latch_assert               0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
window_trip                0        0        0        0        0        0        0        1        0        0        0        0        0        0        0        0        0
window_trip_SS             0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
ss_active                  0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
run_active                 1        1        1        1        1        1        1        1        0        0        0        0        0        0        0        0        0
fault_reg_read_done        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
timestamp_ms        15877372 12595919 16777214 16777214  3041449 10799938  7988856  2249188  2249188  2249188  2249188  2249188        1  3127797  7882221 16777215  7717534
fault_time                 0        0        0        0        0        0        0        0  2249188  2249188  2249188  2249188  2249188  2249188  2249188  2249188  2249188
fault_reg                  0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
convertor_running          1        1        1        1        1        1        1        1        0        0        0        0        0        0        0        0        0
ovp                        0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
episode_start              0        0        0        0        0        0        0        1        0        0        0        0        0        0        0        0        0
```

**E14** - trace `shadow_r5`, clock 67914 (VCD time 679150000), 283 clocks into its run of counted clocks after a reset; breaks N3, N8.

```
                          -8       -7       -6       -5       -4       -3       -2       -1       *0        1        2        3        4        5        6        7        8
reset                      .        .        .        .        .        .        .        .        .        .        .        .        .        R        R        R        .
otp_state                  0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
uvlo_state                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
latch_state                0        0        0        0        0        0        0        0        1        1        1        1        1        1        0        0        0
latch_assert               0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
window_trip                0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
window_trip_SS             0        0        0        0        0        0        0        0        1        0        0        0        0        0        0        0        0
ss_active                  1        1        1        1        1        1        1        1        1        0        0        0        0        0        0        0        0
run_active                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
fault_reg_read_done        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
timestamp_ms               1        1  6973864  2173332  4467443  4467443  6210716  7940994  7940994  7940994  3945088  1506879  1506879  1506879  1506879  1215356 15296091
fault_time                 0        0        0        0        0        0        0        0        0  7940994  7940994  7940994  7940994        0        0        0        0
fault_reg                  0        0        0        0        0        0        0        0        0       17       17       17       17        0        0        0        0
convertor_running          1        1        1        1        1        1        1        1        1        0        0        0        0        0        0        0        0
ovp                        0        0        0        0        0        0        0        0        1        1        1        1        1        1        0        0        0
episode_start              0        0        0        0        0        0        0        0        1        0        0        0        0        0        0        0        0
```

**E15** - trace `shadow_r6`, clock 102993 (VCD time 1029940000), 14 clocks into its run of counted clocks after a reset; breaks N8.

```
                          -8       -7       -6       -5       -4       -3       -2       -1       *0        1        2        3        4        5        6        7        8
reset                      .        .        .        .        .        .        .        .        .        .        .        .        .        .        .        .        .
otp_state                  0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
uvlo_state                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
latch_state                0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
latch_assert               0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
window_trip                0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
window_trip_SS             0        0        0        0        0        0        0        1        0        0        0        0        0        0        0        0        0
ss_active                  0        0        0        0        0        1        1        1        0        0        0        0        0        0        0        0        0
run_active                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
fault_reg_read_done        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
timestamp_ms        16777215 16777215  2786323  2786323  2786323  2786323  2786323  2786323  3978238  7581207  7581207 16777215  7909165  7909165  2820732  2820732 12373803
fault_time                 0        0        0        0        0        0        0        0  2786323  2786323  2786323  2786323  2786323  2786323  2786323  2786323  2786323
fault_reg                  0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
convertor_running          0        0        0        0        0        1        1        1        0        0        0        0        0        0        0        0        0
ovp                        0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
episode_start              0        0        0        0        0        0        0        1        0        0        0        0        0        0        0        0        0
```
