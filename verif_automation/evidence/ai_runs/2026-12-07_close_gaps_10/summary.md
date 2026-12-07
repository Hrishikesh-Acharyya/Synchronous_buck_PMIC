# Gap closure for `reg_file` - 2026-12-07 - commit 7628810

Scratch run: `2026-12-07_160410_close_gaps`. Models: claude-opus-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.260.AIM.316, reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | stimulus_added | fault_clear_alone_after_each_transaction_end (new cocotb test), a_fault_clear_exact (existing), a_fault_clear_on_first_byte (existing), a_key_readbacks (existing; the 570/571 mutants cannot reach it) |
| 2 | reg_file.636.AIM.226, reg_file.742.AIM.76, reg_file.743.AIM.112, reg_file.744.AIM.46, reg_file.745.AIM.113 | unclosable | a_dirty_is_what_was_written (existing), a_write_rejected_matches_decision (existing), a_rejected_commit_changes_nothing (existing), a_multibyte_whole_or_nothing (existing) |

- group 1: reg_file.260.AIM.316: the existing checker already compares fault_reg_read_done with (rd_byte_done && addr == 0x20) on every clock (a_fault_clear_exact), and also names the first-byte case (a_fault_clear_on_first_byte). Three earlier tests already read 0x20 alone and assert exactly one pulse, so any mutant that does what its description says should already be failing. The new test changes what comes just before the one-byte read of 0x20: a committed write, a bad-CRC abort, a read cut inside its first data byte (rd_first with no byte-done), a read cut right after its turnaround, and a read stalled into S_DEAD. Each case runs at the fastest (500 ns) and slowest (1500 ns) random-walk SCK speed. If the RTL keeps first-byte state that a different earlier transaction leaves set, a missing clear shows here, both in the pulse count and in a_fault_clear_exact. The test also checks the byte read against the model and ends with the scoreboard. reg_file.570.AIM.269 and reg_file.571.{CID,SDL,STK,CCS}.1 are NOT closed by this. They only change rdata while addr is 0x4F or 0x40 with disable_armed set, and port stimulus cannot produce that. disable_armed rises only on the clock after the 0x40 strobe, and spi_slave moves the address to 0x41 on that same strobe. The only way the address can leave 0x41 is the next strobe, which is a CONTROL write, and that spends the key (a_control_write_spends_disable_key). The other ways the key ends (integrity_OK, txn_abort, arm-timer lapse, reset) clear it first. key_registers_read_in_short_key_frames already logs any such clock it sees. In the host_if bench these five mutants are equivalent. a_key_readbacks would kill them as soon as the situation occurred, so no new checker can help. Stimulus needed: For 570.AIM.269 and 571.*: disable_armed = 1 while reg_file's addr is 0x40 or 0x4F. This needs reg_file's host port (addr/wr_en/wdata) driven directly, for example by a reg_file-level bench without spi_slave. host_if_wrapper keeps that port internal, and rule 8b forbids writing below the top, so it cannot be written in test_host_if.py.

- group 2: reg_file.636.AIM.226 (the dirty clear loses to a write strobe on the same clock): a_dirty_is_what_was_written models exactly this, because its chk_staged clear wins over wr_en. It fails as soon as wr_en lands on an integrity_OK or txn_abort clock. Port stimulus cannot produce that clock on the real design. spi_slave strobes a byte on the SCK edge that completes the next byte. CS_n may only rise with SCK low, so integrity_OK and a CRC/cut abort always come at least one filtered half-period after the last strobe. The only coincidence is an SCK edge on the clock the SCK timeout fires. write_strobe_at_stall_boundary reports that this window (stall of 70-80 clocks) trips spi_slave_sva's a_dead_entered_at_boundary on the unmodified RTL, so a test that drives it would fail rule 11. reg_file.742.AIM.76 / 743.AIM.112 / 744.AIM.46 / 745.AIM.113: these are already driven and checked as described. multibyte_partial_without_byte_0 sends keyed S_OFF frames that write hiccup_base bytes 1-2, hiccup_base byte 2 alone, clean_run_target bytes 1-2 and clean_run_target byte 2 alone, each wrapped to the key and a trip_run change. keyless_refusal_raises_flag writes each of those bytes alone without the key. If the completeness or any term drops byte 0 or byte 2, the frame is accepted, and a_write_rejected_matches_decision and a_rejected_commit_changes_nothing fail at the commit (the scoreboard disagrees too). There are two possibilities: (a) the mutation record predates those tests or the mutation run does not reach them, or (b) in the RTL these four expressions feed only paths that another, correct term already covers (for example only the off-change or commit enable, while the reject decision uses its own partial test, or only a term that also includes a same-clock wr_en). In case (b) the mutants are equivalent, apart from the end-of-transaction strobe that cannot be driven. Writing another checker would not change either case. Stimulus needed: 636.AIM.226 (and 742-745 if they depend on a same-clock strobe): wr_en together with integrity_OK or txn_abort on one clock. The only port-level way to get this is an SCK edge exactly on spi_slave's timeout clock, and that trips a_dead_entered_at_boundary on the unmodified RTL. To get it otherwise, reg_file's host port must be driven directly (a reg_file-level bench), or the designer must first settle the spi_slave boundary behaviour.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -5575,2 +5575,99 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (a one-byte read of
+# 0x20 as the first read after each other way a transaction can end). The
+# earlier fault-clear tests read 0x20 alone after reset and after complete
+# reads; here the transaction just before it is a committed write, an aborted
+# write, a read cut inside its first data byte, a read cut straight after its
+# turnaround, and a read stalled into S_DEAD, each at two SCK speeds. Added
+# below the earlier switch tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def fault_clear_alone_after_each_transaction_end(dut):
+
+    """
+    Purpose: Closes gap group 1 (a one-byte read of 0x20 alone must clear the
+             fault record), fourth attempt. Whatever the slave and reg_file
+             remember from the transaction before - a commit, an abort, a read
+             that started its first byte (rd_first) and never finished it, a
+             read that reached its turnaround only, a read that went dead -
+             0x20 read as the FIRST and only data byte of the next read must
+             give exactly one fault_reg_read_done pulse and return the top byte
+             of fault_time. Each case runs at the fastest and the slowest SCK
+             speed of the random walk. a_fault_clear_exact and
+             a_fault_clear_on_first_byte see a missing pulse at the port; the
+             pulse count and the byte read are checked here, and the scoreboard
+             compares every register with the model at the end.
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
+    # a fault record whose three bytes all differ, so the byte read is checked too
+    set_status_input(dut, model, "fault_time", 0xA55A3C)
+
+    # read_0x1f: a one-byte read of 0x1F, the byte below the clearing one
+    read_0x1f = [READ_FLAG | (ADDR_FTIME_2 - 1), 0x00, 0x00]
+
+    async def committed_write(half_period_ns):
+        await spi_write(dut, ADDR_SCRATCH, [0x6C], half_period_ns=half_period_ns)
+        model.apply_write(ADDR_SCRATCH, [0x6C])
+
+    async def aborted_write(half_period_ns):
+        await spi_write(dut, ADDR_SCRATCH, [0x93], corrupt_crc=True, half_period_ns=half_period_ns)
+        model.apply_write(ADDR_SCRATCH, [0x93], crc_ok=False)
+
+    async def read_cut_in_first_byte(half_period_ns):
+        await spi_transfer(dut, read_0x1f, half_period_ns=half_period_ns, stop_after_bits=19)
+        model.apply_frame(read_0x1f, bits_sent=19)
+
+    async def read_cut_after_turnaround(half_period_ns):
+        await spi_transfer(dut, read_0x1f, half_period_ns=half_period_ns, stop_after_bits=16)
+        model.apply_frame(read_0x1f, bits_sent=16)
+
+    async def read_stalled_dead(half_period_ns):
+        await spi_transfer(dut, read_0x1f, half_period_ns=half_period_ns,
+                           pause_after_bits=20, pause_ns=SCK_PAUSE_NS)
+        model.apply_frame(read_0x1f, dead_after_bits=20)
+
+    # (description, the transaction before the read of 0x20)
+    preambles = [
+        ("after a committed write",          committed_write),
+        ("after an aborted write",           aborted_write),
+        ("after a read cut in its byte",     read_cut_in_first_byte),
+        ("after a read cut at turnaround",   read_cut_after_turnaround),
+        ("after a read stalled into S_DEAD", read_stalled_dead),
+    ]
+
+    expected_byte = model.predict_read(ADDR_FTIME_2)
+
+    for half_period_ns in (SCK_HALF_PERIODS[0], SCK_HALF_PERIODS[-1]):
+        for description, preamble in preambles:
+            dut._log.info(f"0x20 alone {description}, SCK half period {half_period_ns} ns")
+            await preamble(half_period_ns)
+            await ClockCycles(dut.clk, IDLE_CLKS)
+
+            before = pulse_count[0]
+            read_data = await spi_read(dut, ADDR_FTIME_2, 1, half_period_ns=half_period_ns)
+            await ClockCycles(dut.clk, IDLE_CLKS)
+            seen = pulse_count[0] - before
+
+            assert seen == 1, \
+                f"0x20 alone {description} ({half_period_ns} ns): {seen} clear pulse(s), expected 1"
+            assert read_data[0] == expected_byte, \
+                f"0x20 alone {description} ({half_period_ns} ns): read {read_data[0]:#04x}, expected {expected_byte:#04x}"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: Short version: I added one test aimed at the fault-record mutant (group 1, 260). I did not change the checker, and I don't think the other 10 mutants can be closed from here.

What I wrote: one new cocotb test, `fault_clear_alone_after_each_transaction_end`. It is appended at the end of `out/tb_additions/test_host_if.py` under its own section comment, the same way the earlier closure runs added theirs, and no existing line is changed. It uses only the suite's own helpers and drives only the top-level ports. I did not write `out/sva/reg_file_sva.sv` and `out/pkg_request.md` is not needed. Every situation these gaps describe is already checked in the current checker: `a_fault_clear_exact`, `a_fault_clear_on_first_byte`, `a_key_readbacks`, `a_dirty_is_what_was_written` and `a_write_rejected_matches_decision`, plus the threshold-reject checks. Nothing has been run yet; `make close_mutate` will show whether the new test kills 260.

Things for you to look at:

1. **Most of these mutants should already be dead.** The repository already has tests that drive what the descriptions say, with checks that should fail on them:
   - 260: `fault_clear_first_byte` and `fault_clear_alone_at_each_speed` read 0x20 alone and assert exactly one clear pulse.
   - 742-745: `multibyte_partial_without_byte_0` and `keyless_refusal_raises_flag` write hiccup_base and clean_run_target without byte 0, and byte 2 alone.
   
   If these mutants still survive `make mutate` on the current tree, check two things. First, whether the mutation run reaches the tests at the end of `test_host_if.py` (a per-mutant time limit, for example). Second, whether the RTL builds these terms in a way that makes the mutants equivalent.

2. **570.AIM.269 and 571.\* can't be reached through the SPI pins, so they are equivalent in this bench.** disable_armed is set only on the clock after the 0x40 write strobe, and that same strobe moves spi_slave's address to 0x41. The next strobe is a CONTROL write, which always spends the key. So the address is never 0x40 or 0x4F while the disable key is armed. Killing them needs a reg_file-level bench that drives the host port directly, or you can record them as equivalent.

3. **636.AIM.226 can't be driven on the real design without failing another checker.** It needs a write strobe on the same clock as integrity_OK or txn_abort. The only port-level way to get that is an SCK edge exactly on spi_slave's timeout clock. According to `write_strobe_at_stall_boundary`, that trips spi_slave_sva's `a_dead_entered_at_boundary` on the unmodified RTL. Either spi_slave or that check may need your decision before this gap can be closed. An `rtl_change_requests.md` entry is yours to make if you think it is warranted.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 30 turns, 2520834 in / 39934 out, $2.879

Testbench on the real RTL with the new checkers: survived, 195 SVA covers hit.
