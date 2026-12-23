# Shadow model of `soft_start` - 2026-12-21 - commit 3cb891b

Scratch run: `2026-12-21_015302_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 31813 values compared, 219 left undefined (None), 11.1 s.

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
| C9 | param:MIN_ON_COUNTS | modelled |
| C10 | param:ON_TIME_W | modelled |
| C11 | port:pwm_sync | modelled |
| C12 | port:ss_active | modelled |
| C13 | port:run_active | modelled |
| C14 | port:cycles_per_step | modelled |
| C15 | port:max_on_limit | modelled |
| C16 | port:max_on_counts | modelled |
| C17 | port:SS_done | modelled |

- C1: "Generates the ramping on-time count ceiling used during soft start." - max_on_counts is the ramp of C2 and C5.

- C2: "Counts switching cycles of the incoming PWM and widens max_on_counts by one clk count every cycles_per_step cycles, from MIN_ON_COUNTS up to max_on_limit, then asserts SS_done." - In S_SS each cycles_per_step-th pwm_sync fall widens the ceiling by one while it is below max_on_limit; SS_done rises once the ceiling is >= max_on_limit. Whether SS_done follows the ceiling after this edge or the registered one before it is not stated; both are kept (None on the clock where they differ). Whether SS_done, once set in S_SS, stays set or is recomputed (the ramp going on if the limit is raised again) is not stated; both are kept.

- C3: "The ceiling is held through S_RUN as a digital backstop sitting above the 70% analog duty clamp, and resets to the floor in any other state so that a hiccup retry always re-ramps." - On a clock with run_active 1 the ceiling and SS_done keep their values whatever max_on_limit does; on a clock with neither ss_active nor run_active the ceiling is MIN_ON_COUNTS. The analog clamp is outside this module.

- C4: "A max_on_limit lowered during S_RUN is therefore applied at the next ramp, not under the running loop; the held ceiling passed reg_file's downward-only clamp when it was reached, so it is never above the safe maximum." - No clamp in S_RUN (C3); the next ramp ramps to the limit then sampled. reg_file's clamp is outside this module.

- C5: "The ceiling widens on every cycles_per_step-th pwm_sync falling edge counted from the first clock of S_SS, so the partial first cycle counts toward the first step." - A fall is a clock with pwm_sync 0 whose previous sample was 1 (both values tried after a reset); falls are counted from the first clock with ss_active 1, and the cycles_per_step-th widens the ceiling and restarts the count. Whether a fall on that very first clock counts (the delayed copy may be cleared outside S_SS) and whether the widening shows at the edge of that fall or one edge later are not stated; all are kept, None where they differ.

- C6: "cycles_per_step changes only in S_OFF (reg_file), and S_SS is entered only from S_OFF or S_HICCUP, where the step count is cleared, so it is stable through a ramp." - The step count is 0 on every clock with neither state active; cycles_per_step is used as sampled.

- C7: "SS_done is held with the ceiling through S_RUN; in reset and in any state other than S_SS and S_RUN it is 0 and the ceiling is MIN_ON_COUNTS." - In reset and on clocks with neither state active: SS_done 0, max_on_counts MIN_ON_COUNTS; in S_RUN both held (C3). Since S_RUN holds SS_done and is entered only after a completed ramp (the profile), a reading whose SS_done is still 0 on the first clock of S_RUN is dropped for that ramp (unless every reading has it 0); every reading is taken up again outside S_SS and S_RUN.

- C8: "A max_on_limit lowered below the ceiling during S_SS clamps it and ends the ramp." - In S_SS a ceiling above max_on_limit becomes max_on_limit and SS_done rises (ceiling >= limit). The clamp is kept at the edge that samples the lowered limit and one edge later; None where they differ.

- C9: "MIN_ON_COUNTS: starting on-time ceiling in clk counts" - The floor: the ceiling in reset, outside S_SS and S_RUN, and at the start of a ramp (12 in this build).

- C10: "ON_TIME_W: width of the on-time ceiling bus" - max_on_counts is ON_TIME_W bits; the ramp stops at max_on_limit, which fits the same width.

- C11: "synchronised raw PWM from the analog modulator" - Its falls are the switching cycles counted (C5).

- C12: "high only while the supervisor is in S_SS" - ss_active 1 is S_SS, where the ramp runs.

- C13: "high only while the supervisor is in S_RUN" - run_active 1 is S_RUN, where ceiling and SS_done hold.

- C14: "switching cycles held at each ceiling before widening" - The number of falls per widening (C5).

- C15: "final target, from reg_file" - The ramp's end and the S_SS clamp (C2, C8), as sampled on each clock.

- C16: "on-time ceiling count handed to pwm_mask" - As C2-C8; MIN_ON_COUNTS in reset.

- C17: "ramp has reached MAX_ON_COUNTS" - Read as the ceiling having reached max_on_limit (MAX_ON_COUNTS being that register's default), as C2; 0 in reset.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone, without the RTL, checker or testbench. The model is the contract's ramp: in S_SS a count of pwm_sync falls from the first clock of S_SS widens the ceiling by one every cycles_per_step falls up to max_on_limit, SS_done rises when the ceiling reaches the limit, a lowered limit clamps the ceiling in S_SS, both are held through S_RUN, and in reset and every other state SS_done is 0 and the ceiling MIN_ON_COUNTS. The readings the contract leaves open are kept as candidate states and an output is returned only where all agree: the clock of a widening, of SS_done after the ceiling, and of a clamp; SS_done held or recomputed once set in S_SS; whether a fall on S_SS's first clock counts; and pwm_sync's delayed copy after a reset. On the first clock of S_RUN a reading whose SS_done is still 0 is dropped for that ramp, as S_RUN holds a completed ramp; all readings come back outside S_SS and S_RUN.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
