# Trace-mined candidates judged for `fault_arbiter` - 2026-12-20 - commit c2db321

Scratch run: `2026-12-20_230954_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `fault_count_run_out <= WINDOW_RUN` | 248000 | already_checked | a_run_count_bounded | - |
| M2 | range | `fault_count_ss_out <= WINDOW_SS` | 248000 | already_checked | a_ss_count_bounded | - |
| M3 | le | `fault_count_run_out <= fault_shifter_RUN` | 248000 | intended | - | needs a dut_ port: fault_shifter_RUN |
| M4 | le | `fault_count_ss_out <= fault_shifter_SS` | 248000 | intended | - | needs a dut_ port: fault_shifter_SS |
| M5 | past | `pwm_sync_d == $past(pwm_sync)` | 247927 | intended | - | needs a dut_ port: pwm_sync_d |
| M6 | past | `pwm_rise == $rose(pwm_sync)` | 247927 | intended | - | needs a dut_ port: pwm_rise |
| M7 | implies | `window_trip -> run_active` | 53589 | already_checked | a_trip_run_confined | - |
| M8 | implies | `window_trip_SS -> ss_active` | 18258 | already_checked | a_trip_ss_confined | - |
| M9 | eventually | `(fault_count_ss_out >= WINDOW_SS - 1) is followed by window_trip_SS within the run (longest wait 7030)` | 2685 | coincidence | - | - |
| M10 | eventually | `(fault_count_ss_out >= WINDOW_SS - 2) is followed by window_trip_SS within the run (longest wait 7045)` | 5111 | coincidence | - | - |
| M11 | changes_only_when | `fault_count_ss_out changes only on the clock after !run_active` | 1568 | already_checked | a_ss_count_holds, a_active_signals_mutually_exclusive | - |
| M12 | changes_only_when | `fault_shifter_SS changes only on the clock after !run_active` | 2526 | intended | - | needs a dut_ port: fault_shifter_SS |
| M13 | changes_with | `fault_count_ss_out changes only on a clock where !window_trip` | 1568 | coincidence | - | - |
| M14 | changes_need_input | `window_trip changes only within 1 clock of a change of an input` | 680 | already_checked | a_window_trip_decode, a_run_count_holds, a_inactive_clears | - |
| M15 | changes_need_input | `window_trip_SS changes only within 1 clock of a change of an input` | 242 | already_checked | a_window_trip_ss_decode, a_ss_count_holds, a_inactive_clears | - |
| M16 | changes_need_input | `fault_count_run_out changes only within 1 clock of a change of an input` | 3883 | already_checked | a_run_count_holds, a_inactive_clears | - |
| M17 | changes_need_input | `fault_count_ss_out changes only within 1 clock of a change of an input` | 1568 | already_checked | a_ss_count_holds, a_inactive_clears | - |
| M18 | changes_need_input | `fault_shifter_SS changes only within 1 clock of a change of an input` | 2526 | intended | - | needs a dut_ port: cp_sync, fault_shifter_SS |
| M19 | changes_need_input | `fault_shifter_RUN changes only within 1 clock of a change of an input` | 5982 | intended | - | needs a dut_ port: cp_sync, fault_shifter_RUN |
| M20 | changes_need_input | `cp_delay changes only within 5 clocks of a change of an input` | 18981 | coincidence | - | - |
| M21 | pulse_width | `window_trip_SS is high at least 2 clocks at a time` | 125 | coincidence | - | - |
| M22 | min_gap | `window_trip stays low at least 3 clocks between pulses` | 288 | coincidence | - | - |
| M23 | min_gap | `window_trip_SS stays low at least 8 clocks between pulses` | 75 | coincidence | - | - |
| M24 | counter_step | `fault_count_run_out steps only by hold, +1, -1, clear to 0` | 2173 | already_checked | a_run_count_step, a_run_count_holds, a_inactive_clears | - |
| M25 | counter_step | `fault_count_ss_out steps only by hold, +1, -1, clear to 0` | 973 | already_checked | a_ss_count_step, a_ss_count_holds, a_inactive_clears | - |

Verdicts: intended 7, already_checked 11, coincidence 7, looks_wrong 0

## Intended

- M3 `fault_count_run_out <= fault_shifter_RUN` (support 248000): The count is promised to be the number of faulted samples held in fault_shifter_RUN (incremental update: plus the bit entering, minus the bit leaving; both cleared together). A count of ones never exceeds the register read as an unsigned number, so this rule is the weak form of count == $countones(fault_shifter_RUN), for every parameter value. The shifter has no checker port and nothing over the ports stands for it (the checker's own model_run_window is inferred from the count, so a rule over it would compare the count with itself); checking it needs a dut_ port. The count's own behaviour is held by groups 4, 5, 7 and 9 and its value by the testbench model.
- M4 `fault_count_ss_out <= fault_shifter_SS` (support 248000): As M3 for the soft-start window: the weak form of fault_count_ss == $countones(fault_shifter_SS), which the incremental update promises for every parameter value. fault_shifter_SS has no checker port and cannot be restated; it needs a dut_ port. The count side is held by groups 4, 6, 7 and 10.
- M5 `pwm_sync_d == $past(pwm_sync)` (support 247927): pwm_sync_d is the module's one-clock delay of pwm_sync (RTL comment: pwm_sync delayed one clk, used to detect the cycle start). It has no checker port, and restated over the ports it becomes $past(pwm_sync) == $past(pwm_sync), which says nothing. Its only effect is the sample pulse pwm_rise (M6), so no property is given.
- M6 `pwm_rise == $rose(pwm_sync)` (support 247927): pwm_rise is promised to be the one-clock pulse at the rising edge of pwm_sync, the sample event. It has no checker port; restated over the ports it is the checker's own run_sample / ss_sample, so the rule itself cannot be written without a dut_ port. Its observable effects are partly held: a spurious pulse in an active state moves a count with no sample and fails a_run_count_holds or a_ss_count_holds; a missing pulse leaves a count unmoved, which only the testbench model sees. No property is given.
- M12 `fault_shifter_SS changes only on the clock after !run_active` (support 2526): The header promises the soft-start window is not cleared on S_SS to S_RUN and holds through S_RUN for telemetry, so fault_shifter_SS moves only on an S_SS sample or the clear. fault_shifter_SS has no checker port and cannot be restated; its count is held through S_RUN by a_ss_count_holds (M11), but the register itself needs a dut_ port.
- M18 `fault_shifter_SS changes only within 1 clock of a change of an input` (support 2526): fault_shifter_SS is promised to move only on an S_SS sample (a rising pwm_sync) or the clear (both states inactive), so every change follows an input change by one clock. It has no checker port and cannot be restated; needs a dut_ port. The count form is M17.
- M19 `fault_shifter_RUN changes only within 1 clock of a change of an input` (support 5982): As M18 for fault_shifter_RUN: it moves only on an S_RUN sample or the clear. No checker port; needs a dut_ port. The count form is M16.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M9 `(fault_count_ss_out >= WINDOW_SS - 1) is followed by window_trip_SS within the run (longest wait 7030)` (support 2685): Nothing promises that a soft-start count near its window size is ever followed by a soft-start trip. Legal and never produced as a counter-case: the count reaches WINDOW_SS - 1 with trip_ss at WINDOW_SS (a legal threshold), then falls or S_SS ends, and no later soft-start trip comes before the run's next reset or the trace's end. The waits of up to 7030 clocks show the trip that followed belonged to a later soft start, so the pairing is the stimulus's pace. It is also not expressible at that length.
- M10 `(fault_count_ss_out >= WINDOW_SS - 2) is followed by window_trip_SS within the run (longest wait 7045)` (support 5111): As M9, one value lower: no promise links a count of WINDOW_SS - 2 to a later soft-start trip; a threshold above the count and a soft start that ends normally breaks it.
- M13 `fault_count_ss_out changes only on a clock where !window_trip` (support 1568): The module does not promise this. A soft-start count changes on the edge after an S_SS sample; window_trip can be high on that edge only if the FSM moved straight to S_RUN on it (as at events E1, E3 and E4) with a run count already at or above trip_run. The supervisor never does that - it enters S_SS only from idle, which clears the run count - but the module's ports allow a direct S_RUN to S_SS to S_RUN sequence (group 1 only requires the two states exclusive), and the traces never combined it with a non-zero run count and a faulted handover sample. At E3 the shadow stimulus drove trip_run 0 (outside group 1's input contract), window_trip was high with an empty run window on exactly such a handover edge, and the rule held only because the sample entering the soft-start window was 0 and the leaving bit 0, leaving the count unchanged.
- M20 `cp_delay changes only within 5 clocks of a change of an input` (support 18981): cp_delay is a BLANK_CLKS-deep shift register of cp_sync, so after the last change of cp_sync it keeps changing for up to BLANK_CLKS clocks as the old value shifts out. The mined delay of 5 is the testbench build's BLANK_CLKS (the shadow build uses 3); a build with a larger BLANK_CLKS breaks it. The promised form is within BLANK_CLKS clocks, and neither cp_delay nor cp_sync is a checker port.
- M21 `window_trip_SS is high at least 2 clocks at a time` (support 125): No minimum width is promised. window_trip_SS is a same-edge decode of ss_active, the soft-start count and trip_ss (group 3), so a one-clock pulse is legal: trip_ss raised by the host, or ss_active falling (the supervisor leaving S_SS on the trip), one clock after the count reaches trip_ss. The traces never moved those inputs on that exact clock.
- M22 `window_trip stays low at least 3 clocks between pulses` (support 288): No minimum gap is promised. The trip falls and rises with the count and trip_run; a one-clock change of trip_run, run_active toggling, or a pwm_sync faster than the 8-clock shortest period the stimulus used gives a shorter gap. Anomaly N4 already shows a gap of 3 clocks from a trip_run change, so this bound is only the stimulus's pace.
- M23 `window_trip_SS stays low at least 8 clocks between pulses` (support 75): As M22 for window_trip_SS: the gap of at least 8 clocks is the stimulus's shortest pwm_sync period and rare trip_ss and ss_active changes; a trip_ss change or a faster PWM legally gives a shorter one.

## Already checked

- M1 `fault_count_run_out <= WINDOW_RUN` (support 248000): The run count is bounded by WINDOW_RUN in group 4: a window of WINDOW_RUN samples cannot hold more faulted ones.
- M2 `fault_count_ss_out <= WINDOW_SS` (support 248000): The soft-start count is bounded by WINDOW_SS in group 4.
- M7 `window_trip -> run_active` (support 53589): Contrapositive of group 8: window_trip is never high outside S_RUN.
- M8 `window_trip_SS -> ss_active` (support 18258): Contrapositive of group 8: window_trip_SS is never high outside S_SS.
- M11 `fault_count_ss_out changes only on the clock after !run_active` (support 1568): In S_RUN ss_active is low (group 1's mutual exclusion), so there is no S_SS sample and no clear, and group 6's hold property keeps the soft-start count stable on the next edge. The drafted guard is $past(rst_n); the existing one uses out_of_reset, which is the stronger guard.
- M14 `window_trip changes only within 1 clock of a change of an input` (support 680): window_trip is a same-edge function of run_active, the run count and trip_run (group 3); the run count moves only on the edge after an S_RUN sample, which needs a rising pwm_sync on the clock before, or after the clear, which needs run_active to have just fallen (groups 5 and 7, which keep it 0 on every later inactive edge). So a change of window_trip with no input change within one clock fails one of these. cp_sync, the input the checker lacks, cannot move window_trip within one clock at all.
- M15 `window_trip_SS changes only within 1 clock of a change of an input` (support 242): As M14 for window_trip_SS: group 3's decode over ss_active, the soft-start count and trip_ss, and groups 6 and 7 for when the count may move.
- M16 `fault_count_run_out changes only within 1 clock of a change of an input` (support 3883): The run count moves only on the edge after an S_RUN sample (a rising pwm_sync the clock before) or after the clear on the first inactive edge (run_active just fell); groups 5 and 7 fail any other change.
- M17 `fault_count_ss_out changes only within 1 clock of a change of an input` (support 1568): As M16 for the soft-start count: groups 6 and 7.
- M24 `fault_count_run_out steps only by hold, +1, -1, clear to 0` (support 2173): After an S_RUN sample the count steps by at most one (a_run_count_step); with no sample and a state active it holds (a_run_count_holds); after an inactive edge it is 0 (a_inactive_clears). Together they allow only hold, +1, -1 and clear to 0.
- M25 `fault_count_ss_out steps only by hold, +1, -1, clear to 0` (support 973): As M24 for the soft-start count: groups 6 and 7.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | changes_with | `fault_shifter_SS changes only on a clock where !window_trip` | 2526 | E3 | legal_corner_case | - | - |
| N2 | changes_with | `fault_count_ss_out changes only on a clock where !run_active` | 1568 | E1 | legal_corner_case | a_ss_count_holds | - |
| N3 | changes_with | `fault_shifter_SS changes only on a clock where !run_active` | 2526 | E1, E3, E4 | legal_corner_case | - | - |
| N4 | min_gap | `window_trip stays low at least 5 clocks between pulses` | 288 | E2 | legal_corner_case | a_window_trip_decode | - |

Anomaly verdicts: legal_corner_case 4, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `fault_shifter_SS changes only on a clock where !window_trip` (support 2526, broken 1 time): E3 (shadow, clock 10199): ss_active and pwm_rise on clock -1 take an S_SS sample, and the stimulus switches straight to run_active on clock 0, so the soft-start shifter moves (30 -> 60, a 0 entering) on the first S_RUN clock - the handover the header describes, where the last S_SS sample lands as the FSM leaves S_SS. window_trip is high on that clock only because the shadow stimulus drove trip_run 0, below group 1's input contract (trip_run >= 1), so an empty run window meets the threshold. Both are legal or stimulus-made; the rule is too strong. Not expressible (no fault_shifter_SS port); no property.
- N2 `fault_count_ss_out changes only on a clock where !run_active` (support 1568, broken 1 time): E1 (testbench, clock 2020): the last S_SS sample is taken on clock -1 (pwm_rise with ss_active), and the supervisor-like sequence moves to S_RUN on clock 0, so the soft-start count steps 2 -> 3 on the first S_RUN clock. This is exactly the handover the header names (a count that reaches trip_ss on the very edge the FSM left S_SS) and the RTL does it by design: the sample uses the pre-edge state. What the module promises instead - the count moves only on the edge after an S_SS sample or a clear - is group 6's hold property, which this break satisfies.
- N3 `fault_shifter_SS changes only on a clock where !run_active` (support 2526, broken 3 times): E1, E3 and E4: at each break the last S_SS sample (pwm_rise with ss_active on clock -1) shifts fault_shifter_SS on clock 0, the first clock of S_RUN (E1 3 -> 7, E3 30 -> 60, E4 671 -> 319 with WINDOW_SS 10). Same handover as N2; the shifter then holds through S_RUN as promised. Not expressible; no property.
- N4 `window_trip stays low at least 5 clocks between pulses` (support 288, broken 1 time): E2 (shadow, clock 3450): trip_run is raised 1 -> 6 on clock -3 with the run count at 5, so window_trip falls (count below threshold); the S_RUN sample on clock -1 brings the count to 6 on clock 0 and window_trip rises again after a 3-clock gap. Both edges follow group 3's decode exactly: a host change of trip_run legally shortens the gap. No minimum gap is promised.

Agent's note: No candidate needed a new property: every promised rule over the checker's ports is already held by groups 3 to 10, and the rest are about internal registers (pwm_sync_d, pwm_rise, the two shifters, cp_delay) with no dut_ port - the count-equals-popcount relation behind M3 and M4 and the shifters' stability (M12, M18, M19) would need fault_shifter ports. Every anomaly is the S_SS to S_RUN handover, where the last soft-start sample lands on the first S_RUN clock, or a host threshold change. The shadow stimulus is deliberately looser than the input contract: it drives trip_run 0 to 7 and trip_ss 0 to 11 (0, and 7 above WINDOW_RUN 6 / 11 above WINDOW_SS 10, are outside group 1's bounds), and ss_active and run_active independently (sometimes both high, and direct S_RUN to S_SS switches the supervisor never makes); windows read during those clocks (E3) are outside the contract. The traces never reached window_trip_SS one clock wide, or a pwm_sync period below 8 clocks (M21 to M23), and the largest counts and thresholds only in the testbench.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
