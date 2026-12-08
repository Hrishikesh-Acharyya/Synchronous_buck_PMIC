# Gap closure for `reg_file` - 2026-12-08 - commit 02d1cba

Scratch run: `2026-12-08_102145_close_gaps`. Models: claude-opus-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.560.AIM.417 | checker_and_stimulus | fault_time_low_byte_first (cocotb test: every read compared with model.predict_reads), c_ftime0_first_byte_not_live (cover) |
| 2 | reg_file.743.AIM.503, reg_file.745.AIM.504 | unclosable | - |

- group 1: No earlier test started a read at 0x1E, so 0x1E was never the first data byte, which is the only case where the mutant's first-byte live-time bypass is active. The new test drives fault_time and timestamp_ms to values that share no byte, then reads 0x1E as the first byte: alone, as the start of a 2-byte burst and as the start of the 3-byte record. It does this at the fastest and the slowest SCK speed and for two record/counter pairs, with a 0x1D-first burst as a control. Each read is compared with the model's fault_time bytes, so the mutant returns timestamp_ms[7:0] and the test's assert fails. On the checker side there is only a cover-only PAC group. c_ftime0_first_byte_not_live shows that 0x1E was on rdata at rd_first while the live counter's low byte was different. A value assertion needs fault_time, and the checker has no port for it, so that port is asked for in pkg_request.md.

- group 2: As far as I can tell these mutants cannot be told apart from the real design through the ports. The bus can never produce a keyed transaction that writes only HICCUP_1 (0x55) or only CLEAN_RUN_1 (0x59). A burst runs over consecutive addresses with a 7-bit wrap, and the write key is valid only inside its own transaction. Going from the key at 0x4F up to 0x55 writes 0x54 (HICCUP_0). Starting at 0x55 and wrapping round to 0x4F writes 0x56 (HICCUP_2). Either way hiccup_any is still true in the mutant. The same holds for 0x59 with 0x58 and 0x5A. A lone middle byte with no key is refused for having no key whatever hiccup_any says. The existing test keyless_refusal_raises_flag already writes 0x55 alone and 0x59 alone right after write_rejected has been cleared, and a_write_rejected_matches_decision checks the result. Both mutants survived that, so write_rejected does not depend on hiccup_any/clean_any either. A keyed checker for a lone middle byte would have a cover that can never be hit, so none was written.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -3438,4 +3438,29 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (reg_file.560.AIM.417: a read that starts at the fault-record timestamp low byte 0x1E)
+
+// ADDR_FTIME_0: the fault-record timestamp low byte, two below ADDR_FTIME_2
+localparam logic [6:0] ADDR_FTIME_0 = 7'h1E;
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1za (gap group 1, 0x1E as the
+         first byte of a read): cover only, no new assertion. The byte a read
+         of 0x1E must return is the frozen episode time, fault_time[7:0], a
+         reg_file input this checker has no port for (requested in
+         pkg_request.md), so the value claim is made by the cocotb test
+         fault_time_low_byte_first against the model. This cover states that
+         the discriminating read is driven: 0x1E on rdata at rd_first while the
+         live counter's low byte is different, so a first-byte live-time
+         bypass on 0x1E cannot read back the right byte by chance.
+*/
+
+c_ftime0_first_byte_not_live: cover property (@(posedge clk) disable iff (!rst_n)
+                                rd_first && (addr == ADDR_FTIME_0)
+                                && (rdata != timestamp_ms[7:0]));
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
@@ -6201,2 +6201,71 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (a read that STARTS at
+# the fault-record timestamp low byte 0x1E). The first byte of a read is the
+# byte on rdata at rd_first; only the live timestamp TIME_0-TIME_2 is bypassed
+# there. Every earlier read of the fault record began at or below 0x1D, or at
+# 0x1F / 0x20, so 0x1E was never the first byte. Added below the earlier
+# clamp tests.
+# ------------------------------------------------------------------------------
+
+# ADDR_FTIME_0: fault_time byte 0, two below ADDR_FTIME_2
+ADDR_FTIME_0 = ADDR_FTIME_2 - 2
+
+
+@cocotb.test()
+async def fault_time_low_byte_first(dut):
+
+    """
+    Purpose: Closes gap group 1 (reg_file.560.AIM.417: a read starting at 0x1E
+             returns the live millisecond counter instead of the frozen
+             episode time). fault_time and timestamp_ms are driven to values
+             whose bytes all differ from each other, then 0x1E is read as the
+             FIRST data byte - alone, as the start of a two-byte burst and as
+             the start of the three-byte record (0x1E-0x20) - at the fastest
+             and the slowest SCK speed of the random walk, and again after the
+             counter and the record have both moved. Each read must return the
+             model's fault_time bytes; a first-byte bypass on 0x1E returns
+             timestamp_ms[7:0] and the comparison here fails. A burst that
+             begins at 0x1D (0x1E second) is read as a control. The scoreboard
+             compares every register with the model at the end, and the cover
+             c_ftime0_first_byte_not_live states that the discriminating read
+             was driven.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (fault_time, timestamp_ms): no byte of one equals any byte of the other
+    record_and_counter = [
+        (0xA55A3C, 0x123456),
+        (0x0F1E2D, 0xC3B4A5),
+    ]
+
+    # (description, start address, bytes)
+    reads = [
+        ("0x1E alone",                ADDR_FTIME_0,     1),
+        ("0x1E first of two",         ADDR_FTIME_0,     2),
+        ("0x1E first of the record",  ADDR_FTIME_0,     3),
+        ("0x1E alone, again",         ADDR_FTIME_0,     1),
+        ("0x1D first, 0x1E second",   ADDR_FTIME_0 - 1, 2),
+    ]
+
+    for fault_time, timestamp in record_and_counter:
+        set_status_input(dut, model, "fault_time", fault_time)
+        await set_timestamp(dut, model, timestamp)
+
+        for half_period_ns in (SCK_HALF_PERIODS[0], SCK_HALF_PERIODS[-1]):
+            for description, address, count in reads:
+                dut._log.info(f"fault time read: {description}, record {fault_time:#08x}, "
+                              f"counter {timestamp:#08x}, SCK half period {half_period_ns} ns")
+                expected = model.predict_reads(address, count)
+                read_data = await spi_read(dut, address, count, half_period_ns=half_period_ns)
+                await ClockCycles(dut.clk, IDLE_CLKS)
+                assert read_data == expected, \
+                    (f"{description} ({half_period_ns} ns): DUT {[hex(b) for b in read_data]}, "
+                     f"fault record {[hex(b) for b in expected]}, live counter low byte {timestamp & 0xFF:#04x}")
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

Add input `fault_time` [TIMESTAMP_W-1:0] to reg_file_sva's port list. The bind's `.*` connects it to reg_file's own fault_time port, so bind_sva.sv needs no new line. Only the checker port list changes, which is an edit to existing lines. With the port, an assertion would check that 0x1E/0x1F/0x20 read fault_time bytes 0/1/2 at every clock. Details are in out/pkg_request.md.

Agent's note: Group 1 is closed by the new cocotb test fault_time_low_byte_first. It is appended at the end of test_host_if.py, under a sub-header, below the existing AI-written section, as the earlier runs did. The test should kill reg_file.560.AIM.417 through its own read-back asserts. The checker gets only a cover-only closure section (c_ftime0_first_byte_not_live, plus the ADDR_FTIME_0 localparam). An SVA value check needs the fault_time port asked for in pkg_request.md. I chose not to use a stability rule ('0x1E is the same at rd_first and on the next clock') because a legal design would fail it when a fault episode latches on that clock. Group 2 is reported as unclosable: I believe the two mutants cannot be told apart through the ports, and the reasons are in the group entry. If the designer knows of a path that keeps the write key across transactions or skips a strobe inside a burst, group 2 should be looked at again.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 31 turns, 1674201 in / 21171 out, $1.558

Testbench on the real RTL with the new checkers: survived, 211 SVA covers hit.
