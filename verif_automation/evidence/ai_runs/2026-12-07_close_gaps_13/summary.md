# Gap closure for `reg_file` - 2026-12-07 - commit b86843a

Scratch run: `2026-12-07_233326_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.560.AIM.417 | stimulus_added | fault_time_low_byte_first (cocotb assertion against the model's predict_reads), scoreboard_check at the end of the test |

- group 1: The checker has no port for the frozen fault_time input, so no assertion can state what 0x1E should read. A checker that restated the live counter would only copy the fault. The existing scoreboard model already knows fault_time, and the testbench never started a read at 0x1E. I added one cocotb test with fault_time = 0x5AC396 and a different live timestamp_ms in every byte, after an earlier read left an old snapshot. It reads from 0x1E as 1, 2 and 3 bytes, from 0x1D as 3 bytes, from 0x1F alone, and from 0x1E again after the counter moved. Each read is compared with the model's frozen fault-time bytes. With the live-counter bypass on 0x1E, the first byte comes back as timestamp_ms[7:0] and the comparison fails. I have not run it, so I have not seen the mutant die.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -5891,2 +5891,55 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (fault-record time
+# read from its low byte): only TIME_0 / TIME_1 / TIME_2 take the live counter
+# on the first byte of a read. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def fault_time_low_byte_first(dut):
+
+    """
+    Purpose: Closes gap group 1 (reg_file.560.AIM.417: the fault-record
+             timestamp low byte, 0x1E, given the live-counter bypass of
+             TIME_0). The fault time is a frozen input that differs from the
+             live timestamp_ms in every byte, and a first read leaves an older
+             snapshot behind. Reads that START at 0x1E (1, 2 and 3 bytes, the
+             3-byte one wrapping through 0x20) must return the frozen fault
+             time, not the live counter; a read starting at 0x1D and one at
+             0x1F give the other bytes. The counter then moves and the 0x1E
+             read is repeated. The scoreboard model predicts every byte; a
+             bypassed 0x1E returns timestamp_ms[7:0] and the comparison fails.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_status_input(dut, model, "fault_time", 0x5AC396)
+    set_status_input(dut, model, "fault_reg", 0x13)
+
+    # a first read leaves an old snapshot behind
+    await set_timestamp(dut, model, 0x123456)
+    await spi_read(dut, ADDR_STATUS, 1)
+
+    # (description, start address, bytes, new counter value)
+    fault_time_reads = [
+        ("0x1E alone",                0x1E, 1, 0x9D3C6B),
+        ("0x1E first of a 2-byte read", 0x1E, 2, 0x2468AC),
+        ("0x1E first of a 3-byte read", 0x1E, 3, 0xC35A96),
+        ("0x1D first of a 3-byte read", 0x1D, 3, 0x6AA5C3),
+        ("0x1F alone",                0x1F, 1, 0x3F1E2D),
+        ("0x1E alone, counter moved", 0x1E, 1, 0xB4C5D6),
+    ]
+
+    for description, address, count, new_timestamp in fault_time_reads:
+        dut._log.info(f"fault time: {description}")
+        await set_timestamp(dut, model, new_timestamp)
+        expected = model.predict_reads(address, count)
+        fault_read = await spi_read(dut, address, count)
+        assert fault_read == expected, \
+            f"{description}: DUT {[hex(b) for b in fault_read]}, model {[hex(b) for b in expected]}"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: I appended the test to out/tb_additions/test_host_if.py, below a comment block in the style of the earlier AI sections. No existing line was changed, and I did not touch out/sva/reg_file_sva.sv. Nothing was simulated, so the test is untested on the real design. It uses only helpers the suite already imports: set_status_input, set_timestamp, spi_read, RegfileModel, scoreboard_check and check_sva. The new test uses the literals 0x1E, 0x1D and 0x1F because host_if_constants.py has no name for them. If a later run wants a checker for this, it would need a dut_fault_time port, which means a pkg_request and a new line in bind_sva.sv.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 22 turns, 586871 in / 6177 out, $0.361

Testbench on the real RTL with the new checkers: survived, 199 SVA covers hit.
