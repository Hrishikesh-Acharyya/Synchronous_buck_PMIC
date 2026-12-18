# Shadow model of `input_sync` - 2026-12-18 - commit 347e487

Scratch run: `2026-12-18_053117_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 16011 values compared, 0 left undefined (None), 5.5 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | param:RESET_VALUE | modelled |
| C5 | param:RESET_VALUE | not_modelled |

- C1: "Two-flop synchronizer for a single asynchronous data input." - Two flops in a chain: on each edge the first samples async_in and the second takes the first; sync_out is the second, so it shows async_in as sampled one edge earlier.

- C2: "rst_n gives both flops a known, defined value at power-up -- it does not represent or override the real state of async_in." - While rst_n is sampled low both flops hold RESET_VALUE (C5); after the release the chain carries async_in again. Before the first reset the value is never stated, so sync_out is None until rst_n has been low.

- C3: "Async clear is used (rather than a synchronous reset) so both flops reach a known state immediately, without waiting for a first clock edge that may be arbitrarily far away after power-on." - sync_out is RESET_VALUE on every edge that samples rst_n low, including the first, and both flops are RESET_VALUE when the reset releases.

- C4: "RESET_VALUE: Safe value on sync_out before a real sample has propagated through." - sync_out is RESET_VALUE in reset and on the first edge after the release (the second flop still holds the reset value); from the second edge after the release it is the async_in sampled on the edge before.

- C5: "For a fault input, set this to the value that means "fault asserted" -- assume the worst until a real reading proves otherwise." - Advice to the instantiating designer on choosing the value; the value itself is C4, taken from the parameter as built (1 in this run).

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: sync_out is async_in delayed by one edge through the two flops; both flops are cleared to RESET_VALUE while rst_n is sampled low, so sync_out is RESET_VALUE in reset and on the first edge after it. Left undefined (None): sync_out before the first reset, since the power-up value is never stated. The data ports have no descriptions (the contract lists them as gaps).

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
