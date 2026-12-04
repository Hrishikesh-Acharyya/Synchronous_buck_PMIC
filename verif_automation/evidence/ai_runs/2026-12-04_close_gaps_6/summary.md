# Gap closure for `reg_file` - 2026-12-04 - commit 3219400

Scratch run: `2026-12-04_015517_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | unclosable | - |
| 2 | reg_file.342.AIM.227, reg_file.342.AIM.242, reg_file.1003.AIM.136, reg_file.1003.AIM.307, reg_file.1003.AIM.33 | checker_and_stimulus | a_watchdog_restores_key_armed, c_wd_expired_disable_key_armed, c_wd_expired_write_key_armed, a_watchdog_restores_on_abort_clock, c_wd_expired_on_abort_clock, a_watchdog_restores_on_enable_commit, c_wd_expired_on_enable_commit, c_wd_expired_disable_pending |

- group 1: All five mutants (WRITE_KEY readback also showing disable_armed, and the four faults in the 0x40 case item) change rdata only when disable_armed is 1 while the address is 0x40 or 0x4F. The existing a_key_readbacks already compares both key registers bit by bit on every clock, and the tests key_registers_read_in_short_key_frames and key_registers_read_with_write_key_armed already drive the frames that could put the address there: the disable key as the only or last data byte at 0x40 and from 0x3F, the write key at 0x4F, and a 129-byte wrap. The mutants still live, so I conclude that no port-level host sequence has the disable key armed while the address is 0x40 or 0x4F. In a write the CONTROL write at 0x41 releases the key before 0x4F. A read never carries an armed key, because the keys clear at every transaction end. I can't see the RTL or run anything, so this rests on the earlier tests and the contract, not on a run. A new checker would only restate a_key_readbacks, and a new cover on that antecedent could never be hit.

- group 2: The checker side adds assertions and covers for the cases the existing a_watchdog_restores leaves unnamed. Expiry with the host disable key or the write key armed, expiry on the clock of an abort, and expiry on the clock an enable commits must each leave spi_enable high and wd_restored set on the next clock. A watchdog that waits for a key, skips the abort clock, or lets the commit win fails these. The stimulus side is four new cocotb tests that drive each situation: a frame held open three bits into its CRC with a key armed or a disable pending, and counter moves placed inside the spi_abort and spi_integrity_ok pulses. Each test ends in scoreboard_check and check_sva.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1470,4 +1470,134 @@
 */
 
+// Gap closure: groups 2 of the reg_file gap decisions (watchdog: expiry with a key armed, on the clock of an abort, on the clock of an enable commit, with a disable pending)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2f (gap group 2, expiry with a
+         key armed):
+         The silence rule has no exception for an armed key: once the veto has
+         run out, the next clock has spi_enable high and wd_restored set
+         whether the host disable key, the threshold write key or neither is
+         armed. a_watchdog_restores holds this on every clock; this group
+         names the two cases and has the covers that are only hit when they
+         are driven (a key taken in a frame that is still waiting for its
+         CRC while the counter moves past the timeout). A watchdog that waits
+         for a key to disarm leaves spi_enable low and fails here.
+*/
+
+property p_watchdog_restores_key_armed;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_wd_expired && !integrity_OK && (dut_disable_armed || dut_unlock_armed))
+        |=> (spi_enable && dut_wd_restored);
+
+endproperty
+
+a_watchdog_restores_key_armed: assert property (p_watchdog_restores_key_armed)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_watchdog_restores_key_armed: veto expired with a key armed (%0b/%0b) but en=%0b restored=%0b",
+      dut_disable_armed, dut_unlock_armed, spi_enable, dut_wd_restored));
+
+  end
+
+c_wd_expired_disable_key_armed: cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_wd_expired && !integrity_OK && dut_disable_armed);
+c_wd_expired_write_key_armed:   cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_wd_expired && !integrity_OK && dut_unlock_armed);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2g (gap group 2, expiry on the
+         clock a bad-CRC write aborts):
+         An abort is not proof of life and not a reason to wait: when the veto
+         runs out on the clock txn_abort is up, the next clock still has
+         spi_enable high and wd_restored set. The cover needs exactly that
+         clock, driven by moving timestamp_ms on the clock the abort is up.
+*/
+
+property p_watchdog_restores_on_abort_clock;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_wd_expired && txn_abort)
+        |=> (spi_enable && dut_wd_restored);
+
+endproperty
+
+a_watchdog_restores_on_abort_clock: assert property (p_watchdog_restores_on_abort_clock)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_watchdog_restores_on_abort_clock: veto expired on the clock of an abort but en=%0b restored=%0b",
+      spi_enable, dut_wd_restored));
+
+  end
+
+c_wd_expired_on_abort_clock: cover property (@(posedge clk) disable iff (!rst_n)
+                               chk_wd_expired && txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2h (gap group 2, expiry on the
+         clock a CONTROL enable commits):
+         The watchdog's release wins over the commit of a pending enable on
+         the same clock: the veto ran out against the mark it had before the
+         write, so wd_restored is set, and spi_enable is high either way. A
+         commit that takes priority over the release leaves wd_restored low,
+         and with spi_enable already high nothing releases it afterwards.
+         (A pending disable on that clock is not stated here: the contract
+         leaves open which of the two wins.) The cover needs exactly that
+         clock.
+*/
+
+property p_watchdog_restores_on_enable_commit;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_wd_expired && integrity_OK && dut_en_pending && dut_en_pending_val)
+        |=> (spi_enable && dut_wd_restored);
+
+endproperty
+
+a_watchdog_restores_on_enable_commit: assert property (p_watchdog_restores_on_enable_commit)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_watchdog_restores_on_enable_commit: veto expired on the clock an enable committed but en=%0b restored=%0b",
+      spi_enable, dut_wd_restored));
+
+  end
+
+c_wd_expired_on_enable_commit: cover property (@(posedge clk) disable iff (!rst_n)
+                                 chk_wd_expired && integrity_OK && dut_en_pending && dut_en_pending_val);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2i (gap group 2, expiry with a
+         disable pending):
+         a_watchdog_restores already holds on every clock where the veto has
+         expired and no commit lands, whatever is pending; no new property is
+         needed. This group is the cover that shows the case was driven: a
+         host disable recorded (en_pending, disable value) and not yet
+         committed while the veto runs out. A watchdog that waits for a
+         pending CONTROL change, of either value, fails a_watchdog_restores
+         on that clock. No assertion, so no PAC cover to pair.
+*/
+
+c_wd_expired_disable_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                                chk_wd_expired && !integrity_OK && dut_en_pending && !dut_en_pending_val);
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
@@ -2605,2 +2605,232 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
+# watchdog, second round (added to the section above; the tests above this
+# line are unchanged):
+#                     group 2 - watchdog_expires_with_key_armed: the veto runs
+#                               out while the host disable key, then the write
+#                               key, is armed and its frame waits for the CRC
+#                             - watchdog_expires_with_disable_pending: the veto
+#                               runs out while a host disable waits for its CRC
+#                             - watchdog_expires_on_abort_clock: the veto runs
+#                               out on the clock a bad-CRC write aborts
+#                             - watchdog_expires_on_enable_commit_clock: the
+#                               veto runs out on the clock a CONTROL enable
+#                               commits
+# ==============================================================================
+
+
+async def ai_veto_one_ms_short(dut, model, t_disable):
+
+    """
+    Purpose: Put the converter under a keyed-disable veto at t_disable, with
+             the counter left 1 ms short of the watchdog timeout. Returns the
+             timestamp at which the veto runs out.
+    """
+    keyed_disable = [DISABLE_KEY, 0x00]
+
+    await set_timestamp(dut, model, t_disable)
+    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
+    model.apply_write(ADDR_DISABLE_KEY, keyed_disable)
+    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS - 1)
+    await scoreboard_check(dut, model)
+    return t_disable + WD_TIMEOUT_MS
+
+
+async def ai_expire_inside_frame(dut, model, address, data, held, label, t_disable):
+
+    """
+    Purpose: Under a keyed-disable veto, clock a write up to three bits into
+             its CRC byte, so every data byte but the last has reached
+             reg_file and the transaction is still open. Check that the state
+             named in held (names of reg_file registers that must read 1) is
+             there and the veto is still held; move timestamp_ms to the
+             timeout after the keyed disable; check the veto is released and
+             wd_restored set at once; then finish the frame. The model is
+             told in the same order.
+    """
+    t_expiry = await ai_veto_one_ms_short(dut, model, t_disable)
+
+    frame_bits = ai_bits(build_write_frame(address, data))
+    sent_bits  = 8 * (len(data) + 1) + 3
+
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, frame_bits[:sent_bits])
+
+    for register_name in held:
+        register_level = int(getattr(dut.u_reg_file, register_name).value)
+        assert register_level == 1, f"{label}: {register_name} is not set, the situation was not reached"
+    spi_enable_before = int(dut.spi_enable.value)
+    assert spi_enable_before == 0, f"{label}: the veto is not held before the timeout"
+
+    await set_timestamp(dut, model, t_expiry)
+
+    # set_timestamp returns on a rising edge; go back to a falling edge so the
+    # frame's SCK and MOSI never change on a rising edge
+    await FallingEdge(dut.clk)
+
+    spi_enable_level = int(dut.spi_enable.value)
+    restored_level   = int(dut.u_reg_file.wd_restored.value)
+    assert spi_enable_level == 1, f"{label}: the veto was not released at the timeout"
+    assert restored_level == 1, f"{label}: wd_restored was not set at the timeout"
+
+    await ai_send_bits(dut, frame_bits[sent_bits:])
+    # CS_n may rise only after SCK has been low for a half-period
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    model.apply_write(address, data)
+
+    await scoreboard_check(dut, model)
+
+
+@cocotb.test()
+async def watchdog_expires_with_key_armed(dut):
+
+    """
+    Purpose: Closes gap group 2 (expiry while a key is armed). Under a keyed
+             disable, a second write [disable key, CONTROL = 0] is clocked up
+             to three bits into its CRC byte: the disable key has reached
+             reg_file (disable_armed set, no CONTROL change yet) while the veto
+             is still held. timestamp_ms is moved to the timeout after the
+             first disable: the watchdog must release the veto and set
+             wd_restored at once, not wait for the key to disarm. The frame is
+             then finished and the scoreboard compares every register with the
+             model. The same is done with a write [write key, trip_run]: the
+             write key is armed (unlock_armed set, a threshold byte staged).
+             a_watchdog_restores_key_armed sees the clock after each move.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    await ai_expire_inside_frame(dut, model, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
+                                 ["disable_armed"], "host disable key armed", 1000)
+
+    await ai_expire_inside_frame(dut, model, ADDR_WRITE_KEY, [WRITE_KEY, 0x05],
+                                 ["unlock_armed"], "threshold write key armed", 20000)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def watchdog_expires_with_disable_pending(dut):
+
+    """
+    Purpose: Closes gap group 2 (expiry with a CONTROL change pending, the
+             disable case). Under a keyed disable, a write [disable key,
+             CONTROL = 0, one more byte] is clocked up to three bits into its
+             CRC byte: the disable has reached reg_file and waits for the
+             commit (en_pending set, disable value, the veto still held).
+             timestamp_ms is moved to the timeout after the first disable. The
+             watchdog must release the veto and set wd_restored at once, not
+             wait for the pending change to commit. The frame is then finished
+             (its disable commits) and the scoreboard compares every register
+             with the model. a_watchdog_restores sees the clock after the
+             move.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    await ai_expire_inside_frame(dut, model, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
+                                 ["en_pending"], "host disable pending", 1000)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def watchdog_expires_on_abort_clock(dut):
+
+    """
+    Purpose: Closes gap group 2 (expiry on the clock of an abort). Under a
+             keyed disable the counter is left 1 ms short of the timeout, then
+             a SCRATCH write with a bad CRC is sent and timestamp_ms is moved
+             to the timeout on the falling edge inside the clock the abort is
+             up. The abort is neither proof of life nor a reason to wait: the
+             veto must be released and wd_restored set on the next clock. The
+             model is told the same, in that order.
+             a_watchdog_restores_on_abort_clock sees the clock; the scoreboard
+             compares the result with the model.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    t_expiry = await ai_veto_one_ms_short(dut, model, 1000)
+
+    pulse_seen = [False]      # a one-item list, so the watcher below can update it
+
+    async def move_counter_on_abort():
+        await RisingEdge(dut.spi_abort)
+        await FallingEdge(dut.clk)
+        pulse_seen[0] = int(dut.spi_abort.value) == 1
+        dut.timestamp_ms.value = t_expiry
+
+    cocotb.start_soon(move_counter_on_abort())
+    await spi_write(dut, ADDR_SCRATCH, [0x5A], corrupt_crc=True)
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert pulse_seen[0], "the counter was not moved inside the abort clock"
+
+    # the aborted write changes nothing but the bus-error count; the expiry
+    # was decided against the old mark
+    model.apply_write(ADDR_SCRATCH, [0x5A], crc_ok=False)
+    model.spi_enable  = 1
+    model.wd_restored = 1
+    model.advance_time(t_expiry)
+
+    spi_enable_level = int(dut.spi_enable.value)
+    restored_level   = int(dut.u_reg_file.wd_restored.value)
+    assert spi_enable_level == 1, "the veto was not released after the clock of an abort"
+    assert restored_level == 1, "wd_restored was not set after the clock of an abort"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def watchdog_expires_on_enable_commit_clock(dut):
+
+    """
+    Purpose: Closes gap group 2 (expiry on the clock a CONTROL change
+             commits). Under a keyed disable the counter is left 1 ms short of
+             the timeout, then a plain CONTROL = enable write is sent and
+             timestamp_ms is moved to the timeout on the falling edge inside
+             the clock integrity_OK is up, with the enable pending. The enable
+             takes spi_enable high either way; the veto, though, has run out
+             against the mark it had before the write, so wd_restored must be
+             set on the next clock: the commit must not take priority over the
+             watchdog's release. The model is told the same, in that order.
+             a_watchdog_restores_on_enable_commit sees the clock; the
+             scoreboard compares the result with the model.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    t_expiry = await ai_veto_one_ms_short(dut, model, 1000)
+
+    pulse_seen = [False]      # a one-item list, so the watcher below can update it
+
+    async def move_counter_on_commit():
+        await RisingEdge(dut.spi_integrity_ok)
+        await FallingEdge(dut.clk)
+        pulse_seen[0] = (int(dut.spi_integrity_ok.value) == 1) and (int(dut.u_reg_file.en_pending.value) == 1)
+        dut.timestamp_ms.value = t_expiry
+
+    cocotb.start_soon(move_counter_on_commit())
+    await spi_write(dut, ADDR_CONTROL, [0x01])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert pulse_seen[0], "the counter was not moved inside the clock of the enable commit"
+
+    model.apply_write(ADDR_CONTROL, [0x01])
+    model.spi_enable  = 1
+    model.wd_restored = 1
+    model.advance_time(t_expiry)
+
+    spi_enable_level = int(dut.spi_enable.value)
+    restored_level   = int(dut.u_reg_file.wd_restored.value)
+    assert spi_enable_level == 1, "spi_enable low after the enable commit"
+    assert restored_level == 1, "wd_restored not set: the enable commit took priority over the watchdog"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was run or compiled here. Group 2 is written but untested, and the RTL was not read.

Group 2, what was added:
- The checker file is a full copy of the existing one with one closure section appended before `endmodule`, starting with `// Gap closure: groups 2 of the reg_file gap decisions`. No existing line was changed.
- The three new assertions each have a cover on their antecedent. There is also one cover with no assertion, for a disable pending at expiry; a_watchdog_restores already holds that case.
- The four new cocotb tests are appended under a new AI-written block at the end of test_host_if.py. They are watchdog_expires_with_key_armed, watchdog_expires_with_disable_pending, watchdog_expires_on_abort_clock and watchdog_expires_on_enable_commit_clock.
- The key-armed test (mutants 342.AIM.227 and 342.AIM.242) holds a frame open until a key has reached reg_file. The pending-disable test (1003.AIM.136) does the same with a disable waiting to commit. Both then move timestamp_ms past the timeout and assert the release.
- The abort-clock test (1003.AIM.307) and the enable-commit-clock test (1003.AIM.33) move timestamp_ms on the falling edge inside the spi_abort or spi_integrity_ok pulse, as the existing watchdog_expires_on_write_clock does.

Two risks to check on the real design:
- a_watchdog_restores_on_enable_commit and the last test assume the watchdog release wins over an enable commit on the same clock, so wd_restored ends up set. I took this from the wording of mutant 1003.AIM.33. If the real RTL leaves wd_restored low there, that assertion and test fail on the unmodified design.
- A disable committing on the expiry clock is deliberately left unchecked, because I could not tell which should win.

Group 1 is, I think, equivalent at the ports: nothing in a legal host sequence can show it. It needs a designer decision, and the RTL may need a look.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 22 turns, 1030995 in / 33337 out, $0.876

Testbench on the real RTL with the new checkers: survived, 104 SVA covers hit.
