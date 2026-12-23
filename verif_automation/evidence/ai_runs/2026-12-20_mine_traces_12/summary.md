# Trace-mined candidates judged for `pwm_stats` - 2026-12-20 - commit b3c4758

Scratch run: `2026-12-20_232349_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | past | `pwm_fall == $fell(pwm_sync)` | 111986 | already_checked | a_duty_count_captures_on_fall, a_duty_count_stable_otherwise, a_duty_count_measured_at_port | - |
| M2 | past | `pwm_rise == $rose(pwm_sync)` | 111986 | already_checked | a_counter_clears_on_rise, a_counter_advances_otherwise, a_prev_period_captures_on_rise, a_prev_period_stable_otherwise, a_prev_period_measured_at_port, a_rise_after_reset_release | - |
| M3 | past | `pwm_sync_d == $past(pwm_sync)` | 111986 | already_checked | a_counter_clears_on_rise, a_duty_count_captures_on_fall, a_prev_period_captures_on_rise, a_rise_after_reset_release | - |
| M4 | changes_only_when | `duty_count changes only on the clock after pwm_fall` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M5 | changes_only_when | `prev_period changes only on the clock after pwm_rise` | 3703 | already_checked | a_prev_period_stable_otherwise | - |
| M6 | changes_with | `duty_count changes only on a clock where !pwm_sync_d` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M7 | changes_with | `prev_period changes only on a clock where pwm_sync_d` | 3703 | already_checked | a_prev_period_stable_otherwise | - |
| M8 | changes_need_input | `duty_count changes only within 1 clock of a change of an input` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M9 | changes_need_input | `prev_period changes only within 1 clock of a change of an input` | 3703 | already_checked | a_prev_period_stable_otherwise | - |
| M10 | counter_step | `period_counter steps only by hold, +1, clear to 0` | 96824 | already_checked | a_counter_clears_on_rise, a_counter_advances_otherwise, a_counter_holds_at_ceiling | - |

Verdicts: intended 0, already_checked 10, coincidence 0, looks_wrong 0

## Already checked

- M1 `pwm_fall == $fell(pwm_sync)` (support 111986): pwm_fall is the falling edge of pwm_sync, by its own line over the delayed copy. Restated over the ports it is $fell(pwm_sync), the edge the checker times duty_count from with its own detector: duty_count must take the count on the edge after each fall (group 4, and group 9 against the checker's own count) and hold on every other edge (group 4), so a pulse that fired without a fall, or missed one, moves duty_count where the checker forbids it or leaves it where the checker expects a capture.
- M2 `pwm_rise == $rose(pwm_sync)` (support 111986): pwm_rise is the rising edge of pwm_sync. Its effects - the counter cleared, prev_period captured - are checked against $rose(pwm_sync) and the checker's own rise on every edge (groups 2, 3 and 8), with the release-with-pwm_sync-high case in group 7.
- M3 `pwm_sync_d == $past(pwm_sync)` (support 111986): pwm_sync_d is the one-clock copy of pwm_sync that both edge detectors read; over the ports the rule reads $past(pwm_sync) == $past(pwm_sync). A copy that lagged or froze would put rises and falls on the wrong edges, which groups 2 to 4 and 8 to 9 check against the checker's own detectors, and its reset value is group 7's subject.
- M4 `duty_count changes only on the clock after pwm_fall` (support 4137): duty_count holds on every edge that is not a fall of pwm_sync: group 4's hold property.
- M5 `prev_period changes only on the clock after pwm_rise` (support 3703): prev_period holds on every edge that is not a rise of pwm_sync: group 3's hold property.
- M6 `duty_count changes only on a clock where !pwm_sync_d` (support 4137): A change of duty_count needs a fall on the edge before, when pwm_sync was low on that edge; weaker than group 4's hold property, which allows a change only after $fell(pwm_sync).
- M7 `prev_period changes only on a clock where pwm_sync_d` (support 3703): A change of prev_period needs a rise on the edge before, when pwm_sync was high on that edge; weaker than group 3's hold property.
- M8 `duty_count changes only within 1 clock of a change of an input` (support 4137): Weaker than group 4's hold: duty_count changes only after a fall, which is a change of pwm_sync one clock back.
- M9 `prev_period changes only within 1 clock of a change of an input` (support 3703): Weaker than group 3's hold: prev_period changes only after a rise, a change of pwm_sync one clock back.
- M10 `period_counter steps only by hold, +1, clear to 0` (support 96824): Group 2 and group 6 pin every step of period_counter: to 0 on the edge after a rise, +1 on every other edge below all-ones, and held at all-ones - exactly the hold, +1 and clear steps the rule lists.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: Ten candidates, no anomaly, no property added: every candidate is the edge detectors or the hold of one output, all of which the handwritten groups and the contract-extracted model (groups 8 and 9) state exactly. None of the candidates touches the documented choices - the one-count offset on both outputs and the window, rise to fall, in which they are a matched pair - and no rule mined contradicts either. The traces saturated after three shadow rounds; the shadow build (CNT_W 5) reaches the counter's saturation often, and the testbench build (CNT_W 6) reaches 63 once, so the top bit of each output rises only there and never falls out of reset in any trace - a release of a saturated reading by a later period, in the six-bit build, is not exercised by the testbench.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
