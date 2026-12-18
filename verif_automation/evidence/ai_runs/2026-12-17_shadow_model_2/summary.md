# Shadow model of `hiccup_timer` - 2026-12-17 - commit 6a717c3

Scratch run: `2026-12-17_232206_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 3000 clocks each, 10390 values compared, 1626 left undefined (None), 6.0 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | not_modelled |
| C4 | description | modelled |
| C5 | description | not_modelled |
| C6 | param:STRIKE_W | not_modelled |
| C7 | param:TIMER_W | not_modelled |
| C8 | port:hiccup_active | modelled |
| C9 | port:strike_level | modelled |
| C10 | port:base_clks | modelled |
| C11 | port:hiccup_done | modelled |

- C1: "Cool-down timer for the hiccup state." - The model times one cool-down for each stay in S_HICCUP (hiccup_active high, C8).

- C2: "Holds the gate driver off for a duration that doubles with each strike" - The duration is base_clks (C10) doubled once per strike: base_clks << strike_level, with strike_level and base_clks as sampled on the entry clock. The gate driver itself is not a port of this module; only the duration is modelled.

- C3: "so a fault that keeps recurring is given progressively longer to clear before the next retry." - The reason for the doubling; nothing further at the ports.

- C4: "Asserts hiccup_done when the interval has elapsed" - hiccup_done is 1 on every clock in S_HICCUP on which at least the interval of C2 has passed since the entry clock (the entry clock is 0 clocks elapsed), and 0 before that. If strike_level or base_clks changes during the cool-down, the contract does not say which value counts, so hiccup_done is None for the rest of that cool-down.

- C5: "which is what releases the supervisor from S_HICCUP back to S_SS." - What the supervisor does with hiccup_done; outside this module.

- C6: "width of the strike level input" - An elaboration fact; the model takes strike_level as the number the harness gives.

- C7: "width of the cool-down counter, sized for the longest interval" - An elaboration fact; the model's count is unbounded, which agrees with a counter sized never to overflow.

- C8: "high only while the supervisor is in S_HICCUP" - The first clock that samples hiccup_active high is the entry into S_HICCUP and starts the interval; a clock that samples it low ends the cool-down, and hiccup_done is 0 outside S_HICCUP, where no cool-down is running.

- C9: "strikes accumulated so far" - The number of doublings in C2.

- C10: "cool-down for strike level 0" - The interval in clocks at strike level 0 (the package says the interval is in clocks, not switching cycles).

- C11: "cool-down interval has elapsed" - As C4.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. The contract never states hiccup_done's value in reset, so the model returns None on every clock that samples rst_n low. Readings taken where the contract is not exact: the interval is base_clks << strike_level clocks, timed from the first clock that samples hiccup_active high; hiccup_done is 0 outside S_HICCUP; a strike_level or base_clks that changes during a cool-down leaves hiccup_done None for the rest of it.

Agent use - a cloud agent session standing in for the repo agent command (see command.txt) - (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
