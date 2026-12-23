# Trace-mined candidates judged for `pwm_mask` - 2026-12-21 - commit d5a3141

Scratch run: `2026-12-21_201743_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 1.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `run_counter <= 96` | 112029 | coincidence | - | - |
| M2 | next | `!pwm_sync |=> pulse_allowed` | 55288 | already_checked | a_pwm_out_follows_envelope, a_gc1_reset_rearms_pulse | - |
| M3 | next | `!pulse_allowed |=> !pwm_out` | 19028 | already_checked | a_long_pulses_truncated | - |
| M4 | holds_until | `!pwm_out, once true, ends only on the clock after pulse_allowed` | 72411 | already_checked | a_long_pulses_truncated, a_mask_doesnt_produce_pwm | - |
| M5 | holds_until | `pulse_allowed, once true, ends only on the clock after pwm_sync` | 92979 | already_checked | a_pwm_out_follows_envelope | - |
| M6 | changes_with | `run_counter changes only on a clock where pulse_allowed` | 42256 | intended | - | kept: a_run_counter_moves_only_below_ceiling |
| M7 | counter_bound | `run_counter saturates at 96: from there it only holds or clears` | 48 | coincidence | - | - |

Verdicts: intended 1, already_checked 4, coincidence 2, looks_wrong 0

Restated by the judge over the checker's own ports and $past (not expressible as drafted): M6.

## Intended

- M6 `run_counter changes only on a clock where pulse_allowed` (support 42256): The header: 'run_counter is held at zero for the whole low phase and counts up through the high phase' and saturates at max_on_counts, so a pulse at its ceiling keeps the count until the low phase. pulse_allowed on the clock after is high exactly when pwm_sync was low or the count was below the ceiling, so the rule restated over the ports is: the count changes only on the clock after a low pwm_sync (the clear) or a high one below the ceiling (the +1). Group 8 lets the count clear to zero from the ceiling (its 'or 0' is for the low phase), and group 7 lets any clear through, so a count that restarted from zero while pwm_sync stayed high at the ceiling passes both; it shows on pwm_out only if pwm_sync stays high another clock (group 5). Restated: pulse_allowed as $past(!pwm_sync || (dut_run_counter < max_on_counts)), its RTL expression. Like every two-edge group of this checker it is guarded by $past(rst_n) alone, as the checker has no out-of-reset helper; a reset pulse no edge samples would clear the count and fire it, as it would groups 5 and 9 (the traces hold none).

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `run_counter <= 96` (support 112029): 96 is the largest max_on_counts the testbench drives (the shadow's ceilings stop at 30); the count is bounded by the ceiling of its own pulse, held there by group 8, and a legal ceiling up to 127 (ON_TIME_W 7) takes it past 96.
- M7 `run_counter saturates at 96: from there it only holds or clears` (support 48): 96 is the testbench's largest ceiling; the count saturates at the ceiling of its pulse whatever it is (group 8 states that over max_on_counts), and with a ceiling above 96 the count steps past 96.

## Already checked

- M2 `!pwm_sync |=> pulse_allowed` (support 55288): pulse_allowed has no port; the rule says a low clock re-arms the envelope, whose only effect is that a pwm_sync high on the next clock reaches pwm_out on the edge after it. The trace-mined group 9 states exactly that over the ports ($past(!pwm_sync || count below the ceiling) with pwm_sync high gives pwm_out next), and the reset re-arm is gap group 1.
- M3 `!pulse_allowed |=> !pwm_out` (support 19028): pulse_allowed is low only on the clock after a high pwm_sync with the count at or past the ceiling, so the rule is: that condition gives pwm_out low two edges later, which is group 6 (a_long_pulses_truncated) word for word over the ports.
- M4 `!pwm_out, once true, ends only on the clock after pulse_allowed` (support 72411): !pwm_out with pulse_allowed low stays low on the next edge: pwm_out is the register of pwm_sync and pulse_allowed, and pulse_allowed low means the ceiling condition held the clock before, so group 6 gives pwm_out low on that edge; with pwm_sync low, group 1 does.
- M5 `pulse_allowed, once true, ends only on the clock after pwm_sync` (support 92979): pulse_allowed with pwm_sync low stays high on the next clock - a low clock re-arms the envelope - whose port-visible effect is group 9: a pwm_sync high after a low clock reaches pwm_out on the next edge.

## Anomalies

The miner listed no anomaly (no near-rule).

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_run_counter_moves_only_below_ceiling | 9 |

Assertions armed: 15 before, 16 after. Covers hit: 17 of 17 before, 18 of 18 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_run_counter_moves_only_below_ceiling is thin: 9 hits (under 10)

## Surviving mutants against the new checker

Killed by a kept property: 2 of 6; by a kept property alone: 0. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| pwm_mask.94.AIM.6 | AIM.6 | accepted | survived | - | - |
| pwm_mask.84.AIM.8 | AIM.8 | accepted | killed | a_run_counter_moves_only_below_ceiling | a_run_counter_holds_at_ceiling, a_run_counter_moves_only_below_ceiling, a_run_counter_steps |
| pwm_mask.76.AIM.9 | AIM.9 | accepted | survived | - | - |
| pwm_mask.79.SDL.1 | 1dff5ae146#2 | accepted | survived | - | - |
| pwm_mask.84.SDL.1 | 8c54a6c73d#1 | equivalent | survived | - | - |
| pwm_mask.84.STK.2 | 77d5e95848#1 | accepted | killed | a_run_counter_moves_only_below_ceiling | a_run_counter_holds_at_ceiling, a_run_counter_moves_only_below_ceiling, a_run_counter_steps |

## Checker additions

```diff
--- a/sva/protect/pwm_mask_sva.sv
+++ b/sva/protect/pwm_mask_sva.sv
@@ -597,2 +597,48 @@
 
+// Trace-mined checkers, continued: candidate M6 (judged intended) of the
+// pwm_mask trace-mining run 2026-12-21_201743_mine_traces (make mine), passed
+// by the mine_traces gate. Every line above is unchanged.
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M6 of
+         run 2026-12-21_201743_mine_traces):
+         The on-time count moves only in two ways: it clears in the low phase,
+         and it adds one on a high clock below the ceiling. Once a pulse has
+         reached the ceiling - or a ceiling lowered mid-pulse has dropped below
+         the count - the count holds until pwm_sync goes low; it neither
+         restarts from zero nor moves while pwm_sync stays high, so the
+         envelope cannot re-open within the pulse. Group 8 accepts a clear from
+         the ceiling, which is right for the low phase but not while the pulse
+         continues. The cover is the step that reaches the ceiling.
+*/
+
+// mined: changes_with `run_counter changes only on a clock where
+// pulse_allowed`, support 42256 (tested on testbench 285, shadow 15962,
+// shadow_r2 31926, shadow_r3 63856 clocks); restated: restated: pulse_allowed
+// as $past((pwm_sync ? ((dut_run_counter < max_on_counts) ? 1 : 0) : 1))
+// (pulse_allowed defined by its RTL expression, confirmed on every trace)
+
+property p_run_counter_moves_only_below_ceiling;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && $changed(dut_run_counter) |-> $past(!pwm_sync || (dut_run_counter < max_on_counts));
+
+endproperty
+
+a_run_counter_moves_only_below_ceiling: assert property (p_run_counter_moves_only_below_ceiling)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_run_counter_moves_only_below_ceiling: run_counter changed on the clock after pwm_sync was high with the count at or past the ceiling"));
+
+  end
+
+c_run_counter_moves_only_below_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && $changed(dut_run_counter) && $past(pwm_sync) && (dut_run_counter == max_on_counts));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: 7 candidates, no anomaly. One property kept for the gate: M6, the count moves only on a low clock or a high one below the ceiling, restated over dut_run_counter and the ports; it closes the clear-from-the-ceiling-while-high case that groups 7 and 8 both allow. The rest restate the envelope register pulse_allowed, whose effects groups 1, 6 and 9 already check over the ports. Checker note, not from a candidate: this checker has no out-of-reset helper, so every two-edge group (1, 2, 4, 5, 7, 8, 9 and the new one) is guarded by $past(rst_n) alone; a reset pulse that starts and ends between two edges would clear pwm_out and run_counter asynchronously and fire groups 5 and 9 on correct hardware. The traces hold no such pulse. Test weakness: the shadow ceilings stop at 30 and the testbench reaches 96 once; no trace ran a ceiling near the counter's range (127).

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
