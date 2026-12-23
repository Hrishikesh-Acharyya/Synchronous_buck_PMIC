# Trace-mined candidates judged for `input_sync` - 2026-12-21 - commit 9bbbfb3

Scratch run: `2026-12-21_194727_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | past | `sync_out == $past(meta_ff)` | 47194 | already_checked | a_two_clock_latency, a_one_clock_after_release | - |
| M2 | past | `meta_ff == $past(async_in)` | 47194 | already_checked | a_two_clock_latency | - |

Verdicts: intended 0, already_checked 2, coincidence 0, looks_wrong 0

## Already checked

- M1 `sync_out == $past(meta_ff)` (support 47194): meta_ff is the first synchroniser flop, which the checker cannot see; its only effect on a port is sync_out one clock later, so the rule cannot be said alone over the ports. Restated with M2 (meta_ff is async_in one clock late) it is sync_out == $past(async_in, 2), which group 2 states from the second edge counted after a release (L1, proved implied by a_two_clock_latency on every edge but the one after an unsampled reset pulse, where the RTL clears both flops and the mined copy relation itself does not hold). On the edge between, meta_ff still holds RESET_VALUE and group 3 holds sync_out at RESET_VALUE. A sync_out that did not copy meta_ff would fail group 2 or group 3; no dut_ port is needed.
- M2 `meta_ff == $past(async_in)` (support 47194): meta_ff is internal and its only effect is sync_out one clock later; group 2 holds sync_out equal to async_in two clocks back once two edges have passed since reset, so a meta_ff that was not async_in one clock late fails group 2 on the next edge, in both builds (RESET_VALUE 1 for u_dut, 0 for u_dut_lo).

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: No property is added: groups 1 to 3 pin sync_out on every edge that matters - RESET_VALUE in reset and on the second edge after a release, async_in two clocks back from the third; the first edge after a release reads the value the reset left, which nothing moves between the two edges. The testbench now builds the module twice, so both reset levels are traced (testbench, RESET_VALUE 1; testbench_u_dut_lo, RESET_VALUE 0); the shadow stimulus still builds only RESET_VALUE 1. No anomaly. Neither kind pulses rst_n between two edges: the asynchronous clear of both flops on such a pulse is never seen, and on the edge right after one (clocks_after_reset_release back to 0) no assertion reads sync_out - see the after-pulse note on L1 in the report.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
