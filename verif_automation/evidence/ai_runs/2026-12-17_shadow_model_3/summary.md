# Shadow model of `strike_counter` - 2026-12-17 - commit 6a717c3

Scratch run: `2026-12-17_232216_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 3000 clocks each, 14706 values compared, 9316 left undefined (None), 6.3 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | not_modelled |
| C5 | description | modelled |
| C6 | description | not_modelled |
| C7 | port:pwm_sync | modelled |
| C8 | param:CLEAN_RUN_W | not_modelled |
| C9 | param:STRIKE_W | modelled |
| C10 | port:hiccup_active | modelled |
| C11 | port:run_active | modelled |
| C12 | port:window_trip | modelled |
| C13 | port:max_strikes | modelled |
| C14 | port:clean_run_target | modelled |
| C15 | port:strike_level | modelled |
| C16 | port:latch_assert | modelled |

- C1: "Counts hiccup retries and gives up after MAX_STRIKES." - strike_level counts entries into S_HICCUP (C2); giving up is latch_assert (C3).

- C2: "Each entry into the hiccup state is one strike" - A clock that samples hiccup_active high after one that sampled it low adds one to strike_level just after that edge; the first clock after a reset counts as coming from outside S_HICCUP. A strike past the top of the strike_level bus is not covered by the contract, so both outputs are None from then until a clean run or a reset.

- C3: "reaching MAX_STRIKES asserts latch_assert to trip the SCR protection latch" - latch_assert is 1 on every clock on which strike_level is at or above max_strikes, 0 otherwise.

- C4: "the strike level sets the cool-down interval in hiccup_timer" - What hiccup_timer does with strike_level; outside this module.

- C5: "A sustained fault-free period in S_RUN clears the count" - A clean run is a stretch of clocks with run_active high, hiccup_active low and window_trip low; it counts switching cycles boundary to boundary (pwm_sync falling, C7), and the boundary that completes clean_run_target whole cycles sets strike_level to 0 on that clock. Any clock that breaks the clean run starts the count again.

- C6: "so unrelated transients separated in time cannot accumulate into a permanent shutdown." - The reason for C5; nothing further at the ports.

- C7: "synchronised raw PWM, for the cycle boundary" - A cycle boundary is a falling edge of pwm_sync: 1 at the previous rising clock edge, 0 at this one (the package says counters re-reference to pwm_fall). No boundary is seen on the first clock after reset.

- C8: "fault-free switching cycle counter width;" - An elaboration fact; it confirms that the clean run counts switching cycles, as C5 models.

- C9: "width of the strike level bus, must match hiccup_timer" - Sets the largest strike_level the bus can show, 2**STRIKE_W - 1 (see C2 for a strike beyond it).

- C10: "high only while the supervisor is in S_HICCUP" - Its rising edge, as sampled, is the entry of C2. A clock with hiccup_active and run_active both high is no supervisor state, so the contract does not cover it: from such a clock both outputs are None until a reset or a completed clean run (C5) makes the count a known 0 again.

- C11: "high only while the supervisor is in S_RUN" - High is 'in S_RUN' for the clean run of C5; both high with hiccup_active is handled as in C10.

- C12: "running fault window exceeded" - High is a fault: it breaks the clean run of C5.

- C13: "hiccup entries permitted before latch assertion" - The threshold of C3, as sampled on each clock.

- C14: "How many cycles no strikes" - The length of the clean run of C5, in whole switching cycles. The contract does not say what a target changed during a clean run does, so a non-zero strike count is unknown (outputs None) from such a change, and the clean run is counted again from it against the new target.

- C15: "strikes accumulated, sets the cool-down" - The count of C2, cleared by C5.

- C16: "MAX_STRIKES reached, trip the latch" - As C3.

## Divergence classes in the last harness run

| Class | Clocks | Episodes | Seeds | Verdict | Clause |
|---|---:|---:|---|---|---|
| `latch_assert/model0_rtl1` | 1064 | 12 | 1, 2, 4 | contract_ambiguity | C3 |
| `strike_level/value` | 97 | 6 | 1, 3, 4 | design_bug | C5 |

## Candidate change requests for the designer - nothing was changed, the RTL stays the specification until the designer decides

- `strike_level/value` - **design_bug**, clause C5: "A sustained fault-free period in S_RUN clears the count". Two RTL behaviours, both at the clean-run clear. (1) A fault-free period in S_RUN does not clear the count at all once clean_run_target is lowered below the cycles already counted: seed 3, run_active high and window_trip low from clock 1843 with clean_run_target 7, pwm_sync falling at 1850, 1862, 1872, 1885, 1896; the target is written to 1 at 1898; the run stays clean through falls at 1912, 1921, 1930, 1939, 1946, 1961, 1968, 1976 and the RTL keeps strike_level=1 for 60 clocks (1921 to 1980, about eight switching cycles at target 1) until the reset at 1981. The model clears at 1921, one whole cycle after the change. The RTL behaves as if it compares its running count for equality with the target, so a count already past a lowered target never matches until the counter wraps; at the real widths (CLEAN_RUN_W 19) that can add about a second before the strikes clear. (2) In the other 5 episodes (seeds 1 and 4, 37 clocks) the RTL clears early: it counts pwm_sync falls from the first clock of the clean run, the partial first cycle and a fall on that very clock included, and clears on the clock after the clean_run_target-th fall. Seed 4: run_active rises at 196 on the same clock as a pwm_sync fall, clean_run_target is 1, and the RTL shows strike_level 1 -> 0 at 197, after 2 clocks in S_RUN rather than a switching cycle ('How many cycles no strikes', C14); seed 1: clean from 566, target 3, falls at 570, 577, 588, RTL clears at 589 after 2 whole cycles plus a part. (2) alone is a question of how C14 counts cycles - the same convention as the pgood_gen finding - but (1) breaks C5 outright. The round-1 run of this class also held episodes on clocks with hiccup_active and run_active both high, which the model predicted through: that part was a model error, fixed in this round by leaving those stretches undefined.
- `latch_assert/model0_rtl1` - **contract_ambiguity**, clause C3: "reaching MAX_STRIKES asserts latch_assert". The contract says reaching MAX_STRIKES asserts latch_assert, and that a clean run clears the count (C5), but not whether latch_assert falls again when the count is cleared below max_strikes. Reading 1 (the model): latch_assert is 'MAX_STRIKES reached' (C16) as a level, strike_level >= max_strikes, so it drops when the count is cleared. Reading 2 (the RTL): once asserted it is held until reset, which fits 'gives up after MAX_STRIKES' (C1) and a latch trip. Seed 1: max_strikes 1, strike_level 3, the clean run clears the count (RTL at 589, model at 598) and the RTL keeps latch_assert=1 with strike_level=0 until the next reset; 12 episodes, 1064 clocks, seeds 1, 2 and 4, every one with strike_level cleared and latch_assert still 1.

## Model errors the agent found and fixed during the run

- `latch_assert/model1_rtl0`: Round 1, seed 3, clock 254: the model predicted latch_assert=1 on a clock with hiccup_active and run_active both high (a strike on top of a count the RTL had already cleared early, see strike_level/value). No supervisor state has both high, so the contract does not cover that clock; the model now returns None from such a clock until a reset or a completed clean run, and the class is gone.

Agent's note: Written from the contract alone. The contract never states either output's value in reset, so the model returns None for both on every clock that samples rst_n low, and starts from strike_level 0 after it. Readings taken where the contract is not exact: an entry is hiccup_active sampled high after low; the clean run counts whole switching cycles (pwm_sync falling to falling) with run_active high, window_trip low and no strike, and clears strike_level on the boundary that completes clean_run_target cycles; latch_assert is strike_level >= max_strikes; a strike past the top of the bus leaves both outputs None until cleared or reset. Also not covered by the contract, and left undefined (None) until a reset or a completed clean run: any clock that samples hiccup_active and run_active both high, which no supervisor state does (the profile's generators are independent), and a clean_run_target changed during a clean run with strikes outstanding. Round 2: the model leaves those stretches undefined; two classes remain, a design_bug against C5 and a contract_ambiguity in C3.

Agent use - a cloud agent session standing in for the repo agent command (see command.txt) - (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0; request 2: None turns, 0 in / 0 out, $0
