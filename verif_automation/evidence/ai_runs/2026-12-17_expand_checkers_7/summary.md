# Contract expansion for `pwm_stats` - 2026-12-17 - commit 8bb66f8

Scratch run: `2026-12-17_195025_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | added | a_prev_period_captures_on_rise, a_duty_count_captures_on_fall, a_counter_clears_on_rise, a_counter_advances_otherwise | a_prev_period_measured_at_port, a_duty_count_measured_at_port, c_prev_period_measured_at_port, c_duty_count_measured_at_port |
| C2 | port:prev_period | added | a_prev_period_captures_on_rise, a_prev_period_stable_otherwise | a_prev_period_measured_at_port, c_prev_period_measured_at_port |
| C3 | port:duty_count | added | a_duty_count_captures_on_fall, a_duty_count_stable_otherwise | a_duty_count_measured_at_port, c_duty_count_measured_at_port |
| C4 | description | already_checked | a_prev_period_captures_on_rise, a_duty_count_captures_on_fall | - |
| C5 | description | already_checked | a_duty_within_period | - |
| C6 | description | already_checked | a_prev_period_captures_on_rise, a_prev_period_stable_otherwise | - |
| C7 | description | added | a_counter_never_wraps, a_counter_holds_at_ceiling | a_prev_period_measured_at_port, c_prev_period_reads_saturated |
| C8 | description | already_checked | a_counter_never_wraps, a_counter_holds_at_ceiling | - |
| C9 | description | cross_module | - | - |

- C1: "Measures the length of each switching period in clk counts and the length of the high phase within it, and exports both for the previous complete period." - The existing checks hold each output only against dut_period_counter, the design's own counter, so a counter that counted wrongly and was captured faithfully passed. The checker now counts clocks itself from pwm_sync (model_clks: 0 on each rise, +1 per clock, saturating at all-ones) and holds prev_period equal to its count at the rise, and duty_count equal to its count at the fall, on the edge after. Both read one below the clocks elapsed, the offset the checker's header documents.

- C2: "prev_period: Stores the previous period length for calculations" - Group 8: on the edge after each rise, prev_period equals the checker's own count of the period just ended.

- C3: "duty_count: keeps track of number of clock ticks the PWM was high for" - Group 9: on the edge after each fall, duty_count equals the checker's own count of the high phase.

- C4: "Exports raw clock counts rather than a computed duty cycle." - Both outputs equal a clock count at their capture edges; no quotient is exported.

- C5: "Both outputs describe the previous complete period and are captured from the same counter run, so they are always consistent with each other." - Between a rise and the next fall both describe the same run, and duty_count never exceeds prev_period there.

- C6: "Data is therefore one switching cycle old: the period is only known once it has ended." - prev_period changes only on the edge after a rise, to the count of the period that has just ended.

- C7: "The period counter saturates at all-ones rather than wrapping." - The existing checks hold the saturation on dut_period_counter. At the port, the checker's own count saturates at all-ones, so after a stall prev_period must read all-ones on the edge after the next rise (group 8); a counter that wrapped would capture a short period and fail it. The saturated capture is reached once in the testbench.

- C8: "A stalled pwm_sync would otherwise roll it over and the next captured period would read short, which the host would take as a higher switching frequency. All-ones is a value a correct period can never produce, so it reads as out-of-range instead." - The rationale for C7; the roll-over it describes fails a_counter_never_wraps and, at the port, group 8.

- C9: "Telemetry only. Drives no control path and takes no part in any protection timing." - A claim about the rest of the design (no control path reads these outputs); it belongs at pmic_top or in a structural review.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_duty_count_measured_at_port | 13 |
| c_prev_period_measured_at_port | 15 |
| c_prev_period_reads_saturated | 1 |

Assertions armed: 11 before, 13 after. Covers hit: 8 of 8 before, 11 of 11 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_prev_period_reads_saturated is thin: 1 hits (under 10)

## Checker additions

```diff
--- a/sva/telemetry/pwm_stats_sva.sv
+++ b/sva/telemetry/pwm_stats_sva.sv
@@ -409,4 +409,161 @@
 */
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: CONTRACT-EXTRACTED CHECKERS
+         Clauses C1, C2, C3, C7 of the pwm_stats contract, as make contract
+         extracts it from the module header, parameters and ports. Added by
+         the expand_checkers task; everything above this banner - the
+         handwritten groups 1 to 6 and the gap-closure group 7 - is
+         unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+// pwm_sync_q: pwm_sync as sampled one edge earlier, cleared by reset - the
+//             checker's own edge detector for the port-level model below
+logic pwm_sync_q;
+// model_rise / model_fall: a switching cycle's start and the end of its high
+//                          phase, seen at the port: pwm_sync differing from
+//                          the edge before
+logic model_rise;
+logic model_fall;
+// model_clks: the checker's own clock count since the last rise, built from
+//             pwm_sync alone and never from dut_period_counter. It starts at
+//             0 on the rise edge, so it reads one below the clocks elapsed -
+//             the offset the header above settles for both outputs - and it
+//             saturates at all-ones, as the contract says the period counter
+//             does.
+logic [CNT_W-1:0] model_clks;
+
+always_ff @(posedge clk or negedge rst_n) begin
+
+  /*
+  Purpose:
+  ---
+  The reference the two ports are measured against. pwm_sync_q is cleared by
+  reset like the module's own delayed copy, so a release with pwm_sync high
+  starts a cycle on its first edge (group 7). The count restarts at 0 on every
+  rise and otherwise advances by one per clock until all-ones, where it holds.
+  */
+
+  if (!rst_n) begin
+
+    pwm_sync_q <= 1'b0;
+    model_clks <= '0;
+
+  end
+  else begin
+
+    pwm_sync_q <= pwm_sync;
+
+    if (model_rise)             model_clks <= '0;
+    else if (model_clks != '1)  model_clks <= model_clks + 1'b1;
+
+  end
+
+end
+
+always_comb begin
+
+  /*
+  Purpose:
+  ---
+  The cycle boundaries the model and the properties below are timed from.
+  */
+
+  model_rise = pwm_sync && !pwm_sync_q;
+  model_fall = !pwm_sync && pwm_sync_q;
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 8 (contract clauses C1, C2,
+         C7):
+         prev_period is measured from pwm_sync, at the port. The contract
+         says the module "measures the length of each switching period in clk
+         counts" (C1), that prev_period is the previous period length (C2),
+         and that the period counter saturates at all-ones (C7). Groups 3 and
+         4 check the capture only against dut_period_counter, so a counter
+         that counted wrongly and was captured faithfully passed them.
+
+         Here the checker counts the clocks itself: on the edge after a rise,
+         prev_period equals the checker's count as it stood at the rise - the
+         length of the period just ended, or all-ones if pwm_sync stalled for
+         that long. Both read one below the clocks elapsed - the offset
+         settled in this file's header - so a capture one further off, from
+         the wrong edge, or of a counter that wrapped or skipped fails. |=>
+         because the capture is registered; $past(rst_n) keeps the edge
+         before inside the same reset run.
+
+         Covers: a rise with a non-zero count to capture - every complete
+         period the testbench drives - and a rise with the count saturated,
+         the stall C7 is about.
+*/
+
+property p_prev_period_measured_at_port;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && model_rise) |=> (prev_period == $past(model_clks));
+
+endproperty
+
+a_prev_period_measured_at_port: assert property (p_prev_period_measured_at_port)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_prev_period_measured_at_port: prev_period=%0d, the checker counted %0d at the rise",
+      prev_period, $past(model_clks)));
+
+  end
+
+c_prev_period_measured_at_port: cover property (@(posedge clk) disable iff (!rst_n)
+                                    model_rise && (model_clks != '0));
+c_prev_period_reads_saturated:  cover property (@(posedge clk) disable iff (!rst_n)
+                                    model_rise && (model_clks == '1));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 9 (contract clauses C1, C3):
+         duty_count is measured from pwm_sync, at the port. Group 8 for the
+         high phase: the contract says the module measures "the length of the
+         high phase within" each period (C1) and that duty_count is the
+         clocks the PWM was high (C3). On the edge after a fall, duty_count
+         equals the checker's count as it stood at the fall, with the same
+         one-below offset and the same reasons for |=> and $past(rst_n) as
+         group 8.
+
+         Cover: a fall with a non-zero count to capture - every high phase
+         the testbench drives.
+*/
+
+property p_duty_count_measured_at_port;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && model_fall) |=> (duty_count == $past(model_clks));
+
+endproperty
+
+a_duty_count_measured_at_port: assert property (p_duty_count_measured_at_port)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_duty_count_measured_at_port: duty_count=%0d, the checker counted %0d at the fall",
+      duty_count, $past(model_clks)));
+
+  end
+
+c_duty_count_measured_at_port: cover property (@(posedge clk) disable iff (!rst_n)
+                                   model_fall && (model_clks != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
 
```

Agent's note: Both outputs were checked only through dut_period_counter. C1-C3 and C7 add a checker-owned count from pwm_sync. Both outputs read one below the clocks elapsed, as the checker header documents; the contract text says 'the length of each switching period in clk counts' without that offset, so the designer may want the RTL header to state it.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
