# Trace-mined candidates judged for `input_sync` - 2026-12-21 - commit 79ea931

Scratch run: `2026-12-21_153259_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | past | `sync_out == $past(async_in, 2)` | 46928 | already_checked | a_two_clock_latency | - |
| M2 | past | `sync_out == $past(meta_ff)` | 47175 | already_checked | a_two_clock_latency, a_one_clock_after_release | - |
| M3 | past | `meta_ff == $past(async_in)` | 47175 | already_checked | a_two_clock_latency | - |

Verdicts: intended 0, already_checked 3, coincidence 0, looks_wrong 0

## Already checked

- M1 `sync_out == $past(async_in, 2)` (support 46928): Group 2 states sync_out == $past(async_in, 2) once clocks_after_reset_release has reached 2. Two edges sampling rst_n high back to back (the draft's guard) advance that counter to 2, so the antecedent of group 2 holds wherever the draft's does - except after a reset pulse no edge sampled, which clears the counter and both flops; there the RTL reads RESET_VALUE and group 2 is rightly disarmed. The input_sync testbench never pulses the reset between edges.
- M2 `sync_out == $past(meta_ff)` (support 47175): meta_ff is the first synchroniser flop, which the checker cannot see. With M3 (meta_ff is async_in one clock late) the rule restated over the ports is M1, group 2's two-clock latency, from the second edge after a release; on the edge between, meta_ff still holds RESET_VALUE and group 3 holds sync_out at RESET_VALUE. A meta_ff that sync_out did not copy fails group 2 on the next edge. No dut_ port is needed.
- M3 `meta_ff == $past(async_in)` (support 47175): meta_ff is internal and its only effect is sync_out one clock later; group 2 holds sync_out equal to async_in two clocks back once two edges have passed since reset, so a meta_ff that was not async_in one clock late fails group 2 on the next edge.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: No property is added: groups 1 to 3 pin sync_out on every edge - RESET_VALUE in reset and on the first edge after a release, async_in two clocks back from the second. The stimulus reached every signal value and change; no anomaly. Trace-quality notes: every trace, the testbench and both shadow rounds, was built with RESET_VALUE = 1 (the fault-input setting), so the default RESET_VALUE = 0 is never exercised; a build with the default would test groups 1 and 3 against the other level. The testbench trace is short (29 clocks, 22 counted); the shadow stimulus carries nearly all of the support. Neither kind pulses rst_n between two edges, so the async clear of both flops on such a pulse (which also clears clocks_after_reset_release) is never seen.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
