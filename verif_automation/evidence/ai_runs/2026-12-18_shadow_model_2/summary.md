# Shadow model of `fault_LED` - 2026-12-18 - commit 347e487

Scratch run: `2026-12-18_052953_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 79735 values compared, 335 left undefined (None), 5.8 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | modelled |
| C7 | description | modelled |
| C8 | description | modelled |
| C9 | description | not_modelled |
| C10 | param:LED_BLINK_HALF_CLKS | modelled |
| C11 | param:BLINK_W | not_modelled |
| C12 | port:strike_level | modelled |
| C13 | port:Green_LED | modelled |
| C14 | port:pgood_LED | modelled |
| C15 | port:Red_LED1 | modelled |
| C16 | port:Red_LED2 | modelled |
| C17 | port:Red_LED3 | modelled |

- C1: "Drives the front-panel indicators." - A summary of the indicator map, C3 to C7.

- C2: "Shows what is wrong RIGHT NOW, which is a different question from the one fault_cause answers." - Read as: every indicator shows the inputs sampled at this edge, with no memory of past faults and no added delay; the outputs are computed from the same edge's inputs (only the blink of C10 keeps state).

- C3: "Green_LED solid while the converter is running unfaulted" - Green_LED is 1 when run_active is high and none of otp_state, uvlo_state, latch_state, latch_assert is high, else 0. 'running' is read as S_RUN (run_active); strikes are not a fault (C8).

- C4: "pgood_LED follows the power-good comparator" - pgood_LED equals pgood on the same edge.

- C5: "Red_LED1 solid on a latched trip, blinking while strikes are outstanding" - Red_LED1 is 1 while latch_state or latch_assert is high; otherwise, while strike_level is non-zero, it is the blink level of C10; otherwise 0. The latched trip takes priority over the blink, since a solid light and a blink cannot both show.

- C6: "Red_LED2 over-temperature" - Red_LED2 equals otp_state (the debounced OTP comparator) on the same edge.

- C7: "Red_LED3 input undervoltage" - Red_LED3 equals uvlo_state (the debounced input UVLO comparator) on the same edge.

- C8: "Green and Red_LED1 are both lit during the clean-run window: the board genuinely is running while strikes are still outstanding, and showing both is more informative than suppressing either." - strike_level does not gate Green_LED, and run_active does not gate the blink of Red_LED1, so both show together.

- C9: "Status only. Drives no control path and takes no part in any protection decision; removing this module leaves the converter functionally identical." - A statement about the system around the unit, not visible at its ports.

- C10: "LED_BLINK_HALF_CLKS: half the blink period, giving a 4 Hz blink." - A free-running square wave, LED_BLINK_HALF_CLKS clocks low then as many high. Its phase is not stated: read as restarting low at the reset and toggling on every LED_BLINK_HALF_CLKS-th edge that samples rst_n high. Before the first reset its phase is unknown, so Red_LED1 is None where it would blink.

- C11: "BLINK_W: derived from the half-period rather than taken independently, so an override cannot leave the two disagreeing." - An elaboration fact about a counter's width, not visible at the ports.

- C12: "strike_level: hiccup strikes outstanding; non-zero from the first hiccup entry until clean_run_target fault-free cycles clear it" - Strikes are outstanding while strike_level is non-zero (C5).

- C13: "running, no fault present" - As C3.

- C14: "output rail in regulation" - As C4.

- C15: "latched trip (solid) or strikes outstanding (blink)" - As C5.

- C16: "over-temperature" - As C6.

- C17: "input undervoltage" - As C7.

## Divergence classes in the last harness run

| Class | Clocks | Episodes | Seeds | Verdict | Clause |
|---|---:|---:|---|---|---|
| `Green_LED/model0_rtl1` | 1343 | 43 | 1, 2, 3, 4 | contract_ambiguity | C3 |
| `Red_LED1/model0_rtl1` | 747 | 747 | 1, 2, 3, 4 | contract_ambiguity | C5 |
| `Red_LED1/model1_rtl0` | 749 | 749 | 1, 2, 3, 4 | contract_ambiguity | C5 |

## Candidate change requests for the designer - nothing was changed, the RTL stays the specification until the designer decides

- `Green_LED/model0_rtl1` - **contract_ambiguity**, clause C3: "running unfaulted". Every onset shown has ss_active=1, run_active=0 and no fault input high: the RTL lights Green_LED during soft start, where the model keeps it dark. 'running' can be read as S_RUN only (run_active, the regulating state, which the model took) or as any state in which the power stage switches, S_SS or S_RUN (ss_active or run_active). The RTL took the second reading. The contract's indicator map gives ss_active no role, so it does not settle which one is meant; the map could say 'running (soft start or regulating) unfaulted'.
- `Red_LED1/model0_rtl1` - **contract_ambiguity**, clause C5: "blinking while strikes are outstanding". One-clock episodes at every rising edge of the blink while strike_level is non-zero and no latched trip: the RTL's blink goes high one clock after the model's. The contract gives the blink's half period (LED_BLINK_HALF_CLKS, honoured: every later half lasts LED_BLINK_HALF_CLKS clocks in both) but not its phase or where it starts after the reset. The model read it as starting low at the reset and first toggling on the LED_BLINK_HALF_CLKS-th edge that samples rst_n high; the RTL toggles one edge later, so the first half after the reset lasts LED_BLINK_HALF_CLKS + 1 clocks and the whole wave lags the model by one clock.
- `Red_LED1/model1_rtl0` - **contract_ambiguity**, clause C5: "blinking while strikes are outstanding". The falling edges of the same one-clock lag as Red_LED1/model0_rtl1: the RTL's blink goes low one clock after the model's. The blink's phase after the reset is not stated in the contract; the RTL's wave is the model's delayed by one clock, with the same LED_BLINK_HALF_CLKS half period.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: every indicator is combinational on the inputs sampled at the edge; running is run_active; a fault for Green is any of otp_state, uvlo_state, latch_state, latch_assert; a latched trip is latch_state or latch_assert and takes priority over the blink; the blink restarts low at the reset and toggles every LED_BLINK_HALF_CLKS clocks. Left undefined (None): every output while rst_n is sampled low, since the outputs in reset are never stated, and Red_LED1 where it would blink before the first reset. ss_active is given no role: the contract's map uses it for no indicator. After the first run: the model is unchanged; the three divergence classes come from two places where the contract can be read two ways (whether soft start counts as running for Green_LED, and the blink's phase after the reset).

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0; request 2: None turns, 0 in / 0 out, $0
