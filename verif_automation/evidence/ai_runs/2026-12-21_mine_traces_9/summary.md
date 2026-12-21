# Trace-mined candidates judged for `input_debounce` - 2026-12-21 - commit 2b9f381

Scratch run: `2026-12-21_154544_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 6.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `target_clks <= ASSERT_CLKS` | 83481 | coincidence | - | - |
| M2 | range | `target_clks >= RELEASE_CLKS` | 83481 | coincidence | - | - |
| M3 | next | `(disagree_counter == RELEASE_CLKS) |=> !flag_out` | 2070 | coincidence | - | - |
| M4 | next | `(disagree_counter == 5) |=> !flag_out` | 1920 | coincidence | - | - |
| M5 | next | `(disagree_counter == 6) |=> !flag_out` | 1800 | coincidence | - | - |
| M6 | holds_until | `flag_out, once true, ends only on the clock after !flag_in` | 33615 | already_checked | a_flag_out_faithful | - |
| M7 | holds_until | `!flag_out, once true, ends only on the clock after flag_in` | 49866 | already_checked | a_flag_out_faithful | - |
| M8 | changes_need_input | `flag_out changes only within 8 clocks of a change of an input` | 3057 | coincidence | - | - |
| M9 | changes_need_input | `disagree_counter changes only within 8 clocks of a change of an input` | 24600 | coincidence | - | - |
| M10 | changes_need_input | `target_clks changes only within 0 clocks of a change of an input` | 6192 | already_checked | a_gap2_flag_out_qualified_strict, a_ASSERT_and_RELEASE_work | - |
| M11 | pulse_width | `flag_out is high at least 3 clocks at a time` | 1799 | coincidence | - | - |
| M12 | min_gap | `flag_out stays low at least 5 clocks between pulses` | 1522 | coincidence | - | - |
| M13 | next_and | `(!flag_in && (disagree_counter == 3)) |=> !flag_out` | 1829 | intended | - | kept: a_release_terminal_count_flips |
| M14 | next_and | `(flag_in && (disagree_counter == 7)) |=> flag_out` | 1518 | intended | - | kept: a_assert_terminal_count_flips |
| M15 | next_and | `(!flag_in && !flag_out) |=> (disagree_counter == 0)` | 33412 | intended | - | kept: a_agree_low_clears_counter |
| M16 | next_and | `(flag_in && (disagree_counter == 5)) |=> (disagree_counter == 6)` | 1807 | intended | - | kept: a_counter_counts_disagreement |
| M17 | next_and | `(flag_in && (disagree_counter == 6)) |=> (disagree_counter == 7)` | 1653 | coincidence | - | - |
| M18 | next_and | `(flag_in && flag_out) |=> (disagree_counter == 0)` | 25900 | intended | - | kept: a_agree_high_clears_counter |
| M19 | next_and | `(!flag_in && (disagree_counter inside {3, 4, 5, 6})) |=> (disagree_counter == 0)` | 2232 | coincidence | - | - |
| M20 | next_and | `(!flag_in && (disagree_counter == RELEASE_CLKS)) |=> (disagree_counter == 0)` | 142 | intended | - | kept: a_abandoned_assert_count_cleared |
| M21 | change_follows | `flag_out changes only 0 clocks after a change of disagree_counter` | 3200 | coincidence | - | - |
| M22 | change_follows | `target_clks changes only 0 clocks after a change of flag_in (and after every one)` | 6192 | already_checked | a_gap2_flag_out_qualified_strict, a_ASSERT_and_RELEASE_work | - |

Verdicts: intended 6, already_checked 4, coincidence 12, looks_wrong 0

## Intended

- M13 `(!flag_in && (disagree_counter == 3)) |=> !flag_out` (support 1829): Restated from the count 3 (RELEASE_CLKS - 1 of the shadow build only; the testbench's 3 is its RELEASE_CLKS, where no release window reaches it) to the parameter form, with flag_out high added to the antecedent so it names the release window (with flag_out low the clock is an agreement and nothing is owed). The RTL comment promises it: flip the believed state once the disagreement has persisted for the selected qualification time, the count reaching target - 1 being that edge. The checker times flips only with its own hold_count; nothing ties the DUT's disagree_counter at its terminal count to the flip (a_counter_clear_on_flip is the other direction: a flip clears it). The consequent is gated on clks_since_release, as a_window_abandoned is, so a reset pulse between edges that returns a RESET_VALUE 1 flag high is excused.
- M14 `(flag_in && (disagree_counter == 7)) |=> flag_out` (support 1518): As M13 for the assert direction: restated from the count 7 (ASSERT_CLKS - 1 of the shadow build only) to ASSERT_CLKS - 1, with flag_out low added to name the assert window. An assert window at its terminal count asserts flag_out on the next edge, the promise the RTL's flip block and its comment make; no assertion ties the DUT's counter to it. Gated on clks_since_release for a reset pulse between edges into a RESET_VALUE 0 instance.
- M15 `(!flag_in && !flag_out) |=> (disagree_counter == 0)` (support 33412): The RTL comment promises it: count the clocks flag_in has disagreed with the believed state, and clear the count the moment they agree again, so only a continuously stable input qualifies. Agreement with both low clears the counter on the next edge, from any count. No assertion says so: a_counter_steps_or_clears allows a +1 on an agreeing clock, and a_window_abandoned reads the counter only after a window of more than one disagreeing clock is cut. Kept as drafted; a reset pulse between edges also lands 0, so no extra guard is needed.
- M16 `(flag_in && (disagree_counter == 5)) |=> (disagree_counter == 6)` (support 1807): Restated from the count 5 -> 6 (inside the shadow build's 8-clock assert window only) to the promise behind it: while flag_in disagrees with flag_out and the count is below the pending target less one, the counter advances by exactly one - the RTL's count of continuous disagreement (the counter block's increment branch, compared against target_clks - 1 as written there, with target_clks the choice by flag_in). a_counter_steps_or_clears allows a clear instead of the step, so a counter that dropped a window part-way was caught only by the flip timing of the checker's own hold_count. Gated on clks_since_release, as a reset pulse between edges legally clears the count.
- M18 `(flag_in && flag_out) |=> (disagree_counter == 0)` (support 25900): As M15 with both high: the count clears the moment flag_in agrees again, the RTL comment's promise; no assertion clears it on agreement. A release attempt that is abandoned (flag_in back high) therefore leaves no count for the next one.
- M20 `(!flag_in && (disagree_counter == RELEASE_CLKS)) |=> (disagree_counter == 0)` (support 142): Generalized from == RELEASE_CLKS to >= RELEASE_CLKS, as for a_long_count_is_assert_window: a count of RELEASE_CLKS or more is an assert window in progress (flag_out low), so flag_in low there is an abandoned assert, and the count clears on the next edge rather than being handed to the release direction - where it would already be past the release target. Promised by the clear on agreement in the RTL comment for every parameter value (vacuous when RELEASE_CLKS is not below ASSERT_CLKS). The == form is never reached in the testbench (support 0 there), the >= form is: its glitch scenario abandons an assert window at a count of 4.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `target_clks <= ASSERT_CLKS` (support 83481): Restated over the ports this is flag_in ? ASSERT_CLKS : RELEASE_CLKS <= ASSERT_CLKS, a fact about the parameters: it holds only because both builds have ASSERT_CLKS at or above RELEASE_CLKS. The header says ASSERT_CLKS is expected to be the larger but the counter is sized for either so a call-site override cannot truncate, so a build with RELEASE_CLKS above ASSERT_CLKS is legal and breaks it. It says nothing about the design.
- M2 `target_clks >= RELEASE_CLKS` (support 83481): As M1 from below: RELEASE_CLKS <= target holds only while RELEASE_CLKS is the smaller time; a legal override the other way breaks it.
- M3 `(disagree_counter == RELEASE_CLKS) |=> !flag_out` (support 2070): A count of RELEASE_CLKS can only belong to an assert window (a_long_count_is_assert_window), and that window flips flag_out on the edge its count reaches ASSERT_CLKS - 1. With ASSERT_CLKS = RELEASE_CLKS + 1 (legal) that is this very count, and flag_out rises on the next clock. Neither build has that pair (5/3, 8/4).
- M4 `(disagree_counter == 5) |=> !flag_out` (support 1920): A count of 5 is followed by flag_out still low only because the shadow build's ASSERT_CLKS is 8 (the testbench count never reaches 5); with ASSERT_CLKS 6 the assert window completes at 5 and flag_out rises. The parameter form is M14's property.
- M5 `(disagree_counter == 6) |=> !flag_out` (support 1800): As M4 for a count of 6: broken by a legal build with ASSERT_CLKS 7.
- M8 `flag_out changes only within 8 clocks of a change of an input` (support 3057): The delay of 8 is the shadow build's ASSERT_CLKS (CNT_MAX): a flip follows the flag_in change that opened its window by exactly that window's target, so a build with a larger ASSERT_CLKS or RELEASE_CLKS (the real DEBOUNCE_ASSERT_CLKS is 50000) legally exceeds 8. The parameter form - no change while agreeing, the flip owed when a window completes - is groups 1 and 4.
- M9 `disagree_counter changes only within 8 clocks of a change of an input` (support 24600): As M8: the counter keeps counting for up to CNT_MAX - 1 clocks after the change that opened its window; 8 is the shadow build's CNT_MAX.
- M11 `flag_out is high at least 3 clocks at a time` (support 1799): 3 is the testbench build's RELEASE_CLKS (the shadow's is 4): a flag_out pulse lasts at least RELEASE_CLKS clocks, so a build with RELEASE_CLKS 1 or 2 legally gives shorter pulses. The parameter form is held by a_gap2_flag_out_qualified_strict (a fall needs hold_count at RELEASE_CLKS).
- M12 `flag_out stays low at least 5 clocks between pulses` (support 1522): 5 is the testbench build's ASSERT_CLKS (the shadow's is 8): flag_out stays low at least ASSERT_CLKS clocks between pulses, so a smaller ASSERT_CLKS legally gives shorter gaps; N1 shows the same rule at 8 broken by the testbench's 5. The parameter form is a_gap2_flag_out_qualified_strict's.
- M17 `(flag_in && (disagree_counter == 6)) |=> (disagree_counter == 7)` (support 1653): A numeric instance of M16's step: a count of 6 steps to 7 only because the shadow build's ASSERT_CLKS is 8; with ASSERT_CLKS 7 the count of 6 is the terminal count and clears with the flip. The parameter form is M16's property (and M14's at the terminal count).
- M19 `(!flag_in && (disagree_counter inside {3, 4, 5, 6})) |=> (disagree_counter == 0)` (support 2232): With flag_in low a count of 3 to 6 is either an assert window just abandoned (agreement, which clears - M15) or a release window at its terminal count 3 (which clears with the flip), and nothing else only because the shadow build's RELEASE_CLKS is 4; with a larger RELEASE_CLKS a release window at 3 legally steps to 4. The parameter forms are M15's and M13's properties with a_counter_clear_on_flip.
- M21 `flag_out changes only 0 clocks after a change of disagree_counter` (support 3200): On a flip the counter clears (a_counter_clear_on_flip) from its terminal count target - 1; that is a change only while both targets are at least 2. ASSERT_CLKS or RELEASE_CLKS of 1 is legal (the RTL's legality check asks only >= 1), and then the counter reads 0 before and after the flip. The parameter-free form is a_counter_clear_on_flip.

## Already checked

- M6 `flag_out, once true, ends only on the clock after !flag_in` (support 33615): While flag_in agrees with flag_out (both high) flag_out is stable on the next edge: a_flag_out_faithful. The checker guards it with clks_since_release, which also excuses the edge after a reset pulse between edges, where a RESET_VALUE 0 instance legally drops flag_out; the drafted $past(rst_n) guard would not.
- M7 `!flag_out, once true, ends only on the clock after flag_in` (support 49866): As M6 with both low: a_flag_out_faithful.
- M10 `target_clks changes only within 0 clocks of a change of an input` (support 6192): target_clks is the RTL's combinational choice of ASSERT_CLKS or RELEASE_CLKS by flag_in, and the miner restated it so: over the ports the rule becomes a change of a function of flag_in implies a change of flag_in, true of the parameters alone and silent about the design. The signal itself has no port; what it does is time each flip, and a target that moved without flag_in would mistime one - early fails a_gap2_flag_out_qualified_strict, late fails a_ASSERT_and_RELEASE_work. No property: the restated text is a tautology.
- M22 `target_clks changes only 0 clocks after a change of flag_in (and after every one)` (support 6192): The same restated text as M10 (change_follows instead of changes_need_input): over the ports a tautology about flag_in and the parameters. The effect of target_clks - the timing of each flip - is checked by a_gap2_flag_out_qualified_strict and a_ASSERT_and_RELEASE_work.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | min_gap | `flag_out stays low at least 8 clocks between pulses` | 1522 | E1, E2 | legal_corner_case | a_gap2_flag_out_qualified_strict, a_flag_out_qualified | - |

Anomaly verdicts: legal_corner_case 1, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `flag_out stays low at least 8 clocks between pulses` (support 1522, broken 2 times): E1 and E2 (testbench clocks 11 and 55, the same directed sequence, 8 and 52 clocks after a release, no unsampled pulse): flag_out falls after flag_in has been low for RELEASE_CLKS (3) clocks; flag_in rises on that same clock, the counter restarts from 0 and counts 0 to 4, and flag_out rises again after exactly ASSERT_CLKS = 5 low clocks. The mined gap of 8 is the shadow build's ASSERT_CLKS; the testbench builds with 5. What the module promises instead is a gap of at least ASSERT_CLKS clocks - an assert is earned by ASSERT_CLKS consecutive disagreeing clocks - which a_gap2_flag_out_qualified_strict (and a_flag_out_qualified, one clock looser) already checks; the break meets it exactly.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_abandoned_assert_count_cleared | 1 |
| c_agree_high_clears_counter | 1 |
| c_agree_low_clears_counter | 2 |
| c_assert_terminal_count_flips | 4 |
| c_counter_counts_disagreement | 42 |
| c_release_terminal_count_flips | 6 |

Assertions armed: 11 before, 17 after. Covers hit: 12 of 12 before, 18 of 18 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_abandoned_assert_count_cleared is thin: 1 hits (under 10)

Warning: new cover c_agree_high_clears_counter is thin: 1 hits (under 10)

Warning: new cover c_agree_low_clears_counter is thin: 2 hits (under 10)

Warning: new cover c_assert_terminal_count_flips is thin: 4 hits (under 10)

Warning: new cover c_release_terminal_count_flips is thin: 6 hits (under 10)

## Surviving mutants against the new checker

Killed by a kept property: 0 of 3; by a kept property alone: 0. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| input_debounce.84.CST.1 | 54bff2c448#1 | equivalent | survived | - | - |
| input_debounce.84.CST.2 | 38a008cf42#1 | equivalent | survived | - | - |
| input_debounce.176.CTD.1 | c403cb5db0#1 | equivalent | survived | - | - |

## Checker additions

```diff
--- a/sva/inputs/input_debounce_sva.sv
+++ b/sva/inputs/input_debounce_sva.sv
@@ -558,2 +558,230 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidates M13, M14, M15, M16, M18, M20 (judged intended) of the
+         input_debounce trace-mining run (make mine), by the mine_traces task,
+         passed by its gate: lint clean, the module's testbench passing on the
+         real RTL, every cover hit. Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M13):
+         A release window whose own disagreement counter has reached
+         RELEASE_CLKS - 1, with flag_in still low against flag_out high,
+         releases flag_out on the next edge. This ties the DUT's counter, which
+         the header names, to the flip it times: the flip-timing groups use the
+         checker's own hold_count, so a counter whose terminal count stopped
+         producing the flip, or a flip compare that read some other count,
+         showed only where the two models disagreed.
+*/
+
+// mined: next_and `(!flag_in && (disagree_counter == 3)) |=> !flag_out`,
+// support 1829 (tested on testbench 0, shadow 261, shadow_r2 538, shadow_r3
+// 1030 clocks)
+
+property p_release_terminal_count_flips;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && flag_out && !flag_in && (dut_disagree_counter == CNT_W'(RELEASE_CLKS - 1)) |=> (clks_since_release -> !flag_out);
+
+endproperty
+
+a_release_terminal_count_flips: assert property (p_release_terminal_count_flips)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_release_terminal_count_flips: disagree_counter reached RELEASE_CLKS - 1 with flag_in low against flag_out high, but flag_out did not release on the next edge"));
+
+  end
+
+c_release_terminal_count_flips: cover property (@(posedge clk) disable iff (!rst_n)
+  flag_out && !flag_in && (dut_disagree_counter == CNT_W'(RELEASE_CLKS - 1)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M14):
+         An assert window whose own disagreement counter has reached
+         ASSERT_CLKS - 1, with flag_in still high against flag_out low, asserts
+         flag_out on the next edge - the counter's terminal count is the
+         qualification the header describes. Complements the release form and
+         a_counter_clear_on_flip, which reads the counter after a flip but not
+         the flip a terminal count owes.
+*/
+
+// mined: next_and `(flag_in && (disagree_counter == 7)) |=> flag_out`, support
+// 1518 (tested on testbench 0, shadow 203, shadow_r2 450, shadow_r3 865
+// clocks)
+
+property p_assert_terminal_count_flips;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && !flag_out && flag_in && (dut_disagree_counter == CNT_W'(ASSERT_CLKS - 1)) |=> (clks_since_release -> flag_out);
+
+endproperty
+
+a_assert_terminal_count_flips: assert property (p_assert_terminal_count_flips)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_assert_terminal_count_flips: disagree_counter reached ASSERT_CLKS - 1 with flag_in high against flag_out low, but flag_out did not assert on the next edge"));
+
+  end
+
+c_assert_terminal_count_flips: cover property (@(posedge clk) disable iff (!rst_n)
+  !flag_out && flag_in && (dut_disagree_counter == CNT_W'(ASSERT_CLKS - 1)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 12 (trace-mined candidate M15):
+         With flag_in and flag_out both low there is no transition pending, and
+         the disagreement counter is cleared on the next edge whatever it held,
+         so a later assert must earn its whole ASSERT_CLKS from zero. A counter
+         that kept or advanced a count through agreement would let separated
+         glitches add up into a false assert - the false shutdown the header
+         guards against.
+*/
+
+// mined: next_and `(!flag_in && !flag_out) |=> (disagree_counter == 0)`,
+// support 33412 (tested on testbench 39, shadow 4625, shadow_r2 9316,
+// shadow_r3 19432 clocks)
+
+property p_agree_low_clears_counter;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && (!flag_in && !flag_out) |=> (dut_disagree_counter == '0);
+
+endproperty
+
+a_agree_low_clears_counter: assert property (p_agree_low_clears_counter)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_agree_low_clears_counter: flag_in agreed with flag_out low, but disagree_counter was not cleared on the next edge"));
+
+  end
+
+c_agree_low_clears_counter: cover property (@(posedge clk) disable iff (!rst_n)
+  !flag_in && !flag_out && (dut_disagree_counter != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M16):
+         While a transition is pending - flag_in differing from flag_out - and
+         the count is still below the pending direction's target less one, the
+         disagreement counter advances by exactly one each edge. Together with
+         the clear on agreement and the flip at the terminal count, this pins
+         the DUT's counter to the number of consecutive disagreeing clocks,
+         which is what the qualification time measures.
+*/
+
+// mined: next_and `(flag_in && (disagree_counter == 5)) |=> (disagree_counter
+// == 6)`, support 1807 (tested on testbench 0, shadow 243, shadow_r2 533,
+// shadow_r3 1031 clocks)
+
+property p_counter_counts_disagreement;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && (flag_in != flag_out) && (dut_disagree_counter < (flag_in ? CNT_W'(ASSERT_CLKS - 1) : CNT_W'(RELEASE_CLKS - 1))) |=> (clks_since_release -> (dut_disagree_counter == $past(dut_disagree_counter) + 1'b1));
+
+endproperty
+
+a_counter_counts_disagreement: assert property (p_counter_counts_disagreement)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_counter_counts_disagreement: flag_in disagreed with flag_out below the window target, but disagree_counter did not advance by one on the next edge"));
+
+  end
+
+c_counter_counts_disagreement: cover property (@(posedge clk) disable iff (!rst_n)
+  (flag_in != flag_out) && (dut_disagree_counter < (flag_in ? CNT_W'(ASSERT_CLKS - 1) : CNT_W'(RELEASE_CLKS - 1))) && (dut_disagree_counter != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 14 (trace-mined candidate M18):
+         With flag_in and flag_out both high there is no transition pending,
+         and the disagreement counter is cleared on the next edge, so a later
+         release must earn its whole RELEASE_CLKS from zero and short low
+         glitches on a faulted flag cannot add up into a false release.
+*/
+
+// mined: next_and `(flag_in && flag_out) |=> (disagree_counter == 0)`, support
+// 25900 (tested on testbench 36, shadow 3911, shadow_r2 7377, shadow_r3 14576
+// clocks)
+
+property p_agree_high_clears_counter;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && (flag_in && flag_out) |=> (dut_disagree_counter == '0);
+
+endproperty
+
+a_agree_high_clears_counter: assert property (p_agree_high_clears_counter)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_agree_high_clears_counter: flag_in agreed with flag_out high, but disagree_counter was not cleared on the next edge"));
+
+  end
+
+c_agree_high_clears_counter: cover property (@(posedge clk) disable iff (!rst_n)
+  flag_in && flag_out && (dut_disagree_counter != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 15 (trace-mined candidate M20):
+         An assert window abandoned past RELEASE_CLKS clocks - flag_in falling
+         back while the count is already at or above the release target -
+         clears the count on the next edge. A count carried over would already
+         meet the release target and could flip flag_out with no release window
+         behind it, which is the sharpest form of the glitch-accumulation the
+         clear on agreement exists to stop.
+*/
+
+// mined: next_and `(!flag_in && (disagree_counter == RELEASE_CLKS)) |=>
+// (disagree_counter == 0)`, support 142 (tested on testbench 0, shadow 18,
+// shadow_r2 47, shadow_r3 77 clocks)
+
+property p_abandoned_assert_count_cleared;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && !flag_in && (dut_disagree_counter >= CNT_W'(RELEASE_CLKS)) |=> (dut_disagree_counter == '0);
+
+endproperty
+
+a_abandoned_assert_count_cleared: assert property (p_abandoned_assert_count_cleared)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_abandoned_assert_count_cleared: an assert window was abandoned with disagree_counter at or above RELEASE_CLKS, but the count was not cleared on the next edge"));
+
+  end
+
+c_abandoned_assert_count_cleared: cover property (@(posedge clk) disable iff (!rst_n)
+  !flag_in && (dut_disagree_counter >= CNT_W'(RELEASE_CLKS)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: Six new properties, all on the DUT's own disagree_counter, which the checker's header makes part of the contract: the existing trace-mined groups bound it, read it at a flip and limit its steps to +1 or clear, but nothing said when it must clear or must step, or that its terminal count produces the flip - the flip-timing groups use the checker's own hold_count. M13 and M14 tie the terminal count to the flip each way, M15 and M18 clear it on agreement, M16 makes it count, and M20 clears an assert window abandoned past the release target. Where a consequent can be undone by a reset pulse between edges, it is gated on clks_since_release as a_window_abandoned is. The coincidences are almost all parameter values: both traced builds have ASSERT_CLKS above RELEASE_CLKS (5/3 and 8/4) and RESET_VALUE 1, so numeric counts, widths and gaps (M3 to M5, M8, M9, M11, M12, M17, M19, M21) and the target ordering (M1, M2) come out as rules. The testbench also instantiates a symmetric RESET_VALUE 0 debouncer (u_dut_sym), but trace mining reads only the first instance's scope, so the symmetric and reset-low cases - which the gate's testbench run does check every property against - are never mined; a shadow profile variant with RESET_VALUE 0, equal times and a target of 1 would exercise them. The testbench trace is short (123 counted clocks) and reached counts only up to 4.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
