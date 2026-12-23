# Shadow model of `pwm_stats` - 2026-12-21 - commit 87355f9

Scratch run: `2026-12-21_015548_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 30530 values compared, 1492 left undefined (None), 8.3 s.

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
| C9 | description | modelled |
| C10 | description | not_modelled |
| C11 | port:duty_count | modelled |
| C12 | port:prev_period | modelled |

- C1: "Measures the length of each switching period in clk counts and the length of the high phase within it, and exports both for the previous complete period." - One counter runs from each rise of pwm_sync; prev_period takes it at the next rise and duty_count at the fall.

- C2: "The period is measured rather than assumed because the analog oscillator drifts from its nominal 111.1 clk ticks with temperature and component tolerance." - Rationale; the model measures whatever period the stimulus gives.

- C3: "Exports raw clock counts rather than a computed duty cycle." - Both outputs are clock counts.

- C4: "Both outputs describe the previous complete period and are captured from the same counter run, so they are always consistent with each other." - Both are taken from the one counter that restarts at each rise.

- C5: "Data is therefore one switching cycle old: the period is only known once it has ended." - prev_period changes only on the rise that ends a period.

- C6: "Note: both values read one count below the true clock counts, because the counter enters each period at zero; the host can add one to each." - The counter is zero just after the rise edge and each output takes the counter as it was before its capturing edge, so a period of P clocks with H sampled high reads P-1 and H-1.

- C7: "Note: they are a matched pair only from a pwm_sync rise to the next fall. From a fall to the next rise duty_count already holds the period in progress while prev_period holds the one before; reg_file reads both live (DUTY_COUNT, PREV_PERIOD) with no snapshot, so a host read can pair values from different periods." - duty_count is captured at the fall (the period in progress), prev_period at the rise (the period just ended).

- C8: "The period counter saturates at all-ones rather than wrapping." - The counter stops at 2**CNT_W - 1; an output captured from it then reads all-ones.

- C9: "All-ones is a value a correct period can never produce, so it reads as out-of-range instead." - As C8.

- C10: "Telemetry only. Drives no control path and takes no part in any protection timing." - A statement about the system around the unit, not visible at its ports.

- C11: "duty_count: keeps track of number of clock ticks the PWM was high for" - As C6 and C7: captured from the counter at each fall.

- C12: "prev_period: Stores the previous period length for calculations" - As C6 and C7: captured from the counter at each rise.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: a period runs from rise to rise of pwm_sync, an edge being seen on the clock that samples the new level; the counter is zero just after the rise and saturates at all-ones; duty_count takes the counter at the fall and prev_period at the rise, each as it stood before that edge. Left undefined (None): both outputs while rst_n is sampled low, and each output after a reset until it is first captured from a counter started at a rise seen after the reset, since the values in reset and the counter after it are never stated.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
