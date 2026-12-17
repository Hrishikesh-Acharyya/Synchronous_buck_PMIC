# Shadow model of `pwm_mask` - 2026-12-17 - commit a92ea22

Scratch run: `2026-12-17_234848_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 15649 values compared, 366 left undefined (None), 6.6 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | modelled |
| C7 | description | not_modelled |
| C8 | param:ON_TIME_W | not_modelled |
| C9 | port:pwm_sync | modelled |
| C10 | port:max_on_counts | modelled |
| C11 | port:pwm_out | modelled |

- C1: "Per-cycle on-time limiter." - pwm_out is pwm_sync with each pulse cut at the ceiling (C2 to C6).

- C2: "Counts clk ticks for the duration of each incoming PWM pulse and truncates that pulse once the count reaches max_on_counts," - A pulse is a run of clocks that sample pwm_sync high; its count starts at 0 on its first clock and adds one each clock after; pwm_out is cut once the count has passed max_on_counts (C5, C6). A max_on_counts that changes during a pulse is not covered: pwm_out is None from that clock until pwm_sync is sampled low.

- C3: "re-arming on the low phase of the next switching cycle." - Any clock that samples pwm_sync low re-arms the block: the next high clock starts a new pulse with a count of 0.

- C4: "The block can only shorten a pulse, never extend one, so the analog modulator keeps control whenever it commands less than the ceiling." - pwm_out is 0 on every clock that samples pwm_sync low, and equals pwm_sync on the same clock while the pulse is allowed, so a pulse shorter than the ceiling passes whole.

- C5: "Enforced on-time is max_on_counts + 1 clk." - A pulse longer than the ceiling shows pwm_out high for exactly max_on_counts + 1 clocks, from its first clock, then 0 until pwm_sync is sampled low.

- C6: "pulse_allowed is decided from the pre-edge run_counter, so it clears one clock after the ceiling is reached." - The count before the edge (0 on the first clock of a pulse) is compared with max_on_counts: allowed while it is at most max_on_counts, so the clock after the count reaches the ceiling is the first one cut, as C5.

- C7: "Fixed offset, measured, not an error — account for it when setting MIN_ON_COUNTS / MAX_ON_COUNTS in soft_start." - Advice to the designer of soft_start; nothing further at these ports beyond C5.

- C8: "ON_TIME_W: width of the on-time ceiling bus, must match soft_start" - An elaboration fact; the profile keeps max_on_counts well inside the bus.

- C9: "synchronised raw PWM from the analog modulator" - The pulses of C2, sampled each clock. A pulse already high on the first clock after a reset began unseen, so pwm_out is None until pwm_sync is sampled low.

- C10: "on-time ceiling count from soft_start" - The ceiling of C2, C5 and C6, sampled on the first clock of each pulse; a change during the pulse leaves pwm_out None until the low phase.

- C11: "truncated PWM to the gate driver" - As C2 to C6; None while rst_n is sampled low, since the contract never states it in reset.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. The contract never states pwm_out in reset, so the model returns None on every clock that samples rst_n low. Readings taken where the contract is not exact: pwm_out follows pwm_sync on the same clock (it may only shorten a pulse, never extend it); a pulse is allowed for max_on_counts + 1 clocks counted from its first high clock and cut from the next until pwm_sync is sampled low. Left undefined (None) until pwm_sync is sampled low: a pulse during which max_on_counts changes, and a pulse already high on the first clock after a reset.

Agent use - a cloud agent session standing in for the repo agent command (see command.txt) - (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
