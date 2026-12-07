# Gap closure for `reg_file` - 2026-12-07 - commit 30c4a7b

Scratch run: `2026-12-07_123319_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.960.SIB.1, reg_file.964.AIM.126, reg_file.964.AIM.167, reg_file.964.AIM.190, reg_file.964.AIM.260, reg_file.964.AIM.289, reg_file.968.AIM.237, reg_file.968.AIM.141, reg_file.968.AIM.253, reg_file.967.SDL.1 | checker_and_stimulus | a_honoured_disable_keeps_write_key_and_timer, c_honoured_disable_both_keys, a_disable_honoured_at_saturation, c_disable_honoured_at_saturation, a_honoured_disable_replaces_enable, c_honoured_disable_over_enable, c_honoured_disable_under_veto, c_honoured_disable_nonzero_value, c_clear_write_write_key_only, c_honoured_disable_apart_from_end |

- group 1: Checker side: a_honoured_disable_keeps_write_key_and_timer covers AIM.141 and AIM.253. It checks the clock after a keyed CONTROL disable written with both keys armed. The write key must still be armed, the disable key spent, a disable pending, and the arm timer not lower than before. The existing a_arm_timer_counts_while_armed skips the write clock, so a timer restart at the write was invisible to it. a_disable_honoured_at_saturation covers AIM.289: a keyed CONTROL disable on the clock the timer reads all ones must still leave a disable pending. a_honoured_disable_replaces_enable covers SDL.1: with an enable already pending, a keyed disable must flip the pending value. The covers name the situations behind AIM.126, 167, 190 and 260: a non-zero value with bit 0 clear, an enable already pending, the converter held off, and the write key armed without the disable key. c_honoured_disable_apart_from_end shows that the CONTROL write is seen a clock before any end pulse, which AIM.237 needs. Stimulus side, in new cocotb tests. control_disable_on_saturating_clock paces SCK so the CONTROL strobe lands on the saturating clock, with the converter enabled beforehand so the lost disable shows in spi_enable. control_disable_with_both_keys_armed reads the hierarchy right after the CONTROL strobe to check the pending disable, the spent disable key, the write key still armed and the timer not restarted. control_disable_apart_from_commit sends each CONTROL case with a trailing byte, so the write is seen before the commit. It includes enable-then-keyed-disable from the enabled and held-off states, 0x02 and 0xFE values, a key followed by an enable, and a repeated disable. keys_armed_then_aborted cuts or stalls writes with the disable key, the write key or both armed and CONTROL bytes pending. It then checks that nothing is armed or pending, and probes with a plain CONTROL = 0x00 and a keyless threshold write. That is aimed at SIB.1, but I could not tell where line 960 sits, so I am not sure it exercises that mutant.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -2788,4 +2788,149 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (the armed CONTROL disable: both keys armed, the saturating clock, a pending enable, each way a disable could be refused)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1af (gap group 1, an honoured
+         CONTROL disable spends the host disable key and leaves the write key and
+         the shared arm timer alone):
+         A write strobe to CONTROL with bit 0 clear, with BOTH keys armed, the
+         timer past 2 and short of saturation and no end pulse, leaves on the
+         next clock: a CONTROL disable pending, the host disable key spent, the
+         write key still armed, and the arm timer not lower than it was (a
+         restart to zero shows as a drop). The cover needs the write on a
+         clock where both keys are armed, away from the end of the transaction.
+*/
+
+property p_honoured_disable_keeps_write_key_and_timer;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                  && dut_disable_armed && dut_unlock_armed
+                  && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_en_pending && !dut_en_pending_val
+             && !dut_disable_armed && dut_unlock_armed
+             && (dut_arm_timer >= $past(dut_arm_timer)));
+
+endproperty
+
+a_honoured_disable_keeps_write_key_and_timer: assert property (p_honoured_disable_keeps_write_key_and_timer)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_honoured_disable_keeps_write_key_and_timer: after a keyed CONTROL disable armed=%0b/%0b pending=%0b/%0b timer %0d -> %0d",
+      dut_disable_armed, dut_unlock_armed, dut_en_pending, dut_en_pending_val,
+      $past(dut_arm_timer), dut_arm_timer));
+
+  end
+
+c_honoured_disable_both_keys: cover property (@(posedge clk) disable iff (!rst_n)
+                                wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                                && dut_disable_armed && dut_unlock_armed
+                                && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
+                                && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ag (gap group 1, an armed CONTROL
+         disable written on the clock the arm timer saturates is honoured):
+         A write strobe to CONTROL with bit 0 clear, the host disable key armed
+         and the timer saturated on that clock, with no end pulse, leaves a
+         CONTROL disable pending on the next clock, and the key spent: the arming
+         was valid when the write was seen, so the expiry must not take the
+         write with it. The cover needs the strobe on exactly that clock, which
+         the test reaches by pacing SCK.
+*/
+
+property p_disable_honoured_at_saturation;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                  && dut_disable_armed && (&dut_arm_timer)
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_en_pending && !dut_en_pending_val && !dut_disable_armed);
+
+endproperty
+
+a_disable_honoured_at_saturation: assert property (p_disable_honoured_at_saturation)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_disable_honoured_at_saturation: keyed CONTROL disable on the saturating clock left en_pending=%0b/%0b armed=%0b",
+      dut_en_pending, dut_en_pending_val, dut_disable_armed));
+
+  end
+
+c_disable_honoured_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
+                                    wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                                    && dut_disable_armed && (&dut_arm_timer)
+                                    && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ah (gap group 1, an armed CONTROL
+         disable replaces a pending enable):
+         A write strobe to CONTROL with bit 0 clear under the host disable key,
+         with an ENABLE already pending in the transaction and no end pulse,
+         leaves a DISABLE pending on the next clock: the later intent wins, the
+         pending value is rewritten and not left at "enable". The covers name
+         each situation in which a disable might wrongly be refused or half
+         applied - an enable already pending, the converter held off, a value
+         other than 0x00 with bit 0 clear, and a write key armed WITHOUT the
+         host disable key (which must not be honoured) - and the clean-of-end
+         case, where the CONTROL write is followed by one more clock of the
+         transaction, so the spent key is seen apart from the commit.
+*/
+
+property p_honoured_disable_replaces_enable;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                  && dut_disable_armed && dut_en_pending && dut_en_pending_val
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_en_pending && !dut_en_pending_val);
+
+endproperty
+
+a_honoured_disable_replaces_enable: assert property (p_honoured_disable_replaces_enable)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_honoured_disable_replaces_enable: a pending enable stayed after a keyed CONTROL disable (en_pending=%0b/%0b)",
+      dut_en_pending, dut_en_pending_val));
+
+  end
+
+c_honoured_disable_over_enable:    cover property (@(posedge clk) disable iff (!rst_n)
+                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                                     && dut_disable_armed && dut_en_pending && dut_en_pending_val
+                                     && !integrity_OK && !txn_abort);
+c_honoured_disable_under_veto:     cover property (@(posedge clk) disable iff (!rst_n)
+                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                                     && dut_disable_armed && !spi_enable
+                                     && !integrity_OK && !txn_abort);
+c_honoured_disable_nonzero_value:  cover property (@(posedge clk) disable iff (!rst_n)
+                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0] && (wdata != 8'h00)
+                                     && dut_disable_armed && spi_enable
+                                     && !integrity_OK && !txn_abort);
+c_clear_write_write_key_only:      cover property (@(posedge clk) disable iff (!rst_n)
+                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                                     && dut_unlock_armed && !dut_disable_armed
+                                     && !integrity_OK && !txn_abort);
+c_honoured_disable_apart_from_end: cover property (@(posedge clk) disable iff (!rst_n)
+                                     (wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                                      && dut_disable_armed && !integrity_OK && !txn_abort)
+                                     ##1 (!integrity_OK && !txn_abort));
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
@@ -4755,2 +4755,287 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (the armed CONTROL
+# disable seen apart from the commit, on the clock the arm timer saturates,
+# beside the write key, and keys left armed by an aborted transaction). A burst
+# runs upward, so a write that must come AFTER a higher address is reached by
+# letting the 7-bit address wrap. Every CONTROL write below is followed by one
+# more data byte, so that its strobe reaches reg_file well before the commit and
+# the checker sees the state it leaves. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+async def ai_control_on_saturating_clock(dut, data, key_index):
+
+    """
+    Purpose: Like ai_key_on_saturating_clock, but the converter is enabled
+             again (a plain CONTROL = enable write) before each frame, so the
+             disable that the landing frame carries is visible in spi_enable.
+             Repeats ai_paced_key_frame until the write strobe of
+             data[key_index] is seen on the clock the arm timer reads its top
+             value; the aim moves by the miss each time. Fails if six frames do
+             not land it.
+    """
+    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1
+    set_timer = timer_top - 40
+    for attempt in range(6):
+        await spi_write(dut, ADDR_CONTROL, [0x01])
+        seen_timer = await ai_paced_key_frame(dut, data, key_index, set_timer)
+        dut._log.info(f"saturation frame {attempt}: aimed at {set_timer}, strobe seen at timer {seen_timer}")
+        if seen_timer == timer_top:
+            return
+        if seen_timer is not None:
+            set_timer = min(timer_top, set_timer + timer_top - seen_timer)
+    assert False, "the CONTROL strobe never landed on the clock the arm timer saturates"
+
+
+@cocotb.test()
+async def control_disable_on_saturating_clock(dut):
+
+    """
+    Purpose: Closes gap group 1 (a CONTROL disable written under the host
+             disable key on the very clock the arm timer saturates is honoured:
+             the arming was valid when the write was seen). One burst from 0x4F:
+             the write key, the bank written back, zeros round the address, the
+             disable key at 0x40 (byte 113), CONTROL = 0x00 at 0x41 (byte 114)
+             and one more byte. SCK is paced so that the CONTROL strobe falls on
+             the clock the timer, started by the write key, reads 0xFFFF. The
+             converter was enabled before the frame, so the disable must switch
+             it off; a disable lost to the expiry leaves it on.
+             a_disable_honoured_at_saturation sees the lost disable at the
+             clock after the write.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00}
+    for index, byte in enumerate(ai_bank_bytes(model)):
+        values[ADDR_TRIP_RUN + index] = byte
+    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41, k = 115 is 0x42
+    data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, values)
+    assert len(data) == 116, f"the burst is {len(data)} bytes, expected 116"
+
+    await ai_control_on_saturating_clock(dut, data, 114)
+
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the CONTROL disable written on the saturating clock was not honoured"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def control_disable_with_both_keys_armed(dut):
+
+    """
+    Purpose: Closes gap group 1 (an honoured CONTROL disable spends the host
+             disable key only: the write key stays armed, the shared arm timer
+             is not restarted, and the disable is recorded as a disable). One
+             burst from 0x4F: the write key, a changed trip_run and trip_ss,
+             zeros, then after the wrap the disable key at 0x40 (byte 113),
+             CONTROL = 0x00 at 0x41 (byte 114) and one more byte. The burst is
+             driven bit by bit; after the byte that releases the CONTROL write
+             to reg_file the test reads, through the hierarchy and never
+             writing, that
+               - the disable is pending (en_pending set, value disable)
+               - the host disable key is spent and the write key still armed
+               - the arm timer is higher than before the write, not restarted
+             The burst ends with a good CRC; the scoreboard checks that the
+             bank was accepted and the converter is off.
+             a_honoured_disable_keeps_write_key_and_timer sees each of those
+             at the clock after the write.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00}
+    for index, byte in enumerate(ai_bank_bytes(model, trip_run=9, trip_ss=20)):
+        values[ADDR_TRIP_RUN + index] = byte
+    data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, values)
+    assert len(data) == 116, f"the burst is {len(data)} bytes, expected 116"
+
+    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))
+    # head: the command and data bytes 0-114 (the disable key is byte 113, CONTROL byte 114)
+    head_bits = 8 * (1 + 115)
+
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, frame[:head_bits])
+    # the disable key is strobed by now; the CONTROL byte is still waiting for its successor
+    await ClockCycles(dut.clk, 6)
+    await FallingEdge(dut.clk)
+
+    assert int(dut.u_reg_file.disable_armed.value) == 1, "the disable key is not armed, the situation was not reached"
+    assert int(dut.u_reg_file.unlock_armed.value) == 1, "the write key is not armed, the situation was not reached"
+    assert int(dut.u_reg_file.en_pending.value) == 0, "a CONTROL change is already pending, the situation was not reached"
+    timer_before = int(dut.u_reg_file.arm_timer.value)
+
+    # the next byte completes: CONTROL = 0x00 is strobed to reg_file
+    await ai_send_bits(dut, frame[head_bits:head_bits + 8])
+    await ClockCycles(dut.clk, 6)
+    await FallingEdge(dut.clk)
+
+    pending_after = int(dut.u_reg_file.en_pending.value)
+    pending_value = int(dut.u_reg_file.en_pending_val.value)
+    disable_after = int(dut.u_reg_file.disable_armed.value)
+    unlock_after  = int(dut.u_reg_file.unlock_armed.value)
+    timer_after   = int(dut.u_reg_file.arm_timer.value)
+    assert pending_after == 1 and pending_value == 0, \
+        f"the keyed CONTROL disable was not recorded: en_pending={pending_after} value={pending_value}"
+    assert disable_after == 0, "the host disable key was not spent by the CONTROL write"
+    assert unlock_after == 1, "the write key was dropped by the CONTROL disable"
+    assert timer_after > timer_before, \
+        f"the arm timer was restarted by the CONTROL disable: {timer_before} before, {timer_after} after"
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
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the pending disable was not committed with the bank"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def control_disable_apart_from_commit(dut):
+
+    """
+    Purpose: Closes gap group 1 (the armed CONTROL disable in every state it can
+             meet, with the CONTROL write followed by one more byte so it is
+             seen apart from the commit; and several CONTROL writes in one
+             transaction). Rows, each checked by the scoreboard and, for the
+             converter, by hand:
+               - enabled: key + 0x00 and key + 0x02, each with a trailing byte
+               - held off: key + 0xFE and key + 0x00 still leave it off
+               - enable pending first (CONTROL = enable at 0x41), then after the
+                 wrap the key and CONTROL = disable: the later disable replaces
+                 the enable, from the enabled state and from the held-off state
+               - key, enable, then a plain disable after the wrap: the enable
+                 spent the key, the disable is ignored
+               - key, disable, then a second plain disable: still disabled
+             a_control_disable_write_keyed, a_honoured_disable_replaces_enable
+             and a_control_write_spends_disable_key see the same faults at the
+             clock after the CONTROL write.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    async def row(description, address, data, expected_enable):
+        await ai_sequence_row(dut, model, description, address, data)
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == expected_enable, \
+            f"{description}: spi_enable = {spi_enable_level}, expected {expected_enable}"
+
+    # data[k] goes to address (0x41 + k) & 0x7F: k = 127 is 0x40, k = 128 is 0x41, k = 129 is 0x42
+    enable_key_disable = [0x00] * 130
+    enable_key_disable[0]   = 0x01
+    enable_key_disable[127] = DISABLE_KEY
+    enable_key_disable[128] = 0x00
+
+    await row("enabled: key + 0x00, trailing byte",  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00], 0)
+    await row("enable",                              ADDR_CONTROL,     [0x01],                    1)
+    await row("enabled: key + 0x02, trailing byte",  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x02, 0x00], 0)
+    await row("off: key + 0xFE, trailing byte",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0xFE, 0x00], 0)
+    await row("off: key + 0x00, trailing byte",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00], 0)
+    await row("enable, bit 0 and bit 1",             ADDR_CONTROL,     [0x03],                    1)
+    await row("enabled: enable, key, disable",       ADDR_CONTROL,     enable_key_disable,        0)
+    await row("off: enable, key, disable",           ADDR_CONTROL,     enable_key_disable,        0)
+    await row("enable",                              ADDR_CONTROL,     [0x01],                    1)
+    await row("enabled: key, enable, trailing byte", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x01, 0x00], 1)
+    await row("enabled: key, disable, plain disable",
+                                                     ADDR_DISABLE_KEY,
+                                                     ai_control_wrap_frame(0x00, 0x00, True) + [0x00],
+                                                                                                  0)
+    await row("enable",                              ADDR_CONTROL,     [0x01],                    1)
+    await row("enabled: key, enable, plain disable",
+                                                     ADDR_DISABLE_KEY,
+                                                     ai_control_wrap_frame(0x01, 0x00, True) + [0x00],
+                                                                                                  1)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def keys_armed_then_aborted(dut):
+
+    """
+    Purpose: Closes gap group 1 (aborted transactions: no key, no pending
+             CONTROL change and no staged write may outlive a transaction that
+             ends in an abort). Each row sends a write whose last byte is cut
+             inside the CRC byte (or stalled there past the SCK timeout), so the
+             keys and CONTROL bytes before it HAVE been strobed to reg_file:
+               - the host disable key alone
+               - the disable key and a pending disable
+               - the same, ended by an SCK stall
+               - a pending enable, then the disable key and a disable (wrapped)
+               - the write key and two bank bytes
+               - the write key, the disable key and a pending disable (wrapped)
+             After each, the test reads that no key is armed and nothing is
+             pending, then drives the two probes that a leaked key would pass:
+             a plain CONTROL = 0x00 (must be ignored, the converter stays on)
+             and a threshold write with no key (must be refused). The
+             scoreboard compares every register with the model after each.
+             a_no_state_survives_transaction sees a key held over the abort.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    enable_key_disable = [0x00] * 129
+    enable_key_disable[0]   = 0x01
+    enable_key_disable[127] = DISABLE_KEY
+    enable_key_disable[128] = 0x00
+
+    both_values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00,
+                   ADDR_TRIP_RUN: 9, ADDR_TRIP_RUN + 1: 20}
+    both_keys = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, both_values)
+
+    # (description, start address, data bytes, stalled instead of cut)
+    abort_rows = [
+        ("disable key alone, cut",                  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],        False),
+        ("disable key + pending disable, cut",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],  False),
+        ("disable key + pending disable, stalled",  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],  True),
+        ("pending enable, key, disable, cut",       ADDR_CONTROL,     enable_key_disable,         False),
+        ("write key + bank bytes, cut",             ADDR_WRITE_KEY,   [WRITE_KEY, 9, 20, 0x00],   False),
+        ("both keys + pending disable, cut",        ADDR_WRITE_KEY,   both_keys,                  False),
+    ]
+
+    for description, address, data, stalled in abort_rows:
+        dut._log.info(f"abort row: {description}")
+
+        frame = build_write_frame(address, data)
+        # two bits into the CRC byte: every data byte is complete, so strobed
+        cut_bit = 8 * (1 + len(data)) + 2
+        if stalled:
+            await spi_transfer(dut, frame, pause_after_bits=cut_bit, pause_ns=SCK_PAUSE_NS)
+            model.apply_frame(frame, dead_after_bits=cut_bit)
+        else:
+            await spi_transfer(dut, frame, stop_after_bits=cut_bit)
+            model.apply_frame(frame, bits_sent=cut_bit)
+        await ClockCycles(dut.clk, IDLE_CLKS)
+
+        for name in ["disable_armed", "unlock_armed", "en_pending", "en_pending_val", "scratch_pending"]:
+            level = int(getattr(dut.u_reg_file, name).value)
+            assert level == 0, f"{description}: {name} = {level} after the abort, expected 0"
+
+        await scoreboard_check(dut, model)
+
+        # probes: a leaked disable key honours this CONTROL write, a leaked write key accepts this one
+        await ai_sequence_row(dut, model, f"{description}: plain CONTROL = 0x00 afterwards",
+                              ADDR_CONTROL, [0x00, 0x00])
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == 1, f"{description}: a key outlived the abort, the plain disable was honoured"
+
+        await ai_threshold_row(dut, model, f"{description}: threshold write with no key afterwards",
+                               SUP_S_OFF, ADDR_TRIP_RUN, [11], "no_key")
+
+    await check_sva(dut, failures_before)
```

Agent's note: I could not run anything, so none of this has been simulated. The existing checker and testbench already had assertions and tests aimed at most of these mutants: a_control_disable_write_keyed, a_control_write_spends_disable_key, a_control_write_keeps_write_key, and the control_value_bits and keyed_disable_after_pending_control tests. The gap list may therefore predate some earlier closure passes. If these mutants still survive after this run, check whether the CONTROL strobe coincides with integrity_OK. The existing properties exclude that clock with !integrity_OK, so a CONTROL write on the commit clock is seen only through the scoreboard. The new tests put a trailing byte after every CONTROL write for that reason. SIB.1: the new aborted-transaction test is the only part aimed at it. Please check whether a key-clearing statement at line 960 is reached only on abort or lapse paths. If it sits elsewhere, this test may not kill it. Existing lines are unchanged in both files: the checker section is added before endmodule, and the tests are appended at the end of test_host_if.py below the existing AI-written sections. The new tests reuse the existing ai_* helpers and add one new helper, ai_control_on_saturating_clock. Their pacing rests on the existing ai_paced_key_frame, so if the saturating-clock test fails to land, look at that helper's latency learning first.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 23 turns, 1443163 in / 38801 out, $1.071

Testbench on the real RTL with the new checkers: survived, 183 SVA covers hit.
