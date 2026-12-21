# Trace-mined candidates judged for `reset_sync` - 2026-12-21 - commit 3c8d0e2

Scratch run: `2026-12-21_153333_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | implies | `rst_n_exit -> meta_ff` | 34925 | already_checked | a_release_on_time | - |
| M2 | implies | `meta_ff -> rst_n_enter` | 35652 | already_checked | a_no_early_release, a_exit_low_in_reset | - |
| M3 | next | `!rst_n_enter |=> !meta_ff` | 11655 | already_checked | a_no_early_release, a_exit_low_in_reset | - |
| M4 | next | `!meta_ff |=> !rst_n_exit` | 12394 | already_checked | a_no_early_release, a_exit_low_in_reset | - |
| M5 | changes_only_when | `rst_n_exit changes only on the clock after meta_ff` | 1423 | already_checked | a_no_early_release, a_release_on_time | - |
| M6 | changes_only_when | `meta_ff changes only on the clock after rst_n_enter` | 1449 | already_checked | a_no_early_release, a_release_on_time | - |
| M7 | changes_with | `meta_ff changes only on a clock where !rst_n_exit` | 1449 | already_checked | a_no_early_release, a_release_on_time | - |
| M8 | changes_need_input | `rst_n_exit changes only within 6 clocks of a change of an input` | 1420 | coincidence | - | - |
| M9 | changes_need_input | `meta_ff changes only within 5 clocks of a change of an input` | 1448 | already_checked | a_no_early_release, a_release_on_time | - |

Verdicts: intended 0, already_checked 8, coincidence 1, looks_wrong 0

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M8 `rst_n_exit changes only within 6 clocks of a change of an input` (support 1420): The bound of 6 clocks is the testbench's placement of a narrow rst_n_enter low glitch (VCD 875000-875100, before clock 44) five clocks after a release: the glitch clears both flops between two edges, so rst_n_exit falls at clock 44 and rises again at clock 46 with no sampled change of rst_n_enter, 5 and 6 clocks after the last one. A glitch later in a long released stretch - legal, and exactly what the asynchronous clear is for - would move rst_n_exit any number of clocks after the last sampled change of the input. What the module does promise there (low on the glitch, back two edges later) is groups 2 and 3, measured from the checker's asynchronously cleared edges_since_release.

## Already checked

- M1 `rst_n_exit -> meta_ff` (support 34925): rst_n_exit high with meta_ff low would load rst_n_exit low on the next edge with rst_n_enter still high and the count saturated, which group 3 forbids; a fall of rst_n_enter clears both together. meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.
- M2 `meta_ff -> rst_n_enter` (support 35652): meta_ff high while rst_n_enter is low would mean the asynchronous clear did not reach it; at the release rst_n_exit would then rise on the first edge, which group 2 forbids (and group 1 if it rose while still in reset). meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.
- M3 `!rst_n_enter |=> !meta_ff` (support 11655): With rst_n_enter low on an edge, meta_ff loads nothing but its clear and reads low on the next; a meta_ff that stayed high would release rst_n_exit early (group 2) or let it rise in reset (group 1). meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.
- M4 `!meta_ff |=> !rst_n_exit` (support 12394): meta_ff low on an edge means the release is less than one edge old (or reset is held), so rst_n_exit must still be low on the next edge: group 2 for the first two edges after release, group 1 while rst_n_enter is low. meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.
- M5 `rst_n_exit changes only on the clock after meta_ff` (support 1423): rst_n_exit rises only by loading meta_ff high and falls only by the asynchronous clear, which clears meta_ff too; a change of rst_n_exit on the clock after meta_ff was low is an early release (group 2) or an output that dropped while released (group 3). meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.
- M6 `meta_ff changes only on the clock after rst_n_enter` (support 1449): meta_ff rises only on an edge that samples rst_n_enter high and falls only with the asynchronous clear; a meta_ff that moved otherwise would move rst_n_exit one edge later out of the window groups 2 and 3 pin. meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.
- M7 `meta_ff changes only on a clock where !rst_n_exit` (support 1449): meta_ff rises one edge before rst_n_exit, while rst_n_exit is still low (group 2), and falls only with the clear that drops rst_n_exit too; a meta_ff that moved while rst_n_exit was high would show as rst_n_exit falling while released (group 3). meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.
- M9 `meta_ff changes only within 5 clocks of a change of an input` (support 1448): meta_ff changes on the edge after rst_n_enter rises or with the asynchronous clear; the bound of 5 is the same glitch placement as M8, one edge earlier. Its only effect is rst_n_exit, pinned by groups 2 and 3, so a meta_ff that moved otherwise fails them. meta_ff is the first synchroniser flop, which the header never promises on its own (the checker's header says it measures from its own edges_since_release on purpose); its only effect is rst_n_exit one edge later, which groups 1 to 3 pin on every edge.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | min_gap | `meta_ff stays low at least 2 clocks between pulses` | 724 | E1 (after an unsampled pulse) | legal_corner_case | a_no_early_release, a_release_on_time | - |
| N2 | min_gap | `rst_n_exit stays low at least 3 clocks between pulses` | 710 | E1 (after an unsampled pulse) | legal_corner_case | a_no_early_release, a_release_on_time | - |

Anomaly verdicts: legal_corner_case 2, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `meta_ff stays low at least 2 clocks between pulses` (support 724, broken 1 time): meta_ff was low for one clock only. E1 (testbench clock 45): rst_n_enter, released five clocks before, pulsed low between the edges at -2 and -1 (VCD 875000-875100), and both edges sample it high. The asynchronous clear dropped meta_ff and rst_n_exit, so both read low at -1; meta_ff is set again at *0 and rst_n_exit at +1 - two edges after the glitch, the module's documented release. A one-clock gap is the shortest a glitch between edges can make; the mined two-clock minimum is the pace of the sampled resets. meta_ff is not a port, and the behaviour it shows is checked through rst_n_exit.
- N2 `rst_n_exit stays low at least 3 clocks between pulses` (support 710, broken 1 time): rst_n_exit was low for two clocks, not three. E1 (testbench clock 45): rst_n_enter, released five clocks before, pulsed low between the edges at -2 and -1 (VCD 875000-875100), and both edges sample it high. The asynchronous clear dropped meta_ff and rst_n_exit, so both read low at -1; meta_ff is set again at *0 and rst_n_exit at +1 - two edges after the glitch, the module's documented release. The weaker rule - at least two clocks low between pulses - is what the module promises (released two edges after the glitch); it is checked by groups 2 and 3 through edges_since_release, and listed as L1, implied.

Agent's note: No property is added: groups 1 to 3 pin rst_n_exit on every edge against the checker's own asynchronously cleared count, which already reads the narrow glitches no edge samples. Every candidate but M8 is over meta_ff, which the checker has no port for and the header never promises; the port wishlist's only entry (meta_ff) is not needed, since meta_ff's only effect is rst_n_exit one edge later. Test weaknesses: the testbench's narrow low glitch comes five clocks after a release, so the miner bounds rst_n_exit's changes at 6 clocks after an input change (M8); a glitch late in a long released stretch would show the asynchronous clear with no sampled cause for as long as one likes. The shadow stimulus has no glitches between edges at all - the minimum gaps of three clocks (rst_n_exit) and two (meta_ff) hold on every shadow trace and only the testbench breaks them - so the shadow profile never tests the asynchronous clear on a pulse the edges miss. The two narrow high pulses of rst_n_enter in the testbench (VCD 53000-54000 and 733000-734000) fall between edges and, as the RTL says, release nothing.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
