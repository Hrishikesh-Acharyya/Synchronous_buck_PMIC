# Gap closure for `reg_file` - 2026-12-04 - commit eb9a0f1

Scratch run: `2026-12-04_082001_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.489.AIM.216, reg_file.489.AIM.249, reg_file.489.AIM.54, reg_file.490.AIM.279, reg_file.505.AIM.149, reg_file.505.AIM.217, reg_file.505.AIM.248, reg_file.505.AIM.55, reg_file.505.CSK.1, reg_file.505.SDL.1 | stimulus_added | threshold_clamp_mid_regions |

- group 1: I appended a cocotb test, threshold_clamp_mid_regions, at the end of out/tb_additions/test_host_if.py. It writes hiccup_base and clean_run_target through whole-bank frames in S_OFF. The raw values are 0 and 1, values just below the minimum, values between the minimum and the default, values between the default and the maximum, and values above the maximum (CLEAN_RUN_TARGET 524288, 1000000 and 0xFFFFFF). The values alternate from one side of the clamp to the other. Each value is read back and compared with a hand-worked number, then compared with the whole model. Every listed mutant changes the read-back value for at least one of these inputs. The under-range saturation mutants (AIM.216, 54, 217 and 55) read back the maximum or the default for 0, 1 or 44999. AIM.149 and CSK.1 pass 1 or 44999 through unclamped. AIM.249 and AIM.248 collapse 100000 or 249999 to the minimum. AIM.279 forces 500000 or 999999 up to the maximum. SDL.1 leaves 0 unclamped. No checker is added because the clamped value is not visible on the checker's ports, so only a read-back can see the fault.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -3132,2 +3132,69 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def threshold_clamp_mid_regions(dut):
+
+    """
+    Purpose: Closes gap group 1 of the second reg_file closure run (HICCUP_BASE
+             and CLEAN_RUN_TARGET clamps at every region). Each register is
+             written, in S_OFF through a whole-bank frame, with raw values that
+             alternate between the far ends of its range and the regions
+             between: 0 and 1 (below the minimum, so a clamp that saturates
+             to the default or the maximum, or only catches a zero write, reads
+             back wrong), values between the minimum and the default, between
+             the default and the maximum, and for CLEAN_RUN_TARGET raw values
+             above its 19-bit counter maximum. The order alternates so each
+             value is read back after one from the other side of the clamp.
+             Every value is compared with a hand-worked one, not the model's.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (register, raw value written, value it must read back as)
+    mid_rows = [
+        ("hiccup_base",      0xFFFFFF, 1000000),
+        ("hiccup_base",      1,        50000),
+        ("hiccup_base",      500000,   500000),
+        ("hiccup_base",      0,        50000),
+        ("hiccup_base",      100000,   100000),
+        ("hiccup_base",      49999,    50000),
+        ("hiccup_base",      249999,   249999),
+        ("hiccup_base",      250001,   250001),
+        ("hiccup_base",      1000001,  1000000),
+        ("hiccup_base",      60000,    60000),
+
+        ("clean_run_target", 0xFFFFFF, 524287),
+        ("clean_run_target", 1,        45000),
+        ("clean_run_target", 500000,   500000),
+        ("clean_run_target", 0,        45000),
+        ("clean_run_target", 100000,   100000),
+        ("clean_run_target", 44999,    45000),
+        ("clean_run_target", 449999,   449999),
+        ("clean_run_target", 450001,   450001),
+        ("clean_run_target", 524288,   524287),
+        ("clean_run_target", 60000,    60000),
+        ("clean_run_target", 1000000,  524287),
+    ]
+
+    for name, raw_value, expected in mid_rows:
+        dut._log.info(f"mid-region clamp row: {name} raw {raw_value} -> {expected}")
+
+        values = dict(model.thresholds)
+        values[name] = raw_value
+        data = [WRITE_KEY]
+        for bank_name, info in THRESHOLD_BIODATA.items():
+            data += [(values[bank_name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]
+
+        await spi_write(dut, ADDR_WRITE_KEY, data)
+        model.apply_write(ADDR_WRITE_KEY, data)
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

Agent's note: I could not run anything, so none of this is simulated. The test file in out/ was an exact copy of the repository's, and the repository already has threshold_clamp_regions. That test already writes 0, 49999, 50001, 999999, 44999, 524288 and 0xFFFFFF, which look sufficient for every listed mutant. The survivor list may therefore predate that test's promotion, or the test may not run or read back as I expect. If the new test also fails to kill these mutants, check whether threshold_clamp_regions runs and passes in the mutation flow, and whether the survivor list is stale. I did not change the checker, because it cannot see the clamped value. The new test sits below the existing AI-written section, whose header names spi_slave. I did not edit that header, and the test's own docstring names the group and the module.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 12 turns, 315558 in / 4162 out, $0.295; attempt 2: 13 turns, 378598 in / 6959 out, $0.333

Testbench on the real RTL with the new checkers: survived, 110 SVA covers hit.
