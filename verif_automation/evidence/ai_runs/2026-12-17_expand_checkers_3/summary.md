# Contract expansion for `fault_arbiter` - 2026-12-17 - commit 8bb66f8

Scratch run: `2026-12-17_195010_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | already_checked | a_run_count_holds, a_ss_count_holds, a_run_count_step, a_ss_count_step | - |
| C2 | description | already_checked | a_window_trip_decode, a_window_trip_ss_decode | - |
| C3 | description | already_checked | a_trip_run_confined, a_trip_ss_confined, a_window_trip_decode, a_window_trip_ss_decode | - |
| C4 | param:WINDOW_RUN | added | - | a_run_window_slides, c_run_window_slides |
| C5 | param:WINDOW_SS | added | - | a_ss_window_slides, c_ss_window_slides |
| C6 | param:BLANK_CLKS | needs_dut_port | - | - |
| C7 | param:BLANK_CLKS | static | - | - |
| C8 | description | already_checked | a_ss_count_holds | - |
| C9 | description | already_checked | a_trip_ss_confined, a_window_trip_ss_decode | - |
| C10 | port:trip_run | already_checked | a_window_trip_decode | - |
| C11 | port:trip_ss | already_checked | a_window_trip_ss_decode | - |
| C12 | port:ss_active | cross_module | - | - |
| C13 | port:run_active | cross_module | - | - |

- C1: "Samples the current-protection flag at the valley, one sample per switching cycle taken at the rising edge of pwm_sync," - One sample per switching cycle at the rising edge: each count moves only on the edge after a pwm_sync rise in its own state, and by at most one step. Which comparator reading each sample takes needs cp_sync, which is not a port of the checker (see C6 and pkg_request); the testbench's reference model checks it.

- C2: "and asserts window_trip / window_trip_SS when the number of faulted cycles within the trailing window reaches the threshold for the present state." - Each trip equals its own state active and its count at or above its threshold, as an equality on every edge. That the count is the count of a trailing window is C4 and C5.

- C3: "Each trip is asserted only while its own state is active: window_trip only in S_RUN, window_trip_SS only in S_SS." - Each trip low whenever its own state is inactive, on the same edge.

- C4: "WINDOW_RUN: trailing switching cycles examined while in S_RUN" - The existing checks (a_run_count_bounded, a_run_count_step) only bound the run count and its step. The checker now keeps its own WINDOW_RUN-sample window from the ports: from an empty window (reset or the clear) every step is the entering sample minus the one leaving, so each sample is read off the step and the one leaving is the one WINDOW_RUN samples back. On the edge after each S_RUN sample the implied entering bit must be 0 or 1. A window of the wrong length, a leaving bit not removed or a window not emptied by the clear makes the count drop with nothing due to leave, or rise with something due to leave and nothing able to enter.

- C5: "WINDOW_SS: trailing switching cycles examined while in S_SS" - C4 for the soft-start window (existing: a_ss_count_bounded, a_ss_count_step bound it only): a checker-owned WINDOW_SS-sample window, frozen through S_RUN with the count, emptied by the clear; on the edge after each S_SS sample the entering bit the step implies must be 0 or 1.

- C6: "BLANK_CLKS: clocks of lookback applied to cp_sync, so the sample taken at pwm_rise reads the comparator as it was before high-side turn-on rather than during the switch-node slew." - The lookback is a property of which cp_sync value a sample takes. cp_sync is not a port of the checker (its header keeps it off on purpose) and BLANK_CLKS is not a checker parameter, so no assertion here can see it. The testbench's reference model checks it today. Request in pkg_request.md.

- C7: "Must be >= 2; the shift concatenation below is malformed at 1." - A limit on a parameter's value, fixed at elaboration; no clocked assertion expresses it, and BLANK_CLKS is not a checker parameter.

- C8: "The soft-start count is not cleared on the S_SS -> S_RUN transition - it holds through S_RUN for telemetry" - With no S_SS sample and a state active, the soft-start count is stable on the next edge, so it holds through the S_SS -> S_RUN edge and the whole of S_RUN.

- C9: "so without the gate a count that reached trip_ss on the very edge the FSM left S_SS (or a TRIP_SS lowered during S_RUN) would hold window_trip_SS high through the whole run, and fault_cause would log an overcurrent that never happened." - window_trip_SS is low on every edge outside S_SS, whatever the frozen count or a lowered trip_ss.

- C10: "TRIP_RUN: faulted cycles within WINDOW_RUN that assert window_trip" - window_trip equals run_active and run count >= trip_run.

- C11: "TRIP_SS: faulted cycles within WINDOW_SS that assert window_trip_SS" - window_trip_SS equals ss_active and soft-start count >= trip_ss.

- C12: "high only while the supervisor is in S_SS" - A promise about the supervisor's state decode, not about fault_arbiter; it belongs in the supervisor checker. The input contract here only holds that ss_active and run_active are never high together (a_active_signals_mutually_exclusive).

- C13: "high only while the supervisor is in S_RUN" - As C12, for S_RUN.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_run_window_slides | 517 |
| c_ss_window_slides | 534 |

Assertions armed: 14 before, 16 after. Covers hit: 23 of 23 before, 25 of 25 after. Testbench verdict: PASS (was PASS).

## Checker additions

```diff
--- a/sva/protect/fault_arbiter_sva.sv
+++ b/sva/protect/fault_arbiter_sva.sv
@@ -584,4 +584,184 @@
 */
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: CONTRACT-EXTRACTED CHECKERS
+         Clauses C4, C5 of the fault_arbiter contract, as make contract
+         extracts it from the module header, parameters and ports. Added by
+         the expand_checkers task; everything above this banner - the
+         handwritten groups 1 to 8 and the directed-scenario covers - is
+         unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+// run_count_q / ss_count_q: each count as it stood one edge earlier, so the
+//                           step a sample made is seen on the edge after it
+logic [$clog2(WINDOW_RUN+1)-1:0] run_count_q;
+logic [$clog2(WINDOW_SS+1)-1:0]  ss_count_q;
+// model_run_window / model_ss_window: the checker's own trailing window of
+//                                     each state, one bit per sample, newest
+//                                     at bit 0 and oldest at [WINDOW-1]. Each
+//                                     bit is the sample the count's step
+//                                     implies - the step plus the bit leaving.
+logic [WINDOW_RUN-1:0] model_run_window;
+logic [WINDOW_SS-1:0]  model_ss_window;
+// run_entering / ss_entering: read on the edge after a sample, the sample
+//                             that step implies: the count's step plus the
+//                             bit leaving the model window. 0 or 1 for a
+//                             window of exactly WINDOW samples; -1 or 2
+//                             means the count moved in a way no such window
+//                             can.
+int run_entering;
+int ss_entering;
+
+always_comb begin
+
+/*
+Purpose:
+---
+The sample each window took on the edge before, inferred from the count alone:
+a window of exactly WINDOW samples moves its count by the entering bit minus
+the leaving one, so the entering bit is the step plus the leaving bit.
+*/
+
+  run_entering = int'(fault_count_run_out) - int'(run_count_q) + int'(model_run_window[WINDOW_RUN-1]);
+  ss_entering  = int'(fault_count_ss_out) - int'(ss_count_q) + int'(model_ss_window[WINDOW_SS-1]);
+
+end
+
+always_ff @(posedge clk or negedge rst_n) begin
+
+/*
+Purpose:
+---
+The checker's own trailing windows, built from the ports. Both start empty at
+reset and at the clear (neither state active), where the header says a retry
+starts on a clean window; each shifts in its inferred sample on the edge after
+one of its own samples, and holds otherwise - the soft-start window through
+S_RUN as well.
+*/
+
+  if (!rst_n) begin
+
+    run_count_q      <= '0;
+    ss_count_q       <= '0;
+    model_run_window <= '0;
+    model_ss_window  <= '0;
+
+  end
+  else begin
+
+    run_count_q <= fault_count_run_out;
+    ss_count_q  <= fault_count_ss_out;
+
+    if (!run_active && !ss_active) begin
+
+      model_run_window <= '0;
+      model_ss_window  <= '0;
+
+    end
+    else begin
+
+      if (run_sample_q) model_run_window <= (model_run_window << 1) | WINDOW_RUN'(run_entering == 1);
+      if (ss_sample_q)  model_ss_window  <= (model_ss_window << 1) | WINDOW_SS'(ss_entering == 1);
+
+    end
+
+  end
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 9 (contract clause C4):
+         THE RUN WINDOW IS EXACTLY WINDOW_RUN SAMPLES LONG. The contract
+         counts "the number of faulted cycles within the trailing window",
+         with WINDOW_RUN the "trailing switching cycles examined" while in
+         S_RUN. Groups 4 and 5 only bound the count and its step.
+
+         Here the checker keeps its own run window, from the ports alone:
+         from an empty window (reset or the clear) every step is the entering
+         sample minus the one leaving, so each sample can be read off the
+         step, and the sample that leaves is the one WINDOW_RUN samples back.
+         On the edge after each S_RUN sample the implied entering bit must be
+         0 or 1: a count that drops when no faulted sample is due to leave,
+         or rises when one is due to leave and none could enter, fails. So
+         does a window one sample too long or too short, a leaving bit that
+         is not removed, or a window not emptied by the clear. The value of
+         each sample - which comparator reading it took - needs cp_sync,
+         which is not a port here (clauses C1 and C6, and the testbench's
+         reference model).
+
+         Edge timing: run_sample_q is high on the edge after a sample, where
+         its step first shows; it is cleared asynchronously, so a reset
+         between the edges disarms the check.
+
+         The cover is a sample with a faulted bit due to leave the window -
+         the window's far edge, where its length is what is tested.
+*/
+
+property p_run_window_slides;
+
+  @(posedge clk) disable iff (!rst_n)
+    run_sample_q |-> ((run_entering == 0) || (run_entering == 1));
+
+endproperty
+
+a_run_window_slides: assert property (p_run_window_slides)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_run_window_slides: one S_RUN sample moved the run count %0d -> %0d with %0d faulted sample(s) due to leave the %0d-sample window: no window of that length moves so",
+      run_count_q, fault_count_run_out, model_run_window[WINDOW_RUN-1], WINDOW_RUN));
+
+  end
+
+c_run_window_slides: cover property (@(posedge clk) disable iff (!rst_n)
+  run_sample_q && model_run_window[WINDOW_RUN-1]);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 10 (contract clause C5):
+         THE SOFT-START WINDOW IS EXACTLY WINDOW_SS SAMPLES LONG. Group 9 for
+         the soft-start window: WINDOW_SS is the "trailing switching cycles
+         examined" while in S_SS, and groups 4 and 6 only bound its count and
+         step. The checker's own soft-start window is frozen through S_RUN
+         with the count and emptied by the clear; on the edge after each S_SS
+         sample the entering bit the step implies must be 0 or 1.
+
+         Edge timing as group 9, on ss_sample_q.
+
+         The cover is an S_SS sample with a faulted bit due to leave the
+         window - its far edge.
+*/
+
+property p_ss_window_slides;
+
+  @(posedge clk) disable iff (!rst_n)
+    ss_sample_q |-> ((ss_entering == 0) || (ss_entering == 1));
+
+endproperty
+
+a_ss_window_slides: assert property (p_ss_window_slides)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_ss_window_slides: one S_SS sample moved the soft-start count %0d -> %0d with %0d faulted sample(s) due to leave the %0d-sample window: no window of that length moves so",
+      ss_count_q, fault_count_ss_out, model_ss_window[WINDOW_SS-1], WINDOW_SS));
+
+  end
+
+c_ss_window_slides: cover property (@(posedge clk) disable iff (!rst_n)
+  ss_sample_q && model_ss_window[WINDOW_SS-1]);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
 
```

## Request for a sva_pkg helper or dut_ port - nothing was changed, the designer decides

cp_sync as a checker port (connected by the existing .* in the bind) and BLANK_CLKS as a checker parameter, for C1 and C6 - see out/pkg_request.md.

Agent's note: The windows' length was checked only as a bound on the count and a one-step limit on each sample; C4 and C5 add a checker-owned window of each state built from the count's steps. Which comparator reading each sample takes, and the BLANK_CLKS lookback, need cp_sync and are left to the testbench's reference model and the request.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
