# Gap closure for `reg_file` - 2026-12-07 - commit 6020efb

Scratch run: `2026-12-07_115049_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.951.AIM.238, reg_file.951.AIM.258, reg_file.951.AIM.278, reg_file.951.AIM.290, reg_file.951.AIM.293, reg_file.952.AIM.111, reg_file.952.AIM.115, reg_file.952.AIM.18, reg_file.952.AIM.288, reg_file.952.AIM.291 | checker_and_stimulus | a_disable_key_write_keeps_control_pending, a_wrong_disable_key_disarms, a_wrong_write_key_relocks, a_write_key_keeps_arm_timer, a_disable_key_wins_at_saturation, a_write_key_wins_at_saturation, c_disable_key_write_with_control_pending, c_wrong_disable_key_written, c_wrong_write_key_written, c_wrong_write_key_relock, c_write_key_rewritten_late, c_disable_key_at_saturation, c_write_key_at_saturation |

- group 1: Checker side: six new PAC groups (1t-1y) in the closure section, each read on the clock after a write strobe. (a) AIM.238: a write to 0x40 leaves a pending CONTROL change and its value alone (the stimulus already existed, in keyed_disable_after_pending_control, but nothing checked it). (b) AIM.258/290: any value other than 0xD1 written to 0x40 leaves disable_armed low. (c) AIM.18/111/291: any value other than 0xA7 written to 0x4F leaves unlock_armed low, which is also the relock. (d) AIM.115: a right write-key write with a key already armed and the timer past 2 never lowers the arm timer. (e) AIM.278/288: a key written on the clock the timer reads 0xFFFF with a key armed is armed on the next clock, for the disable key and for the write key. AIM.293 is seen by the existing a_disable_key_arms plus the new test disable_key_with_write_key_armed, which also checks spi_enable and the scoreboard. Stimulus side, all appended to test_host_if.py: near_miss_write_keys (14 near misses of 0xA7, including 0x27, 0xA0, 0x07 and single-bit flips, each refused as no_key); near_miss_disable_keys (12 near misses of 0xD1, including 0x51 and the single-bit flips, each leaving spi_enable high); wrong_write_key_relocks (key, bank, wrap, wrong value at 0x4F, expects no_key); write_key_rewritten_keeps_timer (same burst with the right key at byte 128, expects accepted); disable_key_with_write_key_armed (write key, then disable key and CONTROL=disable, expects spi_enable low); write_key_on_saturating_clock and disable_key_on_saturating_clock (SCK paced against the hierarchy-read arm timer, learning the SCK-to-strobe latency over up to six frames until the key strobe falls on the 0xFFFF clock).

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -2322,4 +2322,215 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (key writes seen at the clock after them: the disable key beside a pending CONTROL change, wrong key values, the arm timer under a key write, a key written on the clock the timer saturates)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1t (gap group 1, a write to the
+         host disable key leaves a pending CONTROL change alone):
+         With a CONTROL change pending, a write strobe to 0x40 with no end pulse
+         leaves the change pending, with the same value, on the next clock. The
+         address 0x40 is reached after a CONTROL write only by a burst that
+         wraps past 0x7F. The cover needs a write to 0x40 with a change pending.
+*/
+
+property p_disable_key_write_keeps_control_pending;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && dut_en_pending
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_en_pending && (dut_en_pending_val == $past(dut_en_pending_val)));
+
+endproperty
+
+a_disable_key_write_keeps_control_pending: assert property (p_disable_key_write_keeps_control_pending)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_disable_key_write_keeps_control_pending: after a write to 0x40 en_pending=%0b/%0b, was %0b",
+      dut_en_pending, dut_en_pending_val, $past(dut_en_pending_val)));
+
+  end
+
+c_disable_key_write_with_control_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                                            wr_en && (addr == ADDR_DISABLE_KEY) && dut_en_pending
+                                            && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1u (gap group 1, any value but
+         the disable key leaves it disarmed):
+         A write strobe to 0x40 of any value other than DISABLE_KEY_ID, with no
+         end pulse, has disable_armed low on the next clock. Seen on the very
+         next clock, so a key matched on one nibble, or without bit 7, shows
+         at once (the near misses 0xD0..0xDF, 0x01, 0x51 and so on), whatever
+         the burst does afterwards. The cover needs a wrong value written.
+*/
+
+property p_wrong_disable_key_disarms;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata != DISABLE_KEY_ID)
+                  && !integrity_OK && !txn_abort)
+        |=> !dut_disable_armed;
+
+endproperty
+
+a_wrong_disable_key_disarms: assert property (p_wrong_disable_key_disarms)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_wrong_disable_key_disarms: disable_armed=%0b after a write of %0h to 0x40", dut_disable_armed, $past(wdata)));
+
+  end
+
+c_wrong_disable_key_written: cover property (@(posedge clk) disable iff (!rst_n)
+                               wr_en && (addr == ADDR_DISABLE_KEY) && (wdata != DISABLE_KEY_ID)
+                               && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1v (gap group 1, any value but
+         the write key relocks the threshold bank):
+         A write strobe to 0x4F of any value other than WRITE_ACCESS_KEY_ID,
+         with no end pulse, has unlock_armed low on the next clock - also when
+         the key was armed before, which is the relock. The covers need a wrong
+         value written, and one written with the key armed.
+*/
+
+property p_wrong_write_key_relocks;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata != WRITE_ACCESS_KEY_ID)
+                  && !integrity_OK && !txn_abort)
+        |=> !dut_unlock_armed;
+
+endproperty
+
+a_wrong_write_key_relocks: assert property (p_wrong_write_key_relocks)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_wrong_write_key_relocks: unlock_armed=%0b after a write of %0h to 0x4F", dut_unlock_armed, $past(wdata)));
+
+  end
+
+c_wrong_write_key_written: cover property (@(posedge clk) disable iff (!rst_n)
+                             wr_en && (addr == ADDR_WRITE_KEY) && (wdata != WRITE_ACCESS_KEY_ID)
+                             && !integrity_OK && !txn_abort);
+c_wrong_write_key_relock:  cover property (@(posedge clk) disable iff (!rst_n)
+                             wr_en && (addr == ADDR_WRITE_KEY) && (wdata != WRITE_ACCESS_KEY_ID)
+                             && dut_unlock_armed && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1w (gap group 1, a write of the
+         write key does not restart the shared arm timer):
+         With a key already armed, a write strobe of WRITE_ACCESS_KEY_ID to
+         0x4F, the timer past 2 and short of saturation and no end pulse, the
+         timer is not lower on the next clock (it is only ever counting up
+         while a key is armed). A restart to zero shows as a drop. The cover
+         needs the key written a second time well into a transaction, which a
+         burst reaches by wrapping the address.
+*/
+
+property p_write_key_keeps_arm_timer;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                  && chk_arm_armed && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_arm_timer >= $past(dut_arm_timer));
+
+endproperty
+
+a_write_key_keeps_arm_timer: assert property (p_write_key_keeps_arm_timer)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_write_key_keeps_arm_timer: arm timer fell %0d -> %0d on a write of the write key", $past(dut_arm_timer), dut_arm_timer));
+
+  end
+
+c_write_key_rewritten_late: cover property (@(posedge clk) disable iff (!rst_n)
+                              wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                              && chk_arm_armed && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
+                              && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1x (gap group 1, the host disable
+         key written on the clock the arm timer saturates):
+         A write strobe of DISABLE_KEY_ID to 0x40 on a clock with a key armed
+         and the timer saturated, with no end pulse, has disable_armed set on
+         the next clock: the write wins over the expiry. The cover needs the
+         strobe on exactly that clock, which the test reaches by pacing SCK.
+*/
+
+property p_disable_key_wins_at_saturation;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
+                  && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort)
+        |=> dut_disable_armed;
+
+endproperty
+
+a_disable_key_wins_at_saturation: assert property (p_disable_key_wins_at_saturation)
+  else begin
+
+    sva_pkg::note_failure("a_disable_key_wins_at_saturation: the disable key written on the saturating clock was lost to the expiry");
+
+  end
+
+c_disable_key_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
+                               wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
+                               && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1y (gap group 1, the write key
+         written on the clock the arm timer saturates):
+         The same for WRITE_ACCESS_KEY_ID written to 0x4F: unlock_armed is set
+         on the next clock, the write wins over the expiry.
+*/
+
+property p_write_key_wins_at_saturation;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                  && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort)
+        |=> dut_unlock_armed;
+
+endproperty
+
+a_write_key_wins_at_saturation: assert property (p_write_key_wins_at_saturation)
+  else begin
+
+    sva_pkg::note_failure("a_write_key_wins_at_saturation: the write key written on the saturating clock was lost to the expiry");
+
+  end
+
+c_write_key_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
+                             wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                             && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort);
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
@@ -4272,2 +4272,280 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (key values, the
+# relock, the shared arm timer under a key write, and a key written on the clock
+# the timer saturates). The two keys are matched on their whole byte, so every
+# near miss is written; a wrong value at 0x4F relocks the bank, which needs the
+# address to wrap in one burst; and a write that lands on the very clock the
+# timer tops out is placed by pacing SCK against the timer, read through the
+# hierarchy and never written. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def near_miss_write_keys(dut):
+
+    """
+    Purpose: Closes gap group 1 (the write key matched on its whole byte). Each
+             near miss of 0xA7 is written to 0x4F in front of trip_run and
+             trip_ss: one bit flipped (including bit 7, 0x27), the upper nibble
+             right (0xA0, 0xAF), the lower nibble right (0x07, 0xF7), and the
+             extremes. None may unlock the bank, so every row is refused as no
+             key; a last row with the real key is accepted. The scoreboard
+             compares every register with the model after each row, and
+             a_unlock_key_rises_only_on_key sees the arming itself.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    near_misses = [0xA6, 0xA5, 0xA3, 0xAF, 0xB7, 0x87, 0xE7, 0x27, 0xA0, 0xA1, 0x07, 0xF7, 0x00, 0xFF]
+    for wrong_key in near_misses:
+        assert wrong_key != WRITE_KEY, "a wrong key must differ from the real one"
+        await ai_threshold_row(dut, model, f"wrong write key {wrong_key:#04x}", SUP_S_OFF,
+                               ADDR_WRITE_KEY, [wrong_key, 9, 20], "no_key")
+
+    await ai_threshold_row(dut, model, "the real write key", SUP_S_OFF,
+                           ADDR_WRITE_KEY, [WRITE_KEY, 9, 20], "accepted")
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def near_miss_disable_keys(dut):
+
+    """
+    Purpose: Closes gap group 1 (the host disable key matched on its whole
+             byte). Every single-bit flip of 0xD1 (bit 7 included, 0x51), the
+             nibble near misses and the extremes are written to 0x40, each
+             followed by CONTROL = disable. The key must not arm, so the
+             disable is ignored and the converter stays enabled. The scoreboard
+             compares every register after each row;
+             a_wrong_disable_key_disarms sees the key on the next clock.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    near_misses = [0xD0, 0xD3, 0xD5, 0xD9, 0xC1, 0xF1, 0x91, 0x51, 0xDF, 0x01, 0x00, 0xFF]
+    for wrong_key in near_misses:
+        assert wrong_key != DISABLE_KEY, "a wrong key must differ from the real one"
+        await ai_sequence_row(dut, model, f"wrong disable key {wrong_key:#04x}",
+                              ADDR_DISABLE_KEY, [wrong_key, 0x00])
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == 1, f"the disable key {wrong_key:#04x} was taken: the converter is disabled"
+
+    await check_sva(dut, failures_before)
+
+
+def ai_rekeyed_bank_frame(model, second_key):
+
+    """
+    Purpose: The data bytes of one write from 0x4F that sets the write key, a
+             changed trip_run and trip_ss, then wraps the address round to 0x4F
+             (byte 128) and writes second_key there, followed by the same
+             trip_run once more. data[k] goes to address (0x4F + k) & 0x7F.
+    """
+    values = {ADDR_WRITE_KEY: WRITE_KEY}
+    for index, byte in enumerate(ai_bank_bytes(model, trip_run=9, trip_ss=20)):
+        values[ADDR_TRIP_RUN + index] = byte
+    data = [values.get((ADDR_WRITE_KEY + k) & 0x7F, 0x00) for k in range(130)]
+    data[128] = second_key
+    return data
+
+
+@cocotb.test()
+async def wrong_write_key_relocks(dut):
+
+    """
+    Purpose: Closes gap group 1 (a wrong value at 0x4F relocks the bank). One
+             burst from the write key: the key, a changed trip_run and trip_ss,
+             then after the wrap a WRONG value at 0x4F and trip_run once more.
+             The relock must refuse the whole write (no key) and move nothing;
+             a key that stays armed accepts it. The burst takes about 1.04 ms,
+             inside the 1.31 ms key timer. The scoreboard compares every
+             register with the model; a_wrong_write_key_relocks sees the key
+             still armed on the next clock.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    data = ai_rekeyed_bank_frame(model, 0xA6)
+    await ai_threshold_row(dut, model, "write key, bank, wrong value at 0x4F", SUP_S_OFF,
+                           ADDR_WRITE_KEY, data, "no_key")
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def write_key_rewritten_keeps_timer(dut):
+
+    """
+    Purpose: Closes gap group 1 (a write of the write key does not restart the
+             shared arm timer). The same burst, with the RIGHT key written at
+             0x4F again after the wrap, about 1 ms into the transaction. The
+             bank is accepted. a_write_key_keeps_arm_timer sees a timer that
+             drops to zero at the second write.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    data = ai_rekeyed_bank_frame(model, WRITE_KEY)
+    await ai_threshold_row(dut, model, "write key written twice", SUP_S_OFF,
+                           ADDR_WRITE_KEY, data, "accepted")
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def disable_key_with_write_key_armed(dut):
+
+    """
+    Purpose: Closes gap group 1 (the host disable key can be armed while the
+             write key is armed). One burst from the write key: the key, the
+             bank written back, then after the wrap the disable key at 0x40 and
+             CONTROL = disable at 0x41, and one more byte. The disable must be
+             honoured, so spi_enable ends low; a disable key refused because
+             the write key is armed leaves it high. The scoreboard compares
+             every register with the model; a_disable_key_arms sees the key on
+             the next clock. CONTROL = enable closes the test.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00}
+    for index, byte in enumerate(ai_bank_bytes(model)):
+        values[ADDR_TRIP_RUN + index] = byte
+    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41, k = 115 is 0x42
+    data = [values.get((ADDR_WRITE_KEY + k) & 0x7F, 0x00) for k in range(116)]
+
+    await ai_sequence_row(dut, model, "write key armed, then the disable key and CONTROL = disable",
+                          ADDR_WRITE_KEY, data)
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the disable was not honoured with the write key armed"
+
+    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])
+
+    await check_sva(dut, failures_before)
+
+
+async def ai_paced_key_frame(dut, data, key_index, set_timer):
+
+    """
+    Purpose: Send one write frame (command ADDR_WRITE_KEY, data bytes data,
+             good CRC) by hand, with SCK paced against the arm timer so that
+             the write strobe of data[key_index] reaches reg_file on a chosen
+             clock. That strobe follows the last SCK rise of the next data
+             byte; this rise is made when the timer reads set_timer. Before a
+             key is armed SCK runs at 32 clocks a half period; afterwards each
+             bit's half period is the clocks left divided by the half periods
+             left, held between 25 and 90 (under the slave's 100-clock SCK
+             timeout), and the last wait is clock by clock. Returns the value
+             the arm timer had on the clock the strobe was seen, or None if the
+             strobe never came.
+    """
+    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))
+    last_rise_bit = 8 * (key_index + 3) - 1
+
+    await ai_open_frame(dut)
+
+    for bit_index in range(last_rise_bit):
+        armed_level = int(dut.u_reg_file.disable_armed.value) | int(dut.u_reg_file.unlock_armed.value)
+        half_clks = 32
+        if armed_level == 1:
+            clks_left = set_timer - int(dut.u_reg_file.arm_timer.value)
+            halves_left = 2 * (last_rise_bit - bit_index) + 1
+            half_clks = max(25, min(90, clks_left // halves_left))
+        await ai_send_bits(dut, [frame[bit_index]], half_period_ns=half_clks * CLK_PERIOD_NS)
+
+    dut.MOSI.value = frame[last_rise_bit]
+    for _ in range(200):
+        if int(dut.u_reg_file.arm_timer.value) >= set_timer:
+            break
+        await FallingEdge(dut.clk)
+
+    seen_timer = None
+    dut.SCK.value = 1
+    for _ in range(40):
+        await FallingEdge(dut.clk)
+        if seen_timer is None and int(dut.spi_wr_en.value) == 1:
+            seen_timer = int(dut.u_reg_file.arm_timer.value)
+    dut.SCK.value = 0
+
+    await ai_send_bits(dut, frame[last_rise_bit + 1:])
+    # CS_n may rise only after SCK has been low for a half-period
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    return seen_timer
+
+
+async def ai_key_on_saturating_clock(dut, data, key_index):
+
+    """
+    Purpose: Repeat ai_paced_key_frame until the write strobe of data[key_index]
+             is seen on the clock the arm timer reads its top value. The first
+             frame aims 40 clocks short of the top; each next one moves the aim
+             by the miss, so the fixed latency from the SCK rise to the strobe
+             is learned in one step. Fails if six frames do not land it.
+    """
+    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1
+    set_timer = timer_top - 40
+    for attempt in range(6):
+        seen_timer = await ai_paced_key_frame(dut, data, key_index, set_timer)
+        dut._log.info(f"saturation frame {attempt}: aimed at {set_timer}, strobe seen at timer {seen_timer}")
+        if seen_timer == timer_top:
+            return
+        if seen_timer is not None:
+            set_timer = min(timer_top, set_timer + timer_top - seen_timer)
+    assert False, "the key strobe never landed on the clock the arm timer saturates"
+
+
+@cocotb.test()
+async def write_key_on_saturating_clock(dut):
+
+    """
+    Purpose: Closes gap group 1 (the write key written on the clock the arm
+             timer saturates wins over the expiry). One burst from 0x4F: the
+             write key, the bank written back, zeros round the address and the
+             write key AGAIN at 0x4F (byte 128), followed by trip_run. SCK is
+             paced so that the second key's strobe falls on the clock the
+             shared timer reads 0xFFFF, with the first key armed.
+             a_write_key_wins_at_saturation sees the key lost on the next clock.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+    data = ai_rekeyed_bank_frame(model, WRITE_KEY)
+    await ai_key_on_saturating_clock(dut, data, 128)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def disable_key_on_saturating_clock(dut):
+
+    """
+    Purpose: Closes gap group 1 (the host disable key written on the clock the
+             arm timer saturates wins over the expiry). One burst from 0x4F: the
+             write key, the bank written back, zeros round the address, the
+             disable key at 0x40 (byte 113) and CONTROL = enable at 0x41. SCK
+             is paced so that the disable key's strobe falls on the clock the
+             timer, started by the write key, reads 0xFFFF.
+             a_disable_key_wins_at_saturation sees the key lost on the next
+             clock.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x01}
+    for index, byte in enumerate(ai_bank_bytes(model)):
+        values[ADDR_TRIP_RUN + index] = byte
+    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41
+    data = [values.get((ADDR_WRITE_KEY + k) & 0x7F, 0x00) for k in range(115)]
+    await ai_key_on_saturating_clock(dut, data, 113)
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was compiled or run, so none of this is simulator-verified.

Assumptions about the real design, taken from the mutant descriptions:
- A key written on the clock the timer saturates wins over the expiry. That is the opposite of what AIM.278 and AIM.288 break. If the design differs, a_disable_key_wins_at_saturation and a_write_key_wins_at_saturation will fail on the real RTL.
- A write of the write key does not restart the arm timer. a_write_key_keeps_arm_timer rests on this.

The saturation tests need the strobe to land exactly on the clock the timer reads 0xFFFF. The test aims 40 clocks early, measures the latency from the SCK rise to the strobe, and corrects. It asserts that it landed within six frames. If it never lands, the test fails and c_disable_key_at_saturation and c_write_key_at_saturation stay unhit, so tell me if that happens.

The saturation frames are not checked against the model, because a lapse one clock later would legitimately drop the threshold write. Only check_sva judges them.

disable_key_value_nibbles already drives 0xC1 and 0xF1 (upper nibble wrong, lower right). The new near_miss_disable_keys adds the bit-7 twin 0x51 and the single-bit flips, which were missing for AIM.290. The existing tests already drive AIM.293 (disable_key_write_keeps_write_key_and_timer) and AIM.238 (keyed_disable_after_pending_control). The new checks add the missing observation of both.

No existing line was changed. The SVA additions are in a new closure section before endmodule. The test additions go at the end of the file, below the AI header that was already there. That header still says "spi_slave gap decisions", which I left as it was.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 26 turns, 1323157 in / 50253 out, $1.159

Testbench on the real RTL with the new checkers: survived, 159 SVA covers hit.
