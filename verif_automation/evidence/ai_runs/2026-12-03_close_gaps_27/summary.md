# Gap closure for `reg_file` - 2026-12-03 - commit f10e9ef

Scratch run: `2026-12-03_222417_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.260.AIM.316, reg_file.555.AIM.251, reg_file.555.SIB.1, reg_file.555.BSL.1, reg_file.555.BSL.2, reg_file.556.AIM.25, reg_file.556.AIM.257, reg_file.556.SIB.1, reg_file.558.BSL.1, reg_file.569.AIM.100 | checker_and_stimulus | a_control_flag_bits, c_control_disable_only, c_control_pending_only |

- group 1: The refusal came from one wrong bit order in a_control_flag_bits. The real CONTROL readback has en_pending in bit 2 and disable_armed in bit 1. I had them the other way round. The log agrees: rdata=3 with disable_armed=1, en_pending=0, spi_enable=1. I corrected the concatenation to {wd_restored, en_pending, disable_armed, spi_enable} and fixed the checker comment and the control_flags_in_long_writes docstring to match. This should clear the failures in control_writes_through_model, watchdog_through_model, random_walk, status_flags_in_long_writes and control_flags_in_long_writes, since they fail only because check_sva counts that assertion. A mutant that swaps the two flag bits now fails the assertion, because the covers drive each flag high without the other. I did not change the other checks and stimulus for group 1, covering STATUS, key registers, TIME first-byte reads, BUS_ERR_H above 255 and the one-byte 0x20 read. The gate did not flag them.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1146,4 +1146,80 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (second pass: TIME_2 first byte, CONTROL bits)
+
+// ADDR_*: the third timestamp byte, one above TIME_1
+localparam logic [6:0] ADDR_TIME_2 = 7'h1A;
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1e (gap group 1, TIME_2 first byte):
+         The first byte of a read that starts at TIME_2 is the LIVE top byte of
+         the counter, timestamp_ms[23:16], as group 1b states for TIME_0 and
+         TIME_1. The cover needs the live top byte to differ from the old
+         snapshot's and from the live middle byte, or a bypass that is missing,
+         reads the snapshot, or reads the middle byte could not be told apart.
+*/
+
+property p_time2_first_byte_live;
+
+  @(posedge clk) disable iff (!rst_n)
+    (rd_first && (addr == ADDR_TIME_2)) |-> (rdata == timestamp_ms[23:16]);
+
+endproperty
+
+a_time2_first_byte_live: assert property (p_time2_first_byte_live)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_time2_first_byte_live: first TIME_2 byte %0h, live counter byte %0h, snapshot byte %0h",
+      rdata, timestamp_ms[23:16], dut_timestamp_snap[23:16]));
+
+  end
+
+c_time2_first_stale:  cover property (@(posedge clk) disable iff (!rst_n)
+                          rd_first && (addr == ADDR_TIME_2)
+                          && (timestamp_ms[23:16] != dut_timestamp_snap[23:16])
+                          && (timestamp_ms[23:16] != timestamp_ms[15:8]));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1f (gap group 1, CONTROL):
+         The CONTROL readback, bit by bit at every clock the address is 0x41:
+         bit 3 is wd_restored, bit 2 the pending CONTROL write en_pending,
+         bit 1 disable_armed, bit 0 the live spi_enable. The address passes 0x41
+         with a key armed or a change pending only in a write (right after the
+         disable key is taken, or after a wrap of the 7-bit address), never in
+         a read. The covers need each of bits 2 and 1 high without the other,
+         or a swap of the two could not be told from the right order.
+*/
+
+property p_control_flag_bits;
+
+  @(posedge clk) disable iff (!rst_n)
+    (addr == ADDR_CONTROL)
+        |-> (rdata[3:0] == {dut_wd_restored, dut_en_pending, dut_disable_armed, spi_enable});
+
+endproperty
+
+a_control_flag_bits: assert property (p_control_flag_bits)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_control_flag_bits: CONTROL read %0h with wd_restored=%0b disable_armed=%0b en_pending=%0b spi_enable=%0b",
+      rdata, dut_wd_restored, dut_disable_armed, dut_en_pending, spi_enable));
+
+  end
+
+c_control_disable_only: cover property (@(posedge clk) disable iff (!rst_n)
+                            (addr == ADDR_CONTROL) && dut_disable_armed && !dut_en_pending);
+c_control_pending_only: cover property (@(posedge clk) disable iff (!rst_n)
+                            (addr == ADDR_CONTROL) && dut_en_pending && !dut_disable_armed);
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
@@ -1836,2 +1836,89 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ADDR_TIME_2: timestamp_ms byte 2, two above ADDR_TIME_0
+ADDR_TIME_2 = ADDR_TIME_0 + 2
+
+
+@cocotb.test()
+async def time_2_first_byte_live_counter(dut):
+
+    """
+    Purpose: Closes gap group 1 (TIME_2 and TIME_1 first bytes, second round).
+             A read that STARTS at TIME_2 must return the live top byte of
+             timestamp_ms as its first byte: the snapshot is only taken on the
+             clock after rd_first. Each read follows a move of the counter,
+             so the old snapshot differs from the live counter in every byte,
+             and the three bytes of every value differ from each other, so a
+             bypass that is missing, reads the snapshot, or returns the middle
+             byte instead of the top one shows. Reads that start at TIME_1
+             repeat this for the middle byte with new values. a_time2_first_
+             byte_live and a_time1_first_byte_live compare the first byte at
+             rd_first; the burst is also compared with the model.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # a first read leaves an old snapshot behind
+    await set_timestamp(dut, model, 0x1B2C3D)
+    await spi_read(dut, ADDR_STATUS, 1)
+
+    # (description, start address, new counter value)
+    first_byte_reads = [
+        ("TIME_2 first, counter moved",  ADDR_TIME_2, 0xB42DE7),
+        ("TIME_1 first, counter moved",  ADDR_TIME_1, 0x5DC81F),
+        ("TIME_2 first again",           ADDR_TIME_2, 0x71E4A9),
+        ("TIME_2 first, top bits high",  ADDR_TIME_2, 0xE9163C),
+    ]
+
+    for description, address, new_timestamp in first_byte_reads:
+        dut._log.info(f"time first byte: {description}")
+        await set_timestamp(dut, model, new_timestamp)
+        expected = model.predict_reads(address, 3)
+        time_read = await spi_read(dut, address, 3)
+        assert time_read == expected, \
+            f"{description}: DUT {[hex(b) for b in time_read]}, snapshot {[hex(b) for b in expected]}"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def control_flags_in_long_writes(dut):
+
+    """
+    Purpose: Closes gap group 1 (CONTROL bits 2 and 1). reg_file's read mux
+             depends on the address alone, so CONTROL is on rdata whenever the
+             host address is 0x41 - in a write too. No read transaction shows
+             a key armed or a CONTROL change pending, so bits 2 and 1 were
+             never non-zero. Three writes put them there:
+               - from the disable key 0x40: the key is taken and the address
+                 moves to 0x41 before the next byte lands, so bit 1 (the
+                 disable key armed) is high and bit 2 low
+               - from CONTROL 0x41, 128 bytes: the enable written at the start
+                 is still pending when the address wraps back to 0x41, so
+                 bit 2 (change pending) is high and bit 1 low
+               - the same frame ending in the disable key at 0x40: both
+                 high
+             a_control_flag_bits sees each one on the clock the address is
+             0x41. The model decides the outcome of every write and the
+             scoreboard compares every register after each.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (description, start address, data bytes)
+    long_writes = [
+        ("disable key taken, address at CONTROL", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x01]),
+        ("enable pending, wrap to CONTROL",       ADDR_CONTROL,     [0x01] + [0x00] * 127),
+        ("enable pending and disable key armed",  ADDR_CONTROL,     [0x01] + [0x00] * 126 + [DISABLE_KEY]),
+    ]
+
+    for description, address, data in long_writes:
+        dut._log.info(f"control flags: {description}")
+        await spi_write(dut, address, data)
+        model.apply_write(address, data)
+        await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
```

Agent's note: I made one fix in this round: the bit order in the CONTROL flag check. It was wrong in the checker and in the docstring of one test. I could not run anything here, so the gate's rerun has to confirm it. I only added lines or edited the closure section I wrote earlier. No existing designer line was changed.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 15 turns, 600226 in / 14910 out, $0.553; attempt 2: 9 turns, 108964 in / 2452 out, $0.093; attempt 3: 8 turns, 75330 in / 2374 out, $0.09

Testbench on the real RTL with the new checkers: survived, 85 SVA covers hit.
