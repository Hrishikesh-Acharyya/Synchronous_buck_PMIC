# Trace-mined candidates judged for `reset_sync` - 2026-12-20 - commit 9d00810

Scratch run: `2026-12-20_230812_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | implies | `rst_n_exit -> meta_ff` | 34925 | already_checked | a_no_early_release, a_release_on_time | - |
| M2 | implies | `meta_ff -> rst_n_enter` | 35652 | already_checked | a_no_early_release | - |
| M3 | next | `!rst_n_enter |=> !meta_ff` | 11655 | already_checked | a_exit_low_in_reset, a_no_early_release | - |
| M4 | next | `!meta_ff |=> !rst_n_exit` | 12394 | already_checked | a_exit_low_in_reset, a_no_early_release | - |
| M5 | changes_only_when | `rst_n_exit changes only on the clock after meta_ff` | 1423 | already_checked | a_exit_low_in_reset, a_no_early_release, a_release_on_time | - |
| M6 | changes_only_when | `meta_ff changes only on the clock after rst_n_enter` | 1449 | already_checked | a_no_early_release, a_release_on_time | - |
| M7 | changes_with | `meta_ff changes only on a clock where !rst_n_exit` | 1449 | already_checked | a_exit_low_in_reset, a_no_early_release | - |
| M8 | changes_need_input | `rst_n_exit changes only within 6 clocks of a change of an input` | 1420 | coincidence | - | - |
| M9 | changes_need_input | `meta_ff changes only within 5 clocks of a change of an input` | 1448 | coincidence | - | - |
| M10 | min_gap | `rst_n_exit stays low at least 2 clocks between pulses` | 710 | already_checked | a_exit_low_in_reset, a_no_early_release | - |

Verdicts: intended 0, already_checked 8, coincidence 2, looks_wrong 0

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M8 `rst_n_exit changes only within 6 clocks of a change of an input` (support 1420): A low pulse of rst_n_enter that falls entirely between two edges (testbench E1, clock 45) is invisible to the edge-sampled input, yet clears rst_n_exit, which drops and returns two edges later with no sampled change of rst_n_enter near it. The delay of 6 is only where the testbench happened to put its one such glitch - three edges after a release - so a glitch placed later in a long released stretch breaks the rule while the module behaves exactly as its header promises (asynchronous assertion, synchronous release). The shadow stimulus never produces a between-edge pulse at all.
- M9 `meta_ff changes only within 5 clocks of a change of an input` (support 1448): As M8: meta_ff is cleared by a between-edge pulse of rst_n_enter that the edge samples never show, so the delay of 5 reflects only where the testbench put its one narrow glitch, not anything the module promises.

## Already checked

- M1 `rst_n_exit -> meta_ff` (support 34925): meta_ff is the first synchroniser flop, which the checker deliberately does not see (its header: time is measured from the checker's own edges_since_release, never from meta_ff); its only effect is rst_n_exit one clock later. Restated over the ports: once rst_n_exit is high it stays high while rst_n_enter does. rst_n_exit is high only from the second edge after a release (group 2), and from there group 3 holds it high until rst_n_enter falls, so a meta_ff that dropped under a high rst_n_exit without a reset would fail group 3 on the next edge.
- M2 `meta_ff -> rst_n_enter` (support 35652): meta_ff is the first synchroniser flop, which the checker deliberately does not see (its header: time is measured from the checker's own edges_since_release, never from meta_ff); its only effect is rst_n_exit one clock later. meta_ff is cleared asynchronously and held clear while rst_n_enter is low. A meta_ff that was not held clear would let rst_n_exit rise one edge after the release, which fails group 2.
- M3 `!rst_n_enter |=> !meta_ff` (support 11655): meta_ff is the first synchroniser flop, which the checker deliberately does not see (its header: time is measured from the checker's own edges_since_release, never from meta_ff); its only effect is rst_n_exit one clock later. Restated: an edge with rst_n_enter low is followed by rst_n_exit low on the next two edges - group 1 while the reset lasts and group 2's two edges after the release (the checker's counter is cleared asynchronously).
- M4 `!meta_ff |=> !rst_n_exit` (support 12394): meta_ff is the first synchroniser flop, which the checker deliberately does not see (its header: time is measured from the checker's own edges_since_release, never from meta_ff); its only effect is rst_n_exit one clock later. meta_ff is low only in reset or on the first edge after a release, and rst_n_exit on the next edge is then owed low by group 1 or group 2.
- M5 `rst_n_exit changes only on the clock after meta_ff` (support 1423): meta_ff is the first synchroniser flop, which the checker deliberately does not see (its header: time is measured from the checker's own edges_since_release, never from meta_ff); its only effect is rst_n_exit one clock later. rst_n_exit rises only on the second edge after a release (groups 2 and 3), when meta_ff has been high for one clock; it falls only by the asynchronous clear, from a clock where meta_ff was high. Groups 1 to 3 pin both.
- M6 `meta_ff changes only on the clock after rst_n_enter` (support 1449): meta_ff is the first synchroniser flop, which the checker deliberately does not see (its header: time is measured from the checker's own edges_since_release, never from meta_ff); its only effect is rst_n_exit one clock later. meta_ff rises only on the edge after one that sampled rst_n_enter high, and falls only through the asynchronous clear; its effect on rst_n_exit is pinned by groups 2 and 3 against the checker's own count of edges since release.
- M7 `meta_ff changes only on a clock where !rst_n_exit` (support 1449): meta_ff is the first synchroniser flop, which the checker deliberately does not see (its header: time is measured from the checker's own edges_since_release, never from meta_ff); its only effect is rst_n_exit one clock later. meta_ff rises on the first edge after a release, where group 2 owes rst_n_exit low, and falls only on a reset, which clears rst_n_exit too (group 1, or group 2 for a pulse between edges, the counter being cleared asynchronously).
- M10 `rst_n_exit stays low at least 2 clocks between pulses` (support 710): After rst_n_exit falls (a reset, possibly a pulse between edges), it is low on that edge and the next: group 1 while rst_n_enter is still low, and group 2's first two edges after the release, counted by the checker's asynchronously cleared edges_since_release. This is the header's release two clocks after rst_n_enter rises.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | min_gap | `meta_ff stays low at least 2 clocks between pulses` | 724 | E1 | legal_corner_case | a_no_early_release, a_release_on_time | - |
| N2 | min_gap | `rst_n_exit stays low at least 3 clocks between pulses` | 710 | E1 | legal_corner_case | a_exit_low_in_reset, a_no_early_release, a_release_on_time | - |

Anomaly verdicts: legal_corner_case 2, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `meta_ff stays low at least 2 clocks between pulses` (support 724, broken 1 time): E1 (testbench, clock 45) is the testbench's narrow-glitch scenario, the one the checker's c_narrow_glitch cover names: rst_n_enter samples high on every edge of the window, but it pulsed low between clocks -2 and -1. The asynchronous clear drops meta_ff and rst_n_exit (both 0 at -1); meta_ff reloads 1 on edge -1 and rst_n_exit 1 on edge 0, so rst_n_exit is high again at +1, exactly two edges after the release, as the header promises. Every other low run of meta_ff lasted at least two clocks only because the stimulus held rst_n_enter low across at least one edge; after a pulse between edges meta_ff is low on one sampled clock, which is the module's documented asynchronous clear. meta_ff is internal; its effect on rst_n_exit is checked by groups 2 and 3.
- N2 `rst_n_exit stays low at least 3 clocks between pulses` (support 710, broken 1 time): E1 (testbench, clock 45) is the testbench's narrow-glitch scenario, the one the checker's c_narrow_glitch cover names: rst_n_enter samples high on every edge of the window, but it pulsed low between clocks -2 and -1. The asynchronous clear drops meta_ff and rst_n_exit (both 0 at -1); meta_ff reloads 1 on edge -1 and rst_n_exit 1 on edge 0, so rst_n_exit is high again at +1, exactly two edges after the release, as the header promises. Elsewhere rst_n_exit stayed low at least three clocks because rst_n_enter was low on at least one edge before the two release edges; after a pulse between edges it is low exactly two. The weaker rule that does hold - low for at least two clocks (M10) - is what groups 1 and 2 already check, and group 3 checks the return on time.

Agent's note: No property is added: groups 1 to 3 already pin rst_n_exit against the checker's own asynchronously cleared count of edges since release, and the remaining candidates are over meta_ff, which the checker deliberately leaves out. Trace quality: the module has no reset of its own, so every clock was counted and rst_n_enter is an ordinary input to the miner. The shadow stimulus only ever holds rst_n_enter low across whole clocks; the testbench's single between-edge glitch (E1) is the only one in 48,046 clocks, which is what makes M8 and M9 coincidences and N1 and N2 anomalies. More such glitches, at random distances from a release, would show it.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
