# Trace-mined candidates judged for `soft_start` - 2026-12-21 - commit 42d1830

Scratch run: `2026-12-21_200017_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `max_on_counts >= MIN_ON_CNT` | 623964 | already_checked | a_reset_floor, a_ceiling_moves_by_known_path, a_contract_inputs_legal, a_floor_when_idle | - |
| M2 | range | `cycle_counter <= 3` | 623964 | coincidence | - | - |
| M3 | neq | `cycles_per_step != cycle_counter` | 623964 | intended | - | needs a dut_ port: cycle_counter |
| M4 | neq | `max_on_limit != cycle_counter` | 623964 | coincidence | - | - |
| M5 | le | `cycle_counter <= max_on_counts` | 623964 | coincidence | - | - |
| M6 | past | `pwm_sync_d == $past(pwm_sync)` | 623319 | already_checked | a_ceiling_moves_by_known_path, a_window_steps_ceiling, a_step_waits_whole_window | - |
| M7 | past | `pwm_fall == $fell(pwm_sync)` | 623319 | already_checked | a_ceiling_moves_by_known_path, a_window_steps_ceiling, a_step_waits_whole_window | - |
| M8 | implies | `(cycles_per_step == 7'd1) -> (cycle_counter == 7'd0)` | 157674 | intended | - | needs a dut_ port: cycle_counter |
| M9 | implies | `(cycle_counter == 7'd3) -> (cycles_per_step == 7'd4)` | 13639 | coincidence | - | - |
| M10 | next | `(cycles_per_step == 7'd1) |=> (cycle_counter == 7'd0)` | 157518 | intended | - | needs a dut_ port: cycle_counter |
| M11 | changes_only_when | `cycle_counter changes only on the clock after !run_active` | 10594 | intended | - | needs a dut_ port: cycle_counter |
| M12 | changes_with | `max_on_counts changes only on a clock where !run_active` | 5300 | coincidence | - | - |
| M13 | changes_with | `SS_done changes only on a clock where !run_active` | 1181 | coincidence | - | - |
| M14 | changes_need_input | `max_on_counts changes only within 1 clock of a change of an input` | 5300 | already_checked | a_ceiling_moves_by_known_path, a_ceiling_within_limit, a_floor_when_idle | - |
| M15 | changes_need_input | `cycle_counter changes only within 1 clock of a change of an input` | 10594 | intended | - | needs a dut_ port: cycle_counter |
| M16 | counter_step | `cycle_counter steps only by hold, +1, clear to 0` | 7123 | intended | - | needs a dut_ port: cycle_counter |
| M17 | counter_bound | `cycle_counter wraps at 3: from there it only holds or steps to 0` | 12460 | coincidence | - | - |
| M18 | implies_and | `(run_active && (cycle_counter inside {7'd1, 7'd2, 7'd3})) -> SS_done` | 28745 | coincidence | - | - |
| M19 | implies_and | `(run_active && !SS_done) -> (cycle_counter == 7'd0)` | 28 | coincidence | - | - |
| M20 | next_and | `(run_active && (cycle_counter inside {7'd1, 7'd2, 7'd3})) |=> SS_done` | 28719 | coincidence | - | - |
| M21 | next_and | `(!ss_active && !run_active) |=> (cycle_counter == 7'd0)` | 67354 | intended | - | needs a dut_ port: cycle_counter |
| M22 | next_and | `(!ss_active && !SS_done) |=> (cycle_counter == 7'd0)` | 67017 | coincidence | - | - |
| M23 | next_and | `(run_active && !SS_done) |=> (cycle_counter == 7'd0)` | 28 | coincidence | - | - |
| M24 | after_reset | `!SS_done holds on the first 2 clocks after every reset release` | 645 | coincidence | - | - |
| M25 | after_reset | `(cycle_counter == 7'd0) holds on the first 2 clocks after every reset release` | 645 | coincidence | - | - |
| M26 | cond_step | `(!run_active && pwm_fall) |=> cycle_counter == $past(cycle_counter) + 1 or 0` | 18787 | intended | - | needs a dut_ port: cycle_counter |

Verdicts: intended 8, already_checked 4, coincidence 14, looks_wrong 0

## Intended

- M3 `cycles_per_step != cycle_counter` (support 623964): cycles_per_step changes only in S_OFF (header; reg_file writes it on an edge where the supervisor is in S_OFF, the same edge on which soft_start clears cycle_counter), and S_SS is entered only from S_OFF or S_HICCUP with the counter cleared, so through a ramp the counter runs 0 .. cycles_per_step - 1 and holds through S_RUN. So the counter never equals cycles_per_step: the window wraps on cycles_per_step - 1, so a counter at cycles_per_step would be a missed wrap (the mutation record's survivors 43 and 52 are of that family). Needs a dut_ port for cycle_counter.
- M8 `(cycles_per_step == 7'd1) -> (cycle_counter == 7'd0)` (support 157674): cycles_per_step changes only in S_OFF (header; reg_file writes it on an edge where the supervisor is in S_OFF, the same edge on which soft_start clears cycle_counter), and S_SS is entered only from S_OFF or S_HICCUP with the counter cleared, so through a ramp the counter runs 0 .. cycles_per_step - 1 and holds through S_RUN. With cycles_per_step at 1 every fall wraps the counter at 0, so it is 0 on every clock (it can only be non-zero under a step of 2 or more, cleared before any write lands). Needs a dut_ port for cycle_counter.
- M10 `(cycles_per_step == 7'd1) |=> (cycle_counter == 7'd0)` (support 157518): Next-clock form of M8: with cycles_per_step at 1 the counter wraps on every fall and is 0 on the next clock too; promised for the reasons of M8. Needs a dut_ port.
- M11 `cycle_counter changes only on the clock after !run_active` (support 10594): The header and RTL promise S_RUN holds everything (Hold: ceiling and SS_done keep their values for all of S_RUN), the step window included: cycle_counter moves only on an S_SS fall or the clear outside S_SS and S_RUN. Needs a dut_ port; the ceiling and SS_done forms are L3 and L4.
- M15 `cycle_counter changes only within 1 clock of a change of an input` (support 10594): cycle_counter moves only on an S_SS fall of pwm_sync (an input change one clock earlier) or the clear on the first idle clock (an active input just fell), so every change is within one clock of an input change. Needs a dut_ port.
- M16 `cycle_counter steps only by hold, +1, clear to 0` (support 7123): The step window counts falls up from 0 and wraps to 0 at cycles_per_step - 1, holds through S_RUN and is cleared to 0 outside S_SS and S_RUN: hold, +1 and clear are its only steps. Needs a dut_ port.
- M21 `(!ss_active && !run_active) |=> (cycle_counter == 7'd0)` (support 67354): Outside S_SS and S_RUN the RTL clears cycle_counter (header: in any other state the ramp resets, so a hiccup retry re-ramps from the bottom and the first window starts at S_SS entry). Needs a dut_ port; the ceiling and SS_done forms are a_floor_when_idle and L6.
- M26 `(!run_active && pwm_fall) |=> cycle_counter == $past(cycle_counter) + 1 or 0` (support 18787): Outside S_RUN a fall of pwm_sync either counts the step window up by one or wraps it to 0 (in S_SS), and outside both states the counter is cleared to 0: +1 or 0 is what the RTL promises (restated with pwm_fall as $fell(pwm_sync)). Needs a dut_ port for cycle_counter.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M2 `cycle_counter <= 3` (support 623964): cycle_counter runs up to cycles_per_step - 1, and cycles_per_step was never above 4 in any trace (quality.md: bits 3 to 6 never rose; the default and the clamp allow up to 64). The bound 3 is the stimulus's largest programmed step, not a promise.
- M4 `max_on_limit != cycle_counter` (support 623964): max_on_limit is at least the floor (2 in the testbench build, 12 in the others) while cycle_counter reaches cycles_per_step - 1, up to 63; with cycles_per_step above the floor (legal) the counter passes through the limit's value. The traces never programmed a step that long. Not expressible either.
- M5 `cycle_counter <= max_on_counts` (support 623964): Unrelated quantities: the counter can reach cycles_per_step - 1 (up to 63) while the ceiling can sit at a floor of 2 or 12; with a long programmed step (never in the traces, cycles_per_step <= 4) the counter passes the ceiling. Not expressible either.
- M9 `(cycle_counter == 7'd3) -> (cycles_per_step == 7'd4)` (support 13639): A counter at 3 needs cycles_per_step of at least 4; it equals 4 only because 4 was the largest step programmed (cycles_per_step <= 4 in every trace). Not expressible either.
- M12 `max_on_counts changes only on a clock where !run_active` (support 5300): The ceiling changes on the clock after an S_SS step or clamp; it is seen with run_active high only if the inputs move S_SS to S_RUN on that very clock. The ports allow it (a host clamp - a lowered max_on_limit - with SS_done already high, or the supervisor's own move timed with the last step); the supervisor enters S_RUN a clock after SS_done, and the stimulus never moved to S_RUN on the clock a ceiling change landed. Not a promise of soft_start.
- M13 `SS_done changes only on a clock where !run_active` (support 1181): SS_done rises on the clock after the last S_SS step or clamp and falls only after an idle clock (a_done_falls_on_exit). A change seen with run_active high needs S_SS to S_RUN on the clock SS_done rises, or idle straight to S_RUN; the supervisor does neither (it enters S_RUN on SS_done, one clock later, and only from S_SS), and so neither did the stimulus. The ports allow both.
- M17 `cycle_counter wraps at 3: from there it only holds or steps to 0` (support 12460): The counter wraps at cycles_per_step - 1; 3 is the wrap only because 4 was the largest step programmed in the traces. Not expressible either.
- M18 `(run_active && (cycle_counter inside {7'd1, 7'd2, 7'd3})) -> SS_done` (support 28745): In S_RUN the counter and SS_done are held from the end of S_SS (header). A non-zero counter in S_RUN with SS_done low needs S_RUN entered before the ramp finished; the module allows it (the header promises only the hold), the supervisor does not do it, and the one testbench case (E4) entered S_RUN with the counter at 0. Not expressible either.
- M19 `(run_active && !SS_done) -> (cycle_counter == 7'd0)` (support 28): As M18 from the other side: S_RUN with SS_done low was reached only in the testbench (28 clocks, rare list), each time with the counter at 0; an unfinished ramp left mid-window into S_RUN holds a non-zero counter. Not promised; not expressible.
- M20 `(run_active && (cycle_counter inside {7'd1, 7'd2, 7'd3})) |=> SS_done` (support 28719): Next-clock form of M18; the same gap (S_RUN entered mid-window with the ramp unfinished).
- M22 `(!ss_active && !SS_done) |=> (cycle_counter == 7'd0)` (support 67017): !ss_active && !SS_done covers S_RUN with SS_done low, where the counter is held, possibly non-zero (as M18); the rule held only because S_RUN with SS_done low came only at counter 0 in the testbench.
- M23 `(run_active && !SS_done) |=> (cycle_counter == 7'd0)` (support 28): As M22, restricted to S_RUN: a counter held non-zero into S_RUN with the ramp unfinished stays non-zero; never reached.
- M24 `!SS_done holds on the first 2 clocks after every reset release` (support 645): On the first clock after a release SS_done still reads its reset value, but on the second it can already be high: with ss_active high from the release and max_on_limit equal to the floor, the first edge out of reset sees the ceiling at the target and sets SS_done (header: a limit equal to the floor finishes on the first clock of S_SS). The stimulus never held ss_active through a reset release with the limit at the floor.
- M25 `(cycle_counter == 7'd0) holds on the first 2 clocks after every reset release` (support 645): On the second clock after a release the counter can already be 1: ss_active high from the release and a fall of pwm_sync on the first edge. The stimulus never had S_SS and a fall on the first clock out of reset. Not expressible either.

## Already checked

- M1 `max_on_counts >= MIN_ON_CNT` (support 623964): The ceiling starts at the floor (a_reset_floor) and moves only to the floor, by +1 below the limit, or to the limit (a_ceiling_moves_by_known_path), and the limit is never below the floor (a_contract_inputs_legal); a_floor_when_idle pins the floor outside S_SS and S_RUN. By induction the ceiling never drops below MIN_ON_CNT. The candidate names the RTL's MIN_ON_CNT, which is exactly the checker's own MIN_CNT (both MIN_ON_COUNTS[ON_TIME_W-1:0]), so it is said over the checker's names as max_on_counts >= MIN_CNT; the proof needs induction, which the prover does not do for a DUT output.
- M6 `pwm_sync_d == $past(pwm_sync)` (support 623319): The drafted form replaces the DUT's pwm_sync_d with the checker's own pwm_sync_q, so it checks only the checker's helper against its own always_ff (the prover finds it true with no assertion wherever no unsampled reset pulse precedes the edge); it says nothing of the DUT. The DUT's copy matters only through pwm_fall and so through the steps, which the checker measures against its own falls: a DUT that sees a fall the checker does not (or misses one) moves cycle_counter off the checker's falls_in_window, and its next owed step lands off window_done (a_ceiling_moves_by_known_path, a_step_waits_whole_window) or is missed (a_window_steps_ceiling). Not seen: a wrong copy once the ramp has ended, or on the first S_SS clock where the mutation record's accepted survivors 6 and 47 sit. No new property: the drafted one checks nothing of the DUT.
- M7 `pwm_fall == $fell(pwm_sync)` (support 623319): pwm_fall is the documented one-clock pulse at the falling edge of pwm_sync, where the ceiling may change (RTL comment). The checker's own fall is exactly that edge over the ports; the DUT's pulse is seen through the steps it drives, as M6: a step on a clock that is not a fall of pwm_sync completing the checker's window fails a_ceiling_moves_by_known_path or a_step_waits_whole_window, a missed one fails a_window_steps_ceiling, while a step is still owed.
- M14 `max_on_counts changes only within 1 clock of a change of an input` (support 5300): Every change of the ceiling follows an input change by at most one clock: a step needs the checker's window_done, a fall of pwm_sync on the clock before (a_ceiling_moves_by_known_path); a clamp needs the ceiling above the limit in S_SS, which a_ceiling_within_limit allows only after max_on_limit or ss_active changed; the return to the floor needs an idle clock with the ceiling off the floor, which a_floor_when_idle allows only on the first idle clock, where an active input just fell. The prover ran over its node budget in the 7-bit build, so it is not listed as implied. As drafted it is also broken legally on the edge after a reset pulse no edge sampled (the reset lands the ceiling at the floor with no input moving), which the $past(rst_n) guards do not see.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | implies | `run_active -> SS_done` | 438280 | E4 | legal_corner_case | a_hold_in_run | - |
| N2 | implies_and | `(ss_active && (cycle_counter == 7'd3)) -> !SS_done` | 12045 | E1, E2 | legal_corner_case | a_ceiling_moves_by_known_path, a_done_follows_target | - |
| N3 | implies_and | `(!run_active && (cycle_counter == 7'd3)) -> !SS_done` | 12050 | E1, E2, E3 | legal_corner_case | a_floor_when_idle | - |

Anomaly verdicts: legal_corner_case 3, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `run_active -> SS_done` (support 438280, broken 1 time): E4 (testbench_dut_pkg, 62 clocks after a reset): the testbench moves S_SS to S_RUN with the ramp unfinished (ceiling 15, limit 83, SS_done 0). The header promises only that SS_done is held with the ceiling through S_RUN, not that S_RUN is entered with SS_done high (that is the supervisor's ordering); both stay put through the window. The weaker rule that holds is the hold, a_hold_in_run.
- N2 `(ss_active && (cycle_counter == 7'd3)) -> !SS_done` (support 12045, broken 2 times): E1 and E2 (shadow): in S_SS max_on_limit is lowered below the ceiling (23 to 12 with the ceiling at 14; 24 to 12 with it at 19), so the next edge clamps the ceiling to the limit and sets SS_done - the documented clamp that ends the ramp (header: a max_on_limit lowered below the ceiling during S_SS clamps it and ends the ramp) - while the step window, which runs on every switching cycle of S_SS whether or not a step is owed, stands at 3. SS_done beside a counter at its wrap value is legal; the clamp and SS_done are checked by a_ceiling_moves_by_known_path, a_ceiling_within_limit and a_done_follows_target.
- N3 `(!run_active && (cycle_counter == 7'd3)) -> !SS_done` (support 12050, broken 3 times): E1 and E2 as N2, and E3: run_active falls with the counter held at 3 and SS_done high; on that first idle clock both still read their S_RUN values, and the registered clear lands on the next clock (counter 0, SS_done 0). One clock of lag on leaving S_RUN is the RTL's registered clear, checked by a_floor_when_idle.

Agent's note: Nothing new is expressible over the checker's ports: every promised rule left (M3, M8, M10, M11, M15, M16, M21, M26) is about cycle_counter, which the checker cannot see; a dut_ port for it would make them properties, and its range and wrap (M3, M16, M26) are the area of the mutation record's survivors 43 and 52. The stimulus never programmed cycles_per_step above 4 (bits 3 to 6 never moved), so the counter never passed 3 (M2, M9, M17) and the longest step window the default (and the clamp up to 64) allows is untested; the shadow profile could widen its cycles_per_step range. The candidates' MIN_ON_CNT (M1) is the checker's MIN_CNT under another name. The drafted pwm_sync_d rule (M6) only re-checks the checker's own pwm_sync_q.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
