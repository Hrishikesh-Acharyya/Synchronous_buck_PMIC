# Trace-mined candidates judged for `input_sync` - 2026-12-20 - commit 18f61a9

Scratch run: `2026-12-20_230749_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | past | `sync_out == $past(meta_ff)` | 47175 | already_checked | a_two_clock_latency, a_one_clock_after_release | - |
| M2 | past | `meta_ff == $past(async_in)` | 47175 | already_checked | a_two_clock_latency | - |
| M3 | next | `meta_ff |=> sync_out` | 24357 | already_checked | a_two_clock_latency | - |
| M4 | next | `!meta_ff |=> !sync_out` | 22818 | already_checked | a_two_clock_latency | - |
| M5 | bounded_response | `!async_in |-> ##[1:2] !sync_out` | 22935 | already_checked | a_two_clock_latency | - |
| M6 | holds_until | `sync_out, once true, ends only on the clock after !meta_ff` | 24605 | already_checked | a_two_clock_latency | - |
| M7 | holds_until | `!sync_out, once true, ends only on the clock after meta_ff` | 22818 | already_checked | a_two_clock_latency | - |
| M8 | changes_need_input | `sync_out changes only within 2 clocks of a change of an input` | 4664 | already_checked | a_two_clock_latency, a_one_clock_after_release | - |

Verdicts: intended 0, already_checked 8, coincidence 0, looks_wrong 0

## Already checked

- M1 `sync_out == $past(meta_ff)` (support 47175): meta_ff is the first synchroniser flop, which the checker cannot see. Restated over the ports with M2 (meta_ff is async_in one clock late), the rule is sync_out == $past(async_in, 2) from the second clock after a reset release, which is group 2, and sync_out == RESET_VALUE on the first clock that reads $past(rst_n) high (meta_ff still at its reset value), which is group 3.
- M2 `meta_ff == $past(async_in)` (support 47175): meta_ff is internal and its only effect is sync_out one clock later; group 2 holds sync_out equal to async_in two clocks back once two edges have passed since reset, so a meta_ff that was not async_in one clock late fails group 2 on the next clock. No dut_ port is needed.
- M3 `meta_ff |=> sync_out` (support 24357): Restated by the miner as async_in high two clocks back gives sync_out high, with rst_n high on the clocks between: that is one half of group 2's latency equality (the clocks after reset counter has reached 2 on that edge).
- M4 `!meta_ff |=> !sync_out` (support 22818): The other half of group 2's latency equality: async_in low two clocks back gives sync_out low.
- M5 `!async_in |-> ##[1:2] !sync_out` (support 22935): The synchroniser's latency is exactly two clocks (group 2), so a low async_in shows on sync_out two clocks later; the bounded form adds nothing.
- M6 `sync_out, once true, ends only on the clock after !meta_ff` (support 24605): Restated over the ports it says sync_out stays high while async_in was high two clocks back - group 2's equality.
- M7 `!sync_out, once true, ends only on the clock after meta_ff` (support 22818): Restated over the ports it says sync_out stays low while async_in was low two clocks back - group 2's equality.
- M8 `sync_out changes only within 2 clocks of a change of an input` (support 4664): sync_out is async_in two clocks late (group 2), so a change of sync_out is a change of async_in two clocks earlier; the guard keeps the clocks after a reset release, where group 3 holds sync_out at RESET_VALUE, out of it.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: No property is added: the eight candidates are the two-flop pipeline, which groups 2 and 3 already pin. Trace quality: both the testbench and the shadow harness build the module with RESET_VALUE = 1 only, so the RESET_VALUE = 0 instances (the non-fault inputs in pmic_top) were never traced; the testbench trace is very short (22 counted clocks), so the shadow stimulus carries nearly all the support. One gap seen while judging, not from a candidate: sync_out on the very first edge after a release (the checker's counter still reading 0) is checked by no group - group 1 needs rst_n low on an edge and group 3 looks one edge later - so a reset pulse that falls between two edges is followed by one unchecked edge.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
