# Shadow model of `pmic_top` - 2026-12-31 - commit 4d50154

Scratch run: `2026-12-31_093923_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 3, 3500000 clocks each, 92560276 values compared, 22939845 left undefined (None), 2703.8 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | not_modelled |
| C2 | description | not_modelled |
| C3 | description | not_modelled |
| C4 | description | not_modelled |
| C5 | description | modelled |
| C6 | description | modelled |
| C7 | description | modelled |
| C8 | description | modelled |
| C9 | description | modelled |
| C10 | description | not_modelled |
| C11 | description | modelled |
| C12 | description | modelled |
| C13 | description | modelled |
| C14 | description | modelled |
| C15 | description | modelled |
| C16 | description | modelled |
| C17 | description | modelled |
| C18 | description | modelled |
| C19 | description | modelled |
| C20 | description | modelled |
| C21 | description | modelled |
| C22 | description | modelled |
| C23 | description | modelled |
| C24 | description | modelled |
| C25 | description | modelled |
| C26 | description | modelled |
| C27 | description | modelled |
| C28 | description | left_undefined |
| C29 | port:rst_n_pin | modelled |
| C30 | port:SCK | not_modelled |
| C31 | port:MISO | modelled |
| C32 | port:CP_trig | modelled |
| C33 | port:OTP_trig | modelled |
| C34 | port:UVLO_trig | modelled |
| C35 | port:latch_stat | modelled |
| C36 | port:PGOOD_comp | modelled |
| C37 | port:en_from_switch | modelled |
| C38 | port:PWM_out | modelled |
| C39 | port:En | modelled |
| C40 | port:PGOOD | modelled |
| C41 | port:latch_out | modelled |
| C42 | port:switch_supply | modelled |
| C43 | port:Green_LED | modelled |
| C44 | port:pgood_LED | left_undefined |
| C45 | port:Red_LED1 | left_undefined |
| C46 | port:Red_LED2 | modelled |
| C47 | port:Red_LED3 | modelled |
| C48 | param:TELEMETRY_EN | modelled |
| C49 | param:TELEMETRY_EN | not_modelled |

- C1: "Top level of the CPLD supervisor." - A title.

- C2: "Instantiates the reset synchroniser and one input synchroniser per asynchronous pin, then wires the supervisor FSM to the soft-start ramp, per-cycle PWM mask, rolling fault window, hiccup cool-down, strike counter and power-good generator." - Structure, not behaviour at the pins. It is read as: every control path from a pin passes a synchroniser and registers whose depth is not stated, which is why the model keeps an early and a late candidate world (shift 2 or 9 clocks from pin to the control logic, 1 or 3 clocks of internal reset after rst_n_pin rises), each with either end of the switching cycle (C21), and predicts an output only where all agree.

- C3: "All clock domain crossing lives here: every signal from the analog side is comparator output with no relation to clk, and no submodule sees a raw pin." - Structure; read as the latency of C2.

- C4: "Each asynchronous input is synchronised once and the result distributed." - Structure; one shifted sample of each pin feeds every part of a candidate world.

- C5: "OTP, UVLO, latch_stat and the enable switch pass through input_debounce between the synchroniser and the supervisor." - One debouncer per flag: the output flips once the synchronised input has held the other level for the qualifying count (restarting on any clock back at the output's level). OTP, UVLO and latch_stat assert after DEBOUNCE_ASSERT_CLKS (50000) and release after DEBOUNCE_RELEASE_CLKS (10000); the switch asserts and releases after 20 ms (1000000), C14 and C19. The late world adds one clock to every count.

- C6: "CP_trig does not: fault_arbiter's rolling window already provides the duration filter." - CP_trig reaches the window synchronised only (C21, C22).

- C7: "PGOOD_comp does not either: pgood_gen's deassert is immediate by design so the rail hands back before the output collapses." - PGOOD_comp is synchronised only: PGOOD falls two clocks after it (C26) and it gates the qualification count (C25).

- C8: "TELEMETRY_EN selects the host-facing blocks in or out: SPI slave, register file, fault log, timestamp and PWM statistics, with the SPI line synchronisers and filters that exist only for them." - With TELEMETRY_EN 0 MISO is 0 on every clock; with 1 it follows port MISO's clause.

- C9: "With it 0 the control path runs on the package defaults - the same values reg_file resets to - so a disabled build behaves exactly as an enabled one the host never writes." - The control path is the same in both builds and uses the package defaults; a valid write frame seen at the pins (C19) makes the model leave every output but MISO undefined until the next reset, since the contract does not give the register map.

- C10: "The Silicluster submission is the enabled build; the disabled build only costs the telemetry." - Not behaviour at the pins.

- C11: "Times are for the 50 MHz clock, the 450 kHz modulator and the package defaults; a host may move the ones marked (w)." - Every count is the package default in clocks of the 50 MHz clock or in switching cycles (Osc_in falling edges).

- C12: "rst_n_pin low clears every output at once." - On a clock that samples rst_n_pin 0 every output is 0 and both worlds go back to their reset state. For LED_SETTLE (8) clocks after rst_n_pin rises the indicator outputs are None (their first clocks out of reset are not stated); En, PGOOD, switch_supply and latch_out stay 0, since nothing can start that soon.

- C13: "It is also the protection latch's drain button, so the SCR and latch_out always clear together." - latch_out is 0 from the clock rst_n_pin is sampled low, with the strikes; the profile's latch_stat is sticky until a reset, as the SCR is.

- C14: "After release the fault flags read as faulted and the switch as off until each has qualified, so with the switch already on the converter starts about 20 ms after reset." - The fault debouncers reset to 1 and release after DEBOUNCE_RELEASE_CLKS of a low input; the switch's resets to 0 and asserts after 20 ms of a high input; En rises when all have qualified (C15). The clocks of latency are the early and late worlds', and En is None where they differ.

- C15: "With the switch on, the host enable set and OTP, UVLO and the latch clear, En rises and soft start widens the on-time ceiling from 12 to 83 clocks (w), one clock every 16 switching cycles (w), about 2.5 ms in all." - From S_OFF, with the switch's flag 1, the host enable at its default (set) and the three fault flags 0, the supervisor enters soft start: En 1, ceiling 12 (MIN_ON_COUNTS), raised by one every 16 switching cycles (C21's cycle end) up to 83 (MAX_ON_COUNTS_DEFAULT), then S_RUN. Open readings kept as candidates: the first step after 16 or 17 falls; S_RUN entered on reaching 83 or 16 cycles later.

- C16: "PWM_out is Osc_in three clocks later, cut to the ceiling plus one clock." - "Three clocks later" counts the edge that first samples Osc_in as the first, so PWM_out on clock k is Osc_in sampled at k-2 while that pulse (counted on the delayed Osc_in) has been high for at most ceiling+1 clocks, and 0 after. The ceiling is the soft-start value in soft start, 83 in S_RUN, and only known to be within 12..83 otherwise, so a pulse position between the lowest and highest ceiling the pulse has seen is None. After a reset PWM_out is None until the delayed Osc_in has been low on a clock more than 6 clocks after rst_n_pin rose.

- C17: "It is never longer than the modulator's pulse." - PWM_out is 0 whenever the delayed Osc_in is 0.

- C18: "It keeps following Osc_in while the converter is off: En is what stops the power stage." - Outside soft start and S_RUN PWM_out still follows the delayed Osc_in, cut at some ceiling in 12..83: 1 for the first 13 clocks of a pulse, 0 after 84, None between.

- C19: "En falls once OTP_trig, UVLO_trig or latch_stat has been high for 1 ms, once the switch has been low for 20 ms, or when a valid SPI frame disables the converter." - In soft start or S_RUN, any fault flag 1 or the switch's flag 0 sends the supervisor to S_OFF and En to 0. The frames at the pins are decoded (Mode 0, MSB first, R/W bit first, CRC-8 poly 0x07 over command and data); a write with a good CRC is taken as possibly the disabling frame, after which every output but MISO is None until reset.

- C20: "It restarts through soft start when the cause has gone." - From S_OFF the conditions of C15 send it to soft start again, ceiling back at 12.

- C21: "CP_trig is sampled once per switching cycle." - One faulted flag per switching cycle in soft start and S_RUN. Open readings kept as candidates: the cycle ended by the Osc_in rise or by its fall (a world for each, with each latency extreme; the same end counts soft-start steps and power-good cycles); the cycle faulted if CP_trig was high on any clock of it (early worlds) or at its end (late worlds).

- C22: "12 faulted cycles of the last 16 in S_RUN (w), or 28 of 32 in soft start (w), drop En for a cool-down of 10 ms after the first strike and 20 ms after the second (w), then soft start runs again." - At each cycle end the window of faulted flags since soft start began is counted: 12 or more of the last 16 in S_RUN, or 28 of the last 32 in soft start, is a strike: En 0 for HICCUP_BASE_DEFAULT_CLKS << strikes clocks (500000, then 1000000), then soft start if C15's conditions hold, else S_OFF. Open readings kept as candidates: the window restarted on S_RUN entry or not; a hard fault or the switch ending the cool-down at once or not.

- C23: "The third strike (w) raises latch_out instead, and only reset clears it." - On the third strike latch_out is 1 until reset. The supervisor's state after it is not stated (in hardware latch_stat would follow the SCR), so En, PGOOD, switch_supply, Green_LED and pgood_LED are None from then until reset.

- C24: "One second of fault-free S_RUN (w) clears the strikes; switching off or a host disable does not." - CLEAN_RUN_CYCLES (450000) S_RUN cycles with no faulted cycle clear the strikes; S_OFF keeps them. Not reachable in a seed of the profile's length, so in practice strikes last until reset.

- C25: "PGOOD and switch_supply rise after 9 ms of good PGOOD_comp in S_RUN." - In S_RUN with the synchronised PGOOD_comp high, switching cycles (C21's cycle end) are counted from S_RUN entry or the last low PGOOD_comp; at PGOOD_DELAY_CYCLES (4050) the qualified flag is set (late world: 4051). PGOOD and switch_supply are the same output in the model.

- C26: "They fall two clocks after PGOOD_comp does, or as soon as S_RUN is left." - "Two clocks after" counts the edge that first samples PGOOD_comp as the first, so PGOOD and switch_supply are 0 on clock k whenever PGOOD_comp was sampled 0 at k-1. Leaving S_RUN clears them; candidates: on the clock the state leaves S_RUN or one clock later (None on that clock).

- C27: "Green_LED is lit in soft start and S_RUN with no fault live." - Green_LED is 1 in soft start and S_RUN, 0 elsewhere. "No fault live" is open (the debounced faults are 0 in those states by C19): candidates are no further condition, and no synchronised CP_trig, OTP_trig, UVLO_trig or latch_stat high; None where they differ. None after the latch (C23).

- C28: "Red_LED1 is solid on a latched trip and blinks, 125 ms on and 125 ms off, while strikes are outstanding; it can be lit together with Green_LED." - 1 while latch_out is 1. While strikes are outstanding it blinks with a phase the contract does not state, so it is None. With no strike and no latch it is 0, unless the debounced latch_stat is high, where "latched trip" may mean the SCR's own latch: None there.

- C29: "asynchronous external reset, active low; also drains the SCR latch" - As C12 and C13.

- C30: "SPI clock from the master, idles low" - A fact about the master's stimulus.

- C31: "SPI data out, supervisor to master; low outside read data" - 0 except in a frame whose first bit (R/W, sampled on the first SCK rise at the pins) is 1, a frame cut by a reset, and MISO_TAIL (40) clocks after such a frame's CS_n rise, where the read data is not predicted (None).

- C32: "valley-current comparator, high = overcurrent" - High is a faulted sample (C21).

- C33: "over-temperature comparator, high = too hot" - High is a fault (C5, C19).

- C34: "input undervoltage lockout comparator, high = input too low" - High is a fault (C5, C19).

- C35: "SCR protection latch, read back, high = tripped" - High is a fault (C5, C19).

- C36: "output rail comparator, high = rail good" - As C25 and C26.

- C37: "Enable switch operated by the user, high = on" - As C14, C15 and C19.

- C38: "masked PWM to the LM5106 IN pin" - As C16 to C18.

- C39: "LM5106 enable driven by the supervisor FSM" - High in soft start and S_RUN (C15, C19, C22).

- C40: "supply changeover and telemetry" - As C25 and C26.

- C41: "CPLD-driven trip into the shared latch" - As C23.

- C42: "NPN drive for the housekeeping rail changeover" - Equal to PGOOD (C25, C26).

- C43: "running, no fault present" - As C27.

- C44: "output rail in regulation" - Open: read as PGOOD, or as the synchronised PGOOD_comp; predicted only where both readings agree (PGOOD_comp low after PGOOD has fallen), else None.

- C45: "latched trip (solid) or strikes outstanding (blink)" - As C28.

- C46: "over-temperature" - Read as the debounced OTP flag or the synchronised OTP_trig; predicted where both agree, None where they differ (after reset until the flag qualifies, and within 1 ms of an edge).

- C47: "input undervoltage" - As Red_LED2, for UVLO.

- C48: "TELEMETRY_EN: 1 builds the SPI host interface, register file, fault log, timestamp and PWM statistics; 0 leaves them out and ties the control values to their package defaults." - As C8 and C9; 1 in this build.

- C49: "A generate condition, so sv2v and synthesis see only one configuration." - Elaboration fact.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

## Model errors the agent found and fixed during the run

- `PWM_out/model0_rtl1`: PWM_out rose one clock before the model on every pulse (seed 1 clock 115: Osc_in first sampled 1 at clock 113, RTL PWM_out 1 at 115, model at 116). The model read "three clocks later" as Osc_in sampled at k-3; the harness changes a pin half a clock before the edge that samples it, so the third clock after the pin changes is that sampling edge plus two. Fixed: PWM_out follows Osc_in sampled two edges back, and the pulse position is counted on that.
- `PWM_out/model1_rtl0`: The same off-by-one at every pulse's fall, and at the 13-clock cut while the converter is off (seed 1 clock 128: the RTL cut the pulse that began at 113 after 13 clocks, the model one clock later). Fixed with PWM_out/model0_rtl1.
- `PGOOD/model1_rtl0`: Seed 2 clock 1728603: PGOOD_comp first sampled 0 at 1728602, the RTL dropped PGOOD at 1728603, the model at 1728604. "Two clocks after PGOOD_comp does" counts the edge that samples the pin as the first clock, as for PWM_out; the model counted from the edge after it. Fixed: PGOOD and switch_supply are 0 on the edge after one that samples PGOOD_comp 0.
- `switch_supply/model1_rtl0`: The same clock as PGOOD/model1_rtl0 (switch_supply follows PGOOD); fixed with it.
- `Red_LED1/model0_rtl1`: One clock in each of seeds 1 and 2 (clock 10008 and 10007), when the fault flags qualify after reset: both worlds had released latch_stat's debounced flag, the RTL released it one clock later. The contract gives the qualifying time but not the clocks of latency; the late world's pin-to-logic latency (6) was a clock too short. Widened to 9 clocks, which keeps the rest of the model unchanged.
- `Red_LED2/model0_rtl1`: As Red_LED1/model0_rtl1, for OTP's flag; fixed with it.
- `Red_LED3/model0_rtl1`: As Red_LED1/model0_rtl1, for UVLO's flag; fixed with it.
- `En/model1_rtl0`: Three episodes. Two are window trips (seed 1 clock 1651402, seed 2 clock 2119711) where the RTL dropped En 52 and 103 clocks before either world, each three clocks after an Osc_in rise: the model had taken one reading of "CP_trig is sampled once per switching cycle", the cycle ended by the Osc_in fall, which the contract does not state. The model now keeps both ends of the cycle open, a world for each with each latency extreme, and predicts En only where all agree. The third (seed 2 clock 1000007, one clock) is the switch qualifying after reset one clock after the late world, fixed by the wider latency of Red_LED1/model0_rtl1.
- `En/model0_rtl1`: The restarts after those cool-downs (seed 1 clock 2151404, 500002 clocks after the trip) and, in seed 2 clock 2778471, a strike sequence the model had followed from the later trip time: both follow from the single cycle-end reading of En/model1_rtl0 and are fixed with it.
- `Green_LED/model1_rtl0`: Green_LED follows the state, so these are En/model1_rtl0's clocks (seed 2 clock 1000007, and the trip at 2119711, where Green_LED was None while CP_trig was high and then predicted 1 until the model's own trip); fixed with it.
- `Green_LED/model0_rtl1`: En/model0_rtl1's restart clocks, seen on Green_LED; fixed with it.

Agent's note: Written from the contract alone, without the RTL, checker or testbench. The contract states pmic_top's behaviour at the pins in milliseconds and switching cycles but not the clocks of latency from a pin to an output, and leaves a few readings open, so the model runs candidate worlds of the control path - an early one (pin to logic 2 clocks, exact counts, the readings that act soonest) and a late one (9 clocks, counts plus one, the readings that act last), each with the switching cycle ended by the Osc_in rise and by its fall - and predicts an output only where all, and every candidate reading of that output, agree. PWM_out is Osc_in three clocks later (two edges after the one that samples it) cut to the ceiling plus one, PGOOD falls two clocks after PGOOD_comp (on the edge after the one that samples it low), MISO is 0 outside reads, and every output is 0 while rst_n_pin is low, in every world.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0; request 2: None turns, 0 in / 0 out, $0
