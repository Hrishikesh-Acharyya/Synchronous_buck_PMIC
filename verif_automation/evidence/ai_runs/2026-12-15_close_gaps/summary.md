# Gap closure for `reg_file` - 2026-12-15 - commit 09cbab4

Scratch run: `2026-12-15_162333_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.560.AIM.417 | stimulus_added | ftime0_first_bit_on_miso (cocotb test: MISO from the end of the turnaround byte to the first sampling edge, and the byte read back, against the model) |

- group 1: The earlier test for this group read 0x1E as the first byte and compared the bytes read back, and the mutant still survived: spi_slave loads the first read byte twice, on the turnaround byte's last falling SCK edge (rd_first high) and again on the read byte's first falling edge (rd_first low, addr still 0x1E), and the host samples only after the reload, so the bytes read back always carry fault_time. The first load reaches the MISO pin, though: the output turns on before the reload, so for that stretch MISO shows bit 7 of the first load. The new test records MISO on every clock between the 16th and 17th rising SCK edge of a one-byte read of 0x1E, with fault_time and timestamp_ms low bytes that differ in bit 7, at the fastest and slowest SCK speed. MISO may be low and then show the first data bit, never the other level. With the mutant, a record low byte 0x2D (bit 7 = 0) and a counter low byte 0xA5 (bit 7 = 1) make MISO go high after the turnaround, and the check fails.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -6201,2 +6201,99 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (the first data bit of
+# a read starting at the fault-record timestamp low byte, 0x1E, as MISO shows
+# it). spi_slave loads the first read byte twice: on the turnaround byte's last
+# falling SCK edge, when rd_first is high, and again on the first falling edge
+# of the read byte, when it is low. The host samples only the second load, so
+# the bytes read back cannot show what the first load held; the MISO pin can,
+# from the moment the output turns on until the reload. The tests above are the
+# designer's and the earlier gap closures'. Added below the earlier group 1
+# tests.
+# ------------------------------------------------------------------------------
+
+async def watch_first_data_bit(dut, samples):
+
+    """
+    Purpose: Record MISO on every clock between the 16th and the 17th rising
+             SCK edge of the next transaction - from the end of the turnaround
+             byte to the edge where the host samples the first data bit. Waits
+             for CS_n to fall, counts SCK rising edges on the pin, and returns
+             after the 17th.
+    """
+    while int(dut.CS_n.value):
+        await RisingEdge(dut.clk)
+    rises = 0
+    sck_before = int(dut.SCK.value)
+    while rises < 17:
+        await RisingEdge(dut.clk)
+        sck_now = int(dut.SCK.value)
+        if sck_now and not sck_before:
+            rises += 1
+        sck_before = sck_now
+        if rises == 16:
+            samples.append(int(dut.MISO.value))
+
+
+@cocotb.test()
+async def ftime0_first_bit_on_miso(dut):
+
+    """
+    Purpose: Closes gap group 1 (reg_file.560.AIM.417: a read starting at 0x1E
+             returns the live millisecond counter instead of the frozen episode
+             time). fault_time and timestamp_ms are driven to values whose low
+             bytes differ in bit 7, then 0x1E is read as the only byte, at the
+             fastest and the slowest SCK speed of the random walk. While the
+             read runs, MISO is recorded from the end of the turnaround byte to
+             the host's first sampling edge. Once the output turns on, MISO must
+             show bit 7 of the byte the model predicts and nothing else: it may
+             be low before that, never the other level, and never fall back. A
+             first-byte live-time bypass on 0x1E drives bit 7 of the counter
+             there until the reload, which fails the check when the record's
+             bit 7 is 0 and the counter's is 1. The byte read back is also
+             compared with the model, and the scoreboard checks every register
+             at the end.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (fault_time, timestamp_ms): low bytes differ in bit 7; no byte shared
+    record_and_counter = [
+        (0x0F1E2D, 0xC3B4A5),
+        (0x6B7C11, 0x3A4D92),
+        (0x5DA2C7, 0x184E36),
+    ]
+
+    for fault_time, timestamp in record_and_counter:
+        set_status_input(dut, model, "fault_time", fault_time)
+        await set_timestamp(dut, model, timestamp)
+
+        for half_period_ns in (SCK_HALF_PERIODS[0], SCK_HALF_PERIODS[-1]):
+            expected = model.predict_reads(ADDR_FTIME_2 - 2, 1)
+            first_bit = (expected[0] >> 7) & 1
+            samples = []
+            watcher = cocotb.start_soon(watch_first_data_bit(dut, samples))
+            read_data = await spi_read(dut, ADDR_FTIME_2 - 2, 1, half_period_ns=half_period_ns)
+            await watcher
+            await ClockCycles(dut.clk, IDLE_CLKS)
+            dut._log.info(f"0x1E first bit: record {fault_time:#08x}, counter {timestamp:#08x}, "
+                          f"SCK half period {half_period_ns} ns, MISO {''.join(str(s) for s in samples)}")
+
+            assert read_data == expected, \
+                (f"0x1E ({half_period_ns} ns): DUT {[hex(b) for b in read_data]}, "
+                 f"model {[hex(b) for b in expected]}")
+            assert samples, f"0x1E ({half_period_ns} ns): no clock between the 16th and 17th SCK rise"
+            wrong = [i for i, s in enumerate(samples) if s not in (0, first_bit)]
+            assert not wrong, \
+                (f"0x1E ({half_period_ns} ns): MISO showed {1 - first_bit} at clocks {wrong[:5]} after the "
+                 f"turnaround, but the first data bit is {first_bit} (record {fault_time:#08x}, "
+                 f"live counter low byte {timestamp & 0xFF:#04x})")
+            if first_bit:
+                turned_on = samples.index(1) if 1 in samples else len(samples)
+                assert all(samples[turned_on:]), \
+                    f"0x1E ({half_period_ns} ns): MISO fell back to 0 before the first sampling edge"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: Checked in the agent's own scratch copy before this answer: the test passes on the real RTL and fails on reg_file.560.AIM.417 at the first read (MISO showed 1 where the first data bit is 0). Same root cause, no gap of its own: the live-timestamp first-byte path of TIME_0..TIME_2 also never reaches the host, because the reload serves timestamp_snap, which the rd_first edge has just set to the same value.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0

Testbench on the real RTL with the new checkers: survived, 210 SVA covers hit.
