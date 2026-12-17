# Shadow model of `pgood_gen` - 2026-12-17 - commit 6a717c3

Scratch run: `2026-12-17_232150_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 2000 clocks each, 7986 values compared, 27 left undefined (None), 5.5 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | not_modelled |
| C4 | description | modelled |
| C5 | param:PGOOD_DELAY_CYCLES | modelled |
| C6 | param:PGOOD_DELAY_CYCLES | not_modelled |
| C7 | param:PGOOD_DELAY_W | not_modelled |
| C8 | port:pwm_sync | modelled |
| C9 | port:pgood_comp | modelled |
| C10 | port:run_active | modelled |

- C1: "Asserts PGOOD once the output comparator has reported a good rail continuously for a qualifying period while the supervisor is regulating" - Counts switching-cycle boundaries (pwm_sync falling, C8) seen while pgood_comp and run_active have both been high on every clock since the count began; PGOOD rises on the clock whose boundary completes PGOOD_DELAY_CYCLES whole cycles, and holds while the condition holds.

- C2: "drops it immediately when either condition fails" - On any clock that samples pgood_comp or run_active low, PGOOD is 0 just after that edge and the count restarts from zero.

- C3: "PGOOD drives the changeover that moves the secondary analog circuitry off the input LDO and onto the converter's own output" - What PGOOD drives outside the module; nothing at this module's ports.

- C4: "so assertion is deliberately slow and deassertion deliberately immediate" - The same behaviour as C1 (slow, qualified assertion) and C2 (deassertion on the failing clock).

- C5: "switching cycles the rail must be continuously good before PGOOD asserts." - The qualifying period of C1, in whole switching cycles, taken from the built parameter value.

- C6: "Overridden far below the default in simulation." - A note on how the parameter is set; the model takes whatever value the unit was built with.

- C7: "width of the qualifying counter, derived so a call-site override cannot truncate it" - An elaboration fact about the counter's width; the model's count is unbounded, so it is never truncated either.

- C8: "synchronised raw PWM, for the cycle boundary" - A cycle boundary is a falling edge of pwm_sync: 1 at the previous rising clock edge, 0 at this one (the package says counters re-reference to pwm_fall). No boundary is seen on the first clock after reset, whose previous sample is unknown.

- C9: "synchronised output comparator, high when the rail is above threshold" - pgood_comp high is the good rail of C1.

- C10: "high only while the supervisor is in S_RUN" - run_active high is 'the supervisor is regulating' of C1.

## Divergence classes in the last harness run

| Class | Clocks | Episodes | Seeds | Verdict | Clause |
|---|---:|---:|---|---|---|
| `PGOOD/model0_rtl1` | 176 | 12 | 1, 2, 3, 4 | design_bug | C5 |

## Candidate change requests for the designer - nothing was changed, the RTL stays the specification until the designer decides

- `PGOOD/model0_rtl1` - **design_bug**, clause C5: "switching cycles the rail must be continuously good before PGOOD asserts.". The RTL raises PGOOD one switching cycle early, on the PGOOD_DELAY_CYCLES-th falling edge of pwm_sync counted from the clock the condition began, so the partial cycle in which the rail became good counts as a whole one. Seed 1: pgood_comp rises (run_active already high) at clock 752, pwm_sync falls at 755, 762, 779 and 789, and the RTL shows PGOOD=1 at 789, after 37 clocks of good rail - 3 whole switching cycles and 3 clocks - when PGOOD_DELAY_CYCLES is 4. The model asserts at the next boundary (here 4 whole cycles), so each episode lasts one PWM period: 12 episodes, 176 clocks, all four seeds, every one with the same shape (the RTL on the 4th boundary, the model on the 5th); the RTL never asserts later than the model and always drops PGOOD on the failing clock. The shortfall is up to one switching cycle (all of it when the condition starts just before a boundary), so the rail can be good for less than PGOOD_DELAY_CYCLES switching cycles when PGOOD asserts, and the secondary circuitry is handed over early. Either count one more boundary (wait for PGOOD_DELAY_CYCLES whole cycles) or reword C5 to say 'cycle boundaries'.

Agent's note: Written from the contract alone. The contract never states PGOOD's value in reset, so the model returns None on every clock that samples rst_n low and starts from PGOOD 0 with an empty count after it. Readings taken where the contract is not exact: the cycle boundary is pwm_sync falling; the qualifying period is PGOOD_DELAY_CYCLES whole switching cycles, boundary to boundary, so the partial cycle in which the condition starts does not count. Round 2: the model is unchanged; its one divergence class is a design_bug against C5. Also seen: the package's PGOOD_DELAY_W text says the counter saturates at all-ones so the realised delay is 2**PGOOD_DELAY_W cycles, but with PGOOD_DELAY_CYCLES=4 and PGOOD_DELAY_W=3 the RTL asserts on the 4th boundary, not after 8 cycles; that package text looks out of date.

Agent use - a cloud agent session standing in for the repo agent command (see command.txt) - (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0; request 2: None turns, 0 in / 0 out, $0
