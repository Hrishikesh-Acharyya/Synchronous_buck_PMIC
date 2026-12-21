# Shadow model of `pgood_gen` - 2026-12-21 - commit b86e6a6

Scratch run: `2026-12-21_015351_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 2000 clocks each, 7931 values compared, 82 left undefined (None), 7.7 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | not_modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | param:PGOOD_DELAY_CYCLES | modelled |
| C5 | param:PGOOD_DELAY_CYCLES | not_modelled |
| C6 | param:PGOOD_DELAY_CYCLES | modelled |
| C7 | param:PGOOD_DELAY_W | not_modelled |
| C8 | port:pwm_sync | modelled |
| C9 | port:pgood_comp | modelled |
| C10 | port:run_active | modelled |
| C11 | port:PGOOD | modelled |

- C1: "Power-good indicator." - A title.

- C2: "Asserts PGOOD once the output comparator has reported a good rail continuously for a qualifying period while the supervisor is regulating, and drops it immediately when either condition fails." - good = pgood_comp and run_active. On any clock with good low PGOOD is 0 and the qualifying count restarts; PGOOD rises as C6 says and stays high while good stays high.

- C3: "PGOOD drives the changeover that moves the secondary analog circuitry off the input LDO and onto the converter's own output, so assertion is deliberately slow and deassertion deliberately immediate: a load must be handed back to the LDO before the rail collapses, not after." - Deassertion is on the same clock edge that samples good low; assertion waits for the qualifying count.

- C4: "PGOOD_DELAY_CYCLES: switching cycles the rail must be continuously good before PGOOD asserts." - N of C6, from the parameters (4 in this build).

- C5: "Overridden far below the default in simulation." - Elaboration fact; the value is taken from the parameters.

- C6: "PGOOD rises on the PGOOD_DELAY_CYCLES-th pwm_sync falling edge of an unbroken run with pgood_comp and run_active high, so the partial cycle in which the run began counts as the first (intended; up to one cycle short)." - A fall is a clock edge that samples pwm_sync 0 after a sample of 1. Falls seen while good is high are counted from 0 at the run's start, saturating at N; PGOOD is 1 once the count reaches N. Open readings kept as candidates (PGOOD None where they differ): the previous pwm_sync sample after a reset (0 or 1); PGOOD rising at the edge that sees the N-th fall or one clock later; a fall seen on the same clock the run begins counted or not.

- C7: "PGOOD_DELAY_W: width of the qualifying counter, derived so a call-site override cannot truncate it" - Elaboration fact: a counter width.

- C8: "synchronised raw PWM, for the cycle boundary" - Its falling edges are the cycle boundaries counted (C6).

- C9: "synchronised output comparator, high when the rail is above threshold" - One half of good (C2).

- C10: "high only while the supervisor is in S_RUN" - The other half of good (C2).

- C11: "power good, to the supply changeover and telemetry" - As C2 and C6; None in reset, whose value is not stated.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone, without the RTL, checker or testbench. good = pgood_comp and run_active; PGOOD is 0 whenever good is low, and rises on the PGOOD_DELAY_CYCLES-th pwm_sync fall of an unbroken good run, the partial first cycle counting. Readings the contract leaves open are kept as candidates (PGOOD None where they differ): the previous pwm_sync sample after reset, PGOOD rising at the detecting edge or a clock later, and a fall on the run's first clock counted or not. PGOOD's reset value is not stated (None in reset).

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
