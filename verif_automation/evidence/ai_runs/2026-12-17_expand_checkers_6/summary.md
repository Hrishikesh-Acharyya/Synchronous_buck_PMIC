# Contract expansion for `input_sync` - 2026-12-17 - commit 8bb66f8

Scratch run: `2026-12-17_194203_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | already_checked | a_sync_out_reads_RESET, a_one_clock_after_release | - |
| C2 | description | already_checked | a_two_clock_latency | - |
| C3 | description | already_checked | a_sync_out_reads_RESET | - |
| C4 | description | untestable | - | - |
| C5 | param:RESET_VALUE | already_checked | a_sync_out_reads_RESET, a_one_clock_after_release | - |
| C6 | param:RESET_VALUE | cross_module | - | - |

- C1: "rst_n gives both flops a known, defined value at power-up" - sync_out reads RESET_VALUE at every edge in reset, and still at the first edge after release, which is the first stage's reset value moved into the output; the testbench enters reset with the two stages differing so both are seen.

- C2: "-- it does not represent or override the real state of async_in." - From the second edge after release sync_out follows async_in with two clocks of latency, whatever RESET_VALUE is.

- C3: "Async clear is used (rather than a synchronous reset)" - Sampled at the first edge of a reset, sync_out must already read RESET_VALUE; a synchronous clear shows only from the edge after, and the differential pair of instances puts one of them on the other value when reset falls. A synchronous-reset version of the module fails a_sync_out_reads_RESET on the real testbench.

- C4: "so both flops reach a known state immediately, without waiting for a first clock edge that may be arbitrarily far away after power-on." - 'Immediately, without waiting for a first clock edge' is about the time before an edge: a clocked assertion has no edge to sample at there, and any clear that lands before the next edge reads the same at that edge. The testbench checks it procedurally (group 4: the outputs read the reset value a settle time after rst_n falls, with no edge in between).

- C5: "RESET_VALUE: Safe value on sync_out before a real sample has propagated through." - sync_out reads RESET_VALUE in reset and on the first edge after release, before a real sample has come through; checked on both RESET_VALUE instances.

- C6: "For a fault input, set this to the value that means "fault asserted" -- assume the worst until a real reading proves otherwise." - A rule for each call site's choice of RESET_VALUE; it belongs in the checker of the module that instantiates input_sync (pmic_top).

The agent added nothing: every clause has a status other than `added`.

Agent's note: Nothing added. Asynchronous clearing is checked at edge resolution by a_sync_out_reads_RESET; 'immediately, without waiting for a first clock edge' needs sampling between edges and is checked procedurally by the testbench. clk, rst_n, async_in and sync_out are undocumented in the contract.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
