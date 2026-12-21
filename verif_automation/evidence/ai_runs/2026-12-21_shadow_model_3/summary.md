# Shadow model of `strike_counter` - 2026-12-21 - commit c770798

Scratch run: `2026-12-21_015150_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 31182 values compared, 854 left undefined (None), 11.5 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | modelled |
| C7 | description | not_modelled |
| C8 | param:CLEAN_RUN_W | modelled |
| C9 | param:STRIKE_W | modelled |
| C10 | port:pwm_sync | modelled |
| C11 | port:hiccup_active | modelled |
| C12 | port:run_active | modelled |
| C13 | port:window_trip | modelled |
| C14 | port:max_strikes | modelled |
| C15 | port:clean_run_target | modelled |
| C16 | port:strike_level | modelled |
| C17 | port:latch_assert | modelled |

- C1: "Counts hiccup retries and gives up after MAX_STRIKES." - Summary of C2 and C6: strike_level counts hiccup entries and latch_assert sets when it reaches max_strikes.

- C2: "Each entry into the hiccup state is one strike; the strike level sets the cool-down interval in hiccup_timer, and reaching MAX_STRIKES asserts latch_assert to trip the SCR protection latch." - An entry is a clock with hiccup_active 1 whose previous sample was 0; strike_level steps by one. The clock the strike lands is not stated: at the edge that first sees hiccup_active high, or one edge later; both are kept, so strike_level is None on the one clock where they differ. 'Reaching' is kept as >= and as ==, compared only at a strike on the new level, every edge on the registered level, or every edge on the next level; latch_assert is None where these differ (in practice only after max_strikes moves). The hiccup_timer use of the level is outside this module.

- C3: "A sustained fault-free period in S_RUN clears the count, so unrelated transients separated in time cannot accumulate into a permanent shutdown." - strike_level goes to 0 when the clean run of C4 completes.

- C4: "The clean run counts pwm_sync falling edges from the first clock of a fault-free stretch in S_RUN (run_active high, window_trip low), so the partial first cycle counts (intended); the strikes clear once it equals clean_run_target." - cnt = 0 on every edge without run_active 1 and window_trip 0; on an edge with them, cnt + 1 if pwm_sync fell (previous sample 1, this one 0), a fall on the stretch's first edge included. The clear is kept at the edge where cnt becomes equal to clean_run_target, or one edge later from the registered cnt (gated by the fault-free condition, or not); strike_level is None on the clock where they differ. A strike and a clear on the same edge try both orders.

- C5: "clean_run_target changes only in S_OFF (reg_file), where run_active is low and the count is held at 0, so the equality compare can never be passed over." - The count is held at 0 whenever run_active is low (C4); the target is used as sampled each clock with an equality compare.

- C6: "latch_assert is set-only: once high it stays high until rst_n." - latch_assert is only ever set; it clears only in reset, where it is returned 0.

- C7: "rst_n_pin is wired to the latch's manual drain button, so the SCR and latch_assert always clear together." - Board wiring of the pin; at this module's ports it is C6's clear by rst_n.

- C8: "CLEAN_RUN_W: fault-free switching cycle counter width;" - The count never comes near 2**CLEAN_RUN_W (19 bits) in a run, so it is kept unbounded.

- C9: "STRIKE_W: width of the strike level bus, must match hiccup_timer" - strike_level is STRIKE_W bits; a level past the top is kept both saturating and wrapping (None where they differ). Matching hiccup_timer is an elaboration fact.

- C10: "synchronised raw PWM, for the cycle boundary" - A switching cycle boundary is a pwm_sync fall (C4), found against the previous sample; that sample's value after a reset is not stated, so both are tried.

- C11: "high only while the supervisor is in S_HICCUP" - A rise of hiccup_active is an entry into S_HICCUP (C2). Its previous sample after a reset is not stated, so both values are tried (a reset released in S_HICCUP may or may not count as an entry).

- C12: "high only while the supervisor is in S_RUN" - run_active 1 is S_RUN for the clean run (C4).

- C13: "running fault window exceeded" - window_trip 1 ends the fault-free stretch (C4).

- C14: "MAX_STRIKES: hiccup entries permitted before latch assertion" - The level compared with max_strikes as sampled on each clock (C2).

- C15: "How many cycles no strikes" - The clean-run target of C4, as sampled on each clock.

- C16: "strikes accumulated, sets the cool-down" - As C2-C4; None during reset (its reset value is not stated), 0 after a reset.

- C17: "MAX_STRIKES reached, trip the latch" - As C2 and C6; 0 during reset.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone, without the RTL, checker or testbench. The model counts hiccup entries, sets the set-only latch at max_strikes, and clears the level on a clean run of pwm_sync falls from the first clock of a fault-free stretch in S_RUN. The readings the contract leaves open are kept as candidate states and an output is returned only where all agree: the clock a strike lands (0 or 1 after the entry is seen), the clock of the clean-run clear (as the count becomes equal, or one edge later, gated or not), the compare behind 'reaching MAX_STRIKES' (>= or ==; at a strike, on the registered or on the next level), saturation past the bus top, a strike and a clear on one edge, and the delayed copies' values after a reset. strike_level is None in reset and 0 after; latch_assert 0 in reset.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
