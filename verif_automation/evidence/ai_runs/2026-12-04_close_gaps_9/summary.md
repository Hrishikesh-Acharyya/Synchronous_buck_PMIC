# Gap closure for `reg_file` - 2026-12-04 - commit cef5206

Scratch run: `2026-12-04_080312_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.369.AIM.218, reg_file.369.AIM.3 | stimulus_added | a_bus_err_counts_one (existing), a_bus_err_saturates (existing), c_bus_err_saturated (existing, now hit), ai_check_bus_err in bus_error_counter_full_range |
| 2 | reg_file.429.AIM.48, reg_file.429.CST.4, reg_file.472.AIM.212, reg_file.472.AIM.78, reg_file.472.CSK.1, reg_file.472.SDL.1, reg_file.472.CST.3, reg_file.472.CST.4 | stimulus_added | a_thresholds_in_safe_range (existing), hand-worked read-back asserts in threshold_clamp_regions, read_back == model.thresholds |

- group 1: The existing checker already fails if the counter does not move: a_bus_err_counts_one fires when the count is not 0xFFFF and fails to increment. The testbench never drove the count past 255 with real aborts, so I added stimulus only. bus_error_counter_full_range drives 65,538 no-clock CS blips through the pins, with no deposit. It reads BUS_ERR back at 0x00FF, 0x0100, 0x7FFF, 0x8000, 0xFFFF and after three more aborts. Each reading is compared with a hand-worked value and with the model. A freeze at 0x00FF or 0x7FFF fails a_bus_err_counts_one and the readback.

- group 2: threshold_clamp_regions writes each threshold in S_OFF through a whole-bank frame, with the other registers written back as the model holds them. The raw values cover below the minimum (0 included), the minimum, between minimum and default, the default, between default and maximum, the maximum, above it, and the widest raw value the bytes carry. That includes CLEAN_RUN above its 19-bit maximum, at 0x7FFFFF and 0xFFFFFF. The DUT read-back is compared with a hand-typed expected value, not only with the model's clamp. A MAX_STRIKES or CYC_PER_STEP zero write that goes to the default or the maximum, a lower bound moved from 1 to 2 or 0, or a deleted clamp reads back wrong. a_thresholds_in_safe_range also fires for the zero and out-of-range cases. No checker was added because the value claims belong to the scoreboard.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -2930,2 +2930,204 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests, groups 1 and 2 of the reg_file gap decisions - bus-error
+# saturation and the threshold clamps (added to the section above; the tests
+# above this line are unchanged):
+#                     group 1 - bus_error_counter_full_range: 65,538 aborted
+#                               commands through the pins take BUS_ERR from 0
+#                               past 255, past 0x7FFF, to 0xFFFF and beyond
+#                     group 2 - threshold_clamp_regions: every threshold
+#                               written with raw values below, at, between and
+#                               above its bounds, each read back against a
+#                               hand-worked value
+# ==============================================================================
+
+# AI_BLIP_CLKS: clocks CS_n is held low, and then high, in a no-clock CS blip -
+#               longer than the 10-clock input path (2-flop synchroniser +
+#               8-clock filter), so both edges reach spi_slave
+AI_BLIP_CLKS = 16
+
+
+async def ai_abort_blips(dut, model, count):
+
+    """
+    Purpose: count aborted commands, each a CS_n fall and rise with no SCK
+             pulse (a truncated command), and the model told the same. The
+             same event spi_transfer makes with stop_after_bits=0, with the
+             SCK half-periods cut to the input path's minimum so tens of
+             thousands fit in one test. CS_n moves on falling clk edges with
+             SCK low, as spi_transfer does.
+    """
+    await FallingEdge(dut.clk)
+    for _ in range(count):
+        dut.CS_n.value = 0
+        await Timer(AI_BLIP_CLKS * CLK_PERIOD_NS, units="ns")
+        dut.CS_n.value = 1
+        await Timer(AI_BLIP_CLKS * CLK_PERIOD_NS, units="ns")
+        model.apply_abort()
+
+
+async def ai_check_bus_err(dut, model, expected, label):
+
+    """
+    Purpose: Read BUS_ERR (0x1B low byte, 0x1C high byte) and require it to
+             equal both the hand-worked value and the model's count.
+    """
+    count_bytes = await spi_read(dut, ADDR_BUS_ERR_L, 2)
+    count_read = count_bytes[0] | (count_bytes[1] << 8)
+    assert model.bus_err_count == expected, \
+        f"{label}: model counts {model.bus_err_count:#06x}, expected {expected:#06x}"
+    assert count_read == expected, \
+        f"{label}: BUS_ERR reads {count_read:#06x}, expected {expected:#06x}"
+
+
+@cocotb.test()
+async def bus_error_counter_full_range(dut):
+
+    """
+    Purpose: Closes gap group 1 (BUS_ERR saturation at 0xFFFF). Every abort is
+             driven through the pins - no deposit - so the counter runs its
+             whole range. It is read back at 255 and 256 (a low-byte freeze
+             stops at 0x00FF), at 0x7FFF and 0x8000 (a 15-bit freeze stops at
+             0x7FFF), at 0xFFFF, and after three further aborts, where it must
+             still read 0xFFFF. a_bus_err_counts_one fails at the clock a
+             frozen counter ought to have moved, a_bus_err_saturates is hit
+             for real, and the scoreboard compares the end state.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (aborts to add, count expected afterwards, label)
+    count_steps = [
+        (255,   0x00FF, "255 aborts"),
+        (1,     0x0100, "256 aborts: past the low byte"),
+        (0x7EFF, 0x7FFF, "0x7FFF"),
+        (1,     0x8000, "0x8000: past the low 15 bits"),
+        (0x7FFF, 0xFFFF, "0xFFFF reached"),
+        (3,     0xFFFF, "three more aborts: held at 0xFFFF"),
+    ]
+
+    for abort_count, expected, label in count_steps:
+        dut._log.info(f"bus-error step: {label}")
+        await ai_abort_blips(dut, model, abort_count)
+        await ai_check_bus_err(dut, model, expected, label)
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def threshold_clamp_regions(dut):
+
+    """
+    Purpose: Closes gap group 2 (threshold clamps at every region). In S_OFF,
+             each threshold in turn is written through a whole-bank frame (the
+             others written back as read) with a raw value below its minimum
+             (0 included), at the minimum, between the minimum and the default,
+             at the default, between the default and the maximum, at the
+             maximum and above it, up to the widest raw value its bytes carry
+             (CLEAN_RUN_TARGET above its 19-bit counter maximum, 0xFFFFFF).
+             Each is read back and compared with a value worked out by hand
+             from pmic_types_pkg, not taken from the model's clamp. A MAX_STRIKES
+             or CYC_PER_STEP write of 0 that saturates upward, a lower bound
+             moved off 1, or a clamp that is missing all read back wrong.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (register, raw value written, value it must read back as)
+    clamp_rows = [
+        ("max_strikes",      0,        1),
+        ("max_strikes",      1,        1),
+        ("max_strikes",      2,        2),
+        ("max_strikes",      3,        3),
+        ("max_strikes",      4,        3),
+        ("max_strikes",      0xFF,     3),
+
+        ("cycles_per_step",  0,        1),
+        ("cycles_per_step",  1,        1),
+        ("cycles_per_step",  2,        2),
+        ("cycles_per_step",  15,       15),
+        ("cycles_per_step",  16,       16),
+        ("cycles_per_step",  17,       17),
+        ("cycles_per_step",  63,       63),
+        ("cycles_per_step",  64,       64),
+        ("cycles_per_step",  65,       64),
+        ("cycles_per_step",  0xFF,     64),
+
+        ("trip_run",         0,        1),
+        ("trip_run",         1,        1),
+        ("trip_run",         2,        2),
+        ("trip_run",         12,       12),
+        ("trip_run",         15,       15),
+        ("trip_run",         16,       16),
+        ("trip_run",         17,       16),
+        ("trip_run",         0xFF,     16),
+
+        ("trip_ss",          0,        1),
+        ("trip_ss",          1,        1),
+        ("trip_ss",          2,        2),
+        ("trip_ss",          28,       28),
+        ("trip_ss",          31,       31),
+        ("trip_ss",          32,       32),
+        ("trip_ss",          33,       32),
+        ("trip_ss",          0xFF,     32),
+
+        ("max_on_limit",     0,        12),
+        ("max_on_limit",     11,       12),
+        ("max_on_limit",     12,       12),
+        ("max_on_limit",     13,       13),
+        ("max_on_limit",     82,       82),
+        ("max_on_limit",     83,       83),
+        ("max_on_limit",     84,       83),
+        ("max_on_limit",     0xFF,     83),
+
+        ("hiccup_base",      0,        50000),
+        ("hiccup_base",      49999,    50000),
+        ("hiccup_base",      50000,    50000),
+        ("hiccup_base",      50001,    50001),
+        ("hiccup_base",      250000,   250000),
+        ("hiccup_base",      999999,   999999),
+        ("hiccup_base",      1000000,  1000000),
+        ("hiccup_base",      1000001,  1000000),
+        ("hiccup_base",      0xFFFFFF, 1000000),
+
+        ("clean_run_target", 0,        45000),
+        ("clean_run_target", 44999,    45000),
+        ("clean_run_target", 45000,    45000),
+        ("clean_run_target", 45001,    45001),
+        ("clean_run_target", 450000,   450000),
+        ("clean_run_target", 524286,   524286),
+        ("clean_run_target", 524287,   524287),
+        ("clean_run_target", 524288,   524287),
+        ("clean_run_target", 0x7FFFFF, 524287),
+        ("clean_run_target", 0xFFFFFF, 524287),
+    ]
+
+    for name, raw_value, expected in clamp_rows:
+        dut._log.info(f"clamp row: {name} raw {raw_value} -> {expected}")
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
+            f"{name} raw {raw_value}: model clamps to {model.thresholds[name]}, expected {expected}"
+
+        read_back = await read_thresholds(dut)
+        assert read_back[name] == expected, \
+            f"{name} raw {raw_value}: DUT reads back {read_back[name]}, expected {expected}"
+        assert read_back == model.thresholds, \
+            f"{name} raw {raw_value}: another threshold moved: DUT {read_back}, model {model.thresholds}"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: Both groups are closed by stimulus only. out/sva/reg_file_sva.sv is the unchanged copy and has no closure section. Only the tests appended to out/tb_additions/test_host_if.py are new. They sit below the existing AI header as a new sub-block, and nothing above it was touched. I could not run anything. Two things are untested. The first is whether the 16-clock CS blip is long enough to count as an abort. The input path needs 10 clocks, and the model comparison at each checkpoint would catch a miscount. The second is run time: bus_error_counter_full_range runs about 2.1M clocks (65,538 blips of 32 clocks each, roughly 43 ms simulated). Allow for that in the gate's timeout. The test drives only CS_n and the other ports, with no internal writes. The helpers ai_abort_blips and ai_check_bus_err take the model as an argument, and the model's apply_abort keeps the count saturated at 0xFFFF.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 19 turns, 546362 in / 12797 out, $0.545

Testbench on the real RTL with the new checkers: survived, 110 SVA covers hit.
