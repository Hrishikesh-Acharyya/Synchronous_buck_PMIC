# Shadow model of `timestamp` - 2026-12-21 - commit 05c9830

Scratch run: `2026-12-21_015414_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 16011 values compared, 0 left undefined (None), 8.2 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | not_modelled |
| C3 | description | modelled |
| C4 | description | not_modelled |
| C5 | param:PRESCALE_VAL | modelled |
| C6 | param:TIMESTAMP_W | modelled |
| C7 | param:TIMESTAMP_W | modelled |
| C8 | param:PRESCALAR_W | not_modelled |
| C9 | port:timestamp_ms | modelled |

- C1: "Free-running millisecond counter." - timestamp_ms advances by one every tick (C5) and never stops outside reset.

- C2: "Sole purpose is to supply a timestamp to the fault log, so an entry records WHEN a cause occurred and not merely that it did." - Intent: names the consumer of the output, nothing visible at this unit's ports.

- C3: "The counter free-runs in every supervisor state and wraps naturally; it is cleared only by rst_n." - timestamp_ms is 0 on every edge that samples rst_n low, counts on every other edge, and wraps from 2**TIMESTAMP_W - 1 to 0. The value at power-up before the first reset is never stated, so it is None until rst_n has been seen low.

- C4: "Telemetry only. Drives no control path; removing this module leaves the converter functionally identical." - A statement about the system around the unit, not visible at its ports.

- C5: "PRESCALE_VAL: clocks per timestamp tick." - A prescaler counts the edges that sample rst_n high from zero after the reset; the counter advances on the PRESCALE_VAL-th of them and on every PRESCALE_VAL-th after, so one tick is exactly PRESCALE_VAL clocks.

- C6: "TIMESTAMP_W: width of the millisecond counter." - The counter is TIMESTAMP_W bits and wraps at 2**TIMESTAMP_W (C3).

- C7: "Also overridden down, so the natural wrap at 2**TIMESTAMP_W can be reached." - The wrap of C3 at 2**TIMESTAMP_W, reached in the run with TIMESTAMP_W overridden to 6.

- C8: "PRESCALAR_W: derived from PRESCALE_VAL rather than taken independently, so an override cannot leave the two disagreeing." - An elaboration fact about the prescaler's width, not visible at the ports.

- C9: "timestamp_ms: the free-running millisecond counter" - The counter of C1, C3 and C5, returned after every edge.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: the prescaler starts from zero when the reset releases, so the first tick lands on the PRESCALE_VAL-th edge that samples rst_n high; the counter is 0 while rst_n is sampled low. Left undefined (None): timestamp_ms before the first reset is seen, since the power-up value is never stated.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
