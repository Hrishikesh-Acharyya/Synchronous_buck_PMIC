# Shadow model of `soft_start` - 2026-12-17 - commit a92ea22

Scratch run: `2026-12-17_234723_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 4000 clocks each, 14393 values compared, 17633 left undefined (None), 6.7 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | not_modelled |
| C7 | param:MIN_ON_COUNTS | modelled |
| C8 | param:ON_TIME_W | not_modelled |
| C9 | port:pwm_sync | modelled |
| C10 | port:ss_active | modelled |
| C11 | port:run_active | modelled |
| C12 | port:cycles_per_step | modelled |
| C13 | port:max_on_limit | modelled |
| C14 | port:max_on_counts | modelled |
| C15 | port:SS_done | modelled |

- C1: "Generates the ramping on-time count ceiling used during soft start." - max_on_counts is the ceiling; its ramp is C2.

- C2: "Counts switching cycles of the incoming PWM and widens max_on_counts by one clk count every cycles_per_step cycles, from MIN_ON_COUNTS up to max_on_limit, then asserts SS_done." - In S_SS (ss_active high, run_active low) the ceiling starts at MIN_ON_COUNTS on the first clock after a clock in another state (or a reset). Switching cycles run pwm_sync fall to fall (C9); the first fall in S_SS starts the first whole cycle, and the fall that completes cycles_per_step whole cycles at the present level adds one to max_on_counts on that clock, until it equals max_on_limit. SS_done is 1 in S_SS from the clock the ceiling reaches max_on_limit, 0 in S_SS before. A max_on_limit that changes during S_SS is not covered: both outputs None until a clock in another state.

- C3: "The ceiling is held through S_RUN as a digital backstop sitting above the 70% analog duty clamp," - On a clock with run_active high (ss_active low) max_on_counts keeps the value it had on the clock before; None when that value is unknown (S_RUN straight after a reset, or after a stretch the contract does not cover). SS_done is None in S_RUN: the contract does not say what it shows there.

- C4: "resets to the floor in any other state so that a hiccup retry always re-ramps." - On a clock with ss_active and run_active both low, max_on_counts is MIN_ON_COUNTS on that clock, and the next S_SS starts a new ramp. SS_done is None there: the contract does not say what it shows outside S_SS.

- C5: "A max_on_limit lowered during S_RUN is therefore applied at the next ramp, not under the running loop;" - max_on_limit is not read in S_RUN; the held ceiling stays whatever the limit does (C3).

- C6: "the held ceiling passed reg_file's downward-only clamp when it was reached, so it is never above the safe maximum." - A claim about reg_file's clamp on max_on_limit, outside this module; the profile keeps max_on_limit in range.

- C7: "MIN_ON_COUNTS: starting on-time ceiling in clk counts" - The floor of C2 and C4, the parameter value the unit was built with.

- C8: "ON_TIME_W: width of the on-time ceiling bus" - An elaboration fact; the profile keeps max_on_limit well inside the bus.

- C9: "synchronised raw PWM from the analog modulator" - A switching cycle boundary is a pwm_sync fall: 1 at the previous rising clock edge, 0 at this one (the package says counters re-reference to pwm_fall). No fall is seen on the first clock after a reset.

- C10: "high only while the supervisor is in S_SS" - High (with run_active low) is S_SS, where the ramp of C2 runs. A clock with ss_active and run_active both high is no supervisor state: both outputs None from it until a clock in another state. S_SS entered straight from S_RUN is not covered either (the contract says only that other states reset the ceiling): None likewise.

- C11: "high only while the supervisor is in S_RUN" - High (with ss_active low) is S_RUN, where the ceiling is held (C3).

- C12: "switching cycles held at each ceiling before widening" - The number of whole switching cycles each level is held (C2), as sampled at the fall that may widen it; a level already held at least that many cycles widens at the next fall.

- C13: "final target, from reg_file" - The top of the ramp of C2, sampled each clock in S_SS; not read in S_RUN (C5).

- C14: "on-time ceiling count handed to pwm_mask" - The ceiling of C2 to C4.

- C15: "ramp has reached MAX_ON_COUNTS" - Read with C2 ('then asserts SS_done'): 1 in S_SS once the ceiling equals max_on_limit, 0 in S_SS before; None outside S_SS and in reset.

## Divergence classes in the last harness run

| Class | Clocks | Episodes | Seeds | Verdict | Clause |
|---|---:|---:|---|---|---|
| `SS_done/model0_rtl1` | 87 | 10 | 2, 3, 4 | contract_ambiguity | C12 |
| `SS_done/model1_rtl0` | 439 | 1 | 2 | design_bug | C2 |
| `max_on_counts/value` | 1178 | 57 | 1, 2, 3, 4 | design_bug | C2 |

## Candidate change requests for the designer - nothing was changed, the RTL stays the specification until the designer decides

- `max_on_counts/value` - **design_bug**, clause C2: "widens max_on_counts by one clk count every cycles_per_step cycles, from MIN_ON_COUNTS up to max_on_limit, then asserts SS_done.". Two RTL behaviours, 1178 clocks in 57 episodes, all four seeds. (1) The ramp stops when cycles_per_step is lowered during S_SS: seed 2, S_SS from clock 2616, cycles_per_step written 4 -> 3 at 2636 and 3 -> 1 at 2680 with the ceiling at 14 and max_on_limit 23; the RTL then holds max_on_counts at 14 through about 52 further pwm_sync falls (2689 to 3203, 515 clocks) until ss_active drops at 3204, never widening and never reaching max_on_limit or asserting SS_done, while one count every cycle is due (the model reaches 23 at 2765). The RTL behaves as if it compares its cycle count for equality with cycles_per_step, so a count already past a lowered value never matches until the counter wraps; at the real width (CYC_STEP_W 7) a write from 64 down to 16 could stall a level for over a hundred switching cycles, so soft start overstays and the supervisor waits for an SS_done that comes late. This part breaks C2 and C12 outright. (2) The other 56 episodes are one switching cycle each: The RTL counts the switching cycles of the first level from the clock S_SS begins, the partial cycle included, and widens on the cycles_per_step-th pwm_sync fall seen in S_SS; the model holds each level for cycles_per_step whole cycles, the first fall in S_SS starting the first, and widens one fall later. After the first step both hold each level for exactly cycles_per_step falls, so the RTL stays one switching cycle ahead for the rest of the ramp and every step is a one-cycle episode. Seed 1: ss_active rises at clock 2377 with cycles_per_step 3 and max_on_limit 22, pwm_sync falls at 2381, 2393 and 2400, and the RTL shows max_on_counts 12 -> 13 at 2400, after 2 whole switching cycles and 4 clocks at the floor; the model widens at 2412. Part (2) alone is a question of where the first level's cycle count starts (see SS_done/model0_rtl1, a contract_ambiguity in C12); part (1) is the bug.
- `SS_done/model1_rtl0` - **design_bug**, clause C2: "widens max_on_counts by one clk count every cycles_per_step cycles, from MIN_ON_COUNTS up to max_on_limit, then asserts SS_done.". The same stall as part (1) of max_on_counts/value: seed 2, the ceiling stuck at 14 after cycles_per_step is lowered from 3 to 1 at clock 2680; the model reaches max_on_limit 23 at 2765 and asserts SS_done, the RTL never does, and SS_done stays 0 for 439 clocks (2765 to 3203) until ss_active drops. One episode.
- `SS_done/model0_rtl1` - **contract_ambiguity**, clause C12: "switching cycles held at each ceiling before widening". 87 clocks in 10 episodes, seeds 2, 3 and 4, each the last step of a ramp arriving one switching cycle earlier in the RTL, so SS_done rises one cycle earlier. Seed 3, clock 665: cycles_per_step 3, max_on_limit 17, the RTL widens 16 -> 17 and raises SS_done on the pwm_sync fall at 665, the model on the next fall. The cause is where the count of the first level starts. Reading 1 (the model): each ceiling is held for cycles_per_step whole switching cycles, fall to fall, so the partial cycle in which S_SS began does not count. Reading 2 (the RTL): cycles are counted from the clock S_SS begins, the partial one included - defensible because the ceiling already sat at the floor before S_SS (C4), so the floor has been 'held' for longer than the S_SS time. The RTL counts the switching cycles of the first level from the clock S_SS begins, the partial cycle included, and widens on the cycles_per_step-th pwm_sync fall seen in S_SS; the model holds each level for cycles_per_step whole cycles, the first fall in S_SS starting the first, and widens one fall later. After the first step both hold each level for exactly cycles_per_step falls, so the RTL stays one switching cycle ahead for the rest of the ramp and every step is a one-cycle episode. Seed 1: ss_active rises at clock 2377 with cycles_per_step 3 and max_on_limit 22, pwm_sync falls at 2381, 2393 and 2400, and the RTL shows max_on_counts 12 -> 13 at 2400, after 2 whole switching cycles and 4 clocks at the floor; the model widens at 2412. The same convention as the pgood_gen finding. Not a safety question here (the ramp ends at most one switching cycle early), so it is a wording change: say 'cycle boundaries' or say where the first level's count starts.

Agent's note: Written from the contract alone. The contract never states either output in reset, so the model returns None for both on every clock that samples rst_n low. Readings taken where the contract is not exact: a switching cycle is pwm_sync fall to fall; each level is held for cycles_per_step whole cycles, the first fall in S_SS starting the first; a level already held at least cycles_per_step cycles widens at the next fall; SS_done is 1 in S_SS once the ceiling equals max_on_limit and is None outside S_SS; the ceiling is MIN_ON_COUNTS on any clock outside S_SS and S_RUN and is held in S_RUN. Left undefined (None) until a clock in another state: a clock with ss_active and run_active both high, S_SS entered straight from S_RUN, and a max_on_limit changed during S_SS. Round 2: the model is unchanged; three classes, two of them one design_bug against C2 (the ramp stalls when cycles_per_step is lowered during S_SS) and one a contract_ambiguity in C12 (where the first level's cycle count starts), which also makes up most episodes of max_on_counts/value.

Agent use - a cloud agent session standing in for the repo agent command (see command.txt) - (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0; request 2: None turns, 0 in / 0 out, $0
