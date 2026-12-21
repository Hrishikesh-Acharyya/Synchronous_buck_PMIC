# Trace-mined candidates judged for `input_debounce` - 2026-12-21 - commit 69bceb0

Scratch run: `2026-12-21_200233_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | changes_need_input | `flag_out changes only within 8 clocks of a change of an input` | 3061 | coincidence | - | - |
| M2 | changes_need_input | `disagree_counter changes only within 8 clocks of a change of an input` | 24645 | coincidence | - | - |
| M3 | implies_and | `(flag_in && (disagree_counter inside {4, 5, 6, 7})) -> !flag_out` | 6942 | coincidence | - | - |
| M4 | next_and | `(flag_in && (disagree_counter inside {5, 6})) |=> !flag_out` | 3466 | coincidence | - | - |
| M5 | next_and | `(flag_in && (disagree_counter == 5)) |=> (disagree_counter == 6)` | 1810 | coincidence | - | - |
| M6 | next_and | `(flag_in && (disagree_counter == 6)) |=> (disagree_counter == 7)` | 1656 | coincidence | - | - |

Verdicts: intended 0, already_checked 0, coincidence 6, looks_wrong 0

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `flag_out changes only within 8 clocks of a change of an input` (support 3061): A flip ends a window of continuous disagreement that began with a change of flag_in (or at a reset release, which the drafted nine-clock guard leaves out), so every change of flag_out comes within the window's qualification time of a flag_in change: within CNT_MAX clocks, not 8. The 8 is CNT_MAX of the shadow and symmetric builds; at the real call sites (thousands of clocks of assert qualification in pmic_top) a flip comes far more than 8 clocks after the last flag_in change, which is legal. As mined it holds only for the traces' parameter values (rule 6); the timing in the module's own terms is already held by a_flag_out_qualified, a_gap2_flag_out_qualified_strict and a_ASSERT_and_RELEASE_work.
- M2 `disagree_counter changes only within 8 clocks of a change of an input` (support 24645): As M1 for the counter: it counts only while a window runs and clears on agreement or at the target, so it moves only within the qualification time of a flag_in change (or of a release) - CNT_MAX clocks in the module's terms. The fixed 8 is the traces' largest CNT_MAX; any instance with a longer qualification time breaks it legally. The counter's own steps are held by a_counter_steps_or_clears and a_counter_counts_disagreement.
- M3 `(flag_in && (disagree_counter inside {4, 5, 6, 7})) -> !flag_out` (support 6942): With flag_in high and flag_out high (agreeing) the counter can still read non-zero on the clock flag_in returns high after a release window it had been counting: the count is registered and clears on the next edge. In a build whose RELEASE_CLKS is above 5 (the symmetric instance has 8) a release window abandoned at a count of 4 to 7 gives exactly flag_in high, a count of 4 to 7 and flag_out high, which breaks the rule. The symmetric instance never abandoned a release window that late (its 132-clock testbench completes its releases, E3 and E5), and the asymmetric builds cannot reach the values. What does hold in the module's terms is a_long_count_is_assert_window (a count of RELEASE_CLKS or more is an assert window).
- M4 `(flag_in && (disagree_counter inside {5, 6})) |=> !flag_out` (support 3466): An assert window at a count of 5 or 6 stays low on the next clock only when ASSERT_CLKS is above 7: with ASSERT_CLKS 6 or 7 (legal) the count reaches its terminal value there and flag_out rises on the next edge. The traces' ASSERT_CLKS were only 5 and 8. Also breaks after a late-abandoned release window in a long-release build (as M3). The parameter form is a_assert_terminal_count_flips with a_counter_counts_disagreement.
- M5 `(flag_in && (disagree_counter == 5)) |=> (disagree_counter == 6)` (support 1810): 5 -> 6 is the counter's +1 only while 5 is below the window's target less one and the window continues: with ASSERT_CLKS 6 the count clears at 5 (the flip), and with flag_out high (a release window abandoned at 5 in a long-release build) it clears to 0. Holds only for the traces' parameter values; the general step is already a_counter_counts_disagreement, which reads the target in its own terms.
- M6 `(flag_in && (disagree_counter == 6)) |=> (disagree_counter == 7)` (support 1656): As M5 one count higher: 6 -> 7 needs a target above 7, true only for the 8-clock builds the traces used (ASSERT_CLKS 7 clears at 6). The general rule is a_counter_counts_disagreement.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | min_gap | `flag_out stays low at least 8 clocks between pulses` | 1523 | E1, E2 | legal_corner_case | a_gap2_flag_out_qualified_strict, a_flag_out_qualified | - |
| N2 | implies | `(disagree_counter == 4) -> !flag_out` | 2082 | E3, E5 | legal_corner_case | a_long_count_is_assert_window | - |
| N3 | implies | `(disagree_counter == 5) -> !flag_out` | 1929 | E3, E5 | legal_corner_case | a_long_count_is_assert_window | - |
| N4 | implies | `(disagree_counter == 6) -> !flag_out` | 1812 | E3, E5 | legal_corner_case | a_long_count_is_assert_window | - |
| N5 | implies | `(disagree_counter == 7) -> !flag_out` | 1658 | E4, E6 | legal_corner_case | a_release_terminal_count_flips, a_long_count_is_assert_window | - |
| N6 | next_and | `(!flag_in && (disagree_counter == 3)) |=> !flag_out` | 1831 | E3, E5 | legal_corner_case | a_release_terminal_count_flips | - |
| N7 | next_and | `(!flag_in && (disagree_counter == 3)) |=> (disagree_counter == 0)` | 1831 | E3, E5 | legal_corner_case | a_counter_counts_disagreement | - |
| N8 | next_and | `(flag_out && (disagree_counter == 3)) |=> (disagree_counter == 0)` | 1797 | E3, E5 | legal_corner_case | a_counter_counts_disagreement, a_release_terminal_count_flips | - |

Anomaly verdicts: legal_corner_case 8, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `flag_out stays low at least 8 clocks between pulses` (support 1523, broken 2 times): E1 and E2 (testbench, ASSERT_CLKS 5): flag_in rises and flag_out follows after exactly 5 clocks of disagreement, so flag_out was low 5 clocks between pulses, not 8. The mined gap of 8 is the shadow build's ASSERT_CLKS; the promise is a gap of at least ASSERT_CLKS, which is what the windows show and what a_gap2_flag_out_qualified_strict and a_flag_out_qualified already pin (the 5-clock form is L14).
- N2 `(disagree_counter == 4) -> !flag_out` (support 2082, broken 2 times): E3 and E5 (testbench_u_dut_sym, RELEASE_CLKS 8): a full release window counts 0 to 7 with flag_in low and flag_out high, and flag_out falls on the edge the count reaches 7. In the asymmetric builds (RELEASE_CLKS 3 and 4) a count of 4 can only be an assert window, so the fixed-value rule held there; the module's promise is the parameter form, a count of RELEASE_CLKS or more means flag_out low, which is a_long_count_is_assert_window and holds at both breaks (the symmetric counts stay below 8).
- N3 `(disagree_counter == 5) -> !flag_out` (support 1929, broken 2 times): Same release windows as N2 (E3, E5), at a count of 5: legal in a build with RELEASE_CLKS 8. The parameter form a_long_count_is_assert_window holds.
- N4 `(disagree_counter == 6) -> !flag_out` (support 1812, broken 2 times): Same release windows as N2 (E3, E5), at a count of 6: legal with RELEASE_CLKS 8; a_long_count_is_assert_window holds.
- N5 `(disagree_counter == 7) -> !flag_out` (support 1658, broken 2 times): E4 and E6 (testbench_u_dut_sym): the release window's last clock, the count at 7 = RELEASE_CLKS - 1 with flag_out still high, and flag_out falls on that edge (count back to 0) - the release terminal count, checked in the module's terms by a_release_terminal_count_flips and a_counter_clear_on_flip. A count of 7 with flag_out high is legal when RELEASE_CLKS is 8.
- N6 `(!flag_in && (disagree_counter == 3)) |=> !flag_out` (support 1831, broken 2 times): E3 and E5: a release window at a count of 3 continues to 4 with flag_out high, because in the symmetric build 3 is not RELEASE_CLKS - 1 (7). In the shadow build (RELEASE_CLKS 4) 3 is the terminal count and flag_out falls next, which is all the mined rule saw. The parameter form is a_release_terminal_count_flips.
- N7 `(!flag_in && (disagree_counter == 3)) |=> (disagree_counter == 0)` (support 1831, broken 2 times): As N6 for the counter: at a count of 3 in a release window the count clears next only when 3 is RELEASE_CLKS - 1; in the symmetric build it steps to 4 (E3, E5), the +1 that a_counter_counts_disagreement requires.
- N8 `(flag_out && (disagree_counter == 3)) |=> (disagree_counter == 0)` (support 1797, broken 2 times): As N7 seen through flag_out: flag_out high with a count of 3 is a release window, which clears at 3 only when RELEASE_CLKS is 4; with RELEASE_CLKS 8 it counts on (E3, E5). Checked in the module's terms by a_counter_counts_disagreement and a_release_terminal_count_flips.

Agent's note: Every remaining candidate and anomaly is a fixed-number form of a rule the checker already holds in its parameters' terms (groups 3, 4, 6, 7, 10, 11, 13 and gap 2): the traces mix builds with ASSERT_CLKS 5 and 8 and RELEASE_CLKS 3, 4 and 8, so a value that is terminal in one build is mid-window in another. The symmetric instance's testbench is only 132 clocks and never abandons a release window past its fourth clock, and no trace has an instance with ASSERT_CLKS 6 or 7 or with RELEASE_CLKS above ASSERT_CLKS; a shadow profile for the symmetric parameters (or a longer symmetric testbench) would exercise the late-abandoned release window that M3 to M6 rest on.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
