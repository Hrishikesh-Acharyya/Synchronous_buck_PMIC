# Gap closure for `reg_file` - 2026-12-07 - commit caaab81

Scratch run: `2026-12-07_125749_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.968.SDL.1, reg_file.968.SIB.1, reg_file.968.CST.1, reg_file.971.AIM.164, reg_file.971.AIM.287, reg_file.985.AIM.160, reg_file.985.AIM.178, reg_file.985.AIM.201, reg_file.990.AIM.303, reg_file.990.AIM.71 | checker_and_stimulus | a_scratch_holds_without_write, c_commit_control_no_scratch, c_commit_threshold_no_scratch |

- group 1: The existing checkers and tests already cover the CONTROL and key mutants (968 SDL/SIB/CST, 971 AIM.164/.287, 990 AIM.71, 985 AIM.178), so I left them alone. Four mutants had no check or no stimulus.

- 985.AIM.160 (stale scratch_temp committed with a CONTROL change): this was the one real checker gap. I added a_scratch_holds_without_write. On a commit with no SCRATCH strobe in the transaction (none before it, none on the commit clock), SCRATCH must be stable on the next clock. It uses the checker's own chk_scr_seen. The new test commit_without_scratch_write stages a different SCRATCH value through a bad-CRC write before each commit that carries no SCRATCH write: CONTROL enable, keyed disable, threshold only, enable. The mutant loads the stale value and the assertion fires.
- 985.AIM.201 (SCRATCH dropped when thresholds are rejected): the existing a_scratch_commits_latest checks the right thing, but nothing drove SCRATCH in the same transaction as a rejected threshold set. The new test scratch_beside_other_commits drives SCRATCH before a no-key threshold, a not-off bank, a partial hiccup_base, and after a refused bank following the wrap.
- 985.AIM.178 (SCRATCH not committed with a CONTROL change pending): scratch_beside_other_commits adds a SCRATCH write with a keyed disable pending and with an enable pending. a_scratch_commits_latest and the scoreboard check the result.
- 990.AIM.303 (DISABLE_KEY strobe on the same clock as the end-of-transaction clear): the new test disable_key_at_stall_boundary sweeps the stall before the last SCK edge of a [0x40][DISABLE_KEY][CRC] frame across the SCK timeout. This puts the key strobe as close to the abort as the bus can. After each row it reads disable_armed through the hierarchy, then writes a plain CONTROL=0x00 that a leaked key would honour. The existing a_no_state_survives_transaction also sees the leak.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -2933,4 +2933,49 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (SCRATCH is moved only by a SCRATCH write: a commit with no SCRATCH write in the transaction leaves it alone)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ai (gap group 1, a commit takes
+         SCRATCH only when SCRATCH was written):
+         On a commit with no SCRATCH write strobe in the transaction (none
+         before it, none on the commit clock itself), SCRATCH is the same on the
+         next clock - whatever else the transaction commits (a CONTROL change,
+         thresholds, or nothing). The register that stages a SCRATCH write keeps
+         its last value after the transaction, including one that was aborted,
+         so a commit that loads it without a pending write puts a stale value
+         into SCRATCH. The covers need a commit with a CONTROL change and one
+         with an accepted threshold set, each with no SCRATCH write in the
+         transaction; the test puts an aborted SCRATCH value of a different
+         value in the staging register before them.
+*/
+
+property p_scratch_holds_without_write;
+
+  @(posedge clk) disable iff (!rst_n)
+    (integrity_OK && !chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH)))
+        |=> $stable(dut_scratch_r);
+
+endproperty
+
+a_scratch_holds_without_write: assert property (p_scratch_holds_without_write)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_scratch_holds_without_write: SCRATCH moved %0h -> %0h at a commit with no SCRATCH write (en_pending=%0b dirty=%0h)",
+      $past(dut_scratch_r), dut_scratch_r, $past(dut_en_pending), $past(dut_temp_dirty)));
+
+  end
+
+c_commit_control_no_scratch:   cover property (@(posedge clk) disable iff (!rst_n)
+                                 integrity_OK && !chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH))
+                                 && dut_en_pending);
+c_commit_threshold_no_scratch: cover property (@(posedge clk) disable iff (!rst_n)
+                                 integrity_OK && !chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH))
+                                 && (|dut_temp_dirty) && !chk_reject);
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
@@ -5040,2 +5040,192 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (SCRATCH beside the
+# other things a transaction commits, and the host disable key meeting the end
+# of a transaction). The staging register of SCRATCH keeps the value of the last
+# SCRATCH write even when that transaction was aborted, so a stale value is
+# put there on purpose before a commit that has no SCRATCH write. A burst runs
+# upward, so a write that must come AFTER a higher address is reached by
+# letting the 7-bit address wrap. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def commit_without_scratch_write(dut):
+
+    """
+    Purpose: Closes gap group 1 (a validated commit that carries no SCRATCH
+             write must leave SCRATCH alone). SCRATCH is set to 0x5A. Before
+             each commit below, a SCRATCH write of another value is sent with a
+             corrupted CRC: it is discarded, but the value stays in the staging
+             register. The commits that follow write no SCRATCH:
+               - CONTROL = enable alone
+               - the host disable key and CONTROL = disable
+               - the write key and one threshold
+               - CONTROL = enable again
+             SCRATCH must still read 0x5A after each. The scoreboard compares
+             every register with the model; a_scratch_holds_without_write sees
+             the stale value land at the clock after the commit.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    async def stale_scratch(value):
+        await spi_write(dut, ADDR_SCRATCH, [value], corrupt_crc=True)
+        model.apply_write(ADDR_SCRATCH, [value], crc_ok=False)
+
+    await ai_sequence_row(dut, model, "SCRATCH committed", ADDR_SCRATCH, [0x5A])
+
+    await stale_scratch(0xA5)
+    await ai_sequence_row(dut, model, "CONTROL = enable alone", ADDR_CONTROL, [0x01])
+    assert model.scratch == 0x5A, "the model lost SCRATCH, the situation was not built"
+
+    await stale_scratch(0x3C)
+    await ai_sequence_row(dut, model, "keyed disable alone", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+
+    await stale_scratch(0xC3)
+    await ai_threshold_row(dut, model, "write key and one threshold alone", SUP_S_OFF,
+                           ADDR_WRITE_KEY, [WRITE_KEY, 9], "accepted")
+
+    await stale_scratch(0x81)
+    await ai_sequence_row(dut, model, "CONTROL = enable, again", ADDR_CONTROL, [0x01])
+    assert model.scratch == 0x5A, "the model lost SCRATCH, the situation was not built"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def scratch_beside_other_commits(dut):
+
+    """
+    Purpose: Closes gap group 1 (a validated SCRATCH write is committed whatever
+             else the same transaction holds). Rows, each a burst whose
+             SCRATCH value differs from the one before:
+               - SCRATCH, then trip_run with a wrong value at the write key
+                 (0x4F): the threshold is refused for want of a key
+               - SCRATCH, the write key and a bank with hiccup_base one count
+                 higher in S_RUN: refused outside S_OFF
+               - SCRATCH, the write key and two bytes of hiccup_base: refused as
+                 partial
+               - the write key and the same S_RUN bank first, then after the
+                 wrap SCRATCH: SCRATCH comes after the refused set
+               - SCRATCH, the host disable key and CONTROL = disable: the
+                 pending disable and SCRATCH are committed together
+               - SCRATCH and CONTROL = enable: the same with an enable
+             The scoreboard reads SCRATCH back after each row and the converter
+             level is checked for the last two; a_scratch_commits_latest sees a
+             SCRATCH write that is dropped, at the clock after the commit.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    # SCRATCH first, then no key and trip_run: the byte at 0x4F is 0x00
+    no_key_frame = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN, {ADDR_SCRATCH: 0x6B, ADDR_TRIP_RUN: 9})
+    await ai_threshold_row(dut, model, "SCRATCH, then a threshold with no key", SUP_S_OFF,
+                           ADDR_SCRATCH, no_key_frame, "no_key")
+    assert model.scratch == 0x6B, "the model did not take SCRATCH"
+
+    # SCRATCH first, then the key and a bank that moves hiccup_base while running
+    running_values = {ADDR_SCRATCH: 0x7C, ADDR_WRITE_KEY: WRITE_KEY}
+    for index, byte in enumerate(ai_bank_bytes(model, hiccup_base=model.thresholds["hiccup_base"] + 1)):
+        running_values[ADDR_TRIP_RUN + index] = byte
+    not_off_frame = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN + 10, running_values)
+    await ai_threshold_row(dut, model, "SCRATCH, then a refused bank in S_RUN", SUP_S_RUN,
+                           ADDR_SCRATCH, not_off_frame, "not_off")
+    assert model.scratch == 0x7C, "the model did not take SCRATCH"
+
+    # SCRATCH first, then the key and two of the three hiccup_base bytes
+    partial_frame = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN + 5,
+                                  {ADDR_SCRATCH: 0x8D, ADDR_WRITE_KEY: WRITE_KEY,
+                                   ADDR_TRIP_RUN + 4: 0x11, ADDR_TRIP_RUN + 5: 0x22})
+    await ai_threshold_row(dut, model, "SCRATCH, then a partial hiccup_base", SUP_S_OFF,
+                           ADDR_SCRATCH, partial_frame, "partial")
+    assert model.scratch == 0x8D, "the model did not take SCRATCH"
+
+    # the refused bank first, SCRATCH after the wrap
+    late_values = dict(running_values)
+    late_values[ADDR_SCRATCH] = 0xE1
+    late_frame = ai_span_frame(ADDR_WRITE_KEY, ADDR_SCRATCH, late_values)
+    await ai_threshold_row(dut, model, "a refused bank, then SCRATCH", SUP_S_RUN,
+                           ADDR_WRITE_KEY, late_frame, "not_off")
+    assert model.scratch == 0xE1, "the model did not take SCRATCH"
+
+    # SCRATCH with a pending CONTROL change, up to 0x41
+    disable_frame = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL,
+                                  {ADDR_SCRATCH: 0x2D, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00})
+    await ai_sequence_row(dut, model, "SCRATCH with a pending keyed disable", ADDR_SCRATCH, disable_frame)
+    assert model.scratch == 0x2D, "the model did not take SCRATCH"
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the pending disable was not committed with SCRATCH"
+
+    enable_frame = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL, {ADDR_SCRATCH: 0xD2, ADDR_CONTROL: 0x01})
+    await ai_sequence_row(dut, model, "SCRATCH with a pending enable", ADDR_SCRATCH, enable_frame)
+    assert model.scratch == 0xD2, "the model did not take SCRATCH"
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 1, "the pending enable was not committed with SCRATCH"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def disable_key_at_stall_boundary(dut):
+
+    """
+    Purpose: Closes gap group 1 (the host disable key meets the end of the
+             transaction: no key outlives it). spi_slave strobes a data byte
+             when the byte after it completes, so a write [command 0x40][disable
+             key][CRC] strobes the key on the last SCK edge of the CRC. That
+             edge is delayed by stalls of 60 to 90 clocks, which straddle the
+             SCK timeout, so the strobe of the key has the chance to meet the
+             end of the transaction (an abort) as near as the bus can bring it.
+             What each row did is read from the pulses of txn_abort and the
+             model is told that. After each row the test reads that the key is
+             not armed, then writes a plain CONTROL = 0x00 that a leaked key
+             would honour (the converter would go off), and the scoreboard
+             compares every register. a_no_state_survives_transaction sees a
+             key that wins over the end of the transaction, at the next clock.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    abort_pulses = [0]      # a one-item list, so the watcher below can update it
+
+    async def count_abort_pulses():
+        while True:
+            await RisingEdge(dut.spi_abort)
+            abort_pulses[0] = abort_pulses[0] + 1
+
+    cocotb.start_soon(count_abort_pulses())
+
+    frame = build_write_frame(ADDR_DISABLE_KEY, [DISABLE_KEY])      # 24 bits
+    last_bit = 8 * len(frame) - 1
+
+    for stall_clks in AI_STALL_CLKS:
+        dut._log.info(f"disable key stall boundary row: {stall_clks} clocks before the last bit")
+        pulses_before = abort_pulses[0]
+
+        await spi_transfer(dut, frame, pause_after_bits=last_bit,
+                           pause_ns=stall_clks * CLK_PERIOD_NS)
+        await ClockCycles(dut.clk, IDLE_CLKS)
+
+        pulses = abort_pulses[0] - pulses_before
+        assert pulses in (0, 1), f"{stall_clks} clocks: {pulses} txn_abort pulses for one frame"
+        if pulses == 1:
+            model.apply_abort()
+        else:
+            model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY])
+
+        armed_level = int(dut.u_reg_file.disable_armed.value)
+        assert armed_level == 0, f"{stall_clks} clocks: the disable key is still armed after the transaction"
+
+        await ai_sequence_row(dut, model, f"{stall_clks} clocks: plain CONTROL = 0x00 afterwards",
+                              ADDR_CONTROL, [0x00])
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == 1, f"{stall_clks} clocks: a key outlived the transaction, the plain disable was honoured"
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was compiled or simulated, so none of this is verified. The simulator decides.

- I added no new assertion for the CONTROL, key and abort mutants (968, 971, 990.AIM.71). Earlier passes already added a_control_write_spends_disable_key, a_control_write_keeps_write_key, a_control_clear_bit_ignored_without_key and a_no_state_survives_transaction, plus the tests keys_armed_then_aborted and control_writes_order_in_one_transaction. Those cover the mutants, so I judged the gap list stale for them. If `make close_mutate` shows any of them still alive, tell me which one and I will look at it.
- 990.AIM.303 depends on the disable-key strobe landing on the abort clock. disable_key_at_stall_boundary reuses the stall range of write_strobe_at_stall_boundary (60-69 and 81-90 clocks, leaving out 70-80). I can't confirm from here that any row lands the strobe exactly on that clock. If the mutant survives, the clock is probably not reachable in that range and the case should be reported as needs_stimulus.
- The new covers c_commit_control_no_scratch and c_commit_threshold_no_scratch are hit by ordinary control-only and threshold-only commits, which existing tests and the new tests already drive.
- Nothing in the checker can see scratch_temp. The stale value is therefore staged on purpose through bad-CRC SCRATCH writes, and the check is on SCRATCH itself.
- The new checker section is inserted just before `endmodule`, and the new tests are appended below the last existing group-1 block of the AI-written section. No existing line was changed.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 21 turns, 1283633 in / 27744 out, $0.944

Testbench on the real RTL with the new checkers: survived, 185 SVA covers hit.
