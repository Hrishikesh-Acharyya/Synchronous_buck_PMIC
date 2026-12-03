# Gap closure for `spi_slave` - 2026-12-03 - commit 9973be0

Scratch run: `2026-12-03_193202_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | spi_slave.170.CSK.1, spi_slave.170.BDL.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.173.SDL.1, spi_slave.214.CSK.1, spi_slave.216.SDL.1, spi_slave.412.SDL.1, spi_slave.413.SDL.1, spi_slave.413.CST.1, spi_slave.544.CSK.1, spi_slave.544.BDL.1, spi_slave.547.SDL.1, spi_slave.547.SIB.1, spi_slave.548.SDL.1, spi_slave.548.SIB.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1, spi_slave.761.CSK.1, spi_slave.761.SIB.1, spi_slave.761.BDL.1, spi_slave.763.SDL.1, spi_slave.764.SDL.1 | stimulus_added | reset_mid_transaction (cocotb test), ai_check_idle assertions: during, at end of, and after reset, state == S_CMD after reset released with CS low, scoreboard bus-error count (exactly one abort), existing a_outputs_idle_in_reset |
| 2 | spi_slave.344.SIB.1, spi_slave.344.SIB.2, spi_slave.355.CTD.2, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.502.SIB.2, spi_slave.624.AIM.18, spi_slave.691.DLY.1, spi_slave.691.SIB.1, spi_slave.693.CST.1, spi_slave.697.AIM.51, spi_slave.697.SIB.1, spi_slave.697.SIB.3 | stimulus_added | framing_corners (cocotb test), existing a_dead_entered_at_boundary and a_silence_forces_dead, now driven with a stall right after CS fall and with SCK stalled high, existing framing assertions, now driven after SCK pulses while CS is high, scoreboard comparison of commit versus abort for frames of 16, 17 and 18 bytes |
| 3 | spi_slave.450.AIM.24, spi_slave.576.AIM.63, spi_slave.573.CSK.1, spi_slave.573.BDL.1, spi_slave.576.SDL.1, spi_slave.576.STK.1, spi_slave.576.STK.2, spi_slave.576.VNG.1, spi_slave.576.BSL.1 | stimulus_added | miso_first_bit_and_wdata (cocotb test), assert window MISO == register MSB, assert turnaround MISO levels == 0, assert data byte == expected, assert wdata == 0 until the first wr_en strobe |
| 4 | spi_slave.779.AIM.16 | stimulus_added | crc_remainder_top_bit (cocotb test), scoreboard SCRATCH and bus-error counter against the model, assert crc8(frame) == 0x80 before sending |

- group 1: New test reset_mid_transaction pulls rst_n in eight places: on the wr_en pulse (so wdata is non-zero), on the CS-rise clock and the integrity_ok pulse, on the CS-rise clock and the txn_abort pulse, in a read while MISO is high (sdio_out=sdio_oe=1), in S_DEAD, and mid-byte. After each reset the test checks every output at the wrapper. With CS low at release it checks a fresh CS fall puts the slave in S_CMD, and the scoreboard confirms the host's CS rise counts as exactly one abort. A reset branch that forgets a register leaves it stale, so either the idle check, the existing a_outputs_idle_in_reset, or the bus-error count fails. I expect these mutants to die: the spi_state, wr_en, wdata, sdio_out/sdio_oe, integrity_ok and txn_abort resets, and the cs_n_d reset. I do not expect the sck_d (172) and idle_counter (680/682) resets to die: the filters hold sck and cs_n at idle levels through reset, and cs_n high clears the counter on the first clock, so these look equivalent from outside. The CSK mutants that disable a whole reset branch may also be equivalent where the else branch recomputes the same reset values.

- group 2: New test framing_corners adds: 3, 5 and 7 SCK pulses with CS high followed by a normal write; a stall straight after CS fall with no SCK edge (pause_after_bits=0); SCK stalled HIGH in S_CMD, S_WRITE, S_TURN and S_READ through a hand-driven transfer; writes of 16, 17 and 18 bytes, where a wrapping 4-bit byte count looks like a short frame and aborts instead of committing; and a 20-byte read. The register model predicts every outcome and the scoreboard compares. The existing precise timeout checks fire on a late or never-arriving S_DEAD, which should kill 691.DLY.1, 693.CST.1 (if it is the CS-start path), 697.SIB.1, 697.SIB.3 and 697.AIM.51. The framing checks should kill the three cs_fall->cs_rise mutants (344.2, 431.2, 502.2). The long frames should kill 355.CTD.2. Not closable: the three cs_fall->cs_n mutants (344.1, 431.1, 502.1) differ from the original only when an SCK edge lands on the same clock as the CS fall. a_cs_moves_with_sck_low forbids that, and driving it would add an SVA failure on the real design. 477.EDG.1 and 624.AIM.18 are not identified: the description is a placeholder and I cannot see the RTL, so only the stalls and frames above may reach them. Stimulus needed: For 344.1, 431.1 and 502.1: an SCK edge on the same clock as a CS fall. This is excluded by the input contract (a_cs_moves_with_sck_low), so the designer must decide whether to relax it or accept these three as equivalent under the contract.

- group 3: The first read bit is loaded at the turnaround's last fall and reloaded at the first S_READ fall. spi_transfer samples MISO only on rising edges, after the reload, so the first load is never seen. The new helper ai_read_probe samples MISO 400 ns after the rising edge of the turnaround's last bit. By then sdio_oe is high and the first S_READ fall has not come, so MISO shows the first load. PMIC_ID (0xB5, MSB 1, bit 6 0), VERSION_ID (0x01, MSB 0), SCRATCH 0xFF read cut after 3 data bits, then VERSION_ID (a stale tx_shift would give 1), and SCRATCH 0x40 (MSB 0, bit 6 1) are probed. This should kill the 576 SDL, STK, VNG and BSL mutants and AIM.63. If the 573 mutants lose the MSB load they should die too; if another path also loads it, they stay equivalent. For 450.AIM.24 a watcher checks that wdata stays 0 after reset until the first wr_en strobe, in a write whose first byte is non-zero. No checker was written because the checker has no rdata or wdata ports. See pkg_request.md.

- group 4: New test crc_remainder_top_bit finds the byte x whose CRC-8 is 0x80, then sends writes whose CRC byte is crc8(body) ^ x. The final remainder is exactly 0x80 although the CRC is wrong. The model predicts a discard plus one bus error; a DUT that ignores the CRC register's top bit would commit SCRATCH and not count the error, so the scoreboard fails. Two data values are used, followed by a good write to show recovery. I wrote no SVA for this group. A bit-serial CRC checker on MOSI that asserts integrity_ok == (CRC == 0) for framed writes would also close it, but it needs a full copy of the 1090-line checker. The designer can ask for it.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -990,2 +990,535 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests - gap closure: groups 1, 2, 3, 4 of the spi_slave gap decisions
+#
+# What this section holds: tests written by the gap-closure agent, not by the
+#                   designer. Everything above this block is the designer's
+#                   and is unchanged. Each test below closes one gap group
+#                   found by mutation testing of spi_slave, drives it through
+#                   the top-level pins only, and ends in check_sva like the
+#                   designer's tests:
+#                     group 1 - reset_mid_transaction: rst_n pulled in the
+#                               middle of a write, a read (MISO high), the
+#                               end-of-transaction pulses and S_DEAD, with
+#                               CS_n low at release; every output checked
+#                               during and after reset
+#                     group 2 - framing_corners: SCK pulses while CS_n is high,
+#                               a stall straight after CS_n falls, SCK stalled
+#                               HIGH, and frames longer than 15 bytes
+#                     group 3 - miso_first_bit_and_wdata: MISO sampled inside
+#                               the window between the turnaround's last
+#                               falling edge and the first read reload, and
+#                               wdata held until the first write strobe
+#                     group 4 - crc_remainder_top_bit: a bad CRC whose final
+#                               remainder is 0x80
+# ==============================================================================
+
+from cocotb.triggers import Timer
+
+from host_if_constants import S_CMD, S_DEAD, CLK_PERIOD_NS, SCK_HALF_PERIOD_NS, RESET_CLKS
+
+# ADDR_VERSION_ID: register-map version, one above PMIC_ID
+ADDR_VERSION_ID = ADDR_PMIC_ID + 1
+
+
+def ai_bits(byte_list):
+
+    """
+    Purpose: The bits of byte_list, MSB first, as one flat list - the same
+             order spi_transfer shifts them.
+    """
+    return [(byte >> bit_index) & 1 for byte in byte_list for bit_index in range(7, -1, -1)]
+
+
+async def ai_open_frame(dut):
+
+    """
+    Purpose: Start a hand-driven frame: align to a falling clk edge, then CS_n
+             low. Every later step is a multiple of the clk period, so SCK,
+             MOSI and CS_n never change on a rising edge.
+    """
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 0
+
+
+async def ai_send_bits(dut, bits, half_period_ns=SCK_HALF_PERIOD_NS):
+
+    """
+    Purpose: Clock bits out in Mode 0 with CS_n already low: MOSI set while
+             SCK is low, SCK high for a half period, SCK low for a half period.
+             Ends with SCK low.
+    """
+    for send_bit in bits:
+        dut.MOSI.value = send_bit
+        await Timer(half_period_ns, units="ns")
+        dut.SCK.value = 1
+        await Timer(half_period_ns, units="ns")
+        dut.SCK.value = 0
+
+
+async def ai_send_bits_until(dut, bits, signal, half_period_ns=SCK_HALF_PERIOD_NS):
+
+    """
+    Purpose: Like ai_send_bits, but looks at signal on every falling clk edge
+             and stops at once when it reads 1. Returns True if it did (SCK may
+             be high), False if every bit went out first. Lets a test catch a
+             one-clock pulse such as wr_en, or a level such as MISO.
+    """
+    steps = half_period_ns // CLK_PERIOD_NS
+    for send_bit in bits:
+        dut.MOSI.value = send_bit
+        for _ in range(steps):
+            await Timer(CLK_PERIOD_NS, units="ns")
+            if int(signal.value) == 1:
+                return True
+        dut.SCK.value = 1
+        for _ in range(steps):
+            await Timer(CLK_PERIOD_NS, units="ns")
+            if int(signal.value) == 1:
+                return True
+        dut.SCK.value = 0
+    return False
+
+
+async def ai_wait_high(dut, signal, label, limit_clks=200):
+
+    """
+    Purpose: Wait, on falling clk edges, until signal reads 1; fail with label
+             if it never does. Returns on a falling edge.
+    """
+    for _ in range(limit_clks):
+        await FallingEdge(dut.clk)
+        if int(signal.value) == 1:
+            return
+    assert False, f"{label}: signal never went high within {limit_clks} clocks"
+
+
+def ai_check_idle(dut, when):
+
+    """
+    Purpose: Every spi_slave output, as seen at the wrapper, is at its reset
+             value and spi_slave is in S_IDLE: MISO and its two sources, the
+             write port, the read handshakes, the end-of-transaction pulses
+             and the address.
+    """
+    levels = {
+        "MISO":             int(dut.MISO.value),
+        "sdio_out":         int(dut.sdio_out.value),
+        "sdio_oe":          int(dut.sdio_oe.value),
+        "spi_wr_en":        int(dut.spi_wr_en.value),
+        "spi_wdata":        int(dut.spi_wdata.value),
+        "spi_rd_first":     int(dut.spi_rd_first.value),
+        "spi_rd_byte_done": int(dut.spi_rd_byte_done.value),
+        "spi_integrity_ok": int(dut.spi_integrity_ok.value),
+        "spi_abort":        int(dut.spi_abort.value),
+        "spi_addr":         int(dut.spi_addr.value),
+    }
+    for name, level in levels.items():
+        assert level == 0, f"{when}: {name} = {level:#x}, expected 0"
+    state = int(dut.u_spi_slave.spi_state.value)
+    assert state == S_IDLE, f"{when}: spi_state = {state}, expected {S_IDLE}"
+
+
+async def ai_reset_cycle(dut, label):
+
+    """
+    Purpose: Pull rst_n low NOW (the caller is on a falling clk edge), with SCK
+             forced low so the bus is legal at release, check every output
+             straight after the fall, at the end of reset and on the first
+             clocks after release. CS_n is left as the caller had it.
+    """
+    dut.rst_n.value = 0
+    dut.SCK.value = 0
+    await Timer(1, units="ns")
+    ai_check_idle(dut, f"{label}: just after rst_n fell")
+
+    await ClockCycles(dut.clk, RESET_CLKS)
+    ai_check_idle(dut, f"{label}: end of reset")
+
+    await FallingEdge(dut.clk)
+    dut.rst_n.value = 1
+    await ClockCycles(dut.clk, 3)
+    ai_check_idle(dut, f"{label}: first clocks after release")
+
+
+async def ai_cs_low_aftermath(dut, label):
+
+    """
+    Purpose: After a reset released with CS_n still low: spi_slave must see a
+             fresh CS fall and enter S_CMD, and the host's CS_n rise must then
+             count as exactly one aborted (truncated) command. The register
+             model, fresh like the reset DUT, is compared with the scoreboard.
+    """
+    await ClockCycles(dut.clk, 40)
+    state = int(dut.u_spi_slave.spi_state.value)
+    assert state == S_CMD, f"{label}: spi_state = {state} with CS_n low after reset, expected {S_CMD}"
+
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, 40)
+
+    model = RegfileModel()
+    model.apply_frame(build_write_frame(ADDR_SCRATCH, [0x5A]), bits_sent=0)
+    await scoreboard_check(dut, model)
+
+
+async def ai_after_reset_cs_high(dut, label):
+
+    """
+    Purpose: After a reset released with CS_n high: nothing may have been
+             counted or committed, so a fresh model must match the DUT.
+    """
+    await ClockCycles(dut.clk, 40)
+    ai_check_idle(dut, f"{label}: settled after release")
+    await scoreboard_check(dut, RegfileModel())
+
+
+@cocotb.test()
+async def reset_mid_transaction(dut):
+
+    """
+    Purpose: Closes gap group 1. Until now reset was applied only at time zero
+             with the bus idle, so a reset branch that forgets a register was
+             never seen. Here rst_n is pulled in the middle of eight different
+             situations, each placed to catch a stale register:
+               - on the wr_en pulse of a write (wr_en, wdata); CS_n left low
+               - at the clock CS_n's rise reaches spi_slave, just before
+                 integrity_ok, and again on the integrity_ok pulse
+               - the same two points for txn_abort after a cut command
+               - in a read at a moment MISO is high (sdio_out and sdio_oe
+                 both 1); CS_n left low
+               - in S_DEAD after an SCK stall; CS_n left low
+               - mid-byte in a write; CS_n left low
+             Each time every output is checked during reset and after release
+             (a_outputs_idle_in_reset also watches during reset). With CS_n
+             low at release spi_slave must see a fresh CS fall (S_CMD) and the
+             later CS rise must abort exactly once; a stale edge-detect
+             register would fake a CS rise and a second abort, which the
+             scoreboard sees in the bus-error counter.
+    """
+    failures_before = await start_test(dut)
+
+    good_frame = build_write_frame(ADDR_SCRATCH, [0x5A, 0xA5])      # [cmd][5A][A5][crc]
+
+    # ---- 1. reset on the first wr_en pulse of a write ----
+    await ai_open_frame(dut)
+    seen = await ai_send_bits_until(dut, ai_bits(good_frame), dut.spi_wr_en)
+    assert seen, "write: no wr_en pulse while the frame was clocked in"
+    wdata_at_strobe = int(dut.spi_wdata.value)
+    assert wdata_at_strobe == 0x5A, f"write: wdata = {wdata_at_strobe:#04x} on the first strobe, expected 0x5a"
+    await ai_reset_cycle(dut, "reset on wr_en")
+    await ai_cs_low_aftermath(dut, "reset on wr_en")
+
+    # ---- 2. and 3. reset around integrity_ok ----
+    for point, signal_name in [("CS rise clock", "cs_n_filt"), ("integrity_ok pulse", "spi_integrity_ok")]:
+        await ai_open_frame(dut)
+        await ai_send_bits(dut, ai_bits(build_write_frame(ADDR_SCRATCH, [0x5A])))
+        await Timer(SCK_HALF_PERIOD_NS, units="ns")
+        dut.CS_n.value = 1
+        await ai_wait_high(dut, getattr(dut, signal_name), f"write, {point}")
+        await ai_reset_cycle(dut, f"reset at integrity: {point}")
+        await ai_after_reset_cs_high(dut, f"reset at integrity: {point}")
+
+    # ---- 4. and 5. reset around txn_abort (a command cut after 5 bits) ----
+    for point, signal_name in [("CS rise clock", "cs_n_filt"), ("txn_abort pulse", "spi_abort")]:
+        await ai_open_frame(dut)
+        await ai_send_bits(dut, ai_bits(good_frame)[:5])
+        await Timer(SCK_HALF_PERIOD_NS, units="ns")
+        dut.CS_n.value = 1
+        await ai_wait_high(dut, getattr(dut, signal_name), f"cut command, {point}")
+        await ai_reset_cycle(dut, f"reset at abort: {point}")
+        await ai_after_reset_cs_high(dut, f"reset at abort: {point}")
+
+    # ---- 6. reset in a read while MISO is high ----
+    # PMIC_ID is 0xB5, so its first data bit is 1: sdio_out and sdio_oe are
+    # both high once the first data bit is launched.
+    await ai_open_frame(dut)
+    seen = await ai_send_bits_until(dut, ai_bits([READ_FLAG | ADDR_PMIC_ID, 0x00, 0x00]), dut.MISO)
+    assert seen, "read: MISO never went high while PMIC_ID was clocked out"
+    assert int(dut.sdio_oe.value) == 1 and int(dut.sdio_out.value) == 1, "read: MISO high but sdio_oe/sdio_out are not both 1"
+    await ai_reset_cycle(dut, "reset in a read, MISO high")
+    await ai_cs_low_aftermath(dut, "reset in a read, MISO high")
+
+    # ---- 7. reset in S_DEAD (SCK stalled past the timeout) ----
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, ai_bits(good_frame)[:3])
+    await Timer(SCK_PAUSE_NS, units="ns")
+    dead_state = int(dut.u_spi_slave.spi_state.value)
+    assert dead_state == S_DEAD, f"stall: spi_state = {dead_state} after the SCK timeout, expected {S_DEAD}"
+    await ai_reset_cycle(dut, "reset in S_DEAD")
+    await ai_cs_low_aftermath(dut, "reset in S_DEAD")
+
+    # ---- 8. reset in the middle of a write byte ----
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, ai_bits(good_frame)[:13])
+    await ai_reset_cycle(dut, "reset mid-byte in a write")
+    await ai_cs_low_aftermath(dut, "reset mid-byte in a write")
+
+    await check_sva(dut, failures_before)
+
+
+async def ai_sck_pulses_cs_high(dut, count):
+
+    """
+    Purpose: count full SCK pulses while CS_n is high, MOSI held high so a
+             stray shift register would fill with ones, then MOSI back low.
+             SCK ends low. CS_n is not touched.
+    """
+    await FallingEdge(dut.clk)
+    dut.MOSI.value = 1
+    for _ in range(count):
+        await Timer(SCK_HALF_PERIOD_NS, units="ns")
+        dut.SCK.value = 1
+        await Timer(SCK_HALF_PERIOD_NS, units="ns")
+        dut.SCK.value = 0
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.MOSI.value = 0
+
+
+async def ai_transfer_high_stall(dut, frame, stall_bit):
+
+    """
+    Purpose: Send frame like spi_transfer, but stretch the HIGH phase of bit
+             number stall_bit to SCK_PAUSE_NS - SCK stalled high, the case
+             spi_transfer's low stalls never reach - then carry on to the end
+             and raise CS_n.
+    """
+    await ai_open_frame(dut)
+    for bit_number, send_bit in enumerate(ai_bits(frame)):
+        dut.MOSI.value = send_bit
+        await Timer(SCK_HALF_PERIOD_NS, units="ns")
+        dut.SCK.value = 1
+        if bit_number == stall_bit:
+            await Timer(SCK_PAUSE_NS, units="ns")
+        await Timer(SCK_HALF_PERIOD_NS, units="ns")
+        dut.SCK.value = 0
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.CS_n.value = 1
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+
+
+@cocotb.test()
+async def framing_corners(dut):
+
+    """
+    Purpose: Closes gap group 2, the framing corners the suite never drove:
+               - SCK pulses while CS_n is high (3, 5 and 7, so every bit
+                 position is hit), then a long quiet CS-high wait, then a
+                 normal write that must frame from bit 0. A bit or byte count
+                 not cleared at CS fall misframes it.
+               - an SCK stall straight after CS_n falls, with no SCK edge yet:
+                 the timeout is measured from CS fall and a_dead_entered_at_
+                 boundary checks it to the clock.
+               - SCK stalled HIGH in S_CMD, S_WRITE, S_TURN and S_READ: the
+                 idle timeout is re-armed by SCK EDGES, not by SCK being high,
+                 so each stall must still end in S_DEAD (a_silence_forces_dead).
+               - frames longer than 15 bytes: a write of 16, 17 and 18 bytes
+                 in total, whose byte count must saturate rather than wrap to
+                 a value that looks like a short frame (and abort), and a read
+                 of 20 bytes.
+             The register model decides every outcome; the scoreboard checks
+             them. An SCK edge on the same clock as a CS edge is not driven:
+             a_cs_moves_with_sck_low makes it an input-contract violation.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    good_write = build_write_frame(ADDR_SCRATCH, [0x3C])        # 24 bits
+    read_frame = [READ_FLAG | ADDR_STATUS, 0x00, 0x00, 0x00]    # 32 bits
+
+    # ---- SCK activity while CS_n is high ----
+    for pulses in (3, 5, 7):
+        dut._log.info(f"framing corner: {pulses} SCK pulses with CS_n high")
+        await ai_sck_pulses_cs_high(dut, pulses)
+        await ClockCycles(dut.clk, 2 * SCK_PAUSE_NS // CLK_PERIOD_NS)
+        await spi_write(dut, ADDR_SCRATCH, [0x3C + pulses])
+        model.apply_write(ADDR_SCRATCH, [0x3C + pulses])
+        await scoreboard_check(dut, model)
+
+    # ---- a stall straight after CS_n falls ----
+    dut._log.info("framing corner: stall right after CS_n falls")
+    await spi_transfer(dut, good_write, pause_after_bits=0, pause_ns=SCK_PAUSE_NS)
+    model.apply_frame(good_write, dead_after_bits=0)
+    await scoreboard_check(dut, model)
+
+    # ---- SCK stalled high ----
+    # (description, frame, the bit whose high phase is stretched)
+    high_stalls = [
+        ("SCK stalled high in S_CMD",   good_write, 3),
+        ("SCK stalled high in S_WRITE", good_write, 12),
+        ("SCK stalled high in S_TURN",  read_frame, 12),
+        ("SCK stalled high in S_READ",  read_frame, 20),
+    ]
+    for description, frame, stall_bit in high_stalls:
+        dut._log.info(f"framing corner: {description}")
+        await ai_transfer_high_stall(dut, frame, stall_bit)
+        model.apply_frame(frame, dead_after_bits=stall_bit)
+        await scoreboard_check(dut, model)
+
+    # ---- frames longer than 15 bytes ----
+    # data length 14, 15, 16 -> 16, 17, 18 bytes with command and CRC; the
+    # bytes after SCRATCH land on addresses the model knows to ignore or keep
+    for data_length in (14, 15, 16):
+        dut._log.info(f"framing corner: write of {data_length + 2} bytes")
+        long_data = [0x60 + data_length] + [0x00] * (data_length - 1)
+        await spi_write(dut, ADDR_SCRATCH, long_data)
+        model.apply_write(ADDR_SCRATCH, long_data)
+        await scoreboard_check(dut, model)
+
+    dut._log.info("framing corner: read of 20 bytes")
+    long_expected = model.predict_reads(ADDR_PMIC_ID, 20)
+    long_read = await spi_read(dut, ADDR_PMIC_ID, 20)
+    assert long_read == long_expected, \
+        f"20-byte read: DUT {[hex(b) for b in long_read]}, model {[hex(b) for b in long_expected]}"
+
+    await check_sva(dut, failures_before)
+
+
+async def ai_read_probe(dut, address, data_bits=8, half_period_ns=SCK_HALF_PERIOD_NS):
+
+    """
+    Purpose: A read driven bit by bit, sampling MISO twice as often as
+             spi_transfer. Besides the usual sample on each rising edge, it
+             samples MISO 4/5 of a half period AFTER the rising edge of the
+             turnaround byte's last bit. By then spi_slave has entered S_READ
+             and sdio_oe is high, but the first falling edge of S_READ has not
+             yet come, so MISO still carries the MSB loaded at the turnaround's
+             last fall. data_bits sets how many data bits are clocked (a read
+             cut short leaves tx_shift part-shifted). Returns
+             (window, turnaround_levels, data_byte): MISO in that window, MISO
+             at the same point of the other turnaround bits, and the data
+             sampled on rising edges.
+    """
+    bits = ai_bits([READ_FLAG | address, 0x00]) + [0] * data_bits
+    window_delay = half_period_ns * 4 // 5
+
+    await ai_open_frame(dut)
+
+    window = None
+    turnaround_levels = []
+    data_byte = 0
+    for bit_number, send_bit in enumerate(bits):
+        dut.MOSI.value = send_bit
+        await Timer(half_period_ns, units="ns")
+        dut.SCK.value = 1
+        if bit_number >= 16:
+            data_byte = (data_byte << 1) | int(dut.MISO.value)
+        if 8 <= bit_number <= 15:
+            await Timer(window_delay, units="ns")
+            if bit_number == 15:
+                window = int(dut.MISO.value)
+            else:
+                turnaround_levels.append(int(dut.MISO.value))
+            await Timer(half_period_ns - window_delay, units="ns")
+        else:
+            await Timer(half_period_ns, units="ns")
+        dut.SCK.value = 0
+
+    await Timer(half_period_ns, units="ns")
+    dut.CS_n.value = 1
+    await Timer(half_period_ns, units="ns")
+
+    return window, turnaround_levels, data_byte
+
+
+@cocotb.test()
+async def miso_first_bit_and_wdata(dut):
+
+    """
+    Purpose: Closes gap group 3. The first read data bit is loaded onto MISO at
+             the last falling edge of the turnaround byte and reloaded at the
+             first falling edge of S_READ, so no ordinary read ever shows the
+             first load: spi_transfer samples MISO only on rising edges, after
+             the reload. ai_read_probe samples inside the window between the
+             two. Reads where the first bit differs from the old MISO level,
+             from the old tx_shift (after a cut read of 0xFF) and from bit 6
+             of the register (0xB5 has 1,0; SCRATCH 0x40 has 0,1) are probed;
+             every turnaround bit must read 0.
+
+             The second half checks wdata outside wr_en: after reset wdata
+             holds 0 and a write must not move it before its first strobe.
+    """
+    failures_before = await start_test(dut)
+
+    # ---- wdata holds its reset value until the first strobe ----
+    wdata_moved = []          # wdata values seen non-zero before the first strobe
+    strobes_seen = [0]        # a one-item list, so the watcher below can update it
+
+    async def watch_wdata():
+        while True:
+            await FallingEdge(dut.clk)
+            if int(dut.spi_wr_en.value) == 1:
+                strobes_seen[0] = strobes_seen[0] + 1
+            if strobes_seen[0] == 0 and int(dut.spi_wdata.value) != 0:
+                wdata_moved.append(int(dut.spi_wdata.value))
+
+    cocotb.start_soon(watch_wdata())
+    await spi_write(dut, ADDR_SCRATCH, [0x5A, 0xA5])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert strobes_seen[0] > 0, "write: no wr_en strobe seen"
+    assert not wdata_moved, f"wdata moved to {[hex(v) for v in wdata_moved]} before the first wr_en strobe"
+
+    # ---- MISO in the first-bit window ----
+    # (description, address, bits to clock after the turnaround, expected register value)
+    async def probe(description, address, data_bits, expected_value):
+        window, turnaround_levels, data_byte = await ai_read_probe(dut, address, data_bits)
+        dut._log.info(f"MISO window probe: {description}: window={window} data={data_byte:#04x}")
+        assert turnaround_levels == [0] * 7, f"{description}: MISO in the turnaround byte read {turnaround_levels}, expected all 0"
+        assert window == (expected_value >> 7) & 1, \
+            f"{description}: MISO in the first-bit window = {window}, expected {(expected_value >> 7) & 1}"
+        if data_bits == 8:
+            assert data_byte == expected_value, f"{description}: data read {data_byte:#04x}, expected {expected_value:#04x}"
+        await ClockCycles(dut.clk, IDLE_CLKS // 2)
+
+    await probe("PMIC_ID (first bit 1, bit 6 0) after reset", ADDR_PMIC_ID,     8, PMIC_ID)
+    await probe("VERSION_ID (first bit 0)",                    ADDR_VERSION_ID, 8, VERSION_ID)
+
+    await spi_write(dut, ADDR_SCRATCH, [0xFF])
+    await probe("SCRATCH 0xFF, cut after 3 data bits",         ADDR_SCRATCH,    3, 0xFF)
+    await probe("VERSION_ID after a cut read of 0xFF",         ADDR_VERSION_ID, 8, VERSION_ID)
+
+    await spi_write(dut, ADDR_SCRATCH, [0x40])
+    await probe("SCRATCH 0x40 (bit 7 0, bit 6 1)",             ADDR_SCRATCH,    8, 0x40)
+    await probe("PMIC_ID again",                               ADDR_PMIC_ID,    8, PMIC_ID)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def crc_remainder_top_bit(dut):
+
+    """
+    Purpose: Closes gap group 4. spi_slave accepts a write when the CRC register
+             is zero after the CRC byte. A check that ignores the register's top
+             bit would also accept a frame whose final remainder is 0x80, and
+             no earlier frame ended there. The CRC byte is chosen so the
+             remainder is exactly 0x80: since the remainder after one more byte
+             c is crc8([crc_so_far ^ c]), c = crc_so_far ^ x where crc8([x]) is
+             0x80. Such a write must be discarded and counted as one bus error;
+             the scoreboard compares SCRATCH and the bus-error counter with the
+             model, which applies the CRC rule to the frame as sent.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # top_bit_xor: the byte x whose own CRC-8 is 0x80
+    top_bit_xor = next(value for value in range(256) if crc8([value]) == 0x80)
+
+    for scratch_value in (0x3C, 0xC3):
+        body = [ADDR_SCRATCH, scratch_value]
+        frame = body + [crc8(body) ^ top_bit_xor]
+        assert crc8(frame) == 0x80, f"frame {[hex(b) for b in frame]} does not end at remainder 0x80"
+
+        await spi_transfer(dut, frame)
+        model.apply_frame(frame)
+        await scoreboard_check(dut, model)
+
+    # a good write after them, so the slave is shown to recover
+    await spi_write(dut, ADDR_SCRATCH, [0x7E])
+    model.apply_write(ADDR_SCRATCH, [0x7E])
+    await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

out/pkg_request.md: add `rdata` and `wdata` ports to spi_slave_sva. The existing `.*` bind connects them, so no bind line changes. They would allow a checker for the MISO first-bit window (576 mutants) and for wdata held outside wr_en (450.AIM.24). Not needed for the tests written here.

Agent's note: Nothing was run, and I could not see the RTL, so every timing assumption is untested and any wrong one will fail a test. I wrote no out/sva file; all four groups are closed by stimulus in out/tb_additions/test_host_if.py. That file is the original with four tests appended under the AI-written header. Those tests are reset_mid_transaction, framing_corners, miso_first_bit_and_wdata and crc_remainder_top_bit. No existing line was changed, and the file adds no import above the header. These are the assumptions most likely to fail:
- The first strobe carries the first data byte (wdata 0x5A) when the third byte completes.
- cs_n_filt, spi_integrity_ok, spi_abort, sdio_out and sdio_oe are visible from the wrapper.
- After a reset released with CS low, the slave is in S_CMD about 43 clocks later.
- MISO is sampled 400 ns after the last turnaround rise. That lands in S_READ before the first read fall: the 1 MHz SCK gives a 500 ns half period and the input path adds about 12 clocks (240 ns).
- RegfileModel.apply_frame with bits_sent=0 or dead_after_bits=n predicts what the DUT does for the cut frames I drive.
- Long writes land on addresses the model already handles.
Not closed:
- 344.1, 431.1 and 502.1 are blocked by the a_cs_moves_with_sck_low input contract.
- 172 (sck_d), 680 and 682 (idle_counter) look equivalent from outside.
- 477.EDG.1 and 624.AIM.18 are not identified.
- 693.CST.1 is only reached if it is the CS-start path.
If the RTL looks wrong, I cannot tell from here.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 18 turns, 755892 in / 105940 out, $1.826

Testbench on the real RTL with the new checkers: survived, 71 SVA covers hit.
