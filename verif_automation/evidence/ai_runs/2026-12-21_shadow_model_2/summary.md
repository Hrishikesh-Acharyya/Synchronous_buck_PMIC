# Shadow model of `fault_cause` - 2026-12-21 - commit 8725b2a

Scratch run: `2026-12-21_002730_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 31614 values compared, 416 left undefined (None), 8.6 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | not_modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | modelled |
| C7 | description | modelled |
| C8 | description | modelled |
| C9 | description | not_modelled |
| C10 | port:ss_active | modelled |
| C11 | port:run_active | modelled |
| C12 | port:fault_time | modelled |
| C13 | port:fault_reg | modelled |
| C14 | port:fault_reg_read_done | modelled |
| C15 | port:timestamp_ms | modelled |
| C16 | port:otp_state | modelled |
| C17 | port:uvlo_state | modelled |
| C18 | port:latch_assert | modelled |
| C19 | port:window_trip | modelled |
| C20 | port:window_trip_SS | modelled |

- C1: "Records WHICH fault conditions occurred during an episode of converter operation, as a one-hot vector that accumulates until the host reads it." - fault_reg is a register OR-ing in, on each edge, the causes sampled at that edge while an episode is under way (ss_active or run_active high), and cleared by fault_reg_read_done (C14).

- C2: "Every fault input in this design is transient." - A statement about the inputs' sources; the stimulus drives them freely.

- C3: "This module stores history to tell what went wrong after the fact." - A captured bit stays set after its input falls, until a host read.

- C4: "Priority is encoded in bit position, MSB highest." - The bit map of C13: OVP in bit 4 down to OVERCURRENT in bit 0. Bits are OR-ed, not prioritised against each other.

- C5: "So latch_assert is always already high on a CPLD-originated trip, and latch_state high with latch_assert low isolates an analog-origin trip." - The OVP bit (bit 4) is set for latch_state high with latch_assert low on the sampled edge.

- C6: "No ordering or repetition is preserved." - Bits are OR-accumulated; a recurring cause sets an already-set bit.

- C7: "A fault asserting while the converter is already stopped is not captured." - Causes are captured only on edges that sample ss_active or run_active high.

- C8: "The register means "faults that interrupted operation", not "conditions that were ever true"." - As C7.

- C9: "Telemetry only. Drives no control path and takes no part in any protection decision; removing this module leaves the converter functionally identical." - A statement about the system around the unit, not visible at its ports.

- C10: "---- episode scoping ----" - ss_active high is part of an episode (C7).

- C11: "---- episode scoping ----" - run_active high is part of an episode (C7).

- C12: "fault_time: timestamp_ms latched at the instant this episode began - the empty-to-non-empty transition of fault_reg. Held while further causes accumulate, cleared with the bits on a host read." - On the edge that takes fault_reg from 0 to non-zero, fault_time takes timestamp_ms sampled at that edge; it holds otherwise and is cleared to 0 with fault_reg on a read.

- C13: "fault_reg: Keeps state of the faults that have occured, 1- hot encoded and OR-accumulated. [10000] - OVP [01000] - LATCH_ASSERT (OCP/SCP) [00100] - OTP [00010] - UVLO [00001] - OVERCURRENT -> WINDOW_TRIP/WINDOW_SS FIRED" - Bit 4 OVP (C5), bit 3 latch_assert, bit 2 otp_state, bit 1 uvlo_state, bit 0 window_trip or window_trip_SS, each OR-ed in during an episode.

- C14: "one-clk pulse from reg_file" - fault_reg_read_done sampled high clears fault_reg and fault_time on that edge; a cause sampled on the same edge is not kept (the contract does not say which wins).

- C15: "free-running ms counter" - Its value is sampled as given; the model does not rely on it counting.

- C16: "debounced OTP comparator" - Sets bit 2 during an episode.

- C17: "debounced input UVLO comparator" - Sets bit 1 during an episode.

- C18: "CPLD's own trip into the latch" - Sets bit 3 during an episode.

- C19: "overcurrent window exceeded in S_RUN" - Sets bit 0 during an episode.

- C20: "overcurrent window exceeded in S_SS" - Sets bit 0 during an episode.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: an episode is ss_active or run_active high, and only causes sampled then are captured; the bit map is that of the fault_reg port; a read clears both outputs on its edge and wins over a cause sampled on the same edge; fault_time is timestamp_ms sampled on the empty-to-non-empty edge. Left undefined (None): both outputs while rst_n is sampled low and before the first reset, since the values in reset are never stated; the register is read as empty after the reset.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
