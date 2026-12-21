# Trace-mined candidates judged for `hiccup_timer` - 2026-12-21 - commit 2775bfb

Scratch run: `2026-12-21_155652_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `cool_down_target >= 1` | 212013 | already_checked | a_contract_base_legal, a_contract_interval_fits, a_done_not_early | - |
| M2 | le | `strike_level <= cool_down_target` | 212013 | coincidence | - | - |
| M3 | le | `base_clks <= cool_down_target` | 212013 | already_checked | a_done_not_early, a_done_on_time, a_contract_interval_fits | - |
| M4 | le | `cool_counter <= cool_down_target` | 212013 | already_checked | a_done_on_time, a_contract_strike_settles, a_contract_base_legal | - |
| M5 | next | `!hiccup_active |=> !hiccup_done` | 66155 | already_checked | a_done_cleared_outside | - |
| M6 | holds_until | `hiccup_done, once true, ends only on the clock after !hiccup_active` | 101476 | already_checked | a_done_held | - |
| M7 | holds_until | `!hiccup_done, once true, ends only on the clock after hiccup_active` | 110537 | already_checked | a_done_cleared_outside | - |
| M8 | changes_with | `cool_down_target changes only on a clock where !hiccup_done` | 1929 | coincidence | - | - |
| M9 | changes_with | `cool_counter changes only on a clock where !hiccup_done` | 45066 | intended | - | needs a dut_ port: cool_counter |
| M10 | changes_need_input | `cool_down_target changes only within 0 clocks of a change of an input` | 1929 | already_checked | a_done_not_early, a_done_on_time | - |
| M11 | counter_step | `cool_counter steps only by hold, +1, clear to 0` | 44253 | intended | - | needs a dut_ port: cool_counter |
| M12 | counter_bound | `cool_counter tops out at 192: from there it only holds or clears` | 34 | coincidence | - | - |
| M13 | cond_eq | `hiccup_done -> cool_counter == cool_down_target` | 101476 | intended | - | needs a dut_ port: cool_counter, cool_down_target |
| M14 | after_reset | `!hiccup_done holds on the first 6 clocks after every reset release` | 130 | coincidence | - | - |

Verdicts: intended 3, already_checked 7, coincidence 4, looks_wrong 0

## Intended

- M9 `cool_counter changes only on a clock where !hiccup_done` (support 45066): The RTL's Purpose block promises it: 'The counter is held at target rather than reset, so a waveform distinguishes a finished cool-down from one that has just re-armed.' Once hiccup_done is high the count holds until S_HICCUP is left (and its clear lands on the clock hiccup_done falls). No assertion sees it: hiccup_done is held either way (group 5), so a counter that ran on after the match - and could wrap - passes every group. Needs a dut_ port for cool_counter; not expressible over the ports, so no property.
- M11 `cool_counter steps only by hold, +1, clear to 0` (support 44253): The counter's steps are the RTL's: clear to 0 outside S_HICCUP, +1 per clock in it, hold at the target. The exact release time (groups 3 and 4) checks only that the count reaches the target after the right number of clocks; a counter that skipped and then held, or loaded, and met the target on the same clock passes, and nothing checks the count after the match. Needs a dut_ port for cool_counter; not expressible over the ports, so no property.
- M13 `hiccup_done -> cool_counter == cool_down_target` (support 101476): The same promise as M9 seen from the flag: when hiccup_done is high the count sits at the target ('held at target rather than reset'). hiccup_done is set on the match and the counter holds there; no group sees the count. Needs dut_ ports for cool_counter (the target could be restated as the checker's interval_clks at TIMER_W); not expressible, so no property.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M2 `strike_level <= cool_down_target` (support 212013): A comparison of a strike count with a clock count, not a promise: it holds only by arithmetic, since base_clks >= 1 gives base << s >= 2**s > s for the levels reached, when nothing is truncated. Outside S_HICCUP the interval may legally overflow TIMER_W (the fit contract is asserted only while hiccup_active is high), and then the truncated target can fall below the level.
- M8 `cool_down_target changes only on a clock where !hiccup_done` (support 1929): The target is a function of base_clks and strike_level, and hiccup_done is still high on the clock S_HICCUP is left (it clears one edge later). A base_clks write or a strike change on that very clock - legal: reg_file writes base_clks in S_OFF, and S_HICCUP can be left straight for S_OFF - changes the target with hiccup_done high. The testbench never did it and the shadow broke the testbench's stronger form (the differential). Nothing depends on the target then.
- M12 `cool_counter tops out at 192: from there it only holds or clears` (support 34): 192 is the shadow's largest target (base_clks up to 63, doubled at the levels it drove; the testbench's largest is 63). The count saturates at the target, not at 192, and any larger legal interval moves it.
- M14 `!hiccup_done holds on the first 6 clocks after every reset release` (support 130): 6 clocks is the stimulus's pace: no trace starts a cool-down soon enough after a release to end it earlier (the shadow does draw base_clks as low as 1, but never with S_HICCUP entered at the release). With base_clks 1 and hiccup_active high at release, hiccup_done is legally high on the third clock. What the module does promise, no hiccup_done in the first two clocks after release, follows from the reset value and group 3 (a rise needs the full interval, at least one clock, in S_HICCUP).

## Already checked

- M1 `cool_down_target >= 1` (support 212013): cool_down_target has no port; it is base_clks << strike_level at TIMER_W. In S_HICCUP, where it matters, the input contracts keep base_clks non-zero and the interval inside the counter, so a target of 0 there would be a DUT fault that releases at once, which group 3 (hiccup_done rises only after exactly the checker's own interval) fails. Outside S_HICCUP the target drives nothing (the counter is held at 0 and hiccup_done cleared).
- M3 `base_clks <= cool_down_target` (support 212013): The target is base_clks doubled strike_level times (header: 'a duration that doubles with each strike'), so it is never below base_clks when it fits the counter. The checker computes that interval itself at 32 bits and pins the release to it (groups 3 and 4), with the fit as a contract.
- M4 `cool_counter <= cool_down_target` (support 212013): The RTL's Purpose block promises it ('the target only ever grows, so the counter can never step past it'), given the strike contract (the level changes only on the clock after entry, when the count is still near 0). Neither signal has a port, but a count that passed the target would miss the match, and hiccup_done would not rise on the clock group 4 asks for.
- M5 `!hiccup_active |=> !hiccup_done` (support 66155): Group 2: any edge with hiccup_active low leaves hiccup_done low after it. Not proved implied only because the candidate's $past(rst_n) is weaker than the checker's out_of_reset under a reset pulse between edges.
- M6 `hiccup_done, once true, ends only on the clock after !hiccup_active` (support 101476): Group 5: hiccup_done stays high for the rest of S_HICCUP.
- M7 `!hiccup_done, once true, ends only on the clock after hiccup_active` (support 110537): With hiccup_active low on the clock before, group 2 leaves hiccup_done low after the edge.
- M10 `cool_down_target changes only within 0 clocks of a change of an input` (support 1929): The target is combinational in base_clks and strike_level, so it changes only with them. A target that moved on its own would release the cool-down at a clock other than the one the checker computes from the inputs.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | pulse_width | `hiccup_done is high at most 2 clocks at a time` | 739 | E1, E2, E3 | legal_corner_case | a_done_held | - |
| N2 | next | `(strike_level == 2'd0) |=> !hiccup_done` | 7146 | E1, E2 | legal_corner_case | a_done_not_early, a_done_on_time | - |
| N3 | implies | `(strike_level == 2'd0) -> !hiccup_done` | 7156 | E1, E2 | legal_corner_case | a_done_not_early, a_done_on_time | - |

Anomaly verdicts: legal_corner_case 3, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `hiccup_done is high at most 2 clocks at a time` (support 739, broken 3 times): E1, E2, E3 (testbench): hiccup_active stays high after the cool-down ends, so hiccup_done is held for 8, 6 and 11 or more clocks until S_HICCUP is left (E1, E2) or the window ends (E3). The shadow's supervisor model leaves S_HICCUP a clock or two after hiccup_done, which made the 2-clock bound; the header promises the hold (group 5).
- N2 `(strike_level == 2'd0) |=> !hiccup_done` (support 7146, broken 2 times): E1 and E2 (testbench): cool-downs at strike level 0. The base interval is documented for level 0 (base_clks: 'cool-down for strike level 0') and the release comes exactly base_clks + 1 clocks after entry (5 and 63), as groups 3 and 4 ask; the shadow never ends a cool-down at level 0, since in it - as with strike_counter - the level is at least 1 by the clock after entry. Level 0 in S_HICCUP is reachable in the system only through the post-latch wrap of the 2-bit count.
- N3 `(strike_level == 2'd0) -> !hiccup_done` (support 7156, broken 2 times): The same level-0 cool-downs as N2 (E1, E2), on the same clock.

Agent's note: 14 candidates, 3 anomalies; no property can be added. The checker is written over the ports only, with its own clock count and its own interval, so every port behaviour the candidates name is already checked; what it cannot see is the cool-down counter itself. Three candidates are the module's promise about cool_counter and need a dut_ port for it (M9, M11, M13): the hold at the target after the release (the RTL's Purpose: 'held at target rather than reset, so a waveform distinguishes a finished cool-down'), and its steps. Port wishlist: cool_counter first (M9, M11, M12, M13, M4); cool_down_target needs no port, since the checker's interval_clks restates it. Test weaknesses: the shadow's supervisor model always leaves S_HICCUP within two clocks of hiccup_done, so only the testbench holds S_HICCUP after the release (N1); the testbench drives strike_level 0 in S_HICCUP and the shadow never does (N2, N3); base_clks never exceeds 63 (bits 6 and up never toggle), so the TIMER_W 22 shadow build exercises intervals up to 192 clocks only; and no trace changes base_clks or strike_level on the clock S_HICCUP is left (M8).

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
