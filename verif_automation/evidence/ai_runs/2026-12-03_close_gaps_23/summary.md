# Gap closure for `pmic_top` - 2026-12-03 - commit 12afcc3

Scratch run: `2026-12-03_212156_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.96.AIM.11, pmic_top.97.CST.1, pmic_top.98.CST.1, pmic_top.99.CST.1, pmic_top.100.CST.1, pmic_top.114.CST.1, pmic_top.140.AIM.80, pmic_top.159.CST.1, pmic_top.162.CST.1, pmic_top.165.CST.1 | checker_written | a_osc_sync_reset_low, a_otp_sync_reset_high, a_uvlo_sync_reset_high, a_latch_sync_reset_high, a_latch_db_reset_high, a_cs_filt_reset_high, c_osc_sync_reset_low, c_otp_sync_reset_high, c_uvlo_sync_reset_high, c_latch_sync_reset_high, c_latch_db_reset_high, c_cs_filt_reset_high |

- group 1: Closure section added to pmic_top_sva.sv. Six assertions check the reset values from the checker side while rst_n has been low for two consecutive edges: Osc_sync low (mutant 96), OTP_sync, UVLO_sync and latch_stat_sync high (98, 99, 100), latch_stat_sync_db high (140), cs_n_filt high when TELEMETRY_EN (162). The claim is independent of the pin level, so the existing do_reset (10 clocks held) already drives it. The two-edge guard keeps it valid if a block resets on the clock instead of asynchronously. Four ports were added to the checker (OTP_sync, UVLO_sync, latch_stat_sync, cs_n_filt), inserted as new lines at the top of the port list. They connect through the existing (.*) bind and the nets are the same ones the testbench already reads as u_dut.OTP_sync, u_dut.UVLO_sync, u_dut.latch_stat_sync and u_dut.cs_n_filt. I could not compile or run any of this. Not closed from the checker side: mutants 97 (u_cp_sync), 114 (u_cs_sync), 159 (u_sck_filt), 165 (u_mosi_filt). Their outputs are not visible at the checker's ports, and I did not guess net names. Ports for them are requested in out/pkg_request.md. Mutant 114 can also be closed by stimulus (see stimulus_needed). Stimulus needed: Only for pmic_top.114.CST.1 (u_cs_sync reset 1 -> 0), and only if the designer does not take the port route. I did not write out/tb_additions/pmic_top_tb.v: the file is 4438 lines, and I have no copy tool, so I would have to retype it whole. I did not do that because of the risk of a copying error and the credit cost. The insertion-only change, in the full-telemetry build, is: (1) a new task `phase_reset_cs_low` placed just before `task extra_phases;` and (2) a call `phase_reset_cs_low;` after `phase_spi_corners;` inside the `if (TELEMETRY_EN) begin ... end` block of extra_phases. The task: set spi_busy=1; pulse rst_n_pin low (as do_reset does) with CS_n driven low at the same time; hold 10 clocks; shadow_reset; release rst_n_pin; `if (dut_rst_n !== 1'b1) @(posedge dut_rst_n);`; then 7 times `@(posedge clk); #(1.0);` sampling cs_filt_int (count any value !== 1'b1 into an integer `lows`); then CS_n = 1; sample cs_filt_int for 30 more clocks, again counting lows; spi_busy = 0; `check_eq("CS_n low for 7 clocks after reset release: filtered CS never falls", lows, 0)`. Why it separates the fault: the CS filter ignores a low shorter than 8 clocks. On the real design the CS synchroniser resets high, so the filter sees only about 7 low samples, which it ignores. With u_cs_sync reset low, the filter sees about 9 low samples, so cs_n_filt falls and lows becomes non-zero. The margin is one sample each way, assuming the CS filter's 8-clock assert time matches the 8 clocks the testbench comments give for SCK and CS.

## Checker additions

```diff
--- a/sva/top/pmic_top_sva.sv
+++ b/sva/top/pmic_top_sva.sv
@@ -40,4 +40,8 @@
     parameter bit TELEMETRY_EN = 1'b1
 )(
+    input  wire logic       OTP_sync,                // over-temperature, synchronised (gap closure)
+    input  wire logic       UVLO_sync,               // undervoltage, synchronised (gap closure)
+    input  wire logic       latch_stat_sync,         // SCR latch read-back, synchronised (gap closure)
+    input  wire logic       cs_n_filt,               // chip select, filtered (gap closure)
     input  wire logic       clk,
     input  wire logic       rst_n,                   // synchronised reset
@@ -284,4 +288,134 @@
 */
 
+// Gap closure: groups 1 of the pmic_top gap decisions
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Gap group 1:
+         INPUT CONDITIONING RESET VALUES. While the synchronised reset has been
+         low for two consecutive edges (so the claim holds whether the block
+         flops reset asynchronously or on the clock), every fault-flag
+         synchroniser and the latch read-back debouncer sit at their fail-safe
+         HIGH value, the modulator PWM synchroniser sits LOW, and the filtered
+         chip select sits at its idle HIGH. This is independent of the level on
+         the pin, so it holds for any input state during reset. A reset value
+         changed on any of these blocks fails on the first held edge.
+         The filtered CS is a telemetry-build net: without telemetry it is not
+         driven, so the claim is made only with TELEMETRY_EN.
+         Covers: the held-reset antecedent, one per assertion.
+*/
+
+property p_osc_sync_reset_low;
+
+  @(posedge clk)
+    (!rst_n && $past(!rst_n)) |-> !Osc_sync;
+
+endproperty
+
+a_osc_sync_reset_low: assert property (p_osc_sync_reset_low)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_osc_sync_reset_low (gap group 1): Osc_sync=%b during reset, expected 0", Osc_sync));
+
+  end
+
+c_osc_sync_reset_low: cover property (@(posedge clk) !rst_n && $past(!rst_n));
+
+
+property p_otp_sync_reset_high;
+
+  @(posedge clk)
+    (!rst_n && $past(!rst_n)) |-> OTP_sync;
+
+endproperty
+
+a_otp_sync_reset_high: assert property (p_otp_sync_reset_high)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_otp_sync_reset_high (gap group 1): OTP_sync=%b during reset, expected 1", OTP_sync));
+
+  end
+
+c_otp_sync_reset_high: cover property (@(posedge clk) !rst_n && $past(!rst_n));
+
+
+property p_uvlo_sync_reset_high;
+
+  @(posedge clk)
+    (!rst_n && $past(!rst_n)) |-> UVLO_sync;
+
+endproperty
+
+a_uvlo_sync_reset_high: assert property (p_uvlo_sync_reset_high)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_uvlo_sync_reset_high (gap group 1): UVLO_sync=%b during reset, expected 1", UVLO_sync));
+
+  end
+
+c_uvlo_sync_reset_high: cover property (@(posedge clk) !rst_n && $past(!rst_n));
+
+
+property p_latch_sync_reset_high;
+
+  @(posedge clk)
+    (!rst_n && $past(!rst_n)) |-> latch_stat_sync;
+
+endproperty
+
+a_latch_sync_reset_high: assert property (p_latch_sync_reset_high)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_latch_sync_reset_high (gap group 1): latch_stat_sync=%b during reset, expected 1",
+      latch_stat_sync));
+
+  end
+
+c_latch_sync_reset_high: cover property (@(posedge clk) !rst_n && $past(!rst_n));
+
+
+property p_latch_db_reset_high;
+
+  @(posedge clk)
+    (!rst_n && $past(!rst_n)) |-> latch_stat_sync_db;
+
+endproperty
+
+a_latch_db_reset_high: assert property (p_latch_db_reset_high)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_latch_db_reset_high (gap group 1): latch_stat_sync_db=%b during reset, expected 1 (SCR latch reads set out of reset)",
+      latch_stat_sync_db));
+
+  end
+
+c_latch_db_reset_high: cover property (@(posedge clk) !rst_n && $past(!rst_n));
+
+
+property p_cs_filt_reset_high;
+
+  @(posedge clk)
+    (!rst_n && $past(!rst_n)) |-> (!TELEMETRY_EN || cs_n_filt);
+
+endproperty
+
+a_cs_filt_reset_high: assert property (p_cs_filt_reset_high)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_cs_filt_reset_high (gap group 1): cs_n_filt=%b during reset, expected 1", cs_n_filt));
+
+  end
+
+c_cs_filt_reset_high: cover property (@(posedge clk) !rst_n && $past(!rst_n));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

Request in out/pkg_request.md: no sva_pkg helper. It asks for dut_ observation ports in the pmic_top bind for the outputs of u_cp_sync, u_sck_filt, u_mosi_filt and (optionally) u_cs_sync, so their reset values can be asserted. I could not see the RTL, so the pmic_top net names are left to the designer.

Agent's note: What is in out/: sva/pmic_top_sva.sv (a full copy of the existing checker with the closure section, no existing line changed or removed) and pkg_request.md. There is no out/tb_additions file. Nothing was compiled or simulated, so the six assertions are untested against the real design. They assume the synchronisers and the latch debouncer hold their reset value on their outputs while rst_n is low. Expected result in make close_mutate: 96, 98, 99, 100, 140 and 162 die. 97, 159 and 165 stay open until the ports in pkg_request.md exist. 114 stays open until either the ports or the stimulus in this answer is applied. Stimulus-only routes for 97, 159 and 165 do not work. The CP synchroniser feeds the fault arbiter, which does not count in S_OFF where reset releases. The SCK and MOSI filter outputs are reached by the slave only after the filtered CS has fallen, so a one-clock reset-value difference never shows at a pin or a probe. If the designer decides these are equivalent mutants rather than gaps, that is the alternative to the port request.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 21 turns, 550708 in / 30095 out, $0.688

Testbench on the real RTL with the new checkers: survived, 86 SVA covers hit.
