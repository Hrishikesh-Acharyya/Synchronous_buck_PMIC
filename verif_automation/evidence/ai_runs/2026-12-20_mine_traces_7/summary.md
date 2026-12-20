# Trace-mined candidates judged for `timestamp` - 2026-12-20 - commit b7a9621

Scratch run: `2026-12-20_231408_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `prescalar <= 4` | 112024 | already_checked | a_prescalar_in_range | - |
| M2 | next | `(prescalar == 3'd0) |=> (prescalar == 3'd1)` | 22413 | already_checked | a_prescalar_advances_by_one | - |
| M3 | next | `(prescalar == 3'd1) |=> (prescalar == 3'd2)` | 22409 | already_checked | a_prescalar_advances_by_one | - |
| M4 | next | `(prescalar == 3'd2) |=> (prescalar == 3'd3)` | 22394 | already_checked | a_prescalar_advances_by_one | - |
| M5 | next | `(prescalar == 3'd3) |=> (prescalar == 3'd4)` | 22379 | already_checked | a_prescalar_advances_by_one | - |
| M6 | next | `(prescalar == 3'd4) |=> (prescalar == 3'd0)` | 22365 | already_checked | a_prescalar_wraps_to_zero | - |
| M7 | changes_only_when | `timestamp_ms changes only on the clock after (prescalar == 3'd4)` | 22365 | already_checked | a_timestamp_stable_otherwise | - |
| M8 | changes_with | `timestamp_ms changes only on a clock where (prescalar == 3'd0)` | 22365 | already_checked | a_timestamp_stable_otherwise, a_prescalar_wraps_to_zero | - |
| M9 | counter_step | `timestamp_ms steps only by hold, +1` | 22365 | already_checked | a_timestamp_stable_otherwise, a_timestamp_increments_on_wrap, a_timestamp_counts_elapsed_ticks | - |
| M10 | counter_step | `prescalar steps only by +1, clear to 0` | 89595 | already_checked | a_prescalar_advances_by_one, a_prescalar_wraps_to_zero | - |

Verdicts: intended 0, already_checked 10, coincidence 0, looks_wrong 0

## Already checked

- M1 `prescalar <= 4` (support 112024): Group 2 bounds the prescaler by PRESCALE_MAX, PRESCALE_VAL - 1; both builds used PRESCALE_VAL 5, so the mined 4 is that bound in numbers.
- M2 `(prescalar == 3'd0) |=> (prescalar == 3'd1)` (support 22413): Group 3: below PRESCALE_MAX the prescaler advances by exactly one on the next clock; this is its case 0 -> 1 for PRESCALE_VAL 5.
- M3 `(prescalar == 3'd1) |=> (prescalar == 3'd2)` (support 22409): Group 3's case 1 -> 2.
- M4 `(prescalar == 3'd2) |=> (prescalar == 3'd3)` (support 22394): Group 3's case 2 -> 3.
- M5 `(prescalar == 3'd3) |=> (prescalar == 3'd4)` (support 22379): Group 3's case 3 -> 4.
- M6 `(prescalar == 3'd4) |=> (prescalar == 3'd0)` (support 22365): Group 4: at PRESCALE_MAX (4 for PRESCALE_VAL 5) the prescaler returns to zero on the next clock.
- M7 `timestamp_ms changes only on the clock after (prescalar == 3'd4)` (support 22365): Group 6: timestamp_ms is stable on the clock after every clock where the prescaler is not at PRESCALE_MAX.
- M8 `timestamp_ms changes only on a clock where (prescalar == 3'd0)` (support 22365): A change of timestamp_ms needs the prescaler at PRESCALE_MAX on the clock before (group 6), and the prescaler is then 0 on the clock of the change (group 4).
- M9 `timestamp_ms steps only by hold, +1` (support 22365): timestamp_ms holds on every non-wrap clock (group 6) and steps by exactly +1, modulo 2**TIMESTAMP_W, on a wrap (group 5); group 7 also pins its value to the elapsed ticks.
- M10 `prescalar steps only by +1, clear to 0` (support 89595): Groups 3 and 4: +1 below PRESCALE_MAX, 0 after it; no hold is possible.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: Every candidate restates groups 2 to 7, which already pin both counters exactly; no property is added. The module has no inputs but clock and reset, so the traces leave nothing unreached beyond the parameters: both builds use PRESCALE_VAL 5, so the prescaler rules come out as numbers and were judged against the PRESCALE_MAX forms already checked; the 4-bit timestamp wrap (15 -> 0) is seen only in the testbench (once) and the 6-bit wrap only in the shadow traces. No anomaly was found.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
