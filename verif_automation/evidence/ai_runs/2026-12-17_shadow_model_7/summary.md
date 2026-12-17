# Shadow model of `supervisor` - 2026-12-17 - commit a92ea22

Scratch run: `2026-12-17_235218_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 58736 values compared, 21329 left undefined (None), 7.1 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | modelled |
| C7 | description | modelled |
| C8 | description | not_modelled |
| C9 | description | modelled |
| C10 | port:en_SW | modelled |
| C11 | port:spi_enable | modelled |
| C12 | port:window_trip_SS | modelled |
| C13 | port:window_trip | modelled |
| C14 | port:en | modelled |
| C15 | port:ss_active | modelled |
| C16 | port:run_active | modelled |
| C17 | port:hiccup_active | modelled |
| C18 | port:state_out | left_undefined |

- C1: "Supervisory state machine for the buck converter." - The four-state machine of C3 to C7, tracked as the set of states it may be in.

- C2: "Decides when the power stage may run, sequences soft start into regulation, sends a faulting converter into a hiccup cool-down, and shuts it off on any hard fault." - A summary of C3 to C7 and C9.

- C3: "S_OFF disabled; leaves only when enabled and no fault is present" - From S_OFF the machine goes to S_SS on the first edge that samples en_SW and spi_enable both high and none of OTP, UVLO, latch_state, latch_assert high; en is 0 in S_OFF. 'fault' is read as the hard faults of C7: the window trips are defined only in S_SS and S_RUN (C12, C13).

- C4: "S_SS enabled, ramping the duty ceiling; to S_RUN on SS_done, to S_HICCUP on window_trip_SS" - From S_SS (not forced off) the machine goes to S_RUN on an edge that samples SS_done high, to S_HICCUP on one that samples window_trip_SS high, and stays otherwise; with both high the contract gives no priority, so either is possible and the outputs that differ are None until a forced S_OFF. en is 1 in S_SS.

- C5: "S_RUN enabled, regulating; to S_HICCUP on window_trip" - From S_RUN (not forced off) to S_HICCUP on an edge that samples window_trip high, else stays; en is 1 in S_RUN.

- C6: "S_HICCUP disabled for the cool-down; back to S_SS on hiccup_done - a retry always re-ramps, never re-enables straight into S_RUN" - From S_HICCUP (not forced off) to S_SS on an edge that samples hiccup_done high, else stays; never to S_RUN; en is 0 in S_HICCUP.

- C7: "OTP, UVLO, the latch read-back, latch_assert and losing the enable force S_OFF from every state." - An edge that samples any of OTP, UVLO, latch_state, latch_assert high, or en_SW or spi_enable low, registers S_OFF whatever the state; this is also how the model learns the state after a reset, which the contract never states.

- C8: "The analog OVP comparator needs no input here: it trips the shared protection latch directly, and the latch is seen on latch_state at once." - OVP reaches this module only as latch_state, modelled in C7.

- C9: "en, the Gate Driver enable, is gated combinationally by the fault inputs as well as by the state, so a trip pulls the gate drive low on the same clock rather than waiting for the next state to register." - en is 1 when the state just registered is S_SS or S_RUN and no hard fault (C7) is sampled on that clock, else 0. 'the fault inputs' is not a defined list: whether a window trip sampled in the other state (window_trip in S_SS, window_trip_SS in S_RUN) gates en is left open, so en is None on such clocks.

- C10: "physical on/off switch, synchronised and debounced" - One half of 'enabled' (C3, C7): enabled is en_SW and spi_enable both high.

- C11: "host enable over SPI (tied high without telemetry)" - The other half of 'enabled'; tied high without a host, so the two are ANDed.

- C12: "fault_arbiter: overcurrent window exceeded in S_SS" - The S_SS exit of C4; not read in other states, except as in C9.

- C13: "fault_arbiter: overcurrent window exceeded in S_RUN" - The S_RUN exit of C5; not read in other states, except as in C9.

- C14: "LM5106 enable" - As C9.

- C15: "high only in S_SS" - 1 when the state just registered is S_SS, else 0; None while the possible states disagree.

- C16: "high only in S_RUN" - 1 when the state just registered is S_RUN, else 0; None while the possible states disagree.

- C17: "high only in S_HICCUP" - 1 when the state just registered is S_HICCUP, else 0; None while the possible states disagree.

- C18: "present state, for telemetry" - The contract does not give the encoding of state_t, so state_out is None on every clock.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. The reset state and the outputs in reset are never stated, so the model returns None for every output while rst_n is sampled low and tracks the set of states the machine may be in: every state after a reset, until a forced S_OFF (C7) makes it known; an output is predicted when every possible state agrees. Readings taken where the contract is not exact: enabled is en_SW and spi_enable both high; the fault S_OFF waits on is the hard-fault set of C7; ss_active, run_active and hiccup_active show the state registered at this edge; en is 1 in S_SS and S_RUN with no hard fault sampled. Left undefined (None): state_out on every clock (no encoding in the contract), en on a clock with the other state's window trip high, and the state after S_SS samples SS_done and window_trip_SS both high.

Agent use - a cloud agent session standing in for the repo agent command (see command.txt) - (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
