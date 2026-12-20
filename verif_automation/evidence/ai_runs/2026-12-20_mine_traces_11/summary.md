# Trace-mined candidates judged for `pwm_mask` - 2026-12-20 - commit 92ef47a

Scratch run: `2026-12-20_232233_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 2.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `run_counter <= 96` | 112029 | coincidence | - | - |
| M2 | next | `!pwm_sync |=> !pwm_out` | 55288 | already_checked | a_mask_doesnt_produce_pwm | - |
| M3 | next | `!pwm_sync |=> pulse_allowed` | 55288 | already_checked | a_short_pulses_pass, a_gc2_pulse_passes_to_ceiling | - |
| M4 | next | `!pulse_allowed |=> !pwm_out` | 19028 | already_checked | a_long_pulses_truncated, a_gc2_pulse_cut_after_ceiling | - |
| M5 | holds_until | `!pwm_out, once true, ends only on the clock after pwm_sync` | 72411 | already_checked | a_mask_doesnt_produce_pwm | - |
| M6 | holds_until | `!pwm_out, once true, ends only on the clock after pulse_allowed` | 72411 | already_checked | a_pwm_out_cannot_go_back_up_once_truncated, a_gc4_stuck_high_stays_cut, a_mask_doesnt_produce_pwm | - |
| M7 | holds_until | `pulse_allowed, once true, ends only on the clock after pwm_sync` | 92979 | already_checked | a_short_pulses_pass, a_gc2_pulse_passes_to_ceiling | - |
| M8 | changes_with | `run_counter changes only on a clock where pulse_allowed` | 42256 | intended | - | needs a dut_ port: pulse_allowed |
| M9 | counter_step | `run_counter steps only by hold, +1, clear to 0` | 37567 | intended | - | kept: a_run_counter_steps |
| M10 | counter_bound | `run_counter saturates at 96: from there it only holds or clears` | 48 | intended | - | kept: a_run_counter_holds_at_ceiling |

Verdicts: intended 3, already_checked 6, coincidence 1, looks_wrong 0

## Intended

- M8 `run_counter changes only on a clock where pulse_allowed` (support 42256): The counter does not advance once the envelope is closed: it changes only by +1 below the ceiling (which also re-opens pulse_allowed) or by the low-phase clear (which re-arms it), and holds while the pulse is cut (RTL Purpose: saturates at max_on_counts rather than wrapping, so a PWM stuck high cannot roll the counter past its range and re-open the envelope). pulse_allowed has no checker port, but no dut_ port is needed: over the ports the same promise is that from the ceiling the count only holds or clears, given as the restated property under M10.
- M9 `run_counter steps only by hold, +1, clear to 0` (support 37567): run_counter counts the clocks of the present pulse: it is held at zero for the whole low phase, counts up through the high phase, and holds rather than wraps at the ceiling (RTL Purpose). Its only steps are hold, +1 and clear to 0. No group checks the counter's steps: group 4 checks the low-phase clear, and the gap closure groups pin the cut from the ports only while the ceiling is steady, so a count that jumped or was pulled to another value on a ceiling change passes them. The drafted property is kept; a reset between edges clears the count, which the rule allows.
- M10 `run_counter saturates at 96: from there it only holds or clears` (support 48): The drafted bound 96 is the testbench's ceiling, a coincidence; the rule the module promises is the same saturation over max_on_counts: from a count at or past the ceiling the counter only holds or clears (RTL: run_counter <= run_counter in the saturation branch; Purpose: saturates rather than wrapping, so a stuck-high input cannot re-open the envelope). Restated with the ceiling as sampled on the same edge as the count, the compare the RTL makes. No group checks it: gap group 4 checks the output stays cut, not the count, and a count clamped down to a ceiling lowered mid-pulse, or loaded with any other value, is invisible at pwm_out while the pulse lasts.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `run_counter <= 96` (support 112029): 96 is the largest ceiling the testbench drives (the shadow profile holds max_on_counts at 1 to 30), not a bound of the module: run_counter counts to whatever max_on_counts is, up to its 7-bit range, and holds above a ceiling lowered mid-pulse (header: saturates at max_on_counts rather than wrapping; the hold, not a clamp). The bound the module does promise - from the ceiling it only holds or clears - is given under M10, restated over max_on_counts.

## Already checked

- M2 `!pwm_sync |=> !pwm_out` (support 55288): pwm_sync low gives pwm_out low on the next edge: the contrapositive of group 1 (pwm_out high needs pwm_sync high on the previous edge).
- M3 `!pwm_sync |=> pulse_allowed` (support 55288): pulse_allowed is re-armed on every low-phase clock (RTL Purpose: armed on the low phase rather than on the rising edge). Its effect is that the first clock of the next pulse passes: after a low clock the counter is 0, below any ceiling of 1 or more, so group 5 requires pwm_out on the edge after the first high clock, and a gate re-armed late - for instance only once the counter is already zero, one clock into the low phase - fails group 5 on a pulse that follows a one-clock low phase. The gap closure pass claim (gap group 2) says the same from the ports. The weakness is in the testbench, which never builds a one-clock low phase.
- M4 `!pulse_allowed |=> !pwm_out` (support 19028): pwm_out is pwm_sync & pulse_allowed registered, and pulse_allowed falls only off an edge with pwm_sync high and the count at or past the ceiling. Over the ports that chain is group 6 (a pulse at or past the ceiling is low two edges later) and the gap closure cut claim (gap group 2).
- M5 `!pwm_out, once true, ends only on the clock after pwm_sync` (support 72411): Weaker than M2: pwm_out low with pwm_sync low stays low on the next edge, because pwm_out high needs pwm_sync high one edge back.
- M6 `!pwm_out, once true, ends only on the clock after pulse_allowed` (support 72411): pwm_out rises only off an edge where pulse_allowed was high. Over the ports: once a pulse is cut it does not come back while pwm_sync stays high (group 2 and gap group 4), and pwm_out never rises without pwm_sync one edge back (group 1); a rise after a low phase is the re-armed case group 5 requires.
- M7 `pulse_allowed, once true, ends only on the clock after pwm_sync` (support 92979): pulse_allowed falls only off an edge with pwm_sync high - the envelope closes only inside a pulse that has reached the ceiling. A gate that closed in the low phase would cut the first clock of the next pulse while the count is 0, below the ceiling, and fail group 5 and the gap closure pass claim.

## Anomalies

The miner listed no anomaly (no near-rule).

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_run_counter_holds_at_ceiling | 6 |
| c_run_counter_steps | 159 |

Assertions armed: 12 before, 14 after. Covers hit: 14 of 14 before, 16 of 16 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_run_counter_holds_at_ceiling is thin: 6 hits (under 10)

## Surviving mutants against the new checker

Killed by a kept property: 2 of 6; by a kept property alone: 2. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| pwm_mask.94.AIM.6 | AIM.6 | accepted | survived | - | - |
| pwm_mask.84.AIM.8 | AIM.8 | accepted | killed | a_run_counter_holds_at_ceiling, a_run_counter_steps | a_run_counter_holds_at_ceiling, a_run_counter_steps |
| pwm_mask.76.AIM.9 | AIM.9 | accepted | survived | - | - |
| pwm_mask.79.SDL.1 | 1dff5ae146#2 | accepted | survived | - | - |
| pwm_mask.84.SDL.1 | 8c54a6c73d#1 | equivalent | survived | - | - |
| pwm_mask.84.STK.2 | 77d5e95848#1 | accepted | killed | a_run_counter_holds_at_ceiling, a_run_counter_steps | a_run_counter_holds_at_ceiling, a_run_counter_steps |

## Checker additions

```diff
--- a/sva/protect/pwm_mask_sva.sv
+++ b/sva/protect/pwm_mask_sva.sv
@@ -460,2 +460,87 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidates M9, M10 (judged intended) of the pwm_mask trace-mining
+         run (make mine), by the mine_traces task, passed by its gate: lint
+         clean, the module's testbench passing on the real RTL, every cover
+         hit. Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 7 (trace-mined candidate M9):
+         The on-time count only holds, adds one on a high clock below the
+         ceiling, or clears to zero in the low phase; it never loads, jumps or
+         counts down. A count that skipped ahead would cut a pulse early and
+         one pulled back would let it run late. Trace mining found 37,567
+         increments and 4,689 clears and no other step over four traces.
+*/
+
+// mined: counter_step `run_counter steps only by hold, +1, clear to 0`,
+// support 37567 (tested on testbench 285, shadow 15962, shadow_r2 31926,
+// shadow_r3 63856 clocks)
+
+property p_run_counter_steps;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) |-> ((dut_run_counter == $past(dut_run_counter)) || (dut_run_counter == $past(dut_run_counter) + 1'b1) || (dut_run_counter == '0));
+
+endproperty
+
+a_run_counter_steps: assert property (p_run_counter_steps)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_run_counter_steps: run_counter stepped by something other than hold, plus one or a clear"));
+
+  end
+
+c_run_counter_steps: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && (dut_run_counter == $past(dut_run_counter) + 1'b1));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 8 (trace-mined candidate M10):
+         Once the on-time count has reached the ceiling - or a ceiling lowered
+         mid-pulse has dropped below it - it holds until the low phase clears
+         it: it neither counts on (and wraps, which could re-open the envelope
+         on a stuck-high input) nor is pulled to the new ceiling. Restated from
+         the trace-mined saturation of run_counter at 96, the testbench's
+         largest ceiling, over max_on_counts. The cover is the lowered-ceiling
+         case.
+*/
+
+// mined: counter_bound `run_counter saturates at 96: from there it only holds
+// or clears`, support 48 (tested on testbench 285, shadow 15962, shadow_r2
+// 31926, shadow_r3 63856 clocks)
+
+property p_run_counter_holds_at_ceiling;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && ($past(dut_run_counter) >= $past(max_on_counts))) |-> ((dut_run_counter == $past(dut_run_counter)) || (dut_run_counter == '0));
+
+endproperty
+
+a_run_counter_holds_at_ceiling: assert property (p_run_counter_holds_at_ceiling)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_run_counter_holds_at_ceiling: run_counter moved from at or past the ceiling other than by holding or clearing"));
+
+  end
+
+c_run_counter_holds_at_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && $past(pwm_sync) && ($past(dut_run_counter) > $past(max_on_counts)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: Ten candidates, no anomaly. The output behaviour is pinned from the ports by the handwritten groups and the gap closures; what nothing checked was the on-time counter itself, which reaches pwm_out only while the ceiling is steady. Two properties are added for it, its steps (M9) and its hold at the ceiling (M10, restated over max_on_counts). The pulse_allowed rules (M3, M4, M6, M7) are all visible at pwm_out and already checked. Stimulus gaps: the testbench is short (285 counted clocks) and never builds a one-clock low phase, so a late re-arm of the envelope is not exercised; the shadow profile holds max_on_counts at 1 to 30 and changes it rarely (0.3 percent of clocks), so the counter never goes above 30 there and the upper half of the 7-bit range is reached only by the testbench.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
