# Trace-mined candidates judged for `pwm_stats` - 2026-12-21 - commit 1bd7734

Scratch run: `2026-12-21_201912_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | past | `pwm_fall == $fell(pwm_sync)` | 111986 | already_checked | a_duty_count_captures_on_fall, a_duty_count_stable_otherwise, a_duty_count_measured_at_port | - |
| M2 | past | `pwm_rise == $rose(pwm_sync)` | 111986 | already_checked | a_counter_clears_on_rise, a_prev_period_captures_on_rise, a_prev_period_stable_otherwise, a_rise_after_reset_release, a_prev_period_measured_at_port | - |
| M3 | past | `pwm_sync_d == $past(pwm_sync)` | 111986 | already_checked | a_counter_clears_on_rise, a_duty_count_captures_on_fall, a_rise_after_reset_release | - |
| M4 | changes_with | `duty_count changes only on a clock where !pwm_sync_d` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M5 | changes_with | `prev_period changes only on a clock where pwm_sync_d` | 3703 | already_checked | a_prev_period_stable_otherwise | - |
| M6 | counter_step | `period_counter steps only by hold, +1, clear to 0` | 96824 | already_checked | a_counter_clears_on_rise, a_counter_advances_otherwise, a_counter_holds_at_ceiling | - |
| M7 | change_follows | `duty_count changes only 0 clocks after a change of pwm_fall` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M8 | change_follows | `duty_count changes only 0 clocks after a change of pwm_sync_d` | 4137 | already_checked | a_duty_count_stable_otherwise | - |
| M9 | change_follows | `prev_period changes only 0 clocks after a change of pwm_sync_d` | 3703 | already_checked | a_prev_period_stable_otherwise | - |
| M10 | change_follows | `prev_period changes only 0 clocks after a change of pwm_rise` | 3703 | already_checked | a_prev_period_stable_otherwise | - |

Verdicts: intended 0, already_checked 10, coincidence 0, looks_wrong 0

## Already checked

- M1 `pwm_fall == $fell(pwm_sync)` (support 111986): pwm_fall has no port; restated it is $fell(pwm_sync), and its only effect is the duty_count capture. Group 4 captures on $fell(pwm_sync) and holds otherwise, and group 9 measures the capture against the checker's own model_fall, so a spurious, missing or late pwm_fall moves duty_count where those groups forbid.
- M2 `pwm_rise == $rose(pwm_sync)` (support 111986): pwm_rise has no port; restated it is $rose(pwm_sync), and its effects are the counter clear and the prev_period capture. Groups 2 and 3 tie both to $rose(pwm_sync), group 7 the first rise after a release, group 8 the capture against the checker's own model_rise.
- M3 `pwm_sync_d == $past(pwm_sync)` (support 111986): Drafted over the checker's own pwm_sync_q, which says nothing of the DUT; the DUT's pwm_sync_d is seen only through pwm_rise and pwm_fall, whose effects the capture and clear groups check (M1, M2), and its reset value through group 7.
- M4 `duty_count changes only on a clock where !pwm_sync_d` (support 4137): duty_count changes only on the edge after a fall (group 4), when pwm_sync was low; the checker's pwm_sync_q then holds that low. The rule follows from group 4 and the definition of pwm_sync_q.
- M5 `prev_period changes only on a clock where pwm_sync_d` (support 3703): prev_period changes only on the edge after a rise (group 3), when pwm_sync was high; pwm_sync_q then holds that high.
- M6 `period_counter steps only by hold, +1, clear to 0` (support 96824): Group 2 clears the counter on a rise and advances it by one on every other clock below all-ones, and group 6 holds it at all-ones: together exactly the steps hold (only at the ceiling), +1 and clear to 0.
- M7 `duty_count changes only 0 clocks after a change of pwm_fall` (support 4137): duty_count changes only on the edge after a fall (group 4); pwm_fall restated is high on that fall clock and low on the next, so it changes on the same clock as duty_count.
- M8 `duty_count changes only 0 clocks after a change of pwm_sync_d` (support 4137): As M4: duty_count changes on the clock after a fall, where pwm_sync_q steps from the high before the fall to the low of the fall.
- M9 `prev_period changes only 0 clocks after a change of pwm_sync_d` (support 3703): As M5: prev_period changes on the clock after a rise, where pwm_sync_q steps from low to high.
- M10 `prev_period changes only 0 clocks after a change of pwm_rise` (support 3703): prev_period changes only on the edge after a rise (group 3); pwm_rise restated is high on the rise clock and low on the next, so it changes with prev_period.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: 10 candidates, no anomaly; no new property: every candidate restates the edge detectors or the capture registers that groups 2 to 4 and the contract groups 8 and 9 already check over the ports. Checker note, not from a candidate: this checker has no out-of-reset helper, so its two-edge groups (2, 3, 4, 6, 8, 9) are guarded by $past(rst_n) alone; a reset pulse that starts and ends between two edges would clear the counter and both outputs asynchronously and fire groups 2, 3, 4 and 6 (a stable or a +1 against a zero) on correct hardware. The traces hold no such pulse. Test weaknesses: the testbench and shadow builds use CNT_W 6 and 5, so the saturation at all-ones is reached at 63 and 31 only, and no trace ran at the package width.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
