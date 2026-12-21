# Shadow model of `fault_LED` - 2026-12-21 - commit 6863876

Scratch run: `2026-12-21_015330_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 78595 values compared, 1470 left undefined (None), 10.1 s.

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
| C9 | description | modelled |
| C10 | description | modelled |
| C11 | description | not_modelled |
| C12 | param:LED_BLINK_HALF_CLKS | modelled |
| C13 | param:LED_BLINK_HALF_CLKS | not_modelled |
| C14 | param:LED_BLINK_HALF_CLKS | not_modelled |
| C15 | param:BLINK_W | not_modelled |
| C16 | port:strike_level | modelled |
| C17 | port:Green_LED | modelled |
| C18 | port:pgood_LED | modelled |
| C19 | port:Red_LED1 | modelled |
| C20 | port:Red_LED2 | modelled |
| C21 | port:Red_LED3 | modelled |

- C1: "Drives the front-panel indicators." - The five outputs are computed as the indicator map below says.

- C2: "Shows what is wrong RIGHT NOW, which is a different question from the one fault_cause answers." - Each indicator is a function of the inputs sampled at the current edge (no memory but the blink timebase); one register stage and a combinational path give the same value where the harness reads.

- C3: "Green_LED solid while the converter is running unfaulted" - Green_LED = (ss_active or run_active) and none of otp_state, uvlo_state, latch_state, latch_assert.

- C4: "Note: running means S_SS or S_RUN (ss_active or run_active), with no OTP, UVLO, latch_state or latch_assert." - As C3: running is ss_active or run_active; any of the four fault inputs clears Green_LED.

- C5: "pgood_LED follows the power-good comparator" - pgood_LED = pgood at every edge out of reset.

- C6: "Red_LED1 solid on a latched trip, blinking while strikes are outstanding" - Red_LED1 = 1 on a latched trip, else the blink level while strike_level != 0, else 0. Which input is 'a latched trip' is open: latch_state alone, or latch_state or latch_assert; both are kept, so Red_LED1 is None while latch_assert is high with latch_state low unless both readings give the same value.

- C7: "Note: the blink timebase is free-running from reset and starts low; the blink on Red_LED1 rises on the (LED_BLINK_HALF_CLKS+1)-th clock edge that samples rst_n high, then toggles every LED_BLINK_HALF_CLKS clocks." - The model counts edges sampling rst_n high since the last reset (n = 1, 2, ...); blink = ((n - 1) div LED_BLINK_HALF_CLKS) mod 2, so 0 for n = 1..H, 1 from n = H+1, toggling every H edges; a mid-run reset restarts the count. The timebase runs whether or not strikes are outstanding.

- C8: "Red_LED2 over-temperature" - Red_LED2 = otp_state.

- C9: "Red_LED3 input undervoltage" - Red_LED3 = uvlo_state.

- C10: "Green and Red_LED1 are both lit during the clean-run window: the board genuinely is running while strikes are still outstanding, and showing both is more informative than suppressing either." - strike_level does not enter Green_LED, and the blink is shown on Red_LED1 whatever Green_LED is.

- C11: "Status only. Drives no control path and takes no part in any protection decision; removing this module leaves the converter functionally identical." - A system-level statement; the module has only LED outputs.

- C12: "LED_BLINK_HALF_CLKS: half the blink period, giving a 4 Hz blink." - H of C7, from the parameters (4 in this build), so the blink period is 2H clocks.

- C13: "Sized against the clean-run window rather than chosen for looks: strikes clear after clean_run_target cycles, about 1 s at the switching frequency, so a slower blink would show only one or two cycles on a board that recovers - which reads as a glitch rather than a pattern." - Rationale for the value.

- C14: "A parameter rather than a localparam so simulation can override it: at 6.25 M clocks one blink edge is 125 ms of simulated time and no property about the timebase is reachable." - Elaboration fact; the override is taken from the parameters.

- C15: "BLINK_W: derived from the half-period rather than taken independently, so an override cannot leave the two disagreeing." - Elaboration fact: a counter width, not visible at the ports.

- C16: "strike_level: hiccup strikes outstanding; non-zero from the first hiccup entry until clean_run_target fault-free cycles clear it" - Strikes are outstanding when strike_level != 0 (C6).

- C17: "running, no fault present" - As C3-C4.

- C18: "output rail in regulation" - As C5.

- C19: "latched trip (solid) or strikes outstanding (blink)" - As C6-C7.

- C20: "over-temperature" - As C8.

- C21: "input undervoltage" - As C9.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone, without the RTL, checker or testbench. Every indicator is a function of the inputs at the edge; Red_LED1's blink comes from an edge count since reset (low for LED_BLINK_HALF_CLKS edges sampling rst_n high, then toggling every LED_BLINK_HALF_CLKS). 'A latched trip' is kept in two readings (latch_state alone, or latch_state or latch_assert), so Red_LED1 is None where they differ. No indicator's value in reset is stated, so all five are None while rst_n is low.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
