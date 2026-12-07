# Gap closure for `reg_file` - 2026-12-07 - commit 753fa2a

Scratch run: `2026-12-07_121352_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.952.AIM.294, reg_file.952.AIM.302, reg_file.952.AIM.308, reg_file.952.AIM.83, reg_file.954.AIM.309, reg_file.956.AIM.202, reg_file.956.AIM.82, reg_file.958.AIM.142, reg_file.960.AIM.184, reg_file.960.SDL.1 | checker_and_stimulus | a_control_enable_write_pends, a_control_disable_write_keyed, a_control_clear_bit_ignored_without_key, a_control_write_spends_disable_key, a_control_write_keeps_write_key, a_write_key_arms, a_scratch_survives_key_and_control_writes, c_enable_write_enabled, c_enable_write_veto, c_enable_write_over_disable, c_enable_write_high_bits, c_disable_write_keyed_nonzero, c_disable_write_keyed_veto, c_clear_bit_nokey_nonzero, c_clear_bit_nokey_veto, c_enable_write_spends_key, c_enable_write_with_write_key, c_clear_write_with_write_key, c_write_key_with_en_pending, c_write_key_with_disable_pending, c_write_key_with_scratch_pending, c_scratch_kept_control, c_scratch_kept_write_key, c_scratch_kept_disable_key |

- group 1: Closure section, groups 1aa-1ae, added to reg_file_sva.sv. Each property reads the state one clock after a write strobe, with no end pulse. It checks six things.
- A CONTROL write with bit 0 set always leaves an enable pending. This is meant for .142 (enabled converter), .202 (a disable already pending) and .82 (high bits set). It also stops a CONTROL change being dropped.
- With bit 0 clear and the disable key armed, a disable is pending. With the key not armed, the pending state is unchanged. This is meant for .82, where a value like 0x02 must not count as an enable.
- Any CONTROL write leaves disable_armed low. This is meant for SDL.1.
- A CONTROL write keeps unlock_armed. This is meant for .184.
- A write of the right key to 0x4F arms unlock, including with a CONTROL change or a staged SCRATCH write pending. This is meant for .302.
- A staged SCRATCH write survives writes to CONTROL, 0x4F and 0x40. This is meant for .308 and .309.
Six new cocotb tests supply the missing stimulus, appended after the existing AI section. All are driven through SPI frames only, and the 7-bit address wrap is used to get the write order a burst needs.
- control_value_bits: CONTROL values 0x02, 0xFE, 0x03 and 0xFF, with and without the key, enabled and held off.
- control_writes_order_in_one_transaction: key, disable, then enable (enable wins); key, enable, then a plain disable (stays on).
- write_key_beside_pending_control: the write key after a pending enable, and after a pending keyed disable.
- write_key_survives_control_write: the write key with a CONTROL write before the commit.
- scratch_staged_before_key_and_control: SCRATCH staged, then a write to 0x4F, CONTROL (0x01 and 0x00), or 0x40.
The scoreboard and model catch the committed effect. The new assertions catch each fault on the next clock.
The covers are hit by these tests, apart from c_enable_write_enabled, c_enable_write_over_disable and c_clear_write_with_write_key, which are not yet confirmed.
- Most covers are reached by the new tests.
- c_enable_write_enabled should also be hit by the existing 'enable while already enabled' row.
- c_enable_write_over_disable and c_clear_write_with_write_key are hit only by the new tests, as far as I can tell from reading them.
- I have not run any of this.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -2533,4 +2533,259 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (CONTROL write rules, the write key taken beside a pending change, SCRATCH kept through key and CONTROL writes)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1aa (gap group 1, a CONTROL write
+         with bit 0 set is an enable request, always):
+         A write strobe to CONTROL with bit 0 set, no end pulse, leaves a CONTROL
+         change pending with the value "enable" on the next clock - whether the
+         converter is enabled or held off, whether a disable was already pending
+         (the later enable wins, the first intent does not stand) and whatever
+         the other bits are. The covers need each of those four situations.
+*/
+
+property p_control_enable_write_pends;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && wdata[0]
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_en_pending && dut_en_pending_val);
+
+endproperty
+
+a_control_enable_write_pends: assert property (p_control_enable_write_pends)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_control_enable_write_pends: CONTROL = %0h written, en_pending=%0b/%0b (was %0b/%0b, spi_enable=%0b)",
+      $past(wdata), dut_en_pending, dut_en_pending_val,
+      $past(dut_en_pending), $past(dut_en_pending_val), $past(spi_enable)));
+
+  end
+
+c_enable_write_enabled:   cover property (@(posedge clk) disable iff (!rst_n)
+                            wr_en && (addr == ADDR_CONTROL) && wdata[0] && spi_enable
+                            && !dut_en_pending && !integrity_OK && !txn_abort);
+c_enable_write_veto:      cover property (@(posedge clk) disable iff (!rst_n)
+                            wr_en && (addr == ADDR_CONTROL) && wdata[0] && !spi_enable
+                            && !integrity_OK && !txn_abort);
+c_enable_write_over_disable: cover property (@(posedge clk) disable iff (!rst_n)
+                            wr_en && (addr == ADDR_CONTROL) && wdata[0]
+                            && dut_en_pending && !dut_en_pending_val
+                            && !integrity_OK && !txn_abort);
+c_enable_write_high_bits: cover property (@(posedge clk) disable iff (!rst_n)
+                            wr_en && (addr == ADDR_CONTROL) && wdata[0] && (wdata[7:1] != 7'h00)
+                            && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ab (gap group 1, a CONTROL write
+         with bit 0 clear is a disable request only under the disable key):
+           - with the host disable key armed, the next clock has a CONTROL change
+             pending with the value "disable", whatever the other bits are (a
+             value such as 0x02 is not an enable)
+           - with the key not armed, the pending change and its value are
+             exactly as they were: the write is ignored
+         The covers need a non-zero value with bit 0 clear in each case.
+*/
+
+property p_control_disable_write_keyed;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0] && dut_disable_armed
+                  && !integrity_OK && !txn_abort)
+        |=> (dut_en_pending && !dut_en_pending_val);
+
+endproperty
+
+a_control_disable_write_keyed: assert property (p_control_disable_write_keyed)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_control_disable_write_keyed: CONTROL = %0h written under the disable key, en_pending=%0b/%0b",
+      $past(wdata), dut_en_pending, dut_en_pending_val));
+
+  end
+
+property p_control_clear_bit_ignored_without_key;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0] && !dut_disable_armed
+                  && !integrity_OK && !txn_abort)
+        |=> ((dut_en_pending == $past(dut_en_pending))
+          && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val))));
+
+endproperty
+
+a_control_clear_bit_ignored_without_key: assert property (p_control_clear_bit_ignored_without_key)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_control_clear_bit_ignored_without_key: CONTROL = %0h written with no key, en_pending %0b/%0b -> %0b/%0b",
+      $past(wdata), $past(dut_en_pending), $past(dut_en_pending_val), dut_en_pending, dut_en_pending_val));
+
+  end
+
+c_disable_write_keyed_nonzero:  cover property (@(posedge clk) disable iff (!rst_n)
+                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0] && (wdata != 8'h00)
+                                  && dut_disable_armed && !integrity_OK && !txn_abort);
+c_disable_write_keyed_veto:     cover property (@(posedge clk) disable iff (!rst_n)
+                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0]
+                                  && dut_disable_armed && !spi_enable && !integrity_OK && !txn_abort);
+c_clear_bit_nokey_nonzero:      cover property (@(posedge clk) disable iff (!rst_n)
+                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0] && (wdata != 8'h00)
+                                  && !dut_disable_armed && !integrity_OK && !txn_abort);
+c_clear_bit_nokey_veto:         cover property (@(posedge clk) disable iff (!rst_n)
+                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0] && !spi_enable
+                                  && !dut_disable_armed && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ac (gap group 1, a CONTROL write
+         spends the host disable key and only that key):
+           - any write strobe to CONTROL, enable or disable, leaves the host
+             disable key disarmed on the next clock
+           - with the threshold write key armed and the timer short of
+             saturation, the same write leaves the write key armed
+         The covers need the disable key spent by an enable write, and the write
+         key held through an enable write and through a disable write.
+*/
+
+property p_control_write_spends_disable_key;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !integrity_OK && !txn_abort)
+        |=> !dut_disable_armed;
+
+endproperty
+
+a_control_write_spends_disable_key: assert property (p_control_write_spends_disable_key)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_control_write_spends_disable_key: disable_armed=%0b after CONTROL = %0h", dut_disable_armed, $past(wdata)));
+
+  end
+
+property p_control_write_keeps_write_key;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && dut_unlock_armed
+                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
+        |=> dut_unlock_armed;
+
+endproperty
+
+a_control_write_keeps_write_key: assert property (p_control_write_keeps_write_key)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_control_write_keeps_write_key: unlock_armed dropped by CONTROL = %0h", $past(wdata)));
+
+  end
+
+c_enable_write_spends_key:     cover property (@(posedge clk) disable iff (!rst_n)
+                                 wr_en && (addr == ADDR_CONTROL) && wdata[0] && dut_disable_armed
+                                 && !integrity_OK && !txn_abort);
+c_enable_write_with_write_key: cover property (@(posedge clk) disable iff (!rst_n)
+                                 wr_en && (addr == ADDR_CONTROL) && wdata[0] && dut_unlock_armed
+                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+c_clear_write_with_write_key:  cover property (@(posedge clk) disable iff (!rst_n)
+                                 wr_en && (addr == ADDR_CONTROL) && !wdata[0] && dut_unlock_armed
+                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ad (gap group 1, the write key is
+         taken whatever the transaction already holds):
+         A write strobe of WRITE_ACCESS_KEY_ID to 0x4F, no end pulse and the
+         timer short of saturation, leaves unlock_armed set on the next clock -
+         also with a CONTROL change already pending and with a SCRATCH write
+         already staged. The covers need those two situations.
+*/
+
+property p_write_key_arms;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
+        |=> dut_unlock_armed;
+
+endproperty
+
+a_write_key_arms: assert property (p_write_key_arms)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_write_key_arms: the write key was written and unlock_armed is %0b (en_pending=%0b scratch_pending=%0b)",
+      dut_unlock_armed, $past(dut_en_pending), $past(dut_scratch_pending)));
+
+  end
+
+c_write_key_with_en_pending:      cover property (@(posedge clk) disable iff (!rst_n)
+                                    wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                                    && dut_en_pending && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+c_write_key_with_disable_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                                    wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                                    && dut_en_pending && !dut_en_pending_val
+                                    && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+c_write_key_with_scratch_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                                    wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
+                                    && dut_scratch_pending && !integrity_OK && !txn_abort && !(&dut_arm_timer));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ae (gap group 1, a staged SCRATCH
+         write survives a key or CONTROL write):
+         With a SCRATCH write staged, a write strobe to CONTROL, to the write key
+         (0x4F) or to the host disable key (0x40), with no end pulse, leaves it
+         staged on the next clock: only the end of the transaction takes it.
+         The covers need each of the three writes with SCRATCH staged.
+*/
+
+property p_scratch_survives_key_and_control_writes;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && wr_en && dut_scratch_pending
+                  && ((addr == ADDR_CONTROL) || (addr == ADDR_WRITE_KEY) || (addr == ADDR_DISABLE_KEY))
+                  && !integrity_OK && !txn_abort)
+        |=> dut_scratch_pending;
+
+endproperty
+
+a_scratch_survives_key_and_control_writes: assert property (p_scratch_survives_key_and_control_writes)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_scratch_survives_key_and_control_writes: the staged SCRATCH write was dropped by a write to %0h", $past(addr)));
+
+  end
+
+c_scratch_kept_control:     cover property (@(posedge clk) disable iff (!rst_n)
+                              wr_en && (addr == ADDR_CONTROL) && dut_scratch_pending
+                              && !integrity_OK && !txn_abort);
+c_scratch_kept_write_key:   cover property (@(posedge clk) disable iff (!rst_n)
+                              wr_en && (addr == ADDR_WRITE_KEY) && dut_scratch_pending
+                              && !integrity_OK && !txn_abort);
+c_scratch_kept_disable_key: cover property (@(posedge clk) disable iff (!rst_n)
+                              wr_en && (addr == ADDR_DISABLE_KEY) && dut_scratch_pending
+                              && !integrity_OK && !txn_abort);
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
@@ -4550,2 +4550,207 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (CONTROL values, the
+# order of CONTROL writes inside one transaction, the write key beside a pending
+# change, and a staged SCRATCH write meeting a key or CONTROL write). A burst
+# runs upward, so a write that must come AFTER a higher address is reached by
+# letting the 7-bit address wrap. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+def ai_control_wrap_frame(first_value, second_value, first_key):
+
+    """
+    Purpose: The 130 data bytes of one write that starts at 0x40 and wraps: the
+             byte at 0x40 is the disable key (or 0x00 when first_key is False),
+             CONTROL gets first_value at once and second_value after the wrap
+             (byte 129 is 0x41 again). Everything between is 0x00.
+    """
+    data = [0x00] * 130
+    data[0]   = DISABLE_KEY if first_key else 0x00
+    data[1]   = first_value
+    data[129] = second_value
+    return data
+
+
+@cocotb.test()
+async def control_value_bits(dut):
+
+    """
+    Purpose: Closes gap group 1 (a CONTROL write is an enable request when bit
+             0 is set and a disable request, under the disable key, when it is
+             clear - whatever the other bits are). Rows, each checked by the
+             scoreboard and, for the converter, by hand:
+               - enabled, CONTROL = 0x02 and 0xFE with no key: ignored
+               - enabled, key + 0x02: a disable, the converter goes off
+               - held off, 0x02 and 0xFE with no key: still off
+               - held off, key + 0x02 and key + 0xFE: still off
+               - held off, 0x03: on; off again by key + 0x00; 0xFF: on
+             a_control_enable_write_pends, a_control_disable_write_keyed and
+             a_control_clear_bit_ignored_without_key see the same faults on
+             the clock after the write.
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
+    await row("enabled, 0x02 no key",       ADDR_CONTROL,     [0x02],              1)
+    await row("enabled, 0xFE no key",       ADDR_CONTROL,     [0xFE],              1)
+    await row("enabled, key + 0x02",        ADDR_DISABLE_KEY, [DISABLE_KEY, 0x02], 0)
+    await row("off, 0x02 no key",           ADDR_CONTROL,     [0x02],              0)
+    await row("off, 0xFE no key",           ADDR_CONTROL,     [0xFE],              0)
+    await row("off, key + 0x02",            ADDR_DISABLE_KEY, [DISABLE_KEY, 0x02], 0)
+    await row("off, key + 0xFE",            ADDR_DISABLE_KEY, [DISABLE_KEY, 0xFE], 0)
+    await row("off, 0x03 enables",          ADDR_CONTROL,     [0x03],              1)
+    await row("on, key + 0x00 disables",    ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00], 0)
+    await row("off, 0xFF enables",          ADDR_CONTROL,     [0xFF],              1)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def control_writes_order_in_one_transaction(dut):
+
+    """
+    Purpose: Closes gap group 1 (several CONTROL writes in one transaction: the
+             LATER one stands, and an enable spends the disable key). Each burst
+             starts at the disable key 0x40 and writes CONTROL again after a
+             full wrap:
+               - key, disable, then enable: the enable wins, the converter ends
+                 on (a first intent that stands switches it off)
+               - the same from the held-off state
+               - key, enable, then a plain disable: the enable spent the key,
+                 so the later disable is ignored and the converter stays on
+                 (a key kept by the enable switches it off)
+             The scoreboard compares every register after each row.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    async def row(description, data, expected_enable):
+        await ai_sequence_row(dut, model, description, ADDR_DISABLE_KEY, data)
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == expected_enable, \
+            f"{description}: spi_enable = {spi_enable_level}, expected {expected_enable}"
+
+    await row("on: key, disable, then enable",   ai_control_wrap_frame(0x00, 0x01, True), 1)
+    await row("hold off",                        [DISABLE_KEY, 0x00],                     0)
+    await row("off: key, disable, then enable",  ai_control_wrap_frame(0x00, 0x01, True), 1)
+    await row("on: key, enable, then plain disable",
+                                                 ai_control_wrap_frame(0x01, 0x00, True), 1)
+    await row("hold off",                        [DISABLE_KEY, 0x00],                     0)
+    await row("off: key, enable, then plain disable",
+                                                 ai_control_wrap_frame(0x01, 0x00, True), 1)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def write_key_beside_pending_control(dut):
+
+    """
+    Purpose: Closes gap group 1 (the write key is taken when a CONTROL change is
+             already pending in the same transaction). Two bursts, each with
+             CONTROL first, the write key at 0x4F after it and a changed
+             trip_run and trip_ss:
+               - CONTROL = enable at 0x41
+               - the disable key at 0x40 and CONTROL = disable at 0x41
+             Both banks must be accepted, and the CONTROL change commits with
+             them. a_write_key_arms sees the key refused at the next clock.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    enable_frame = ai_span_frame(ADDR_CONTROL, ADDR_TRIP_RUN + 1,
+                                 {ADDR_CONTROL: 0x01, ADDR_WRITE_KEY: WRITE_KEY,
+                                  ADDR_TRIP_RUN: 9, ADDR_TRIP_RUN + 1: 20})
+    await ai_threshold_row(dut, model, "enable pending, then the write key", SUP_S_OFF,
+                           ADDR_CONTROL, enable_frame, "accepted")
+
+    disable_frame = ai_span_frame(ADDR_DISABLE_KEY, ADDR_TRIP_RUN + 1,
+                                  {ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00,
+                                   ADDR_WRITE_KEY: WRITE_KEY,
+                                   ADDR_TRIP_RUN: 7, ADDR_TRIP_RUN + 1: 22})
+    await ai_threshold_row(dut, model, "disable pending, then the write key", SUP_S_OFF,
+                           ADDR_DISABLE_KEY, disable_frame, "accepted")
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the pending disable was not committed with the bank"
+
+    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def write_key_survives_control_write(dut):
+
+    """
+    Purpose: Closes gap group 1 (a CONTROL write leaves the write key armed).
+             Bursts from the write key at 0x4F: the key, a changed trip_run and
+             trip_ss, then after the wrap CONTROL at 0x41 and one more byte, so
+             the CONTROL write is strobed with the key still to be used at the
+             commit. CONTROL = enable (0x01), then a plain 0x00 (ignored). The
+             bank must be accepted both times; a key dropped by the CONTROL
+             write refuses it. a_control_write_keeps_write_key sees the drop.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    for control_value, trip_run in [(0x01, 9), (0x00, 10)]:
+        values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_CONTROL: control_value,
+                  ADDR_TRIP_RUN: trip_run, ADDR_TRIP_RUN + 1: 20}
+        data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, values)
+        await ai_threshold_row(dut, model, f"write key, bank, CONTROL = {control_value:#04x}", SUP_S_OFF,
+                               ADDR_WRITE_KEY, data, "accepted")
+        assert model.thresholds["trip_run"] == trip_run, "the model did not accept the bank"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def scratch_staged_before_key_and_control(dut):
+
+    """
+    Purpose: Closes gap group 1 (a SCRATCH write staged earlier in the
+             transaction survives a later write to the write key, to CONTROL
+             or to the host disable key). Four bursts from SCRATCH at 0x03,
+             each with its own value:
+               - on to the write key at 0x4F and a changed trip_run: SCRATCH
+                 and the bank are both committed
+               - on to CONTROL at 0x41 = enable
+               - on to CONTROL at 0x41 = 0x00, ignored
+               - on to the host disable key at 0x40, a wrong value
+             The scoreboard reads SCRATCH back after each row;
+             a_scratch_survives_key_and_control_writes sees the staged write
+             dropped on the clock after the later write.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    to_key = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN,
+                           {ADDR_SCRATCH: 0x5A, ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: 9})
+    await ai_threshold_row(dut, model, "SCRATCH, then the write key", SUP_S_OFF,
+                           ADDR_SCRATCH, to_key, "accepted")
+    assert model.scratch == 0x5A, "the model did not take SCRATCH"
+
+    to_enable = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL, {ADDR_SCRATCH: 0xA5, ADDR_CONTROL: 0x01})
+    await ai_sequence_row(dut, model, "SCRATCH, then CONTROL = enable", ADDR_SCRATCH, to_enable)
+
+    to_clear = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL, {ADDR_SCRATCH: 0x3C, ADDR_CONTROL: 0x00})
+    await ai_sequence_row(dut, model, "SCRATCH, then CONTROL = 0x00", ADDR_SCRATCH, to_clear)
+
+    to_disable_key = ai_span_frame(ADDR_SCRATCH, ADDR_DISABLE_KEY, {ADDR_SCRATCH: 0xC3, ADDR_DISABLE_KEY: 0x12})
+    await ai_sequence_row(dut, model, "SCRATCH, then a wrong disable key", ADDR_SCRATCH, to_disable_key)
+    assert model.scratch == 0xC3, "the model did not take SCRATCH"
+
+    await check_sva(dut, failures_before)
```

Agent's note: I couldn't run anything here, so none of this is compiled or simulated.

Two mutants look equivalent from the bus side: `reg_file.952.AIM.294` and `reg_file.952.AIM.83`.
- Both need disable_armed still set when the write key at 0x4F is written.
- A burst reaches 0x4F from 0x40 only through CONTROL at 0x41, and every CONTROL write clears disable_armed. The existing checker comments say the same.
- The new `a_write_key_arms` and `a_control_write_spends_disable_key` would still flag them if they ever fired. I left out covers for that situation because they could never be hit.
- The designer should treat these two as unreachable, or look for a different RTL path.

Four assumptions from the register model could make a new check fail on the real design. If one fails, the gate rejects it, and that points at the model or RTL, not at a mutant:
- A CONTROL write with bit 0 clear and the disable key armed always records a disable.
- A CONTROL write with bit 0 clear and no key leaves the pending state unchanged.
- Any CONTROL write clears disable_armed.
- Writes to CONTROL, 0x4F or 0x40 never cancel a staged SCRATCH write.

The existing `disable_key_write_keeps_write_key_and_timer` already looks like it would catch `reg_file.960.AIM.184`. The new `a_control_write_keeps_write_key` and `write_key_survives_control_write` add a direct check and a cleaner test for it.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 15 turns, 695848 in / 27372 out, $0.798

Testbench on the real RTL with the new checkers: survived, 176 SVA covers hit.
