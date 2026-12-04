# Gap closure for `reg_file` - 2026-12-04 - commit 0918553

Scratch run: `2026-12-04_014256_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | checker_and_stimulus | - |
| 2 | reg_file.324.AIM.124, reg_file.324.AIM.170, reg_file.324.AIM.58, reg_file.342.AIM.161, reg_file.342.AIM.198 | stimulus_added | watchdog_expires_with_enable_pending |

- group 1: No change in this round; the earlier files for group 1 are kept as they were.

- group 2: The test raised CS_n one clock after the last SCK fall. That broke the input contract a_cs_moves_with_sck_low, which needs SCK low for a half-period before CS_n rises. I now wait SCK_HALF_PERIOD_NS before raising CS_n. The stimulus and checks are otherwise unchanged. The expiry check is unchanged: the veto must release and wd_restored must set while en_pending is still 1.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1350,4 +1350,124 @@
 */
 
+// Gap closure: groups 2 of the reg_file gap decisions (watchdog: expiry on a write clock, expiry with an enable pending, proof of life)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2b (gap group 2, expiry on the
+         clock of a valid write):
+         a_watchdog_restores leaves out the clock on which integrity_OK is
+         high. The silence rule has no exception for it: a write that
+         completes on the very clock the veto runs out was not proof of life in
+         time, because the expiry is decided on the mark the veto had before
+         that write. With no CONTROL change pending (a pending one commits on
+         the same clock and may move spi_enable itself), the next clock has
+         spi_enable high and wd_restored set. The cover needs exactly that
+         clock, driven by moving timestamp_ms on the clock integrity_OK is up.
+*/
+
+property p_watchdog_restores_on_write_clock;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_wd_expired && integrity_OK && !dut_en_pending)
+        |=> (spi_enable && dut_wd_restored);
+
+endproperty
+
+a_watchdog_restores_on_write_clock: assert property (p_watchdog_restores_on_write_clock)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_watchdog_restores_on_write_clock: veto expired on the clock of a valid write but en=%0b restored=%0b",
+      spi_enable, dut_wd_restored));
+
+  end
+
+c_wd_expired_on_write_clock: cover property (@(posedge clk) disable iff (!rst_n)
+                               chk_wd_expired && integrity_OK && !dut_en_pending);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2c (gap group 2, expiry with a
+         CONTROL change pending):
+         a_watchdog_restores already holds on every clock where the veto has
+         expired and no commit lands, whatever is pending; no new property is
+         needed. This group is the cover that shows the case was driven: a
+         host enable recorded (en_pending, enable value) and not yet
+         committed, while the veto runs out. A watchdog that waits for the
+         pending enable to commit fails a_watchdog_restores on that clock.
+         No assertion, so this group has no PAC cover of its own to pair.
+*/
+
+c_wd_expired_enable_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                               chk_wd_expired && !integrity_OK && dut_en_pending && dut_en_pending_val);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2d (gap group 2, proof of life):
+         While the veto is held every valid write re-marks the watchdog: on
+         the clock after integrity_OK the mark is the timestamp the write
+         completed at. Nothing else about the write matters - not a threshold
+         rejection still flagged in write_rejected from an earlier write, and
+         not a rejection of the threshold bytes of this very transaction. An
+         expiring write is left out (its clock is group 2b's). The old rule
+         only said the mark must not move without a write; this one says it
+         must move with one. The covers need the mark to be stale (different
+         from the live counter), or a mark that was not moved could not be
+         told from one that was.
+*/
+
+property p_veto_write_remarks;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && !spi_enable && integrity_OK && !chk_wd_expired)
+        |=> (dut_wd_mark == $past(timestamp_ms));
+
+endproperty
+
+a_veto_write_remarks: assert property (p_veto_write_remarks)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_veto_write_remarks: valid write under the veto, wd_mark=%0d, counter was %0d",
+      dut_wd_mark, $past(timestamp_ms)));
+
+  end
+
+c_veto_write_stale_mark:     cover property (@(posedge clk) disable iff (!rst_n)
+                               !spi_enable && integrity_OK && !chk_wd_expired
+                               && (dut_wd_mark != timestamp_ms));
+c_veto_write_after_rejected: cover property (@(posedge clk) disable iff (!rst_n)
+                               !spi_enable && integrity_OK && !chk_wd_expired
+                               && (dut_wd_mark != timestamp_ms) && dut_write_rejected && !(|dut_temp_dirty));
+c_veto_write_rejecting:      cover property (@(posedge clk) disable iff (!rst_n)
+                               !spi_enable && integrity_OK && !chk_wd_expired
+                               && (dut_wd_mark != timestamp_ms) && (|dut_temp_dirty) && chk_reject);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2e (gap group 2, aborts are not
+         proof of life):
+         a_veto_mark_moves_only_on_write already holds the mark still on every
+         clock without integrity_OK; no new property is needed. This group is
+         the cover that shows an abort was driven while the mark was stale, so
+         that a mark taken from the aborted write would show as a move. No
+         assertion, so no PAC cover to pair.
+*/
+
+c_veto_abort_stale_mark: cover property (@(posedge clk) disable iff (!rst_n)
+                           !spi_enable && txn_abort && (dut_wd_mark != timestamp_ms));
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
@@ -2388,2 +2388,219 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
+# watchdog (added to the section above; the tests above this line are
+# unchanged):
+#                     group 2 - watchdog_proof_of_life_rejected_writes: valid
+#                               writes under the veto that are rejected, or
+#                               that follow a rejection, still re-mark the
+#                               watchdog
+#                             - watchdog_aborts_are_not_proof_of_life: a
+#                               bad-CRC write and a cut write, each with the
+#                               counter moved since the mark
+#                             - watchdog_expires_on_write_clock: the veto runs
+#                               out on the clock a valid write completes
+#                             - watchdog_expires_with_enable_pending: the veto
+#                               runs out while an enable write waits for its CRC
+# ==============================================================================
+
+
+@cocotb.test()
+async def watchdog_proof_of_life_rejected_writes(dut):
+
+    """
+    Purpose: Closes gap group 2 (proof of life from rejected writes). Under a
+             keyed disable every CRC-valid write re-marks the watchdog, also
+             one whose threshold bytes are rejected and one that follows a
+             rejection still flagged in write_rejected. The counter moves
+             between the writes, so each mark differs from the one before:
+               - a threshold write without the write key at +2000 ms: the
+                 transaction's own threshold is rejected
+               - a SCRATCH write at +4000 ms, with write_rejected still set
+                 from the write before
+             Then the counter goes to 1 ms short of the timeout after the
+             last write: the veto must still be held (a mark left at an
+             earlier write would have expired by then), and one ms later it
+             must be released. a_veto_write_remarks sees the mark at each
+             write; the scoreboard compares the veto with the model.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    t_disable = 1000
+    await set_timestamp(dut, model, t_disable)
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await scoreboard_check(dut, model)
+
+    t_rejected = t_disable + 2000
+    await set_timestamp(dut, model, t_rejected)
+    await spi_write(dut, ADDR_TRIP_RUN, [10])
+    model.apply_write(ADDR_TRIP_RUN, [10])
+    await scoreboard_check(dut, model)
+
+    t_after_rejection = t_rejected + 2000
+    await set_timestamp(dut, model, t_after_rejection)
+    await spi_write(dut, ADDR_SCRATCH, [0x5A])
+    model.apply_write(ADDR_SCRATCH, [0x5A])
+    await scoreboard_check(dut, model)
+
+    await set_timestamp(dut, model, t_after_rejection + WD_TIMEOUT_MS - 1)
+    await scoreboard_check(dut, model)
+
+    await set_timestamp(dut, model, t_after_rejection + WD_TIMEOUT_MS)
+    await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def watchdog_aborts_are_not_proof_of_life(dut):
+
+    """
+    Purpose: Closes gap group 2 (an aborted write as proof of life). Under a
+             keyed disable, a write with a bad CRC at +2000 ms and a write cut
+             in the middle of a byte at +3500 ms are both aborted. The counter
+             has moved since the mark each time, so a mark taken from an
+             aborted write would be seen to move
+             (a_veto_mark_moves_only_on_write) and would push the release past
+             the timeout from the keyed disable, which the scoreboard sees: at
+             the timeout after the DISABLE (not after the aborts) the veto
+             must be released and wd_restored set.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    t_disable = 1000
+    await set_timestamp(dut, model, t_disable)
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await scoreboard_check(dut, model)
+
+    await set_timestamp(dut, model, t_disable + 2000)
+    await spi_write(dut, ADDR_SCRATCH, [0xA5], corrupt_crc=True)
+    model.apply_write(ADDR_SCRATCH, [0xA5], crc_ok=False)
+    await scoreboard_check(dut, model)
+
+    cut_frame = build_write_frame(ADDR_SCRATCH, [0x33])
+    await set_timestamp(dut, model, t_disable + 3500)
+    await spi_transfer(dut, cut_frame, stop_after_bits=13)
+    model.apply_frame(cut_frame, bits_sent=13)
+    await scoreboard_check(dut, model)
+
+    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS)
+    await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def watchdog_expires_on_write_clock(dut):
+
+    """
+    Purpose: Closes gap group 2 (expiry on the clock of a valid write). Under
+             a keyed disable the counter is left 1 ms short of the timeout,
+             then a SCRATCH write is sent and timestamp_ms is moved to the
+             timeout on the falling edge inside the clock integrity_OK is up.
+             On that clock the veto has expired against the mark it had before
+             the write, so spi_enable must go high and wd_restored be set; the
+             write's own re-mark must not hide the expiry. The model is told
+             the same, in that order. a_watchdog_restores_on_write_clock sees
+             the clock; the scoreboard compares the result with the model.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    t_disable = 1000
+    await set_timestamp(dut, model, t_disable)
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS - 1)
+    await scoreboard_check(dut, model)
+
+    t_expiry = t_disable + WD_TIMEOUT_MS
+    pulse_seen = [False]      # a one-item list, so the watcher below can update it
+
+    async def move_counter_on_commit():
+        await RisingEdge(dut.spi_integrity_ok)
+        await FallingEdge(dut.clk)
+        pulse_seen[0] = int(dut.spi_integrity_ok.value) == 1
+        dut.timestamp_ms.value = t_expiry
+
+    cocotb.start_soon(move_counter_on_commit())
+    await spi_write(dut, ADDR_SCRATCH, [0x5A])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert pulse_seen[0], "the counter was not moved inside the integrity_OK clock"
+
+    # the write was judged against the old mark, the expiry against the old
+    # mark too: the veto is released whatever the write's own mark
+    model.apply_write(ADDR_SCRATCH, [0x5A])
+    model.spi_enable  = 1
+    model.wd_restored = 1
+    model.advance_time(t_expiry)
+
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 1, "the veto was not released on the clock of a valid write"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def watchdog_expires_with_enable_pending(dut):
+
+    """
+    Purpose: Closes gap group 2 (expiry with a CONTROL change pending). Under
+             a keyed disable a write [CONTROL = enable, one more byte] is
+             clocked up to three bits into its CRC byte: the enable byte has
+             reached reg_file and waits for the commit (en_pending set, the
+             veto still held). There timestamp_ms is moved to the timeout
+             after the keyed disable. The watchdog must release the veto and
+             set wd_restored at once, not wait for the pending enable to
+             commit. The frame is then finished and the scoreboard compares
+             every register with the model (the enable leaves wd_restored
+             alone). a_watchdog_restores sees the clock after the move.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    t_disable = 1000
+    await set_timestamp(dut, model, t_disable)
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await scoreboard_check(dut, model)
+
+    enable_data = [0x01, 0x00]
+    frame = build_write_frame(ADDR_CONTROL, enable_data)
+    frame_bits = ai_bits(frame)
+
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, frame_bits[:8 * (len(enable_data) + 1) + 3])
+
+    enable_pending = int(dut.u_reg_file.en_pending.value)
+    assert enable_pending == 1, "the enable write has not reached reg_file, the situation was not reached"
+    spi_enable_before = int(dut.spi_enable.value)
+    assert spi_enable_before == 0, "the veto is not held before the timeout"
+
+    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS)
+
+    # set_timestamp returns on a rising edge; go back to a falling edge so the
+    # frame's SCK and MOSI never change on a rising edge
+    await FallingEdge(dut.clk)
+
+    spi_enable_level = int(dut.spi_enable.value)
+    restored_level   = int(dut.u_reg_file.wd_restored.value)
+    assert spi_enable_level == 1, "the veto was not released while the enable was pending"
+    assert restored_level == 1, "wd_restored was not set while the enable was pending"
+
+    await ai_send_bits(dut, frame_bits[8 * (len(enable_data) + 1) + 3:])
+    # CS_n may rise only after SCK has been low for a half-period
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    model.apply_write(ADDR_CONTROL, enable_data)
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: I did not run the simulation, so the fix is unverified. The only change is in out/tb_additions/test_host_if.py, in watchdog_expires_with_enable_pending. It waits a half-period of SCK, using the Timer already imported in the file, before raising CS_n. Nothing else changed, and the checker file in out/sva is untouched.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 18 turns, 845128 in / 34947 out, $0.919; attempt 2: 10 turns, 143600 in / 3234 out, $0.12; attempt 3: 7 turns, 95955 in / 2120 out, $0.099

Testbench on the real RTL with the new checkers: survived, 99 SVA covers hit.
