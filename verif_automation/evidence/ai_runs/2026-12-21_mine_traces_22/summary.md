# Trace-mined candidates judged for `timestamp` - 2026-12-21 - commit cc25acf

Scratch run: `2026-12-21_200056_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | counter_step | `prescalar steps only by +1, clear to 0` | 89595 | already_checked | a_prescalar_advances_by_one, a_prescalar_wraps_to_zero, a_prescalar_in_range, a_timestamp_counts_elapsed_ticks | - |

Verdicts: intended 0, already_checked 1, coincidence 0, looks_wrong 0

## Already checked

- M1 `prescalar steps only by +1, clear to 0` (support 89595): From the second edge out of reset on, a_prescalar_advances_by_one (+1 below PRESCALE_MAX) and a_prescalar_wraps_to_zero (0 from PRESCALE_MAX) give exactly the two steps the rule allows. The rule also reaches the first edge out of reset, which those two skip (their antecedent carries its own $past(rst_n), one clock further back than the |=> needs), so the prover found it not implied. There the prescaler starts from its reset value 0 (a_counters_zero_in_reset on the clock before): a first step to 5, 6 or 7 fails a_prescalar_in_range on that clock, and a first step to 2, 3 or 4 (or a hold) moves the DUT's tick off the checker's own clock count, so timestamp_ms leaves model_ms within one tick and a_timestamp_counts_elapsed_ticks fails. So a broken step fails an existing assertion on every edge, though the first one only through the tick it shifts.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: timestamp is fully covered: ten more candidates were proved implied (L1 to L10) and the one left is checked by the model group. The stimulus has no input but the reset; the testbench trace is only 156 clocks with TIMESTAMP_W 4, and the shadow build reaches the 6-bit wrap (63 to 0) many times.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
