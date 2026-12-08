# Gap closure for `reg_file` - 2026-12-08 - commit 9f8e10f

Scratch run: `2026-12-08_052953_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.397.AIM.494, reg_file.412.AIM.495, reg_file.472.AIM.497, reg_file.489.AIM.498 | checker_and_stimulus | a_trip_run_clamped_full_width, a_trip_ss_clamped_full_width, a_cyc_step_clamped_full_width, a_hiccup_clamped_full_width, c_trip_run_commit, c_trip_run_over_low_zero, c_trip_ss_commit, c_trip_ss_over_low_zero, c_cyc_step_commit, c_cyc_step_over_low_zero, c_hiccup_commit, c_hiccup_over_low_small |

- group 1: Stimulus: the new cocotb test clamp_over_range_low_bits_small writes over-range raw values whose truncated low bits are zero or small: trip bytes 0x20/0x40/0x80/0xC0/0x41/0x82/0xC1, cycles_per_step 0x80/0x81/0x82/0xC0/0x90, hiccup_base 0x100000/0x100001/0x10C34F/0x200000/0x900000/0x1FFFFF. Each is followed by an in-range row. Every row is read back against a hand-worked value. Checker: four assertions rebuild the clamp from the raw staged value at full width, saturating to [min, max] from the pkg constants. They run on every accepted commit (integrity_OK, register dirty, !chk_reject). A zero or lower-bound test on truncated bits gives the minimum where the check expects the maximum, so the assertion fails. The trip raw bytes are not checker ports, so a small always_ff rebuilds them from wr_en, addr and wdata. The cyc and hiccup raw values come from the existing dut_temp_* ports. The covers need an over-range raw value whose truncated bits are zero or below the minimum, so the assertions are not vacuous.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -3228,4 +3228,166 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (clamps of trip_run, trip_ss, cycles_per_step, hiccup_base judged on the whole written value, not on its low bits)
+
+// chk_raw_trip_run / chk_raw_trip_ss: the last byte the host wrote to 0x50 /
+//                                     0x51 in the transaction in progress.
+//                                     The staged byte is not a checker port,
+//                                     so it is rebuilt from the write strobe.
+logic [7:0] chk_raw_trip_run, chk_raw_trip_ss;
+
+always_ff @(posedge clk) begin
+
+  /*
+  Purpose:
+  ---
+  Remember the raw byte written to TRIP_RUN (0x50) and TRIP_SS (0x51). Only
+  read while the matching dirty bit is set, so its value outside a
+  transaction does not matter. A write on the clock a transaction ends is not
+  taken, as for chk_staged.
+  */
+
+  if (!rst_n) begin
+
+    chk_raw_trip_run <= 8'h00;
+    chk_raw_trip_ss  <= 8'h00;
+
+  end else if (!(integrity_OK || txn_abort) && wr_en) begin
+
+    if (addr == 7'h50) chk_raw_trip_run <= wdata;
+    if (addr == 7'h51) chk_raw_trip_ss  <= wdata;
+
+  end
+
+end
+
+// chk_*_clamped: the raw staged value saturated to the register's safe range,
+//                judged on its full width
+logic [31:0] chk_trip_run_clamped, chk_trip_ss_clamped, chk_cyc_clamped, chk_hiccup_clamped;
+
+assign chk_trip_run_clamped = (32'(chk_raw_trip_run) < 32'd1)            ? 32'd1
+                            : (32'(chk_raw_trip_run) > 32'(WINDOW_RUN))  ? 32'(WINDOW_RUN)
+                            : 32'(chk_raw_trip_run);
+assign chk_trip_ss_clamped  = (32'(chk_raw_trip_ss) < 32'd1)             ? 32'd1
+                            : (32'(chk_raw_trip_ss) > 32'(WINDOW_SS))    ? 32'(WINDOW_SS)
+                            : 32'(chk_raw_trip_ss);
+assign chk_cyc_clamped      = (32'(dut_temp_cyc_step) < 32'd1)                       ? 32'd1
+                            : (32'(dut_temp_cyc_step) > 32'(CYCLES_PER_STEP_MAX))    ? 32'(CYCLES_PER_STEP_MAX)
+                            : 32'(dut_temp_cyc_step);
+assign chk_hiccup_clamped   = (dut_temp_hiccup_full[23:0] < 24'(HICCUP_BASE_MIN_CLKS)) ? 32'(HICCUP_BASE_MIN_CLKS)
+                            : (dut_temp_hiccup_full[23:0] > 24'(HICCUP_BASE_MAX_CLKS)) ? 32'(HICCUP_BASE_MAX_CLKS)
+                            : 32'(dut_temp_hiccup_full[23:0]);
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1m (gap group 1, clamps of the
+         narrow thresholds judged on the whole written value):
+         An accepted commit of trip_run, trip_ss, cycles_per_step or
+         hiccup_base takes the staged raw value saturated to the register's
+         range, judged on every bit of the raw value: an over-range value
+         saturates to the MAXIMUM even when its low bits (the ones that fit the
+         register) are zero or small, and is never taken for a zero or
+         below-minimum write. The antecedent is the contract's own accept
+         decision (chk_reject low, the register written, all three hiccup bytes
+         written). The covers need an over-range raw value whose truncated
+         low bits are below the minimum, so a clamp that only looks at the
+         truncated bits goes the wrong way.
+*/
+
+property p_trip_run_clamped_full_width;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK && dut_temp_dirty[0] && !chk_reject)
+        |=> (32'(trip_run) == $past(chk_trip_run_clamped));
+
+endproperty
+
+a_trip_run_clamped_full_width: assert property (p_trip_run_clamped_full_width)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_trip_run_clamped_full_width: trip_run=%0d, raw %0d clamps to %0d",
+      trip_run, $past(chk_raw_trip_run), $past(chk_trip_run_clamped)));
+
+  end
+
+property p_trip_ss_clamped_full_width;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK && dut_temp_dirty[1] && !chk_reject)
+        |=> (32'(trip_ss) == $past(chk_trip_ss_clamped));
+
+endproperty
+
+a_trip_ss_clamped_full_width: assert property (p_trip_ss_clamped_full_width)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_trip_ss_clamped_full_width: trip_ss=%0d, raw %0d clamps to %0d",
+      trip_ss, $past(chk_raw_trip_ss), $past(chk_trip_ss_clamped)));
+
+  end
+
+property p_cyc_step_clamped_full_width;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK && dut_temp_dirty[7] && !chk_reject)
+        |=> (32'(cycles_per_step) == $past(chk_cyc_clamped));
+
+endproperty
+
+a_cyc_step_clamped_full_width: assert property (p_cyc_step_clamped_full_width)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_cyc_step_clamped_full_width: cycles_per_step=%0d, raw %0d clamps to %0d",
+      cycles_per_step, $past(dut_temp_cyc_step), $past(chk_cyc_clamped)));
+
+  end
+
+property p_hiccup_clamped_full_width;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK && chk_hiccup_all && !chk_reject)
+        |=> (32'(hiccup_base) == $past(chk_hiccup_clamped));
+
+endproperty
+
+a_hiccup_clamped_full_width: assert property (p_hiccup_clamped_full_width)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_hiccup_clamped_full_width: hiccup_base=%0d, raw %0d clamps to %0d",
+      hiccup_base, $past(dut_temp_hiccup_full), $past(chk_hiccup_clamped)));
+
+  end
+
+c_trip_run_commit:       cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && dut_temp_dirty[0] && !chk_reject);
+c_trip_run_over_low_zero: cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && dut_temp_dirty[0] && !chk_reject
+                           && (32'(chk_raw_trip_run) > 32'(WINDOW_RUN))
+                           && (TRIP_W'(chk_raw_trip_run) == '0));
+c_trip_ss_commit:        cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && dut_temp_dirty[1] && !chk_reject);
+c_trip_ss_over_low_zero: cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && dut_temp_dirty[1] && !chk_reject
+                           && (32'(chk_raw_trip_ss) > 32'(WINDOW_SS))
+                           && (TRIP_W'(chk_raw_trip_ss) == '0));
+c_cyc_step_commit:       cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && dut_temp_dirty[7] && !chk_reject);
+c_cyc_step_over_low_zero: cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && dut_temp_dirty[7] && !chk_reject
+                           && (32'(dut_temp_cyc_step) > 32'(CYCLES_PER_STEP_MAX))
+                           && (CYC_STEP_W'(dut_temp_cyc_step) == '0));
+c_hiccup_commit:         cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && chk_hiccup_all && !chk_reject);
+c_hiccup_over_low_small: cover property (@(posedge clk) disable iff (!rst_n)
+                           integrity_OK && chk_hiccup_all && !chk_reject
+                           && (dut_temp_hiccup_full[23:0] > 24'(HICCUP_BASE_MAX_CLKS))
+                           && (HICCUP_BASE_W'(dut_temp_hiccup_full) < HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -6101,2 +6101,102 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (clamps judged on the
+# whole raw value). The clamp tests above write over-range values whose low bits
+# are large (0xFF, 0xFFFFFF, 1000001), so a zero or lower-bound test that looks
+# only at the bits the register holds still goes the right way. These write
+# over-range values whose low bits are zero or small. Added below the earlier
+# group 1 tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def clamp_over_range_low_bits_small(dut):
+
+    """
+    Purpose: Closes gap group 1 (zero / lower-bound tests of the TRIP_RUN,
+             TRIP_SS, CYC_PER_STEP and HICCUP_BASE clamps that see only the
+             bits that fit the register). In S_OFF, each register is written
+             through a whole-bank frame with an over-range raw value whose low
+             bits (the register's width) are zero or just a small number: bytes
+             0x20, 0x40, 0x80, 0xC0 and the same plus 1 or 2 for the 8-bit
+             registers, and 0x100000, 0x100001, 0x10C34F, 0x200000, 0x900000 for
+             HICCUP_BASE (20 bits wide). Each must saturate to the register's
+             maximum, never collapse to the minimum. Expected values are worked
+             out by hand from the ranges. A check on the truncated bits reads
+             back the minimum (1, or 50000); a_trip_run_clamped_full_width,
+             a_trip_ss_clamped_full_width, a_cyc_step_clamped_full_width and
+             a_hiccup_clamped_full_width see the same fault on the commit.
+             Each over-range row is followed by an in-range one so a clamp that
+             sticks at the maximum is also seen.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (register, raw value written, value it must read back as)
+    low_bit_rows = [
+        ("trip_run",         0x20,     16),
+        ("trip_run",         12,       12),
+        ("trip_run",         0x40,     16),
+        ("trip_run",         3,        3),
+        ("trip_run",         0x80,     16),
+        ("trip_run",         0xC0,     16),
+        ("trip_run",         0x41,     16),
+        ("trip_run",         0x82,     16),
+        ("trip_run",         0xC1,     16),
+
+        ("trip_ss",          0x20,     32),
+        ("trip_ss",          0x40,     32),
+        ("trip_ss",          7,        7),
+        ("trip_ss",          0x80,     32),
+        ("trip_ss",          20,       20),
+        ("trip_ss",          0xC0,     32),
+        ("trip_ss",          0x41,     32),
+        ("trip_ss",          0x82,     32),
+        ("trip_ss",          0xC1,     32),
+
+        ("cycles_per_step",  0x80,     64),
+        ("cycles_per_step",  20,       20),
+        ("cycles_per_step",  0x81,     64),
+        ("cycles_per_step",  5,        5),
+        ("cycles_per_step",  0x82,     64),
+        ("cycles_per_step",  0xC0,     64),
+        ("cycles_per_step",  0x90,     64),
+        ("cycles_per_step",  0xFF,     64),
+
+        ("hiccup_base",      0x100000, 1000000),
+        ("hiccup_base",      300000,   300000),
+        ("hiccup_base",      0x100001, 1000000),
+        ("hiccup_base",      0x10C34F, 1000000),
+        ("hiccup_base",      70000,    70000),
+        ("hiccup_base",      0x200000, 1000000),
+        ("hiccup_base",      0x900000, 1000000),
+        ("hiccup_base",      0x1FFFFF, 1000000),
+    ]
+
+    for name, raw_value, expected in low_bit_rows:
+        dut._log.info(f"low-bit clamp row: {name} raw {raw_value:#x} -> {expected}")
+
+        # the whole bank, each register as the model holds it, the one under
+        # test replaced by its raw value
+        values = dict(model.thresholds)
+        values[name] = raw_value
+        data = [WRITE_KEY]
+        for bank_name, info in THRESHOLD_BIODATA.items():
+            data += [(values[bank_name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]
+
+        await spi_write(dut, ADDR_WRITE_KEY, data)
+        model.apply_write(ADDR_WRITE_KEY, data)
+
+        assert model.thresholds[name] == expected, \
+            f"{name} raw {raw_value:#x}: model clamps to {model.thresholds[name]}, expected {expected}"
+
+        read_back = await read_thresholds(dut)
+        assert read_back[name] == expected, \
+            f"{name} raw {raw_value:#x}: DUT reads back {read_back[name]}, expected {expected}"
+        assert read_back == model.thresholds, \
+            f"{name} raw {raw_value:#x}: another threshold moved: DUT {read_back}, model {model.thresholds}"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: I could not run anything here, so none of this has been compiled or simulated. Three assumptions need the gate's confirmation. (1) TRIP_W is 6, CYC_STEP_W is 7 and HICCUP_BASE_W is 20, taken from the clamp maxima (trip_ss 32, cycles_per_step 64, hiccup 1000000). The covers use the package widths directly, so a wrong width shows up as an unhit cover. (2) The mutants' exact bit tests are unseen, so the stimulus covers several low-bit patterns per register. (3) For trip_run and trip_ss the raw byte is rebuilt in the checker from the write strobe, because the staged raw byte is not a checker port. A write strobe on the clock a transaction ends is ignored, as chk_staged does. No sva_pkg helper is needed. The checker section is appended just before endmodule, under a new 'Gap closure: groups 1' comment line.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 21 turns, 589418 in / 14425 out, $0.471

Testbench on the real RTL with the new checkers: survived, 208 SVA covers hit.
