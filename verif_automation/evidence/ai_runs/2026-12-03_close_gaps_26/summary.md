# Gap closure for `reg_file` - 2026-12-03 - commit 84ad5fd

Scratch run: `2026-12-03_221337_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.260.AIM.316, reg_file.541.AIM.310, reg_file.541.SIB.1, reg_file.542.AIM.312, reg_file.554.AIM.11, reg_file.554.AIM.243, reg_file.554.SIB.1, reg_file.554.TRN.1, reg_file.554.BSL.1, reg_file.555.AIM.12 | checker_and_stimulus | a_status_flag_bits, c_status_addr, c_status_unlock_only, c_status_disable_pending, c_status_enable_pending, a_time0_first_byte_live, a_time1_first_byte_live, c_time0_first_stale, c_time1_first_stale, a_bus_err_bytes_read_back, c_bus_err_high_read, a_fault_clear_on_first_byte, c_fault_clear_first_byte |

- group 1: I could not run or compile anything, so none of this has been simulated yet. The read mux depends on addr alone: existing assertions a_unmapped_reads_zero and a_identity_bytes already treat rdata as a pure function of addr, at every clock. The new checkers compare rdata with the register or port it should show.

STATUS (541.AIM.310, 541.SIB.1, 542.AIM.312): a_status_flag_bits checks rdata[7]==write_rejected, rdata[6]==disable_armed and rdata[5]==spi_enable whenever addr==0x10. Keys and pending CONTROL changes never exist during a read transaction, so the new test status_flags_in_long_writes uses writes long enough to wrap the 7-bit address back to 0x10.
- Write key armed from 0x4F, wrap to 0x10: the unlock-only mutants set bit 6.
- Keyed disable pending from 0x40, spi_enable still 1: a pending-as-live mutant reads bit 5 as 0.
- Enable pending from 0x41 while spi_enable is 0: the same mutant reads bit 5 as 1.

TIME first byte (554.*, 555.AIM.12): a_time0_first_byte_live and a_time1_first_byte_live check that on rd_first the byte is the live timestamp_ms[7:0] or [15:8]. Each assertion fails for the matching mutants:
- no bypass (554.AIM.11, 555.AIM.12) and snapshot instead of live (554.SIB.1): the old snapshot differs from the live byte;
- swapped branches (554.TRN.1): the first byte comes from the snapshot instead of the live counter;
- middle byte (554.AIM.243): live mid differs from live low;
- [8:1] (554.BSL.1): the shifted byte differs.
The new test time_first_byte_live_counter moves timestamp_ms after a read so the snapshot is stale, using counter values whose bytes all differ. It reads from 0x18 and 0x19, and ticks the counter once mid-burst. The existing coherence test never made these bytes differ: its counter 0x00FFFF has equal low and mid bytes, and its snapshot was the reset value.

0x20 first byte (260.AIM.316): a_fault_clear_on_first_byte uses a checker-local first-byte tracker (set by rd_first, cleared by rd_byte_done) and requires fault_reg_read_done on that byte's done at 0x20. The new test fault_clear_first_byte reads 0x20 alone, repeated, first of a 2-byte read, and last of a burst, and counts the pulses. This is the weakest part of the group; see the note.

BUS_ERR_H above 255 (not in the mutant list): a_bus_err_bytes_read_back compares rdata with bus_err_count[7:0] at 0x1B and [15:8] at 0x1C. The test bus_err_high_byte reaches 0x0104 with 260 aborted commands (CS_n blips with no clocks) and no deposit.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -946,4 +946,204 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions
+
+// ADDR_*: more of reg_file's register map, copied from its header
+localparam logic [6:0] ADDR_STATUS    = 7'h10;
+localparam logic [6:0] ADDR_TIME_0    = 7'h18;
+localparam logic [6:0] ADDR_TIME_1    = 7'h19;
+localparam logic [6:0] ADDR_BUS_ERR_L = 7'h1B;
+localparam logic [6:0] ADDR_BUS_ERR_H = 7'h1C;
+
+// chk_in_first_byte: a read data byte has begun (rd_first seen) and its
+//                    rd_byte_done has not come yet
+logic chk_in_first_byte;
+
+always_ff @(posedge clk) begin
+
+  /*
+  Purpose:
+  ---
+  Track whether the read byte now being clocked out is the first of its
+  transaction: set by rd_first, cleared by the byte's own rd_byte_done.
+  */
+
+  if (!rst_n) begin
+
+    chk_in_first_byte <= 1'b0;
+
+  end else if (rd_byte_done) begin
+
+    chk_in_first_byte <= 1'b0;
+
+  end else if (rd_first) begin
+
+    chk_in_first_byte <= 1'b1;
+
+  end
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1a (gap group 1, STATUS):
+         The flag bits of STATUS, read bit by bit at every clock the host
+         address is 0x10. The read mux is a function of addr alone, so the
+         address also passes 0x10 during a long write (the 7-bit address wraps
+         past 0x7F); there a write key or a pending CONTROL change can be
+         present, which no read transaction ever shows.
+           - bit 7 is write_rejected
+           - bit 6 is disable_armed and only that: the threshold unlock key
+             must not show there
+           - bit 5 is the live spi_enable, never a pending CONTROL write
+         The remaining bits (the status inputs, sup_state) are the scoreboard's.
+*/
+
+property p_status_flag_bits;
+
+  @(posedge clk) disable iff (!rst_n)
+    (addr == ADDR_STATUS)
+        |-> ((rdata[7] == dut_write_rejected)
+          && (rdata[6] == dut_disable_armed)
+          && (rdata[5] == spi_enable));
+
+endproperty
+
+a_status_flag_bits: assert property (p_status_flag_bits)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_status_flag_bits: STATUS read %0h with rejected=%0b disable_armed=%0b unlock_armed=%0b spi_enable=%0b en_pending=%0b/%0b",
+      rdata, dut_write_rejected, dut_disable_armed, dut_unlock_armed, spi_enable,
+      dut_en_pending, dut_en_pending_val));
+
+  end
+
+c_status_addr:             cover property (@(posedge clk) disable iff (!rst_n) (addr == ADDR_STATUS));
+c_status_unlock_only:      cover property (@(posedge clk) disable iff (!rst_n)
+                               (addr == ADDR_STATUS) && dut_unlock_armed && !dut_disable_armed);
+c_status_disable_pending:  cover property (@(posedge clk) disable iff (!rst_n)
+                               (addr == ADDR_STATUS) && dut_en_pending && !dut_en_pending_val && spi_enable);
+c_status_enable_pending:   cover property (@(posedge clk) disable iff (!rst_n)
+                               (addr == ADDR_STATUS) && dut_en_pending && dut_en_pending_val && !spi_enable);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1b (gap group 1, TIME):
+         The first byte of a timestamp read is the LIVE counter, not the
+         snapshot: the snapshot is only taken on the clock after rd_first, so
+         on rd_first itself TIME_0 reads timestamp_ms[7:0] and TIME_1 reads
+         timestamp_ms[15:8]. The covers need the live byte and the old
+         snapshot to differ, or a read of the snapshot could not be told from
+         the right one.
+*/
+
+property p_time0_first_byte_live;
+
+  @(posedge clk) disable iff (!rst_n)
+    (rd_first && (addr == ADDR_TIME_0)) |-> (rdata == timestamp_ms[7:0]);
+
+endproperty
+
+a_time0_first_byte_live: assert property (p_time0_first_byte_live)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_time0_first_byte_live: first TIME_0 byte %0h, live counter byte %0h, snapshot byte %0h",
+      rdata, timestamp_ms[7:0], dut_timestamp_snap[7:0]));
+
+  end
+
+property p_time1_first_byte_live;
+
+  @(posedge clk) disable iff (!rst_n)
+    (rd_first && (addr == ADDR_TIME_1)) |-> (rdata == timestamp_ms[15:8]);
+
+endproperty
+
+a_time1_first_byte_live: assert property (p_time1_first_byte_live)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_time1_first_byte_live: first TIME_1 byte %0h, live counter byte %0h, snapshot byte %0h",
+      rdata, timestamp_ms[15:8], dut_timestamp_snap[15:8]));
+
+  end
+
+c_time0_first_stale:  cover property (@(posedge clk) disable iff (!rst_n)
+                          rd_first && (addr == ADDR_TIME_0)
+                          && (timestamp_ms[7:0] != dut_timestamp_snap[7:0])
+                          && (timestamp_ms[7:0] != timestamp_ms[15:8])
+                          && (timestamp_ms[7:0] != {timestamp_ms[8], timestamp_ms[7:1]}));
+c_time1_first_stale:  cover property (@(posedge clk) disable iff (!rst_n)
+                          rd_first && (addr == ADDR_TIME_1)
+                          && (timestamp_ms[15:8] != dut_timestamp_snap[15:8]));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1c (gap group 1, bus errors):
+         The bus-error counter reads back whole: 0x1B is the low byte and 0x1C
+         the high byte, at every clock the address names them. The cover needs
+         a high byte above zero, i.e. a count above 255.
+*/
+
+property p_bus_err_bytes_read_back;
+
+  @(posedge clk) disable iff (!rst_n)
+    ((addr != ADDR_BUS_ERR_L) || (rdata == dut_bus_err_count[7:0]))
+ && ((addr != ADDR_BUS_ERR_H) || (rdata == dut_bus_err_count[15:8]));
+
+endproperty
+
+a_bus_err_bytes_read_back: assert property (p_bus_err_bytes_read_back)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_bus_err_bytes_read_back: addr %0h read %0h, counter %0h", addr, rdata, dut_bus_err_count));
+
+  end
+
+c_bus_err_high_read: cover property (@(posedge clk) disable iff (!rst_n)
+                         (addr == ADDR_BUS_ERR_H) && (dut_bus_err_count[15:8] != 8'h00));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1d (gap group 1, fault record):
+         When 0x20 is the FIRST byte of its read transaction (a read of 0x20
+         alone, or the start of a longer burst) its byte-done still pulses
+         fault_reg_read_done. a_fault_clear_exact already states the equality
+         on every clock; this group names the first-byte case, with a cover
+         that is only hit when it is driven.
+*/
+
+property p_fault_clear_on_first_byte;
+
+  @(posedge clk) disable iff (!rst_n)
+    (rd_byte_done && (addr == ADDR_FTIME_2) && (chk_in_first_byte || rd_first))
+        |-> fault_reg_read_done;
+
+endproperty
+
+a_fault_clear_on_first_byte: assert property (p_fault_clear_on_first_byte)
+  else begin
+
+    sva_pkg::note_failure("a_fault_clear_on_first_byte: 0x20 read as the first byte did not pulse fault_reg_read_done");
+
+  end
+
+c_fault_clear_first_byte: cover property (@(posedge clk) disable iff (!rst_n)
+                              rd_byte_done && (addr == ADDR_FTIME_2) && (chk_in_first_byte || rd_first));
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
@@ -1639,2 +1639,199 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests - gap closure: groups 1 of the reg_file gap decisions
+#
+# What this section holds: tests written by the gap-closure agent, not by the
+#                   designer. Everything above this block is the designer's
+#                   and is unchanged. Each test below closes part of gap group
+#                   1 found by mutation testing of reg_file, drives it through
+#                   the top-level ports only, and ends in check_sva like the
+#                   designer's tests:
+#                     group 1 - status_flags_in_long_writes: a write long
+#                               enough to wrap the 7-bit address back to 0x10
+#                               with the write key armed, or a CONTROL change
+#                               pending, so STATUS bits 6 and 5 are seen
+#                               where the flags differ
+#                             - time_first_byte_live_counter: first-byte reads
+#                               of TIME_0 and TIME_1 with a stale snapshot
+#                             - bus_err_high_byte: the bus-error count above 255
+#                             - fault_clear_first_byte: 0x20 as the first byte
+#                               of one-byte and longer reads
+# ==============================================================================
+
+# ADDR_TIME_1: timestamp_ms byte 1, one above ADDR_TIME_0
+ADDR_TIME_1 = ADDR_TIME_0 + 1
+
+
+@cocotb.test()
+async def status_flags_in_long_writes(dut):
+
+    """
+    Purpose: Closes gap group 1 (STATUS bits 6 and 5). reg_file's read mux
+             depends on the address alone, so STATUS is on rdata whenever the
+             host address passes 0x10 - during a write too, once the 7-bit
+             address has wrapped past 0x7F. Three long writes put a flag in
+             play at that moment, which no read transaction can (keys and
+             pending CONTROL changes never survive into a read):
+               - from the write key 0x4F, key armed, 0x10 reached 66 bytes
+                 later: STATUS bit 6 must stay 0 (only the DISABLE key shows
+                 there)
+               - from the disable key 0x40 then CONTROL = 0: a disable is
+                 pending, spi_enable is still 1: bit 5 must read the live 1
+               - from CONTROL = 1 while spi_enable is 0 (the commit of the
+                 write before): an enable is pending, bit 5 must read the
+                 live 0
+             a_status_flag_bits sees each one on the clock the address is 0x10.
+             The model decides the outcome of every write and the scoreboard
+             compares every register after each.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # span_to_0x14: zero bytes from 0x00 on up to 0x14, STATUS (0x10) in the middle
+    span_to_0x14 = [0x00] * 21
+
+    # (description, start address, data bytes)
+    long_writes = [
+        ("write key armed, wrap to STATUS",   ADDR_WRITE_KEY,   [WRITE_KEY] + [0x00] * 48 + span_to_0x14),
+        ("disable pending, wrap to STATUS",   ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00] + [0x00] * 62 + span_to_0x14),
+        ("enable pending, wrap to STATUS",    ADDR_CONTROL,     [0x01] + [0x00] * 62 + span_to_0x14),
+    ]
+
+    for description, address, data in long_writes:
+        dut._log.info(f"status flags: {description}")
+        await spi_write(dut, address, data)
+        model.apply_write(address, data)
+        await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def time_first_byte_live_counter(dut):
+
+    """
+    Purpose: Closes gap group 1 (first-byte TIME reads). On rd_first the
+             snapshot has not been taken yet, so the first byte of a TIME_0 or
+             TIME_1 read must come from the live counter, not from the old
+             snapshot. Each read follows a move of timestamp_ms, so the old
+             snapshot differs from the live counter in every byte, and the
+             counter bytes are all different (0x96, 0x5A, 0xC3 ...) so a byte
+             taken from the wrong position or shifted by one bit shows too.
+             The last read moves the counter again in the middle of the burst.
+             a_time0_first_byte_live and a_time1_first_byte_live compare the
+             first byte on the clock of rd_first; the burst is also compared
+             with the model's snapshot prediction.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # a first read leaves an old snapshot behind
+    await set_timestamp(dut, model, 0x123456)
+    await spi_read(dut, ADDR_STATUS, 1)
+
+    # (description, start address, new counter value)
+    first_byte_reads = [
+        ("TIME_0 first, counter moved", ADDR_TIME_0, 0xC35A96),
+        ("TIME_1 first, counter moved", ADDR_TIME_1, 0x6AA5C3),
+        ("TIME_0 first again",          ADDR_TIME_0, 0x9D3C6B),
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
+    # the counter moves again after the first byte of a TIME_0 burst
+    await set_timestamp(dut, model, 0x2468AC)
+    expected = model.predict_reads(ADDR_TIME_0, 3)
+
+    async def tick_after_first_byte():
+        await RisingEdge(dut.spi_rd_byte_done)
+        await FallingEdge(dut.clk)
+        dut.timestamp_ms.value = 0x2468F1
+
+    cocotb.start_soon(tick_after_first_byte())
+    time_read = await spi_read(dut, ADDR_TIME_0, 3)
+    assert time_read == expected, \
+        f"TIME_0 burst with a tick: DUT {[hex(b) for b in time_read]}, snapshot {[hex(b) for b in expected]}"
+
+    model.advance_time(0x2468F1)
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def bus_err_high_byte(dut):
+
+    """
+    Purpose: Closes gap group 1 (BUS_ERR_H above 255). 260 aborted commands
+             (CS_n falls and rises with no clock, a truncated command) take
+             the bus-error counter to 0x0104, so the high byte at 0x1C is
+             non-zero and the low byte wraps through zero. The scoreboard
+             compares both with the model, and a_bus_err_bytes_read_back
+             compares them at the port.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    blip_frame = build_write_frame(ADDR_SCRATCH, [0x5A])
+
+    for _ in range(260):
+        await spi_transfer(dut, blip_frame, stop_after_bits=0)
+        model.apply_frame(blip_frame, bits_sent=0)
+
+    await scoreboard_check(dut, model)
+    assert model.bus_err_count == 0x0104, f"model counts {model.bus_err_count:#06x}, expected 0x0104"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def fault_clear_first_byte(dut):
+
+    """
+    Purpose: Closes gap group 1 (0x20 as the first byte of its read). The
+             fault-record clear must pulse once when 0x20 is the first data
+             byte of a transaction: read alone, read twice in a row, and at the
+             start of a two-byte burst (0x20 then the wrapped 0x21), and still
+             once when 0x20 is the last byte of a burst that began lower.
+             a_fault_clear_exact and a_fault_clear_on_first_byte watch the
+             pulse; the count is also checked here.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    pulse_count = [0]      # a one-item list, so the watcher below can update it
+
+    async def count_clear_pulses():
+        while True:
+            await RisingEdge(dut.fault_reg_read_done)
+            pulse_count[0] = pulse_count[0] + 1
+
+    cocotb.start_soon(count_clear_pulses())
+
+    # (description, start address, bytes, expected pulses)
+    clear_reads = [
+        ("0x20 alone",                  ADDR_FTIME_2,     1, 1),
+        ("0x20 alone, again",           ADDR_FTIME_2,     1, 1),
+        ("0x20 first of a 2-byte read", ADDR_FTIME_2,     2, 1),
+        ("0x20 last of a 2-byte read",  ADDR_FTIME_2 - 1, 2, 1),
+        ("0x1F alone",                  ADDR_FTIME_2 - 1, 1, 0),
+        ("0x20 alone after 0x1F",       ADDR_FTIME_2,     1, 1),
+    ]
+
+    for description, address, count, expected in clear_reads:
+        before = pulse_count[0]
+        await spi_read(dut, address, count)
+        await ClockCycles(dut.clk, IDLE_CLKS)
+        seen = pulse_count[0] - before
+        assert seen == expected, f"{description}: {seen} clear pulse(s), expected {expected}"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: Both files were only edited, so nothing has been compiled or simulated. out/sva/reg_file_sva.sv now ends with a "Gap closure: groups 1" section; every existing line is unchanged. It adds localparams, the chk_in_first_byte flag in an always_ff, and four PAC groups, 1a to 1d. out/tb_additions/test_host_if.py has a new header block for the reg_file groups and four appended tests. The file already carried a header for the spi_slave groups, so there are now two AI sections. The new section sits below the old one, and nothing above it was touched.\n\nThings the designer should check:\n1. I assumed the read mux has the form `rd_first ? timestamp_ms[byte] : timestamp_snap[byte]` for TIME_0 and TIME_1. That follows from the mutant descriptions, but I could not see the RTL. If the real bypass condition is different, a_time0_first_byte_live and a_time1_first_byte_live will fail on the unmodified design. I added no check for TIME_2 and none for the non-first bytes, to avoid guessing.\n2. 260.AIM.316 is the least certain. The existing test already reads 0x20 alone and counts the pulse, and a_fault_clear_exact already ties fault_reg_read_done to rd_byte_done at 0x20. If the mutant still survives, its fault condition is something I cannot see from the ports. In that case it may need the designer's view of the RTL, or it may be equivalent.\n3. The status_flags_in_long_writes frames have 70, 85 and 84 data bytes. They assume spi_slave wraps the write address 0x7F to 0x00 (the model and the random_walk comments say it does) and that the arm timer (65,536 clocks) outlasts the roughly 30,000 clocks each frame takes. If spi_slave caps the write length, the long writes need a look.\n4. CONTROL bits 2 and 1, the 0x40 and 0x4F key registers, and STATUS bits 4 to 0 are not checked at the port. CONTROL bits 2 and 1 hold the keys, but their order is not documented in what I could read. None of the listed mutants needs them, so I did not guess.\n5. STATUS bit 6 with disable_armed set is unreachable through the bus. The disable key at 0x40 is always followed by CONTROL at 0x41, which clears it. a_status_flag_bits still asserts the equality; only the covers on the unlock-only and pending cases can be hit.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 20 turns, 769653 in / 35876 out, $0.916

Testbench on the real RTL with the new checkers: survived, 82 SVA covers hit.
