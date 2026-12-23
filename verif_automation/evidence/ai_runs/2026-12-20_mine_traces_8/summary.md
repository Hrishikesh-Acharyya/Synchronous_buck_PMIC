# Trace-mined candidates judged for `input_debounce` - 2026-12-20 - commit c37416e

Scratch run: `2026-12-20_231448_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 4.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `disagree_counter <= 7` | 83481 | intended | - | kept: a_counter_below_cnt_max |
| M2 | range | `target_clks <= ASSERT_CLKS` | 83481 | coincidence | - | - |
| M3 | range | `target_clks >= RELEASE_CLKS` | 83481 | coincidence | - | - |
| M4 | encoding | `target_clks takes only 3, 4, 5, 8` | 83481 | coincidence | - | - |
| M5 | implies | `(disagree_counter == RELEASE_CLKS) -> !flag_out` | 2075 | intended | - | kept: a_long_count_is_assert_window |
| M6 | implies | `(disagree_counter == 3'd4) -> !flag_out` | 2075 | coincidence | - | - |
| M7 | implies | `(disagree_counter == 3'd5) -> !flag_out` | 1923 | coincidence | - | - |
| M8 | implies | `(disagree_counter == 3'd6) -> !flag_out` | 1807 | coincidence | - | - |
| M9 | implies | `(disagree_counter == 3'd7) -> !flag_out` | 1653 | coincidence | - | - |
| M10 | next | `(disagree_counter == RELEASE_CLKS) |=> !flag_out` | 2070 | coincidence | - | - |
| M11 | next | `(disagree_counter == 3'd5) |=> !flag_out` | 1920 | coincidence | - | - |
| M12 | next | `(disagree_counter == 3'd6) |=> !flag_out` | 1800 | coincidence | - | - |
| M13 | next | `(disagree_counter == 3'd7) |=> (disagree_counter == 3'd0)` | 1643 | coincidence | - | - |
| M14 | holds_until | `flag_out, once true, ends only on the clock after !flag_in` | 33615 | already_checked | a_flag_out_faithful | - |
| M15 | holds_until | `!flag_out, once true, ends only on the clock after flag_in` | 49866 | already_checked | a_flag_out_faithful | - |
| M16 | changes_with | `flag_out changes only on a clock where (disagree_counter == 3'd0)` | 3200 | intended | - | kept: a_counter_clear_on_flip |
| M17 | changes_need_input | `flag_out changes only within 8 clocks of a change of an input` | 3057 | coincidence | - | - |
| M18 | changes_need_input | `disagree_counter changes only within 8 clocks of a change of an input` | 24600 | coincidence | - | - |
| M19 | changes_need_input | `target_clks changes only within 0 clocks of a change of an input` | 6192 | intended | - | needs a dut_ port: target_clks |
| M20 | pulse_width | `flag_out is high at least 3 clocks at a time` | 1799 | coincidence | - | - |
| M21 | min_gap | `flag_out stays low at least 5 clocks between pulses` | 1522 | coincidence | - | - |
| M22 | counter_step | `disagree_counter steps only by hold, +1, clear to 0` | 20692 | intended | - | kept: a_counter_steps_or_clears |
| M23 | transitions | `target_clks steps only 3->5, 4->8, 5->3, 8->4` | 6192 | coincidence | - | - |

Verdicts: intended 5, already_checked 2, coincidence 16, looks_wrong 0

## Intended

- M1 `disagree_counter <= 7` (support 83481): Restated from the number 7 (CNT_MAX - 1 of the shadow build, ASSERT_CLKS 8) to the parameter form; the testbench build's largest count, 4, is CNT_MAX - 1 there too. The header promises the count clears on the edge it reaches its target, and a disagreement window keeps one target throughout (flag_in reversing makes it agree with flag_out, which clears), so the count never exceeds the larger target less one, for every parameter value. No existing assertion bounds the DUT's own disagree_counter: groups 3, 4 and gap 2 time the flips with the checker's hold_count, and gap 1 and group 5 read the counter only in reset and after a glitch.
- M5 `(disagree_counter == RELEASE_CLKS) -> !flag_out` (support 2075): Generalized from == RELEASE_CLKS to >= RELEASE_CLKS, which holds for every parameter value. A release window's count clears on reaching RELEASE_CLKS - 1, so a count of RELEASE_CLKS or more can only be an assert window in progress: flag_in high against flag_out low, and the edge that wrote that count did not flip flag_out (it incremented, which the flip condition excludes). When RELEASE_CLKS is not below ASSERT_CLKS the antecedent never holds. No existing assertion ties the DUT's counter to the window direction.
- M16 `flag_out changes only on a clock where (disagree_counter == 3'd0)` (support 3200): The header promises the count clears on the edge it reaches its target, which is the edge flag_out flips on, so on the clock a change of flag_out is first seen the counter reads 0 and the next window starts from zero. No existing assertion reads the DUT's counter at a flip: gap 2 times the next window with the checker's own hold_count and catches a stale count only when flag_in reverses at once and the window is cut short; group 5 reads the counter only after a glitch. Holds for every parameter value; the drafted property is kept as it stands.
- M19 `target_clks changes only within 0 clocks of a change of an input` (support 6192): target_clks is the combinational choice of ASSERT_CLKS or RELEASE_CLKS by flag_in, so it changes only with flag_in on the same clock. It has no checker port; restated over the ports it is the checker's own qual_target, which is built from flag_in the same way, so the restatement says nothing. Needs a dut_ port; no property.
- M22 `disagree_counter steps only by hold, +1, clear to 0` (support 20692): Tightened from hold, +1 or clear to +1 or clear: on every edge the RTL either increments the count (disagreeing, below target - 1) or clears it, so it never holds a non-zero value - every hold in the traces was 0 -> 0, which is the clear. The header promises the count runs only through continuous disagreement and clears on any agreement and at its target. No existing assertion checks the DUT counter's steps (group 5 reads it only after a glitch of more than one clock, gap 1 only in reset), so a counter that froze on agreement for one edge, stepped by two, or held at its target passed. Holds for every parameter value.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M2 `target_clks <= ASSERT_CLKS` (support 83481): target_clks is ASSERT_CLKS or RELEASE_CLKS, chosen by flag_in. It stays at or below ASSERT_CLKS only because both builds had ASSERT_CLKS above RELEASE_CLKS; the header sizes the counter for either being larger, and an override with RELEASE_CLKS above ASSERT_CLKS (legal) breaks the rule. Also not expressible.
- M3 `target_clks >= RELEASE_CLKS` (support 83481): As M2: target_clks at or above RELEASE_CLKS holds only while ASSERT_CLKS is the larger, which the module does not require.
- M4 `target_clks takes only 3, 4, 5, 8` (support 83481): The values are the two builds' ASSERT_CLKS and RELEASE_CLKS (5 and 3, 8 and 4); any other override gives other values.
- M6 `(disagree_counter == 3'd4) -> !flag_out` (support 2075): A numeric instance of M5 for these builds: a count of 4 implies an assert window only because RELEASE_CLKS was 3 or 4. With RELEASE_CLKS above 4 a release window legally reaches 4 with flag_out high. The parameter form is M5's property.
- M7 `(disagree_counter == 3'd5) -> !flag_out` (support 1923): As M6 for a count of 5: broken by a legal build with RELEASE_CLKS above 5; the parameter form is M5's.
- M8 `(disagree_counter == 3'd6) -> !flag_out` (support 1807): As M6 for a count of 6; the parameter form is M5's.
- M9 `(disagree_counter == 3'd7) -> !flag_out` (support 1653): As M6 for a count of 7; the parameter form is M5's.
- M10 `(disagree_counter == RELEASE_CLKS) |=> !flag_out` (support 2070): A count of RELEASE_CLKS is followed by flag_out still low only because neither build had ASSERT_CLKS equal to RELEASE_CLKS + 1; with that legal override the assert window completes at a count of RELEASE_CLKS and flag_out rises on the next edge.
- M11 `(disagree_counter == 3'd5) |=> !flag_out` (support 1920): A count of 5 followed by flag_out low holds only because the shadow build's ASSERT_CLKS is 8 and the testbench's count never reaches 5; with ASSERT_CLKS 6 the window completes at 5 and flag_out rises.
- M12 `(disagree_counter == 3'd6) |=> !flag_out` (support 1800): As M11 for a count of 6: broken by a legal build with ASSERT_CLKS 7.
- M13 `(disagree_counter == 3'd7) |=> (disagree_counter == 3'd0)` (support 1643): 7 is CNT_MAX - 1 of the shadow build only; with a larger CNT_MAX a count of 7 legally steps to 8. The parameter-free form - the largest count is always followed by 0 - follows from M1's bound and M22's step property together, so it is not written again.
- M17 `flag_out changes only within 8 clocks of a change of an input` (support 3057): The delay of 8 is the shadow build's ASSERT_CLKS (CNT_MAX). A flip follows the flag_in change that opened its window by exactly that window's target, so with a larger ASSERT_CLKS or RELEASE_CLKS the delay legally exceeds 8. The parameter form - a flip within its target of the change - is held by groups 1 and 4 (no change while agreeing, the flip owed when the window completes).
- M18 `disagree_counter changes only within 8 clocks of a change of an input` (support 24600): As M17: the counter keeps counting for up to CNT_MAX - 1 clocks after the flag_in change that opened its window, so the 8 is the shadow build's CNT_MAX; a larger build legally breaks it.
- M20 `flag_out is high at least 3 clocks at a time` (support 1799): 3 is the testbench build's RELEASE_CLKS (the shadow's is 4): a flag_out pulse lasts at least RELEASE_CLKS clocks, so a build with RELEASE_CLKS 1 or 2 legally gives shorter pulses. The parameter form is held by gap 2's strict lower bound (a fall needs hold_count at RELEASE_CLKS).
- M21 `flag_out stays low at least 5 clocks between pulses` (support 1522): 5 is the testbench build's ASSERT_CLKS (the shadow's is 8): flag_out stays low at least ASSERT_CLKS clocks between pulses, so a build with a smaller ASSERT_CLKS legally gives shorter gaps; anomaly N1 shows the same rule at 8 broken by the testbench's 5. The parameter form is gap 2's strict lower bound.
- M23 `target_clks steps only 3->5, 4->8, 5->3, 8->4` (support 6192): The steps are between the two builds' ASSERT_CLKS and RELEASE_CLKS values (3 and 5, 4 and 8); with other overrides the values differ. Its parameter form - target_clks moves only between RELEASE_CLKS and ASSERT_CLKS, with flag_in - is M19's and needs a target_clks port.

## Already checked

- M14 `flag_out, once true, ends only on the clock after !flag_in` (support 33615): Group 1: while flag_in agrees with flag_out (both high), flag_out is stable on the next edge.
- M15 `!flag_out, once true, ends only on the clock after flag_in` (support 49866): Group 1 with both low.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | min_gap | `flag_out stays low at least 8 clocks between pulses` | 1522 | E1, E2 | legal_corner_case | a_gap2_flag_out_qualified_strict, a_flag_out_qualified | - |

Anomaly verdicts: legal_corner_case 1, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `flag_out stays low at least 8 clocks between pulses` (support 1522, broken 2 times): E1 and E2 (testbench, clocks 11 and 55, the same directed sequence): flag_out falls after flag_in has been low for RELEASE_CLKS (3) clocks; flag_in rises on that same clock, the counter restarts from 0 and counts 0 to 4, and flag_out rises again after exactly ASSERT_CLKS = 5 low clocks. The mined gap of 8 is the shadow build's ASSERT_CLKS; the testbench builds with ASSERT_CLKS 5. What the module promises instead is a gap of at least ASSERT_CLKS clocks - an assert must be earned by ASSERT_CLKS consecutive disagreeing clocks - which gap 2's strict lower bound (and group 3's looser one) already checks, and the break meets it exactly.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_counter_below_cnt_max | 5 |
| c_counter_clear_on_flip | 10 |
| c_counter_steps_or_clears | 50 |
| c_long_count_is_assert_window | 10 |

Assertions armed: 7 before, 11 after. Covers hit: 8 of 8 before, 12 of 12 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_counter_below_cnt_max is thin: 5 hits (under 10)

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
@@ -402,2 +402,158 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidates M1, M5, M16, M22 (judged intended) of the
+         input_debounce trace-mining run (make mine), by the mine_traces task,
+         passed by its gate: lint clean, the module's testbench passing on the
+         real RTL, every cover hit. Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 6 (trace-mined candidate M1):
+         The disagreement counter never exceeds the longer qualification time
+         less one. The count clears on the edge it reaches its window's target
+         (the edge flag_out flips on) and a window keeps one target from start
+         to end, so a value of CNT_MAX or more means a count that ran past its
+         target or was never cleared. Groups 3, 4 and gap 2 time the flips with
+         the checker's own hold_count, so a DUT counter that overruns while
+         flag_out still flips on time passed them.
+*/
+
+// mined: range `disagree_counter <= 7`, support 83481 (tested on testbench
+// 123, shadow 11890, shadow_r2 23814, shadow_r3 47654 clocks)
+
+property p_counter_below_cnt_max;
+
+  @(posedge clk) disable iff (!rst_n)
+    dut_disagree_counter <= CNT_W'(CNT_MAX - 1);
+
+endproperty
+
+a_counter_below_cnt_max: assert property (p_counter_below_cnt_max)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_counter_below_cnt_max: disagree_counter is above CNT_MAX - 1, past the end of any qualification window"));
+
+  end
+
+c_counter_below_cnt_max: cover property (@(posedge clk) disable iff (!rst_n)
+  dut_disagree_counter == CNT_W'(CNT_MAX - 1));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 7 (trace-mined candidate M5):
+         A disagreement count of RELEASE_CLKS or more can only belong to an
+         assert qualification in progress, so flag_out is low. A release window
+         clears its count on the edge it reaches RELEASE_CLKS - 1, the edge
+         flag_out falls, so a release count that ran on past its target - or a
+         count left from an assert window after flag_out rose - shows here on
+         the clock it appears, before any flip is mistimed.
+*/
+
+// mined: implies `(disagree_counter == RELEASE_CLKS) -> !flag_out`, support
+// 2075 (antecedent held on testbench 5, shadow 284, shadow_r2 609, shadow_r3
+// 1177 clocks)
+
+property p_long_count_is_assert_window;
+
+  @(posedge clk) disable iff (!rst_n)
+    (dut_disagree_counter >= CNT_W'(RELEASE_CLKS)) |-> !flag_out;
+
+endproperty
+
+a_long_count_is_assert_window: assert property (p_long_count_is_assert_window)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_long_count_is_assert_window: disagree_counter is at or above RELEASE_CLKS with flag_out high, a release window that ran past its target"));
+
+  end
+
+c_long_count_is_assert_window: cover property (@(posedge clk) disable iff (!rst_n)
+  dut_disagree_counter >= CNT_W'(RELEASE_CLKS));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 8 (trace-mined candidate M16):
+         The qualification window that earns a flip is spent by it: the
+         disagreement counter clears on the edge flag_out changes, so the next
+         window, even one that starts on the very next clock with flag_in
+         reversing, has to earn its full qualification time. A count carried
+         over shows here on the flip itself, whatever flag_in does next.
+*/
+
+// mined: changes_with `flag_out changes only on a clock where
+// (disagree_counter == 3'd0)`, support 3200 (tested on testbench 123, shadow
+// 11890, shadow_r2 23814, shadow_r3 47654 clocks)
+
+property p_counter_clear_on_flip;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && $changed(flag_out)) |-> (dut_disagree_counter == '0);
+
+endproperty
+
+a_counter_clear_on_flip: assert property (p_counter_clear_on_flip)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_counter_clear_on_flip: flag_out flipped but disagree_counter was not cleared on the same edge"));
+
+  end
+
+c_counter_clear_on_flip: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && $changed(flag_out));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 9 (trace-mined candidate M22):
+         The disagreement counter moves by exactly one of two steps on every
+         edge: +1 while flag_in keeps disagreeing below the window's target, or
+         back to 0 on agreement or at the target. It never holds a non-zero
+         count, never skips and never decrements, so a window's length is the
+         count of consecutive disagreeing clocks, which is what the
+         qualification time measures.
+*/
+
+// mined: counter_step `disagree_counter steps only by hold, +1, clear to 0`,
+// support 20692 (tested on testbench 123, shadow 11890, shadow_r2 23814,
+// shadow_r3 47654 clocks)
+
+property p_counter_steps_or_clears;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) |-> ((dut_disagree_counter == $past(dut_disagree_counter) + 1'b1) || (dut_disagree_counter == '0));
+
+endproperty
+
+a_counter_steps_or_clears: assert property (p_counter_steps_or_clears)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_counter_steps_or_clears: disagree_counter neither advanced by one nor cleared"));
+
+  end
+
+c_counter_steps_or_clears: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && (dut_disagree_counter == $past(dut_disagree_counter) + 1'b1));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: Four properties over the DUT's own disagree_counter (it has a dut_ port): its bound (M1), its step (M22), its clear on a flip (M16), and that a count at or past RELEASE_CLKS is an assert window (M5). The existing groups time flag_out with the checker's own hold_count, so the counter itself was checked only in reset and after a glitch. Most numeric rules here are the builds' parameters in disguise (ASSERT_CLKS 5 and 8, RELEASE_CLKS 3 and 4) and are coincidences as numbers; their parameter forms are either already checked or the properties above. Trace quality: the testbench trace is short (123 counted clocks) and reached counts only up to 4; the shadow build reached 0 to 7. Neither build has RELEASE_CLKS at or above ASSERT_CLKS, ASSERT_CLKS equal to RELEASE_CLKS + 1, or a target of 1, so the symmetric en_from_switch-style instance and the smallest windows are untested by the traces; RESET_VALUE 0 is not built either.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
