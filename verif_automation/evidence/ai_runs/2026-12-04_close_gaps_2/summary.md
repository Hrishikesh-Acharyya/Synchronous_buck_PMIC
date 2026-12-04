# Gap closure for `reg_file` - 2026-12-04 - commit 44a7f2f

Scratch run: `2026-12-04_011447_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1, reg_file.571.SIB.1 | checker_and_stimulus | - |
| 2 | reg_file.292.CSK.1, reg_file.292.SDL.1, reg_file.292.CST.1, reg_file.619.CSK.1 | stimulus_added | reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset |

- group 1: Unchanged from the previous attempt. The refusal concerned only the group 2 test.

- group 2: The refusal was a scoreboard mismatch at 0x1B: the DUT's bus-error counter read 1 and the fresh model read 0. The cause was in my test. Each of the three frames is aborted by reset, which counts one abort, and rounds 2 and 3 started a fresh model while the DUT still held that count from the earlier round. Each round now begins with a clean reset through ai_reset_cycle with CS_n high, so the DUT counter and the fresh model both start at zero. The mid-frame reset, the checks on the pending-state signals and the snapshot, and the scoreboard comparison are as before. I haven't run the gate on this change.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1310,4 +1310,44 @@
 */
 
+// Gap closure: groups 2 of the reg_file gap decisions
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2a (gap group 2, reset):
+         The timestamp snapshot is zero while rst_n is low. a_reset_values
+         lists every other register but not this one, so a snapshot that is
+         not cleared by reset, or is set to all ones, was never seen. The
+         covers need a reset that arrives with a non-zero snapshot, and a
+         reset that arrives in the middle of a transaction (dirty bits, a key
+         armed, a CONTROL or SCRATCH change pending), which only the stimulus
+         of the closure tests produces. a_reset_values then sees every one of
+         those registers on the clock after rst_n falls.
+*/
+
+property p_snapshot_reset;
+
+  @(posedge clk)
+    (!rst_n) |-> (dut_timestamp_snap == '0);
+
+endproperty
+
+a_snapshot_reset: assert property (p_snapshot_reset)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_snapshot_reset: timestamp_snap = %0h while rst_n is low, expected 0", dut_timestamp_snap));
+
+  end
+
+c_reset_with_stale_snapshot: cover property (@(posedge clk)
+                               $past(rst_n) && !rst_n && ($past(dut_timestamp_snap) != '0));
+c_reset_mid_transaction:     cover property (@(posedge clk)
+                               $past(rst_n) && !rst_n
+                               && (($past(dut_temp_dirty) != '0) || $past(dut_unlock_armed)
+                                   || $past(dut_en_pending) || $past(dut_scratch_pending)));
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
@@ -2069,2 +2069,188 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests, group 2 of the reg_file gap decisions (added to the section
+# above; the tests above this line are unchanged):
+#                     group 2 - reset_mid_transaction_reg_file: rst_n pulled in
+#                               the middle of a frame with dirty bits and the
+#                               write key armed, a pending disable, and a
+#                               pending SCRATCH plus CONTROL write, after a
+#                               run that left every register away from its
+#                               reset value
+#                             - time_before_first_snapshot_after_reset: the
+#                               address passes the TIME bytes in a write after
+#                               a reset, before any read took a snapshot
+# ==============================================================================
+
+
+async def ai_dirty_baseline(dut, model, released):
+
+    """
+    Purpose: Take reg_file away from its reset value in the registers the
+             closure resets are meant to clear: a threshold changed, SCRATCH
+             written, a keyed disable (veto held, spi_enable low), a non-zero
+             timestamp with a TIME burst read so the snapshot is non-zero. The
+             bus-error counter is left at zero, so the one abort counted after
+             each reset is the only one the model expects. With released the
+             watchdog has also expired, so wd_restored is set and spi_enable is
+             high again. The model is told the same and the scoreboard checks
+             the result.
+    """
+    ai_time = 0x13579B
+
+    await set_timestamp(dut, model, ai_time)
+    for address, data, crc_ok in [(ADDR_WRITE_KEY,   [WRITE_KEY, 0x09],    True),
+                                  (ADDR_SCRATCH,     [0x77],               True),
+                                  (ADDR_TRIP_RUN,    [0x0A],               True),
+                                  (ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],  True)]:
+        await spi_write(dut, address, data, corrupt_crc=not crc_ok)
+        model.apply_write(address, data, crc_ok=crc_ok)
+
+    if released:
+        await set_timestamp(dut, model, ai_time + WD_TIMEOUT_MS)
+
+    expected = model.predict_reads(ADDR_TIME_0, 3)
+    time_read = await spi_read(dut, ADDR_TIME_0, 3)
+    assert time_read == expected, f"baseline TIME burst: DUT {[hex(b) for b in time_read]}, model {[hex(b) for b in expected]}"
+    await scoreboard_check(dut, model)
+
+    assert int(dut.u_reg_file.timestamp_snap.value) != 0, "baseline: the timestamp snapshot is still zero"
+
+
+async def ai_reset_in_frame(dut, label, address, data, released, in_play):
+
+    """
+    Purpose: One reset in the middle of a write frame. After the baseline, the
+             frame is clocked up to three bits into its CRC byte (every data
+             byte but the last has reached reg_file), the pending state named in
+             in_play is checked to be there, then rst_n is pulled. Afterwards
+             the snapshot is zero, CS_n is still low, and the registers match a
+             fresh model: a reset that leaves a register alone shows as a
+             difference, and a_reset_values / a_snapshot_reset see it while
+             rst_n is low.
+    """
+    # clean start: an earlier round left one counted abort in the DUT, and the
+    # fresh model below starts at zero, so reset the bus-error counter first
+    await FallingEdge(dut.clk)
+    await ai_reset_cycle(dut, f"{label}: clean start")
+
+    model = RegfileModel()
+    await ai_dirty_baseline(dut, model, released)
+
+    frame = build_write_frame(address, data)
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, ai_bits(frame)[:8 * (len(data) + 1) + 3])
+
+    for signal_name in in_play:
+        level = int(getattr(dut.u_reg_file, signal_name).value)
+        assert level != 0, f"{label}: {signal_name} is 0 just before the reset, the situation was not reached"
+
+    await ai_reset_cycle(dut, label)
+
+    snapshot = int(dut.u_reg_file.timestamp_snap.value)
+    assert snapshot == 0, f"{label}: timestamp_snap = {snapshot:#x} after reset, expected 0"
+    for signal_name in in_play:
+        level = int(getattr(dut.u_reg_file, signal_name).value)
+        assert level == 0, f"{label}: {signal_name} = {level:#x} after reset, expected 0"
+
+    # the fresh model starts at timestamp 0, like the reset snapshot
+    await set_timestamp(dut, RegfileModel(), 0)
+    await ai_cs_low_aftermath(dut, label)
+
+
+@cocotb.test()
+async def reset_mid_transaction_reg_file(dut):
+
+    """
+    Purpose: Closes gap group 2 (reset applied only at time zero). Three
+             resets, each in the middle of a frame and each after a run that
+             left thresholds, SCRATCH, the veto, wd_restored and the
+             timestamp snapshot away from their
+             reset values:
+               - from the write key 0x4F: key armed, trip_run, trip_ss and
+                 max_strikes staged (dirty bits), veto held
+               - from the disable key 0x40: a keyed disable pending in CONTROL
+                 while the watchdog has restored spi_enable
+               - from SCRATCH 0x03, 64 bytes: a SCRATCH write and an enable
+                 write to CONTROL both pending, veto held
+             Each reset releases with CS_n low, so the aborted frame is
+             counted once. a_reset_values and a_snapshot_reset check the
+             registers while rst_n is low; here the same registers are read
+             back through the scoreboard against a fresh model.
+    """
+    failures_before = await start_test(dut)
+
+    await ai_reset_in_frame(dut, "reset with dirty bits and the write key armed",
+                            ADDR_WRITE_KEY, [WRITE_KEY, 0x05, 0x07, 0x02, 0x09],
+                            False, ["unlock_armed", "temp_dirty"])
+
+    await ai_reset_in_frame(dut, "reset with a disable pending",
+                            ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
+                            True, ["en_pending", "wd_restored"])
+
+    await ai_reset_in_frame(dut, "reset with SCRATCH and CONTROL pending",
+                            ADDR_SCRATCH, [0x33] + [0x00] * 61 + [0x01, 0x00],
+                            False, ["scratch_pending", "en_pending"])
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def time_before_first_snapshot_after_reset(dut):
+
+    """
+    Purpose: Closes gap group 2 (a TIME byte before the first snapshot after a
+             reset). After a run that left the snapshot non-zero, reset with
+             the bus idle and the live counter still non-zero, then write 29
+             bytes from 0x00: the address passes 0x18, 0x19 and 0x1A with no
+             read ever started, so the read mux shows the snapshot itself, which
+             reset must have cleared. The falling-edge watcher below requires
+             0x00 on those three addresses and fails the test if it never saw
+             one of them.
+    """
+    failures_before = await start_test(dut)
+
+    model = RegfileModel()
+    await ai_dirty_baseline(dut, model, False)
+
+    await FallingEdge(dut.clk)
+    dut.rst_n.value = 0
+    await ClockCycles(dut.clk, RESET_CLKS)
+    await FallingEdge(dut.clk)
+    dut.rst_n.value = 1
+    await ClockCycles(dut.clk, 3)
+
+    # hits: samples seen with the address on each TIME byte
+    hits = {ADDR_TIME_0: 0, ADDR_TIME_0 + 1: 0, ADDR_TIME_0 + 2: 0}
+    errors = []
+    watching = [True]      # a one-item list, so the watcher below can stop
+
+    async def watch_time_bytes():
+        while watching[0]:
+            await FallingEdge(dut.clk)
+            address = int(dut.spi_addr.value)
+            if address in hits:
+                hits[address] += 1
+                read_value = int(dut.spi_rdata.value)
+                if read_value != 0:
+                    errors.append(f"{address:#04x} read {read_value:#04x} before any snapshot, expected 0x00")
+
+    cocotb.start_soon(watch_time_bytes())
+
+    data = [0x00] * 29
+    await spi_write(dut, 0x00, data)
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    watching[0] = False
+    await FallingEdge(dut.clk)
+
+    assert not errors, "TIME read before the first snapshot: " + "; ".join(errors[:4])
+    for address, count in hits.items():
+        assert count > 0, f"the address never reached {address:#04x} during the write"
+
+    fresh_model = RegfileModel()
+    fresh_model.apply_write(0x00, data)
+    await set_timestamp(dut, fresh_model, 0)
+    await scoreboard_check(dut, fresh_model)
+    await check_sva(dut, failures_before)
```

Agent's note: Only out/tb_additions/test_host_if.py changed in this fix, by an insertion of a clean-start reset at the top of ai_reset_in_frame. No existing line was touched. The checker file is unchanged.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 14 turns, 524259 in / 25826 out, $0.705; attempt 2: 14 turns, 245636 in / 10692 out, $0.267; attempt 3: 9 turns, 123065 in / 2906 out, $0.125

Testbench on the real RTL with the new checkers: survived, 93 SVA covers hit.
