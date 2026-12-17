# Contract expansion for `timestamp` - 2026-12-17 - commit 8bb66f8

Scratch run: `2026-12-17_195020_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | cross_module | - | - |
| C2 | description | static | - | - |
| C3 | description | static | - | - |
| C4 | param:PRESCALE_VAL | added | a_prescalar_advances_by_one, a_prescalar_wraps_to_zero, a_timestamp_increments_on_wrap | a_timestamp_counts_elapsed_ticks, c_timestamp_counts_elapsed_ticks |
| C5 | description | added | a_timestamp_stable_otherwise, a_timestamp_increments_on_wrap, a_counters_zero_in_reset | a_timestamp_counts_elapsed_ticks, c_timestamp_counts_elapsed_ticks |
| C6 | description | untestable | - | - |
| C7 | description | cross_module | - | - |
| C8 | param:TIMESTAMP_W | static | - | - |
| C9 | param:PRESCALAR_W | static | - | - |

- C1: "Sole purpose is to supply a timestamp to the fault log, so an entry records WHEN a cause occurred and not merely that it did." - About fault_cause, which latches timestamp_ms into the fault log; that wiring belongs in the fault_cause or pmic_top checker.

- C2: "Counts milliseconds rather than switching cycles, which was the alternative." - That one tick is a millisecond is PRESCALE_VAL = CLK_HZ / PRESCALAR_HZ in the package, an elaboration-time fact; that the counter counts clocks and not switching cycles is C4's assertion, which uses no input but clk and rst_n.

- C3: "It would also wrap in about 37 seconds at 450 kHz over TIMESTAMP_W bits, against 4.66 hours here." - A figure that follows from the package values of PRESCALE_VAL and TIMESTAMP_W; no clocked assertion expresses it, and the unit testbench overrides both.

- C4: "PRESCALE_VAL: clocks per timestamp tick." - The existing checks time the tick only through dut_prescalar, the design's own counter. The checker now counts clocks itself (model_clks, model_ms, from clk and rst_n only) and holds timestamp_ms equal to the number of whole PRESCALE_VAL-clock periods since reset. A wrong division ratio, or a skipped or doubled tick, fails it whatever the internal prescaler reads.

- C5: "The counter free-runs in every supervisor state and wraps naturally; it is cleared only by rst_n." - The same group: the checker's model never pauses, wraps only at 2**TIMESTAMP_W and is cleared only by rst_n, so a timestamp that stops, is cleared by anything else, or wraps elsewhere no longer equals it. There is no supervisor-state input to the module, so 'every supervisor state' is every edge.

- C6: "A host reading a timestamp older than one wrap period cannot distinguish it from a recent one, which is a documented limitation rather than a bug - the fault log is read during a debug session, not weeks later." - A stated limitation of the host's reading, not behaviour of the module; there is nothing for an assertion to fail on.

- C7: "Telemetry only. Drives no control path; removing this module leaves the converter functionally identical." - A claim about the rest of the design (no control path reads timestamp_ms); it belongs at pmic_top or in a structural review, not in this checker.

- C8: "TIMESTAMP_W: width of the millisecond counter. Also overridden down, so the natural wrap at 2**TIMESTAMP_W can be reached." - A width, fixed at elaboration. The wrap at 2**TIMESTAMP_W that it sets is checked by C5's group and a_timestamp_increments_on_wrap.

- C9: "PRESCALAR_W: derived from PRESCALE_VAL rather than taken independently, so an override cannot leave the two disagreeing." - A derived width, fixed at elaboration; a disagreement with PRESCALE_VAL would show as a wrong tick length in C4's group.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_timestamp_counts_elapsed_ticks | 26 |

Assertions armed: 6 before, 7 after. Covers hit: 6 of 6 before, 7 of 7 after. Testbench verdict: PASS (was PASS).

## Checker additions

```diff
--- a/sva/status/timestamp_sva.sv
+++ b/sva/status/timestamp_sva.sv
@@ -238,4 +238,102 @@
 */
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: CONTRACT-EXTRACTED CHECKERS
+         Clauses C4, C5 of the timestamp contract, as make contract extracts
+         it from the module header, parameters and ports. Added by the
+         expand_checkers task; everything above this banner - the handwritten
+         groups 1 to 6 - is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+// model_clks: the checker's own count of clocks into the current tick, from 0
+//             at reset to PRESCALE_VAL-1 and back - built from clk and rst_n
+//             alone, never from dut_prescalar
+logic [PRESCALAR_W-1:0] model_clks;
+// model_ms: the checker's own count of whole PRESCALE_VAL-clock periods since
+//           reset, TIMESTAMP_W wide so it wraps where the contract says the
+//           port does
+logic [TIMESTAMP_W-1:0] model_ms;
+
+always_ff @(posedge clk or negedge rst_n) begin
+
+  /*
+  Purpose:
+  ---
+  The reference the port is measured against: elapsed time since reset, in
+  ticks of PRESCALE_VAL clocks. Cleared only by rst_n, asynchronously, as the
+  contract says the counter is; nothing else stops or clears it.
+  */
+
+  if (!rst_n) begin
+
+    model_clks <= '0;
+    model_ms   <= '0;
+
+  end
+  else if (model_clks == PRESCALE_MAX) begin
+
+    model_clks <= '0;
+    model_ms   <= model_ms + 1'b1;
+
+  end
+  else begin
+
+    model_clks <= model_clks + 1'b1;
+
+  end
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 7 (contract clauses C4, C5):
+         timestamp_ms reads the elapsed ticks, measured at the port. The
+         contract makes PRESCALE_VAL "clocks per timestamp tick" (C4) and the
+         counter one that "free-runs in every supervisor state and wraps
+         naturally; it is cleared only by rst_n" (C5). Groups 3 to 6 time the
+         tick through dut_prescalar, so a prescaler that divided by the wrong
+         number, and agreed with itself, would show only where it crosses
+         PRESCALE_MAX.
+
+         Here the checker counts the clocks itself: at every edge out of
+         reset, timestamp_ms equals the number of whole PRESCALE_VAL-clock
+         periods since reset, modulo 2**TIMESTAMP_W. A wrong division ratio,
+         a skipped or doubled tick, a pause, a clear by anything but rst_n,
+         or a wrap anywhere but 2**TIMESTAMP_W fails it. A plain equality on
+         one edge: both sides are registered from the same reset, so neither
+         needs $past.
+
+         The cover is the first edge of a new tick with the count past zero -
+         the edge where the port has just moved and the equality has
+         something to check.
+*/
+
+property p_timestamp_counts_elapsed_ticks;
+
+  @(posedge clk) disable iff (!rst_n)
+    (timestamp_ms == model_ms);
+
+endproperty
+
+a_timestamp_counts_elapsed_ticks: assert property (p_timestamp_counts_elapsed_ticks)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_timestamp_counts_elapsed_ticks: timestamp_ms=%0d, but %0d ticks of %0d clocks have passed since reset (%0d clocks into the next)",
+      timestamp_ms, model_ms, PRESCALE_VAL, model_clks));
+
+  end
+
+c_timestamp_counts_elapsed_ticks: cover property (@(posedge clk) disable iff (!rst_n)
+                                      (model_clks == '0) && (model_ms != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
 
```

Agent's note: Every timing claim was checked only through dut_prescalar. C4 and C5 add one port-level group: a checker-owned count of PRESCALE_VAL-clock ticks since reset that timestamp_ms must equal on every edge.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
