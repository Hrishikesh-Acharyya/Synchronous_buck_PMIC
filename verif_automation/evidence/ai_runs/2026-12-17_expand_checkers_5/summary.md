# Contract expansion for `reset_sync` - 2026-12-17 - commit 8bb66f8

Scratch run: `2026-12-17_194201_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | already_checked | a_exit_low_in_reset, a_no_early_release | - |
| C2 | description | untestable | a_exit_low_in_reset | - |
| C3 | description | untestable | a_no_early_release, a_release_on_time | - |
| C4 | description | already_checked | a_no_early_release, a_release_on_time | - |
| C5 | description | cross_module | - | - |

- C1: "Reset asserts asynchronously" - A held reset reads rst_n_exit low at every edge. A low pulse that falls between two edges restarts the checker's asynchronously cleared count (c_narrow_glitch), so a_no_early_release then needs rst_n_exit low at the next edge: a reset taken only at a clock edge misses that pulse and fails. A synchronous-reset version of the module fails both assertions on the real testbench.

- C2: "the instant rst_n_enter falls" - 'The instant' is zero latency between rst_n_enter falling and rst_n_exit falling. A clocked assertion samples rst_n_exit only at clk edges, so any latency shorter than the time to the next edge looks the same as none; catching it needs sampling between edges, which the checker's house style (assertions clocked on clk, Verilator --assert) does not offer. The testbench checks it procedurally (rst_n_exit low at once, with no clock edge in between).

- C3: "and releases synchronously" - That rst_n_exit rises at a clk edge and not between two: sampled only at the edges, a rise on the edge and a rise just after it read the same. The edge on which it is seen is pinned by C4's assertions; the exact instant is checked by the testbench procedurally (the rise time equals the last clock edge's).

- C4: "two clocks after rst_n_enter rises" - Counted by the checker's own edges_since_release: low at the first two edges after release, high from the second on and held.

- C5: "so every flop clocked by clk comes out of reset on the same edge." - About the flops rst_n_exit drives in other modules. Within this module, the one release edge is pinned by C4's assertions; that every consumer takes it from this one output is the wiring of pmic_top.

The agent added nothing: every clause has a status other than `added`.

Agent's note: Nothing added. The clauses a clocked assertion can see are checked; the two it cannot - assertion 'the instant' rst_n_enter falls, and a release exactly on the clock edge rather than just after it - need sampling between clock edges and are checked procedurally by the testbench. Both ports are undocumented in the contract.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
