# Shadow model of `reset_sync` - 2026-12-21 - commit cf1f475

Scratch run: `2026-12-21_015454_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 15931 values compared, 69 left undefined (None), 7.9 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | not_modelled |

- C1: "Two-flop synchronizer for the supervisor clock domain." - Two flops: the release passes through both before reaching rst_n_exit (C3).

- C2: "Reset asserts asynchronously the instant rst_n_enter falls," - rst_n_exit (active low) is 0 on every edge that samples rst_n_enter low, and the fall clears any release in progress. Before rst_n_enter has first been low the power-up value is never stated, so rst_n_exit is None until then.

- C3: "and releases synchronously two clocks after rst_n_enter rises," - rst_n_exit goes to 1 on the second consecutive edge that samples rst_n_enter high (0 on the first) and stays 1 while rst_n_enter stays high.

- C4: "so every flop clocked by clk comes out of reset on the same edge." - A statement about the flops this reset drives elsewhere, not visible at this unit's ports; the release being on a clock edge is C3.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: rst_n_exit is active low; asynchronous assertion shows as 0 on every edge that samples rst_n_enter low; 'two clocks after rst_n_enter rises' is the second consecutive edge that samples it high. Left undefined (None): rst_n_exit before rst_n_enter has first been low, since the power-up value is never stated. The ports have no descriptions (the contract lists them as gaps).

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
