# Trace-mined candidates judged for `timestamp` - 2026-12-21 - commit 97b9977

Scratch run: `2026-12-21_154458_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | counter_step | `prescalar steps only by +1, clear to 0` | 89595 | already_checked | a_prescalar_advances_by_one, a_prescalar_wraps_to_zero, a_prescalar_in_range | - |

Verdicts: intended 0, already_checked 1, coincidence 0, looks_wrong 0

## Already checked

- M1 `prescalar steps only by +1, clear to 0` (support 89595): Below the wrap point the prescaler advances by exactly one (a_prescalar_advances_by_one), at PRESCALE_MAX it returns to 0 on the next clock (a_prescalar_wraps_to_zero), and it never exceeds PRESCALE_MAX (a_prescalar_in_range), so its only steps are +1 and the clear to 0 - the division by PRESCALE_VAL the header promises. A step of any other kind fails one of them on the clock it happens. The rule is listed rather than proven implied only because the proof lets a reset pulse fall between two edges, where the asynchronous reset legally lands 0 - the rule's own clear case.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: The module has no inputs but the clock and the reset, and only one candidate survived the pruning: every other mined rule (the range, the prescaler's per-value steps and wrap, timestamp_ms's stability, steps and increment on a wrap) was proved implied by groups 2 to 7 and listed apart. No anomaly was found and no property is needed. Both builds use PRESCALE_VAL 5, so a division ratio other than 5 is never traced (the prescaler rules come out as numbers 0 to 4, not in terms of PRESCALE_MAX), and the TIMESTAMP_W wrap is reached once in the testbench (4 bits, 15 -> 0) and only in the shadow traces at 6 bits (63 -> 0), as quality.md lists. One checker observation, not from a candidate: groups 3 to 6 guard their next-clock claims with $past(rst_n), not with an asynchronously cleared out-of-reset helper as most checkers here do, so a reset pulse that falls between two edges would leave them armed on the edge after it while the asynchronous reset has cleared both counters; the traces hold no such pulse (quality.md lists none), so nothing here exercises it.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
