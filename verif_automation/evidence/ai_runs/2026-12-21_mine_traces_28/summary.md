# Trace-mined candidates judged for `hiccup_timer` - 2026-12-21 - commit e7cbbda

Scratch run: `2026-12-21_202740_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `cool_down_target >= 1` | 312315 | already_checked | a_done_not_early, a_done_on_time, a_contract_base_legal, a_contract_interval_fits | - |
| M2 | le | `strike_level <= cool_down_target` | 312315 | coincidence | - | - |
| M3 | le | `base_clks <= cool_down_target` | 312315 | already_checked | a_done_not_early, a_done_on_time, a_contract_interval_fits | - |
| M4 | le | `cool_counter <= cool_down_target` | 312315 | intended | - | needs a dut_ port: cool_counter, cool_down_target |
| M5 | changes_with | `cool_down_target changes only on a clock where !hiccup_done` | 1937 | coincidence | - | - |
| M6 | changes_with | `cool_counter changes only on a clock where !hiccup_done` | 145328 | intended | - | needs a dut_ port: cool_counter |
| M7 | changes_need_input | `cool_down_target changes only within 0 clocks of a change of an input` | 1937 | already_checked | a_done_not_early, a_done_on_time | - |
| M8 | counter_step | `cool_counter steps only by hold, +1, clear to 0` | 144503 | intended | - | needs a dut_ port: cool_counter |
| M9 | counter_bound | `cool_counter tops out at 100000: from there it only holds or clears` | 37 | coincidence | - | - |
| M10 | cond_eq | `hiccup_done -> cool_counter == cool_down_target` | 101479 | intended | - | needs a dut_ port: cool_counter, cool_down_target |
| M11 | after_reset | `!hiccup_done holds on the first 6 clocks after every reset release` | 133 | coincidence | - | - |

Verdicts: intended 4, already_checked 3, coincidence 4, looks_wrong 0

## Intended

- M4 `cool_counter <= cool_down_target` (support 312315): The RTL's Purpose block promises it ('the target only ever grows, so the counter can never step past it'). Up to the release the exact release time checks it (a count past the target would never match, and group 4 fails), but after the release a count that stepped past the target leaves hiccup_done high and no port shows it. Not expressible: the checker has no port for cool_counter (or cool_down_target), and the release-time groups see the counter only up to the clock hiccup_done rises; reported as needing a dut_cool_counter port, never added.
- M6 `cool_counter changes only on a clock where !hiccup_done` (support 145328): The RTL's Purpose block: 'The counter is held at target rather than reset, so a waveform distinguishes a finished cool-down from one that has just re-armed.' Once hiccup_done is high the count holds until S_HICCUP is left, which clears both on the same edge. hiccup_done itself is held regardless (the RTL assigns it only on the match or the clear), so a count that moved after the release - re-armed and counted again - is invisible at the ports; group 5 sees only the flag. Not expressible: the checker has no port for cool_counter (or cool_down_target), and the release-time groups see the counter only up to the clock hiccup_done rises; reported as needing a dut_cool_counter port, never added.
- M8 `cool_counter steps only by hold, +1, clear to 0` (support 144503): The counter's steps are the RTL's: clear to 0 outside S_HICCUP, +1 per clock in it, hold at the target. The exact release time (groups 3 and 4) checks only that the count reaches the target after the promised number of clocks; a step after the release, or a clear while still in S_HICCUP after the flag rose, is not seen at any port. Not expressible: the checker has no port for cool_counter (or cool_down_target), and the release-time groups see the counter only up to the clock hiccup_done rises; reported as needing a dut_cool_counter port, never added.
- M10 `hiccup_done -> cool_counter == cool_down_target` (support 101479): The same promise as M6 seen from the flag: when hiccup_done is high the count sits at the target ('held at target rather than reset'). hiccup_done is set on the match and the counter holds there; no group can state it without the counter. Not expressible: the checker has no port for cool_counter (or cool_down_target), and the release-time groups see the counter only up to the clock hiccup_done rises; reported as needing a dut_cool_counter port, never added.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M2 `strike_level <= cool_down_target` (support 312315): A comparison of a strike count with a clock count: it holds only by arithmetic (base_clks >= 1 gives base << s >= 2**s > s when nothing is truncated). The module promises nothing between the two; outside S_HICCUP a truncated target can fall below the level.
- M5 `cool_down_target changes only on a clock where !hiccup_done` (support 1937): The target is a function of base_clks and strike_level, and hiccup_done is still high on the clock S_HICCUP is left (it clears one edge later). A base_clks write in S_OFF or a strike change on that very clock is legal; the stimulus never put one there.
- M9 `cool_counter tops out at 100000: from there it only holds or clears` (support 37): 100000 is base_clks of the testbench's package-default instance at level 0 (2 ms of clocks); the count tops out at the target of its cool-down, whatever it is, and any longer legal interval moves the bound.
- M11 `!hiccup_done holds on the first 6 clocks after every reset release` (support 133): 6 clocks is the stimulus's pace: no trace entered S_HICCUP at a reset release with a small base. With base_clks 1 at level 0 a cool-down entered on the release edge ends a few clocks after it, legally; the floor the module promises (never before the interval) is group 3.

## Already checked

- M1 `cool_down_target >= 1` (support 312315): cool_down_target has no port; it is base_clks << strike_level at TIMER_W, which the checker recomputes as interval_clks. In S_HICCUP, where the target matters, the contracts keep base_clks non-zero and the interval inside the counter, so the target is at least base_clks; a target of 0 there would release on the first clock and fail the exact release groups. Outside S_HICCUP the target is unused (and can truncate to 0 for a large base, which no trace drove).
- M3 `base_clks <= cool_down_target` (support 312315): The target is base_clks doubled strike_level times (header: 'a duration that doubles with each strike'), so it is never below base_clks while it fits the counter; the checker computes that interval itself and pins the release to it exactly, and the fit contract holds in S_HICCUP.
- M7 `cool_down_target changes only within 0 clocks of a change of an input` (support 1937): The target is combinational in base_clks and strike_level, so it changes only with them; a target that moved on its own would release the cool-down at a clock other than the interval the checker computes from those inputs.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | pulse_width | `hiccup_done is high at most 3 clocks at a time` | 740 | E2, E4, E5 | legal_corner_case | a_done_held | - |
| N2 | implies | `(strike_level == 2'd0) -> !hiccup_done` | 7256 | E1, E3 | legal_corner_case | a_done_not_early, a_done_on_time | - |

Anomaly verdicts: legal_corner_case 2, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `hiccup_done is high at most 3 clocks at a time` (support 740, broken 3 times): E2, E4 (testbench clocks 16, 276) and E5 (clock 297): hiccup_active stays high after the cool-down ends, so hiccup_done is held for 8 and 6 clocks until S_HICCUP is left (E2, E4), and for 12 or more in E5, where the window ends first. The shadow's supervisor model leaves S_HICCUP within a clock or two of hiccup_done; the testbench holds it on purpose. Holding the flag for the rest of S_HICCUP is the documented behaviour, checked by group 5.
- N2 `(strike_level == 2'd0) -> !hiccup_done` (support 7256, broken 2 times): E1 and E3 (testbench clocks 13, 273): cool-downs at strike level 0, base_clks 5 and 63. The base interval is documented for level 0 (base_clks: 'cool-down for strike level 0'); the release comes base_clks + 1 clocks after entry, as groups 3 and 4 pin it. In the system strike_counter's entry strike lands on the clock after entry, so the shadow never finishes a cool-down at level 0; the testbench drives the level directly.

Agent's note: 11 candidates, 2 anomalies; no property can be added. The checker is written over the ports with its own clock count and interval, so every port behaviour the candidates name is already checked; what it cannot see is the cool-down counter. Four candidates are the module's promise about cool_counter after the release and need a dut_ port for it (M4, M6, M8, M10): the hold at the target ('held at target rather than reset') and its steps. Port wishlist: cool_counter (it alone blocks M6, M8, M9 and, with the target, M4 and M10); cool_down_target needs no port, since interval_clks restates it. On the first edge after a reset no edge sampled, every next-clock group is disarmed by out_of_reset and group 1 checks hiccup_done only on edges that sample rst_n low, so nothing checks that the asynchronous reset cleared hiccup_done on that edge; a flag that survived a short pulse in S_HICCUP would release the next cool-down at once. The traces hold no such pulse. Test weaknesses: the shadow leaves S_HICCUP within a clock or two of the release and never finishes a cool-down at level 0; base_clks bits 10, 11, 13 to 15, 18 and 19 never toggled, so long intervals near the counter's top are reached only by the 6-bit testbench build.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
