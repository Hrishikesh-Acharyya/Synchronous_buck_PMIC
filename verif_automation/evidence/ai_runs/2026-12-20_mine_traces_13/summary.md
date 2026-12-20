# Trace-mined candidates judged for `hiccup_timer` - 2026-12-20 - commit 997f321

Scratch run: `2026-12-20_232638_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `cool_down_target >= 1` | 663008 | already_checked | a_contract_base_legal, a_contract_interval_fits, a_done_not_early, a_done_on_time | - |
| M2 | le | `strike_level <= cool_down_target` | 663008 | already_checked | a_contract_base_legal, a_contract_interval_fits, a_done_not_early, a_done_on_time | - |
| M3 | le | `base_clks <= cool_down_target` | 663008 | already_checked | a_contract_interval_fits, a_done_not_early, a_done_on_time | - |
| M4 | next | `!hiccup_active |=> !hiccup_done` | 287489 | already_checked | a_done_cleared_outside | - |
| M5 | holds_until | `hiccup_done, once true, ends only on the clock after !hiccup_active` | 301131 | already_checked | a_done_held | - |
| M6 | holds_until | `!hiccup_done, once true, ends only on the clock after hiccup_active` | 361877 | already_checked | a_done_cleared_outside | - |
| M7 | changes_need_input | `cool_down_target changes only within 0 clocks of a change of an input` | 1935 | already_checked | a_done_not_early, a_done_on_time | - |
| M8 | min_gap | `hiccup_done stays low at least 5 clocks between pulses` | 792 | coincidence | - | - |
| M9 | counter_step | `cool_counter steps only by hold, +1, clear to 0` | 125767 | intended | - | needs a dut_ port: cool_counter |

Verdicts: intended 1, already_checked 7, coincidence 1, looks_wrong 0

## Intended

- M9 `cool_counter steps only by hold, +1, clear to 0` (support 125767): cool_counter counts the clocks of the present cool-down, is held at the target rather than reset once the interval has elapsed (RTL Purpose: so a waveform distinguishes a finished cool-down from one that has just re-armed), and is cleared outside S_HICCUP: its only steps are hold, +1 and clear. The checker has no port for it, and it cannot be restated over the ports: before the target, a wrong step moves hiccup_done and fails groups 3 and 4, but after it hiccup_done is held high whatever the count does, so the documented hold is visible only on the counter itself. It needs a dut_ port for cool_counter (the designer's call); the step rule over that port would be the drafted counter_step property.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M8 `hiccup_done stays low at least 5 clocks between pulses` (support 792): The gap is the shortest interval the traces ran plus the exit clock. A quick re-entry into S_HICCUP one clock after leaving it (the case c_quick_reentry is about) with base_clks 1 and strike level 0 gives a gap of two clocks, which the module allows: hiccup_done falls on the edge after the exit and rises two edges after the re-entry. The testbench's shortest target is 5 and the shadow stimulus never combined its short intervals with a one-clock exit. The release timing that sets the gap is checked by groups 2 to 4.

## Already checked

- M1 `cool_down_target >= 1` (support 663008): cool_down_target is base_clks << strike_level at TIMER_W bits. It is at least 1 because base_clks is never 0 and the shifted interval fits the counter (input contracts a_contract_base_legal and a_contract_interval_fits); the checker computes the same interval itself at 32 bits, and a DUT target other than that interval moves hiccup_done off the one clock groups 3 and 4 allow.
- M2 `strike_level <= cool_down_target` (support 663008): A numeric consequence of the target being base_clks << strike_level with base_clks at least 1: 2 to the power s exceeds s. It says nothing the module promises beyond the interval itself, which groups 3 and 4 check against the checker's own interval_clks, with the input contracts ruling out the truncation that alone could break it.
- M3 `base_clks <= cool_down_target` (support 663008): As M2: base_clks << strike_level is never below base_clks while the interval fits the counter. The interval is checked exactly by groups 3 and 4.
- M4 `!hiccup_active |=> !hiccup_done` (support 287489): Group 2: an edge with hiccup_active low leaves hiccup_done low after it.
- M5 `hiccup_done, once true, ends only on the clock after !hiccup_active` (support 301131): Group 5: once high, hiccup_done stays high while hiccup_active is still high.
- M6 `!hiccup_done, once true, ends only on the clock after hiccup_active` (support 361877): Weaker than group 2: with hiccup_active low the next edge leaves hiccup_done low whatever it was.
- M7 `cool_down_target changes only within 0 clocks of a change of an input` (support 1935): cool_down_target is a combinational function of base_clks and strike_level, so it changes only with them by construction; its value is checked through the release timing of groups 3 and 4.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: Nine candidates, no anomaly, no property added. The checker computes the interval and counts the clocks itself, so everything the counter and target do before release is checked through hiccup_done; the one promise it cannot see is the counter held at its target after release (M9), which needs a dut_ port. The shadow traces reach cool_counter values up to 1,596 against targets of at most 192: the profile changes base_clks and strike_level at random during S_HICCUP, which the input contracts forbid (base_clks only in S_OFF, strike_level only on the clock after entry), and a target lowered below a running count lets the counter pass over it and count on towards its 22-bit wrap. That is the header's own condition (the target only ever grows), so it is not a fault, but it means much of the shadow stimulus exercises an illegal case; a profile that moved base_clks and strike_level only while hiccup_active is low would mine the legal behaviour. base_clks never goes above 63 in any trace, so its upper 14 bits never toggle.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
