# Gap closure for `pmic_top` - 2026-12-03 - commit 9a3ffbb

Scratch run: `2026-12-03_213415_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.96.AIM.11, pmic_top.97.CST.1, pmic_top.98.CST.1, pmic_top.99.CST.1, pmic_top.100.CST.1, pmic_top.114.CST.1, pmic_top.140.AIM.80, pmic_top.159.CST.1, pmic_top.162.CST.1, pmic_top.165.CST.1 | stimulus_added | in reset: PWM synchroniser at its reset value 0, in reset: OTP/UVLO/latch synchronisers at 1, in reset: latch read-back debouncer at 1, in reset: filtered CS_n at 1, at release: PWM/OTP/UVLO/latch synchronisers and latch debouncer at reset values, first clocks after release: filtered SCK stays low, first clocks after release: filtered CS_n stays high, filtered CS_n fall after release equals the steady-state fall (clocks) |

- group 1: New phase 21 (phase_reset_inputs) releases reset with Osc_in high, OTP/UVLO/latch_stat low, CS_n low and SCK idle low, and checks probe values in reset, at release and over the first clocks. CS_n sync reset value is detected by comparing clocks-to-filtered-fall after release with the steady-state count (mutant falls earlier). Covers mutants 96, 98, 99, 100, 114, 140, 159, 162. Mutants 97 (u_cp_sync) and 165 (u_mosi_filt) are not closed: there is no probe name for the CP synchroniser output or the MOSI filter, and the MOSI filter reset value is hidden by the CS filter holding the slave idle over the same clocks. Stimulus needed: 97: a probe of the CP synchroniser output (name not visible without RTL). 165: a probe of the filtered MOSI inside the SPI slave; at the pins the difference is masked by the CS_n filter delay.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/pmic_top_tb.v
+++ b/tb/pmic_top_tb.v
@@ -259,4 +259,5 @@
 wire        abort_int;
 wire        rd_first_int;
+wire        sck_d_int;
 // millisecond counter and its read snapshot (g_tel_probes)
 wire [23:0] ts_live_int;
@@ -309,4 +310,5 @@
         assign abort_int      = u_dut.spi_abort;
         assign rd_first_int   = u_dut.spi_rd_first;
+        assign sck_d_int      = u_dut.g_telemetry.u_spi_slave.sck_d;
         assign ts_live_int    = u_dut.timestamp_ms;
         assign sw_rise_int    = u_dut.en_switch_rise;
@@ -337,4 +339,5 @@
         assign abort_int      = 1'b0;
         assign rd_first_int   = 1'b0;
+        assign sck_d_int      = 1'b0;
         assign ts_live_int    = 24'd0;
         assign sw_rise_int    = 1'b0;
@@ -3327,4 +3330,106 @@
 endtask
 
+task phase_reset_inputs;
+
+    /*
+    Purpose:
+    ---
+    Phase 21: reset released with the inputs away from their reset values. The
+    modulator is held high (its synchroniser resets low), the fault inputs and the
+    latch read-back sit low (their synchronisers and debouncers reset high), CS_n
+    is held low (its synchroniser and filter reset high) and SCK idles low (its
+    filter resets low). The first clocks after the release show the reset values
+    of the synchronisers, debouncers and filters. The CS_n synchroniser is judged
+    by time: the filtered CS_n must fall as late after the release as after the
+    same step in steady state.
+    */
+
+    integer k_i;
+    integer d_a;
+    integer d_s;
+    integer bad_sck;
+    integer bad_csf;
+    begin
+
+        note("Phase 21: reset released with every input away from its reset value");
+        d_a     = 0;
+        d_s     = 0;
+        bad_sck = 0;
+        bad_csf = 0;
+        spi_busy       = 1'b1;
+        osc_stuck_high = 1'b1;
+        #(5.0 * SW_PERIOD_NS);
+        check("modulator held high before the reset", Osc_in === 1'b1);
+        rst_n_pin = 1'b0;
+        if (TELEMETRY_EN) CS_n = 1'b0;
+        #(10.0 * CLK_PERIOD_NS);
+        check("in reset: internal reset low", dut_rst_n === 1'b0);
+        check("in reset: PWM synchroniser at its reset value 0", osc_sync_int === 1'b0);
+        check("in reset: OTP synchroniser at its reset value 1", otp_sync_int === 1'b1);
+        check("in reset: UVLO synchroniser at its reset value 1", uvlo_sync_int === 1'b1);
+        check("in reset: latch read-back synchroniser at its reset value 1", latch_sync_int === 1'b1);
+        check("in reset: latch read-back debouncer at its reset value 1", latch_db_int === 1'b1);
+        if (TELEMETRY_EN) begin
+
+            check("in reset: filtered CS_n at its reset value 1", cs_filt_int === 1'b1);
+            check("in reset: delayed filtered SCK at 0", sck_d_int === 1'b0);
+
+        end
+        shadow_reset;
+        rst_n_pin = 1'b1;
+        if (dut_rst_n !== 1'b1) @(posedge dut_rst_n);
+        #1;
+        check("at release: PWM synchroniser still 0 with the modulator high", osc_sync_int === 1'b0);
+        check("at release: OTP synchroniser still 1 with the input low", otp_sync_int === 1'b1);
+        check("at release: UVLO synchroniser still 1 with the input low", uvlo_sync_int === 1'b1);
+        check("at release: latch synchroniser still 1 with the input low", latch_sync_int === 1'b1);
+        check("at release: latch debouncer still 1", latch_db_int === 1'b1);
+        if (TELEMETRY_EN) begin
+
+            // first clocks after the release, then until the filtered CS_n falls
+            for (k_i = 1; k_i <= 40; k_i = k_i + 1) begin
+
+                @(posedge clk);
+                #1;
+                if ((k_i <= 6) && (sck_d_int !== 1'b0)) bad_sck = bad_sck + 1;
+                if ((k_i <= 4) && (cs_filt_int !== 1'b1)) bad_csf = bad_csf + 1;
+                if ((d_a == 0) && (cs_filt_int === 1'b0)) d_a = k_i;
+
+            end
+            check_eq("first clocks after release: filtered SCK stays low (bad clocks)", bad_sck, 0);
+            check_eq("first clocks after release: filtered CS_n stays high (bad clocks)", bad_csf, 0);
+            check("CS_n held low from reset: filtered CS_n did fall", d_a != 0);
+            CS_n = 1'b1;
+            #(30.0 * CLK_PERIOD_NS);
+            check("CS_n released: filtered CS_n back high", cs_filt_int === 1'b1);
+            @(posedge clk);
+            #1;
+            CS_n = 1'b0;
+            for (k_i = 1; k_i <= 40; k_i = k_i + 1) begin
+
+                @(posedge clk);
+                #1;
+                if ((d_s == 0) && (cs_filt_int === 1'b0)) d_s = k_i;
+
+            end
+            check_eq("filtered CS_n fall after release equals the steady-state fall (clocks)", d_a, d_s);
+            CS_n = 1'b1;
+            #(30.0 * CLK_PERIOD_NS);
+
+        end
+        osc_stuck_high = 1'b0;
+        #(5.0 * SW_PERIOD_NS);
+        spi_busy = 1'b0;
+        if (TELEMETRY_EN) begin
+
+            reg_read(A_ID);
+            check_eq("after the input-opposite reset: SPI works (PMIC_ID)", rd_val, 8'hB5);
+
+        end
+
+    end
+
+endtask
+
 task extra_phases;
 
@@ -3349,4 +3454,5 @@
 
         end
+        phase_reset_inputs;
 
     end
```

Agent's note: Insertions only: a sck_d_int probe wire with assigns in both generate branches (full build reads u_dut.g_telemetry.u_spi_slave.sck_d, named in bind_sva.sv; reduced build ties 0), the phase_reset_inputs task, and one call at the end of extra_phases. Not compiled or run here. Assumes spi_slave.sck_d resets to 0. The SPI-side checks are gated on TELEMETRY_EN; the pin-level synchroniser checks run in both builds. Groups 97 and 165 remain open for lack of probes; the designer may add them.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 24 turns, 708813 in / 25433 out, $0.618

Testbench on the real RTL with the new checkers: survived, 86 SVA covers hit.
