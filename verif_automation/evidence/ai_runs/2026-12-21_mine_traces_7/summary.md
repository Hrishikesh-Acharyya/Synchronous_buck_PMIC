# Trace-mined candidates judged for `soft_start` - 2026-12-21 - commit 784694e

Scratch run: `2026-12-21_154412_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `max_on_counts >= MIN_ON_CNT` | 623230 | already_checked | a_reset_floor, a_ceiling_moves_by_known_path, a_contract_inputs_legal | - |
| M2 | range | `cycle_counter <= 3` | 623230 | coincidence | - | - |
| M3 | neq | `cycles_per_step != cycle_counter` | 623230 | intended | - | needs a dut_ port: cycle_counter |
| M4 | neq | `max_on_limit != cycle_counter` | 623230 | coincidence | - | - |
| M5 | le | `cycle_counter <= max_on_counts` | 623230 | coincidence | - | - |
| M6 | past | `pwm_sync_d == $past(pwm_sync)` | 622595 | intended | - | needs a dut_ port: pwm_sync_d |
| M7 | past | `pwm_fall == $fell(pwm_sync)` | 622595 | intended | - | needs a dut_ port: pwm_fall |
| M8 | implies | `run_active -> SS_done` | 438242 | coincidence | - | - |
| M9 | implies | `(cycles_per_step == MIN_ON_COUNTS) -> !SS_done` | 35 | coincidence | - | - |
| M10 | implies | `(cycles_per_step == 7'd1) -> (cycle_counter == 7'd0)` | 157136 | intended | - | needs a dut_ port: cycle_counter |
| M11 | implies | `(cycle_counter == MIN_ON_COUNTS) -> (cycles_per_step == 7'd3)` | 20 | coincidence | - | - |
| M12 | implies | `(cycle_counter == MIN_ON_COUNTS) -> !SS_done` | 20 | coincidence | - | - |
| M13 | implies | `(cycle_counter == 7'd3) -> (cycles_per_step == 7'd4)` | 13639 | coincidence | - | - |
| M14 | next | `run_active |=> SS_done` | 437792 | coincidence | - | - |
| M15 | next | `(cycles_per_step == MIN_ON_COUNTS) |=> !SS_done` | 34 | coincidence | - | - |
| M16 | next | `(cycles_per_step == 7'd1) |=> (cycle_counter == 7'd0)` | 156986 | intended | - | needs a dut_ port: cycle_counter |
| M17 | bounded_response | `(cycles_per_step == MIN_ON_COUNTS) |-> ##[1:6] (cycle_counter == 7'd1)` | 24 | coincidence | - | - |
| M18 | holds_until | `SS_done, once true, ends only on the clock after !ss_active` | 439719 | already_checked | a_done_falls_on_exit | - |
| M19 | holds_until | `!SS_done, once true, ends only on the clock after ss_active` | 183511 | already_checked | a_done_rises_at_target | - |
| M20 | changes_only_when | `max_on_counts changes only on the clock after !run_active` | 5186 | already_checked | a_hold_in_run | - |
| M21 | changes_only_when | `SS_done changes only on the clock after !run_active` | 1179 | already_checked | a_hold_in_run | - |
| M22 | changes_only_when | `cycle_counter changes only on the clock after !run_active` | 10566 | intended | - | needs a dut_ port: cycle_counter |
| M23 | changes_with | `max_on_counts changes only on a clock where !run_active` | 5186 | coincidence | - | - |
| M24 | changes_with | `SS_done changes only on a clock where !run_active` | 1179 | coincidence | - | - |
| M25 | changes_need_input | `max_on_counts changes only within 1 clock of a change of an input` | 5186 | already_checked | a_ceiling_moves_by_known_path, a_floor_when_idle, a_ceiling_within_limit | - |
| M26 | changes_need_input | `SS_done changes only within 1 clock of a change of an input` | 1179 | already_checked | a_done_rises_at_target, a_done_follows_target, a_done_with_last_step, a_done_falls_on_exit, a_floor_when_idle | - |
| M27 | changes_need_input | `cycle_counter changes only within 1 clock of a change of an input` | 10566 | intended | - | needs a dut_ port: cycle_counter |
| M28 | counter_step | `cycle_counter steps only by hold, +1, clear to 0` | 7105 | intended | - | needs a dut_ port: cycle_counter |
| M29 | counter_bound | `cycle_counter wraps at 3: from there it only holds or steps to 0` | 12446 | coincidence | - | - |
| M30 | next_and | `(!ss_active && !run_active) |=> !SS_done` | 67252 | already_checked | a_floor_when_idle | - |
| M31 | next_and | `(!ss_active && !run_active) |=> (cycle_counter == 7'd0)` | 67252 | intended | - | needs a dut_ port: cycle_counter |
| M32 | next_and | `(!ss_active && !SS_done) |=> (cycle_counter == 7'd0)` | 66888 | coincidence | - | - |
| M33 | after_reset | `!SS_done holds on the first 2 clocks after every reset release` | 635 | coincidence | - | - |
| M34 | after_reset | `(cycle_counter == 7'd0) holds on the first 2 clocks after every reset release` | 635 | coincidence | - | - |
| M35 | cond_step | `(!run_active && pwm_fall) |=> cycle_counter == $past(cycle_counter) + 1 or 0` | 18664 | intended | - | needs a dut_ port: cycle_counter |

Verdicts: intended 10, already_checked 8, coincidence 17, looks_wrong 0

## Intended

- M3 `cycles_per_step != cycle_counter` (support 623230): cycle_counter counts the falls of the present step window and wraps at cycles_per_step - 1, so under the input contract (cycles_per_step at least 1 and changed only in S_OFF, where the counter is cleared) it is always below cycles_per_step, so it never equals cycles_per_step; this rule is the weak form of cycle_counter < cycles_per_step, promised for every parameter value by the wrap compare and the S_OFF-only change of cycles_per_step. cycle_counter has no checker port, and the checker deliberately keeps its own falls_in_window instead (header), so it needs a dut_ port; no property.
- M6 `pwm_sync_d == $past(pwm_sync)` (support 622595): pwm_sync_d is the RTL's one-clock delay of pwm_sync (comment: used to detect the cycle boundary). No checker port; restated it is $past(pwm_sync) == $past(pwm_sync), which says nothing. Its only effect is pwm_fall (M7); no property.
- M7 `pwm_fall == $fell(pwm_sync)` (support 622595): pwm_fall is promised to be the one-clock pulse at the falling edge of pwm_sync, the end of a switching cycle. No checker port; restated over the ports it is the checker's own fall (pwm_sync_q && !pwm_sync), so it cannot be written without a dut_ port. Its effect - the ceiling steps only on a completed window of falls - is held by groups 5, 6 and 11.
- M10 `(cycles_per_step == 7'd1) -> (cycle_counter == 7'd0)` (support 157136): cycle_counter counts the falls of the present step window and wraps at cycles_per_step - 1, so under the input contract (cycles_per_step at least 1 and changed only in S_OFF, where the counter is cleared) it is always below cycles_per_step; with cycles_per_step at 1 every fall wraps it at once, so it is always 0 - the weak form of the same promise. Not expressible (no cycle_counter port); needs a dut_ port.
- M16 `(cycles_per_step == 7'd1) |=> (cycle_counter == 7'd0)` (support 156986): Next-clock form of M10: with cycles_per_step at 1 the counter is 0 on the next clock too (wrap on every fall; held in S_RUN; cleared outside; cycles_per_step changes only in S_OFF). Weak form of cycle_counter < cycles_per_step; needs a dut_ port.
- M22 `cycle_counter changes only on the clock after !run_active` (support 10566): The RTL holds the whole ramp in S_RUN (comment: hold, ceiling and SS_done keep their values for all of S_RUN), the counter included, so it changes only after a clock with run_active low. No checker port; needs a dut_ port. The ceiling and SS_done forms are M20 and M21.
- M27 `cycle_counter changes only within 1 clock of a change of an input` (support 10566): cycle_counter is promised to move only on a pwm_fall in S_SS or on leaving S_SS / S_RUN, so each change follows an input change by one clock. No checker port (the checker keeps its own falls_in_window); needs a dut_ port.
- M28 `cycle_counter steps only by hold, +1, clear to 0` (support 7105): cycle_counter counts switching cycles at the present ceiling: +1 on a pwm_fall in S_SS, back to 0 at the end of a step window or outside S_SS / S_RUN, held otherwise - the RTL's ramp block for every parameter value. No checker port; needs a dut_ port.
- M31 `(!ss_active && !run_active) |=> (cycle_counter == 7'd0)` (support 67252): The RTL clears the counter outside S_SS and S_RUN, so a hiccup retry starts a whole first window (header: S_SS is entered only from S_OFF or S_HICCUP, where the step count is cleared). No checker port; needs a dut_ port.
- M35 `(!run_active && pwm_fall) |=> cycle_counter == $past(cycle_counter) + 1 or 0` (support 18664): The counting rule: on a fall outside S_RUN the counter steps by one in S_SS (wrapping to 0 at cycles_per_step - 1) and is 0 when idle - the RTL's step window. pwm_fall restates as $fell(pwm_sync), but cycle_counter has no checker port; needs a dut_ port.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M2 `cycle_counter <= 3` (support 623230): cycle_counter counts the falls of the present step window and wraps at cycles_per_step - 1, so under the input contract (cycles_per_step at least 1 and changed only in S_OFF, where the counter is cleared) it is always below cycles_per_step. The bound 3 is only the largest cycles_per_step (4) the shadow stimulus drew; cycles_per_step is a 7-bit register and up to 127 is legal, which takes the counter to 126. Not expressible either (no cycle_counter port).
- M4 `max_on_limit != cycle_counter` (support 623230): The limit is at least the floor (2 in the testbench build, 12 in the shadow build) and the counter at most 3 here, so they never met by their ranges. A small floor with a large cycles_per_step (legal) puts the counter on the limit's value; nothing relates the two.
- M5 `cycle_counter <= max_on_counts` (support 623230): As M4: the counter stays below cycles_per_step and the ceiling at or above the floor, and the stimulus's cycles_per_step of at most 4 sits below every ceiling. cycles_per_step above the floor (legal, up to 127) breaks it; no relation is promised.
- M8 `run_active -> SS_done` (support 438242): The stimulus follows the supervisor's moves: S_RUN is entered only from S_SS, on the clock after SS_done rises, and S_SS only from S_OFF or S_HICCUP. soft_start's ports allow other orders (its input contract only makes the two states exclusive), and the RTL simply holds whatever the ramp left on entering S_RUN, so this is a cross-module ordering, not a promise of soft_start. Entering S_RUN with the ramp unfinished (legal at the ports) holds SS_done low through S_RUN and breaks it.
- M9 `(cycles_per_step == MIN_ON_COUNTS) -> !SS_done` (support 35): Support 35, all in the testbench, where cycles_per_step happened to equal MIN_ON_COUNTS (2) only while a ramp was unfinished. Nothing links the step period to SS_done; a ramp at cycles_per_step 2 legally completes, and the shadow build's MIN_ON_COUNTS 12 is outside its cycles_per_step range.
- M11 `(cycle_counter == MIN_ON_COUNTS) -> (cycles_per_step == 7'd3)` (support 20): Support 20, testbench only: the counter reached 2 (MIN_ON_COUNTS of that build) only in a window of 3. A counter at 2 is legal under any cycles_per_step of 3 or more; the MIN_ON_COUNTS spelling is a numeric accident.
- M12 `(cycle_counter == MIN_ON_COUNTS) -> !SS_done` (support 20): Support 20, testbench only, as M11: nothing ties a window position to SS_done; the window keeps running after SS_done (RTL: the step window runs on every switching cycle of S_SS).
- M13 `(cycle_counter == 7'd3) -> (cycles_per_step == 7'd4)` (support 13639): cycle_counter counts the falls of the present step window and wraps at cycles_per_step - 1, so under the input contract (cycles_per_step at least 1 and changed only in S_OFF, where the counter is cleared) it is always below cycles_per_step; a counter at 3 is legal under any cycles_per_step of 4 or more, and 4 was only the stimulus's largest draw.
- M14 `run_active |=> SS_done` (support 437792): Next-clock form of M8: The stimulus follows the supervisor's moves: S_RUN is entered only from S_SS, on the clock after SS_done rises, and S_SS only from S_OFF or S_HICCUP. soft_start's ports allow other orders (its input contract only makes the two states exclusive), and the RTL simply holds whatever the ramp left on entering S_RUN, so this is a cross-module ordering, not a promise of soft_start.
- M15 `(cycles_per_step == MIN_ON_COUNTS) |=> !SS_done` (support 34): Next-clock form of M9: 34 testbench clocks; a completed ramp at cycles_per_step 2 breaks it.
- M17 `(cycles_per_step == MIN_ON_COUNTS) |-> ##[1:6] (cycle_counter == 7'd1)` (support 24): 24 testbench clocks: the wait from cycles_per_step equal to MIN_ON_COUNTS to the counter at 1 is the testbench's PWM pace (a fall within 6 clocks); a slower PWM or an idle stretch breaks it, and the MIN_ON_COUNTS spelling is a numeric accident.
- M23 `max_on_counts changes only on a clock where !run_active` (support 5186): The ceiling changes on the edge after an S_SS edge (a step or a clamp) or after an inactive one (the floor). run_active can be high on that clock only if the FSM entered S_RUN on that very edge - from S_SS with a step or clamp landing, or from idle. The stimulus follows the supervisor's moves: S_RUN is entered only from S_SS, on the clock after SS_done rises, and S_SS only from S_OFF or S_HICCUP. soft_start's ports allow other orders (its input contract only makes the two states exclusive), and the RTL simply holds whatever the ramp left on entering S_RUN, so this is a cross-module ordering, not a promise of soft_start; the module itself would just hold the new ceiling through S_RUN.
- M24 `SS_done changes only on a clock where !run_active` (support 1179): As M23 for SS_done: it rises on the edge after an S_SS edge and falls after an inactive one, so a change on an S_RUN clock needs S_RUN entered on the edge SS_done lands or straight from idle. The stimulus follows the supervisor's moves: S_RUN is entered only from S_SS, on the clock after SS_done rises, and S_SS only from S_OFF or S_HICCUP. soft_start's ports allow other orders (its input contract only makes the two states exclusive), and the RTL simply holds whatever the ramp left on entering S_RUN, so this is a cross-module ordering, not a promise of soft_start.
- M29 `cycle_counter wraps at 3: from there it only holds or steps to 0` (support 12446): The counter wraps at cycles_per_step - 1, not at 3: 3 is only the stimulus's largest cycles_per_step (4) less one, and the testbench never reached it. The promised form is in terms of cycles_per_step, over a signal the checker has no port for.
- M32 `(!ss_active && !SS_done) |=> (cycle_counter == 7'd0)` (support 66888): !ss_active with SS_done low is idle (cleared) - or S_RUN entered before the ramp finished, where the RTL holds the counter at whatever it was. The stimulus follows the supervisor's moves: S_RUN is entered only from S_SS, on the clock after SS_done rises, and S_SS only from S_OFF or S_HICCUP. soft_start's ports allow other orders (its input contract only makes the two states exclusive), and the RTL simply holds whatever the ramp left on entering S_RUN, so this is a cross-module ordering, not a promise of soft_start (M8).
- M33 `!SS_done holds on the first 2 clocks after every reset release` (support 635): SS_done is 0 on the first clock out of reset, but on the second it can be 1: released with ss_active high and max_on_limit at the floor (legal, reg_file's clamp floor), the ramp is done on the first edge (RTL: a ramp with nothing to climb finishes on the first clock of S_SS). The stimulus always releases reset into S_OFF, as the supervisor does.
- M34 `(cycle_counter == 7'd0) holds on the first 2 clocks after every reset release` (support 635): As M33 for the counter: released into S_SS with a fall on the first clock, the counter is 1 on the second. Never released into S_SS; not expressible either.

## Already checked

- M1 `max_on_counts >= MIN_ON_CNT` (support 623230): The ceiling sits at the floor under reset (a_reset_floor) and moves only to the floor, by +1 below the limit, or to the limit when clamped (a_ceiling_moves_by_known_path), and the limit is at least the floor by reg_file's clamp (a_contract_inputs_legal). A ceiling below the floor fails one of them on the first edge it appears; the one edge group 5 leaves disarmed, the first after a reset pulse between edges, is the asynchronous reset's, which lands the floor.
- M18 `SS_done, once true, ends only on the clock after !ss_active` (support 439719): SS_done falls only on the edge after both states are inactive (a_done_falls_on_exit), so with ss_active high it stays high on the next edge. The drafted $past(rst_n) guard would also fail on the edge after a reset pulse between edges, where the asynchronous reset legally clears it; the checker's out_of_reset excuses that edge.
- M19 `!SS_done, once true, ends only on the clock after ss_active` (support 183511): SS_done rises only on the edge after an S_SS edge (a_done_rises_at_target, $past(ss_active)), so with ss_active low it stays low on the next edge.
- M20 `max_on_counts changes only on the clock after !run_active` (support 5186): The header's hold through S_RUN: a_hold_in_run keeps the ceiling stable on the edge after every S_RUN edge. Guard as M18.
- M21 `SS_done changes only on the clock after !run_active` (support 1179): As M20 for SS_done: a_hold_in_run.
- M25 `max_on_counts changes only within 1 clock of a change of an input` (support 5186): The ceiling changes only after a completed window (a fall, so pwm_sync changed the clock before), after an inactive edge that follows an active one (a_floor_when_idle keeps it at the floor on every later inactive edge, so the change follows the state change at once), or by a clamp, which a_ceiling_within_limit allows only after max_on_limit dropped or ss_active rose on the clock before. Any change with no input change within one clock fails one of them.
- M26 `SS_done changes only within 1 clock of a change of an input` (support 1179): SS_done rises only with the ceiling at the limit after an S_SS edge (a_done_rises_at_target), and must rise on the edge after the ceiling is at or above the limit in S_SS (a_done_follows_target) and on the edge of the last step (a_done_with_last_step), so a rise cannot lag the change that brought the ceiling there; it falls only after an inactive edge (a_done_falls_on_exit) and a_floor_when_idle forces it low after the first. So every change follows an input change within one clock.
- M30 `(!ss_active && !run_active) |=> !SS_done` (support 67252): Back to the floor outside S_SS and S_RUN: a_floor_when_idle has SS_done low on the edge after every inactive edge.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | implies_and | `(ss_active && (cycle_counter == 7'd3)) -> !SS_done` | 12045 | E1, E2 | legal_corner_case | a_ceiling_within_limit, a_ceiling_moves_by_known_path, a_done_follows_target | - |
| N2 | implies_and | `(!run_active && (cycle_counter == 7'd3)) -> !SS_done` | 12050 | E1, E2, E3 | legal_corner_case | a_floor_when_idle, a_ceiling_within_limit, a_done_follows_target | - |

Anomaly verdicts: legal_corner_case 2, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `(ss_active && (cycle_counter == 7'd3)) -> !SS_done` (support 12045, broken 2 times): E1 (shadow_r4 clock 31297): the host lowers max_on_limit 23 -> 12 on clock -1 under a ceiling of 14 in S_SS; on clock 0 the ceiling is clamped to 12 and SS_done rises - the header's documented case (a max_on_limit lowered below the ceiling during S_SS clamps it and ends the ramp). cycle_counter was at 3 of a 4-cycle window only because the window runs on independently of the ramp's end. E2 (shadow_r7 clock 50360): the same, 24 -> 12 under a ceiling of 19, with the counter at 3 after a fall on clock -2. In both the stimulus then moves to S_RUN. The module promises the clamp and the done, and those are checked: a_ceiling_within_limit, a_ceiling_moves_by_known_path and a_done_follows_target. Nothing links the window position to SS_done.
- N2 `(!run_active && (cycle_counter == 7'd3)) -> !SS_done` (support 12050, broken 3 times): E1 and E2 as for N1 (the clamp ends the ramp mid-window; run_active is low there because the FSM is still in S_SS). E3 (shadow_r7 clock 51248): S_RUN is left for idle on clock 0, so run_active is low while SS_done and the counter still hold their S_RUN values (SS_done 1, counter 3); the registered clear lands on clock 1, counter 0 and SS_done 0, ceiling at the floor. That one-clock lag is the RTL's registered reset to the floor, checked by a_floor_when_idle on the next edge.

Agent's note: No new property: the ceiling and SS_done are already pinned by groups 1 to 11 (every way the ceiling can move, the limit bound, the hold through S_RUN, and when SS_done may rise and fall), and the promised rules left are over internal signals with no dut_ port - pwm_sync_d, pwm_fall, and above all cycle_counter (M3, M10, M16, M22, M27, M28, M31, M35), which the checker deliberately does not read (it keeps its own falls_in_window). The stimulus now follows the supervisor's moves and the S_OFF-only cycles_per_step, so the earlier out-of-contract counts above cycles_per_step are gone; the coincidences that remain are that ordering (S_RUN entered only after SS_done, reset released into S_OFF: M8, M14, M23, M24, M32, M33, M34) and the small cycles_per_step range of 1 to 4 (M2, M4, M5, M13, M29), which never exercises a long step window. Gaps from quality.md: the capture stopped at the 600000-clock cap, not at saturation (round 7 still added a new ceiling step), so not every clamp from one ceiling to a lower limit was reached; the two builds split the range - the testbench saw only ceilings 2 to 7 on a 3-bit bus, the shadow only 12 to 24 - and ss_active never rose with the ceiling off the floor (every S_SS entry is from a cleared state, as promised). The testbench trace is short (734 counted clocks). The miner spelled small constants as MIN_ON_COUNTS where the testbench build's value happened to match (M9, M11, M15, M17).

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
