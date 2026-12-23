# Trace-mined candidates judged for `pwm_stats` - 2026-12-21 - commit ac82b9a

Scratch run: `2026-12-21_155558_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | past | `pwm_fall == $fell(pwm_sync)` | 111986 | already_checked | a_duty_count_captures_on_fall, a_duty_count_stable_otherwise, a_duty_count_measured_at_port | - |
| M2 | past | `pwm_rise == $rose(pwm_sync)` | 111986 | already_checked | a_counter_clears_on_rise, a_prev_period_captures_on_rise, a_prev_period_stable_otherwise, a_prev_period_measured_at_port | - |
| M3 | past | `pwm_sync_d == $past(pwm_sync)` | 111986 | already_checked | a_duty_count_stable_otherwise, a_prev_period_stable_otherwise, a_rise_after_reset_release | - |
| M4 | changes_with | `duty_count changes only on a clock where !pwm_sync_d` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M5 | changes_with | `prev_period changes only on a clock where pwm_sync_d` | 3703 | already_checked | a_prev_period_stable_otherwise | - |
| M6 | counter_step | `period_counter steps only by hold, +1, clear to 0` | 96824 | already_checked | a_counter_clears_on_rise, a_counter_advances_otherwise, a_counter_holds_at_ceiling | - |
| M7 | change_follows | `duty_count changes only 0 clocks after a change of pwm_fall` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M8 | change_follows | `duty_count changes only 0 clocks after a change of pwm_sync_d` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M9 | change_follows | `prev_period changes only 0 clocks after a change of pwm_sync_d` | 3703 | already_checked | a_prev_period_stable_otherwise | - |
| M10 | change_follows | `prev_period changes only 0 clocks after a change of pwm_rise` | 3703 | already_checked | a_prev_period_stable_otherwise | - |

Verdicts: intended 0, already_checked 10, coincidence 0, looks_wrong 0

## Already checked

- M1 `pwm_fall == $fell(pwm_sync)` (support 111986): pwm_fall has no port; its only effect is the capture of duty_count, including in the saturated branch. The checker detects the same edge as $fell(pwm_sync) on its own and checks that duty_count takes the counter on it (group 4), holds otherwise (group 4), and equals its own port-level count at the fall (group 9), so a spurious, missing or late pwm_fall fails one of them.
- M2 `pwm_rise == $rose(pwm_sync)` (support 111986): pwm_rise has no port; it clears the counter and captures prev_period. Groups 2, 3 and 8 check exactly those effects against the checker's own $rose(pwm_sync), and the hold of prev_period otherwise.
- M3 `pwm_sync_d == $past(pwm_sync)` (support 111986): pwm_sync_d's only effects are pwm_rise and pwm_fall (M1, M2); a copy that differed from $past(pwm_sync) would move an edge and fail the capture and hold groups, and its reset value is checked by gap group 7 (a release with pwm_sync high is a rise). Over the ports the rule reads $past(pwm_sync) == $past(pwm_sync).
- M4 `duty_count changes only on a clock where !pwm_sync_d` (support 4137): duty_count changes only on the clock after a fall (group 4's hold), and on that clock $past(pwm_sync) is the low level just after the fall, so the restated rule follows.
- M5 `prev_period changes only on a clock where pwm_sync_d` (support 3703): prev_period changes only on the clock after a rise (group 3's hold), and on that clock $past(pwm_sync) is the high level just after the rise.
- M6 `period_counter steps only by hold, +1, clear to 0` (support 96824): Group 2 has the counter clear on a rise and advance by one on every other clock below all-ones, and group 6 holds it at all-ones: hold, +1 and clear are the only steps.
- M7 `duty_count changes only 0 clocks after a change of pwm_fall` (support 4137): duty_count changes only on the clock after a fall (group 4). There $fell(pwm_sync) of the clock before was true and is false now (two falls cannot come on consecutive clocks), so it changed.
- M8 `duty_count changes only 0 clocks after a change of pwm_sync_d` (support 4137): As M7 through the restated copy: on the clock after a fall $past(pwm_sync) reads low and read high a clock before.
- M9 `prev_period changes only 0 clocks after a change of pwm_sync_d` (support 3703): prev_period changes only on the clock after a rise (group 3), where $past(pwm_sync) has just gone from low to high.
- M10 `prev_period changes only 0 clocks after a change of pwm_rise` (support 3703): As M9 through $rose: on the clock after a rise $rose(pwm_sync) of the clock before was true and is false now.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: Ten candidates, no anomaly; all already checked. The handwritten groups pin both captures, both holds and every counter step, and the contract groups 8 and 9 measure both outputs at the port, so the edge detectors and the delayed copy (no ports) are covered through their effects; six more were proved implied (likely already checked). The documented one-count offset and the matched-pair window (a rise to the next fall, same_run in the checker) are already the checker's subject (groups 5, 8, 9); no candidate bears on them. Test weaknesses: the testbench never drives a low phase of one clock (the differential's 'duty_count changes only on a clock where !pwm_sync' holds only there - after a one-clock low the next rise is already sampled when duty_count moves), so that case and the rise right after a fall come from the shadow alone; the two builds differ in width (5 bits in the shadow, 6 in the testbench), and each reaches its own all-ones (31, 63) only in its own kind of trace; in the 6-bit build duty_count's and prev_period's top bit never fell, so a saturated reading followed by a normal period was never captured there.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
