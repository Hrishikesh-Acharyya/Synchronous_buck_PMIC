# Gap closure for `reg_file` - 2026-12-07 - commit e81b52b

Scratch run: `2026-12-07_112906_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.947.AIM.338, reg_file.948.AIM.285, reg_file.948.AIM.286, reg_file.948.AIM.252, reg_file.951.AIM.107, reg_file.951.AIM.110, reg_file.951.AIM.120, reg_file.951.AIM.140, reg_file.951.AIM.17, reg_file.951.AIM.196 | checker_and_stimulus | a_scratch_commits_latest, a_scratch_keeps_control_pending, a_unlock_survives_other_writes, a_disable_key_arms, a_disable_key_rises_only_on_key |

- group 1: Checker side unchanged from the previous attempt. Stimulus fix: in disable_key_write_keeps_write_key_and_timer, ClockCycles(dut.clk, 6) returned on a rising clk edge, so the next SCK/MOSI change landed on a rising edge. That broke the synchroniser latency check (a_two_clock_latency) on the real RTL. I added `await FallingEdge(dut.clk)` after it, so every later SCK step is aligned to a falling edge again. I did not run the simulation.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -2129,4 +2129,197 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (key arming and SCRATCH / CONTROL sequencing inside one transaction)
+
+// ADDR_SCRATCH: the read/write byte with no side effect, copied from reg_file's map
+localparam logic [6:0] ADDR_SCRATCH = 7'h03;
+
+// chk_scr_seen / chk_scr_val: a SCRATCH write strobe has been taken in this
+//                             transaction, and the value of the latest one
+logic       chk_scr_seen;
+logic [7:0] chk_scr_val;
+
+always_ff @(posedge clk) begin
+
+  /*
+  Purpose:
+  ---
+  Remember the value of the latest SCRATCH write strobe of the transaction
+  under way. Cleared by reset and by the end pulses, so it is the value the
+  commit must take.
+  */
+
+  if (!rst_n || integrity_OK || txn_abort) begin
+
+    chk_scr_seen <= 1'b0;
+    chk_scr_val  <= 8'h00;
+
+  end else if (wr_en && (addr == ADDR_SCRATCH)) begin
+
+    chk_scr_seen <= 1'b1;
+    chk_scr_val  <= wdata;
+
+  end
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1p (gap group 1, the host disable
+         key is taken whenever it is written):
+         A write strobe of DISABLE_KEY_ID to 0x40, with no end pulse and the arm
+         timer short of saturation, leaves disable_armed set on the next clock -
+         whatever else the transaction already holds. The covers need the key
+         written while the host veto is held (spi_enable low) and while a CONTROL
+         change is already pending in the same transaction; a key that is refused
+         in either state is missed only there. (A wrong key value arming, or the
+         key being matched on a nibble, is already seen by
+         a_disable_key_rises_only_on_key once such a value is driven.)
+*/
+
+property p_disable_key_arms;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
+                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
+        |=> dut_disable_armed;
+
+endproperty
+
+a_disable_key_arms: assert property (p_disable_key_arms)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_disable_key_arms: the disable key was written and disable_armed is %0b (spi_enable=%0b en_pending=%0b)",
+      dut_disable_armed, $past(spi_enable), $past(dut_en_pending)));
+
+  end
+
+c_disable_key_written:         cover property (@(posedge clk) disable iff (!rst_n)
+                                 wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
+                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+c_disable_key_under_veto:      cover property (@(posedge clk) disable iff (!rst_n)
+                                 wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
+                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer) && !spi_enable);
+c_disable_key_with_en_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                                 wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
+                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer) && dut_en_pending);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1q (gap group 1, an armed write
+         key survives unrelated writes):
+         With the threshold write key armed, a write strobe to the host disable
+         key (0x40) or to SCRATCH (0x03), with no end pulse and the arm timer
+         short of saturation, leaves unlock_armed set on the next clock. Only a
+         write to 0x4F, an end pulse or the timer may take it. The covers need
+         each of the two writes with the key armed, which a burst reaches by
+         letting the 7-bit address wrap past 0x7F.
+*/
+
+property p_unlock_survives_other_writes;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && dut_unlock_armed && wr_en
+                  && ((addr == ADDR_DISABLE_KEY) || (addr == ADDR_SCRATCH))
+                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
+        |=> dut_unlock_armed;
+
+endproperty
+
+a_unlock_survives_other_writes: assert property (p_unlock_survives_other_writes)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_unlock_survives_other_writes: unlock_armed dropped by a write to %0h", $past(addr)));
+
+  end
+
+c_unlock_kept_disable_key_write: cover property (@(posedge clk) disable iff (!rst_n)
+                                   dut_unlock_armed && wr_en && (addr == ADDR_DISABLE_KEY)
+                                   && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+c_unlock_kept_scratch_write:     cover property (@(posedge clk) disable iff (!rst_n)
+                                   dut_unlock_armed && wr_en && (addr == ADDR_SCRATCH)
+                                   && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1r (gap group 1, a SCRATCH write
+         leaves a pending CONTROL change alone):
+         With a CONTROL change pending, a write strobe to SCRATCH with no end
+         pulse leaves the change pending, with the same value (enable or
+         disable), on the next clock. The covers need one of each value. (A
+         SCRATCH write cannot meet an armed host disable key: CONTROL always
+         lies between the key and any later address of the burst.)
+*/
+
+property p_scratch_keeps_control_pending;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_SCRATCH) && dut_en_pending
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_en_pending && (dut_en_pending_val == $past(dut_en_pending_val)));
+
+endproperty
+
+a_scratch_keeps_control_pending: assert property (p_scratch_keeps_control_pending)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_scratch_keeps_control_pending: after a SCRATCH write en_pending=%0b/%0b, was %0b",
+      dut_en_pending, dut_en_pending_val, $past(dut_en_pending_val)));
+
+  end
+
+c_scratch_with_enable_pending:  cover property (@(posedge clk) disable iff (!rst_n)
+                                  wr_en && (addr == ADDR_SCRATCH) && dut_en_pending && dut_en_pending_val
+                                  && !integrity_OK && !txn_abort);
+c_scratch_with_disable_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                                  wr_en && (addr == ADDR_SCRATCH) && dut_en_pending && !dut_en_pending_val
+                                  && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1s (gap group 1, several SCRATCH
+         writes in one transaction):
+         At a commit, SCRATCH takes the value of the LATEST SCRATCH write strobe
+         of the transaction, not the first. (A SCRATCH strobe on the very clock
+         of the commit is left out: whether it lands is the end-of-transaction
+         corner the stall tests drive.) The cover needs a second SCRATCH write
+         of a different value in a transaction.
+*/
+
+property p_scratch_commits_latest;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK && chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH)))
+        |=> (dut_scratch_r == $past(chk_scr_val));
+
+endproperty
+
+a_scratch_commits_latest: assert property (p_scratch_commits_latest)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_scratch_commits_latest: SCRATCH committed %0h, the latest write was %0h",
+      dut_scratch_r, $past(chk_scr_val)));
+
+  end
+
+c_scratch_rewritten: cover property (@(posedge clk) disable iff (!rst_n)
+                       wr_en && (addr == ADDR_SCRATCH) && chk_scr_seen && (wdata != chk_scr_val)
+                       && !integrity_OK && !txn_abort);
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
@@ -4054,2 +4054,220 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (key arming and the
+# order of SCRATCH / CONTROL writes inside one transaction). A burst runs upward
+# from its start address, so a write that must come AFTER a higher address is
+# reached by letting the 7-bit address wrap. Every burst below is built that
+# way, sent at 1 MHz (8 us a byte, so the 1.3 ms key timer never runs out
+# inside one), and told to the model. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+async def ai_sequence_row(dut, model, description, address, data):
+
+    """
+    Purpose: One row: send the write, tell the model, then compare every
+             register with the scoreboard.
+    """
+    dut._log.info(f"sequencing row: {description}")
+    await spi_write(dut, address, data)
+    model.apply_write(address, data)
+    await scoreboard_check(dut, model)
+
+
+@cocotb.test()
+async def scratch_control_sequencing(dut):
+
+    """
+    Purpose: Closes gap group 1 (several SCRATCH writes, and a SCRATCH write
+             between other writes of one transaction). Four bursts:
+               - SCRATCH written at 0x03 and again after a full wrap of the
+                 address (0x11, then 0x22): the LATER value must be committed
+               - under the host veto, CONTROL = enable at 0x41 and SCRATCH at
+                 0x03 further on: the pending enable must survive the SCRATCH
+                 write, so spi_enable comes back high
+               - converter enabled, the disable key and CONTROL = disable at
+                 0x40/0x41 and SCRATCH at 0x03: the pending disable survives
+               - the write key at 0x4F, a changed threshold bank, and SCRATCH
+                 at 0x03: the write key survives the SCRATCH write, so the
+                 bank is accepted
+             The scoreboard compares every register with the model after each
+             burst. a_scratch_commits_latest, a_scratch_keeps_control_pending
+             and a_unlock_survives_other_writes see the same faults at the
+             clock of the SCRATCH write.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    # SCRATCH twice: data[k] goes to address (0x03 + k) & 0x7F, k = 128 wraps to 0x03
+    twice = [0x00] * 129
+    twice[0]   = 0x11
+    twice[128] = 0x22
+    await ai_sequence_row(dut, model, "SCRATCH twice, the latter wins", ADDR_SCRATCH, twice)
+
+    # the host veto: a keyed disable
+    await ai_sequence_row(dut, model, "keyed disable: veto held", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+
+    # CONTROL = enable at 0x41 first, SCRATCH at 0x03 after the wrap
+    enable_then_scratch = ai_span_frame(ADDR_CONTROL, ADDR_SCRATCH, {ADDR_CONTROL: 0x01, ADDR_SCRATCH: 0x5A})
+    await ai_sequence_row(dut, model, "pending enable, then SCRATCH", ADDR_CONTROL, enable_then_scratch)
+
+    # the converter is enabled again: keyed disable at 0x40/0x41, SCRATCH at 0x03
+    disable_then_scratch = ai_span_frame(ADDR_DISABLE_KEY, ADDR_SCRATCH,
+                                         {ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00, ADDR_SCRATCH: 0xA5})
+    await ai_sequence_row(dut, model, "pending keyed disable, then SCRATCH", ADDR_DISABLE_KEY, disable_then_scratch)
+
+    # write key, a changed bank, then SCRATCH after the wrap
+    bank = ai_bank_bytes(model, trip_run=9, trip_ss=20, max_on_limit=60,
+                         hiccup_base=model.thresholds["hiccup_base"] + 1)
+    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_SCRATCH: 0x77}
+    for index, byte in enumerate(bank):
+        values[ADDR_TRIP_RUN + index] = byte
+    key_then_scratch = ai_span_frame(ADDR_WRITE_KEY, ADDR_SCRATCH, values)
+    await ai_sequence_row(dut, model, "write key and bank, then SCRATCH", ADDR_WRITE_KEY, key_then_scratch)
+    assert model.thresholds["trip_run"] == 9, "the model did not accept the bank, the situation was not built"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def keyed_disable_after_pending_control(dut):
+
+    """
+    Purpose: Closes gap group 1 (the host disable key is taken whatever the
+             transaction already holds). One burst from CONTROL at 0x41: CONTROL
+             = enable first, then, after a full wrap of the address, the disable
+             key at 0x40 and CONTROL = disable at 0x41 again. The later keyed
+             disable must win, so the converter ends disabled:
+               - once with the converter enabled and a CONTROL change already
+                 pending when the key arrives
+               - once more with the host veto already held: a key that is only
+                 taken while the converter is enabled leaves the pending enable
+                 in force and spi_enable comes back high
+             Then a plain keyed disable under the veto, and an enable. The
+             scoreboard compares every register after each row.
+             a_disable_key_arms sees the key refused at the clock after it.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # data[k] goes to address (0x41 + k) & 0x7F: k = 127 is 0x40, k = 128 is 0x41
+    enable_key_disable = [0x00] * 129
+    enable_key_disable[0]   = 0x01
+    enable_key_disable[127] = DISABLE_KEY
+    enable_key_disable[128] = 0x00
+
+    await ai_sequence_row(dut, model, "pending enable, key, disable (converter enabled)",
+                          ADDR_CONTROL, enable_key_disable)
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the converter is not disabled, the situation was not reached"
+
+    await ai_sequence_row(dut, model, "pending enable, key, disable (veto held)",
+                          ADDR_CONTROL, enable_key_disable)
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the veto was lifted by a pending enable that the later disable should have replaced"
+
+    await ai_sequence_row(dut, model, "keyed disable under the veto", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def disable_key_value_nibbles(dut):
+
+    """
+    Purpose: Closes gap group 1 (the disable key matched on its whole value).
+             Eight wrong values - every one a near miss of 0xD1 - are written
+             to 0x40 each followed by CONTROL = disable: the lower nibble wrong
+             with the upper right (0xD0, 0xD5, 0xDF), the upper wrong with the
+             lower right (0xC1, 0xF1, 0x01), and each nibble wrong (0x00,
+             0xFF). The key must not arm, so the disable is ignored and the
+             converter stays enabled. The scoreboard compares every register
+             after each row; a_disable_key_rises_only_on_key sees the arming.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    for wrong_key in [0xD0, 0xD5, 0xDF, 0xC1, 0xF1, 0x01, 0x00, 0xFF]:
+        assert wrong_key != DISABLE_KEY, "a wrong key must differ from the real one"
+        await ai_sequence_row(dut, model, f"wrong disable key {wrong_key:#04x}",
+                              ADDR_DISABLE_KEY, [wrong_key, 0x00])
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == 1, f"the disable key {wrong_key:#04x} was taken: the converter is disabled"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def disable_key_write_keeps_write_key_and_timer(dut):
+
+    """
+    Purpose: Closes gap group 1 (a write of the host disable key leaves the
+             write key and the shared arm timer alone). One burst from the
+             write key at 0x4F: a changed threshold bank, zeros, then after the
+             wrap the disable key at 0x40 (byte 113) and CONTROL = enable at
+             0x41 (byte 114). The burst is driven bit by bit. After the byte
+             that follows the disable key (the one that releases it to
+             reg_file) the test reads, through the hierarchy and never
+             writing, that
+               - the write key is still armed and the host disable key is armed
+               - the arm timer is higher than it was before the key was
+                 written, not restarted
+             The burst then ends with a good CRC and the scoreboard checks that
+             the bank was accepted (a write key dropped by the disable key
+             refuses it). a_unlock_survives_other_writes sees the key drop.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    bank = ai_bank_bytes(model, trip_run=9, trip_ss=20, max_on_limit=60,
+                         hiccup_base=model.thresholds["hiccup_base"] + 1)
+    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x01}
+    for index, byte in enumerate(bank):
+        values[ADDR_TRIP_RUN + index] = byte
+    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41
+    data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL, values)
+    assert len(data) == 115, f"the burst is {len(data)} bytes, expected 115"
+
+    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))
+    # head: the command and data bytes 0-113 (the disable key is byte 113)
+    head_bits = 8 * (1 + 114)
+
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, frame[:head_bits])
+
+    unlock_before = int(dut.u_reg_file.unlock_armed.value)
+    timer_before  = int(dut.u_reg_file.arm_timer.value)
+    assert unlock_before == 1, "the write key is not armed before the disable key, the situation was not reached"
+
+    # byte 114 completes: the disable key (byte 113) is strobed to reg_file
+    await ai_send_bits(dut, frame[head_bits:head_bits + 8])
+    await ClockCycles(dut.clk, 6)
+    # back onto a falling clk edge: SCK and MOSI must never change on a rising edge
+    await FallingEdge(dut.clk)
+
+    disable_after =int(dut.u_reg_file.disable_armed.value)
+    unlock_after  = int(dut.u_reg_file.unlock_armed.value)
+    timer_after   = int(dut.u_reg_file.arm_timer.value)
+    assert disable_after == 1, "the disable key was not taken by this clock, the situation was not reached"
+    assert unlock_after == 1, "the write key was dropped by the write of the disable key"
+    assert timer_after > timer_before, \
+        f"the arm timer was restarted by the disable key: {timer_before} before, {timer_after} after"
+
+    await ai_send_bits(dut, frame[head_bits + 8:])
+    # CS_n may rise only after SCK has been low for a half-period
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, IDLE_CLKS)
+
+    reason = model.apply_write(ADDR_WRITE_KEY, data)
+    assert reason == "accepted", f"the model decided {reason}, the burst expects accepted"
+    await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
```

Agent's note: Only the one-line stimulus fix above was changed. The gate must be re-run to confirm a_two_clock_latency no longer fires and that the new tests pass on the real RTL.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 24 turns, 1403223 in / 48332 out, $1.186; attempt 2: 9 turns, 118624 in / 2431 out, $0.117

Testbench on the real RTL with the new checkers: survived, 152 SVA covers hit.
