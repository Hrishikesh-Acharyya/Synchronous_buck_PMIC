# Gap closure for `reg_file` - 2026-12-07 - commit 19305c2

Scratch run: `2026-12-07_163900_close_gaps`. Models: claude-opus-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.866.AIM.200, reg_file.868.AIM.364, reg_file.868.CSK.1 | checker_and_stimulus | c_keyed_commit_trip_run_unwritten, c_keyed_commit_trip_ss_no_trip_run, c_off_only_accepted_after_refusal, c_off_only_writeback_after_refusal, keyed_commit_without_trip_run (cocotb), off_only_acceptance_clears_refusal (cocotb) |
| 2 | reg_file.948.AIM.285, reg_file.951.AIM.17, reg_file.952.AIM.294, reg_file.952.AIM.83, reg_file.990.AIM.303, reg_file.991.AIM.292, reg_file.992.AIM.324, reg_file.994.AIM.323 | unclosable | - |

- group 1: The assertions that see all three mutants are already in the checker. a_only_written_thresholds_change catches a trip_run commit when temp_dirty[0] is clear (868.CSK.1, 868.AIM.364). a_write_rejected_matches_decision catches write_rejected still high after an accepted commit (866.AIM.200). What was missing was a keyed transaction that does not write trip_run. Every earlier keyed frame starts at the write key 0x4F and runs upward through 0x50, so it always writes trip_run, which is a live threshold. The new tests start the frame at the first byte of a higher register (0x51/52/53/54/57/58) and let the 7-bit address wrap, so the write key at 0x4F is the last data byte. spi_slave writes it to reg_file when the CRC byte completes, before integrity_OK. keyed_commit_without_trip_run first sends a refused keyless trip_run write with a different value, which leaves a stale value in the trip_run staging register. It then sends the wrapped keyed frame in S_OFF. The model says the frame is accepted and leaves trip_run alone. Each mutant commits the stale value, so a_only_written_thresholds_change, the scoreboard and a direct trip_run port check all fail. off_only_acceptance_clears_refusal sets write_rejected with a keyless refusal. It then sends wrapped keyed frames that write only the S_OFF-only registers (0x54, 0x57 and 0x58 onward): changes in S_OFF, and write-backs of the current values in S_RUN. Both are accepted, so write_rejected must clear. The 866.AIM.200 mutant leaves it set, so a_write_rejected_matches_decision, the scoreboard's STATUS bit 7 and a direct read of write_rejected all fail. The four new covers record that each of these situations is driven.

- group 2: No checker was added. The existing assertions would already catch every one of these mutants if the situation were driven: a_disable_key_falls_known_ways (948.AIM.285, 952.AIM.83), a_wrong_disable_key_disarms (951.AIM.17), a_write_key_arms (952.AIM.294) and a_no_state_survives_transaction (990.AIM.303, 991.AIM.292, 992.AIM.324, 994.AIM.323). The situations cannot be reached from the host_if top. (a) 285, 17, 294 and 83 each need disable_armed to be set while a write lands on SCRATCH, 0x4F or 0x40 again. In the host_if top, reg_file's write port is driven only by spi_slave, which writes one byte per address, rising by one each byte. So the next write after the disable key at 0x40 is always CONTROL at 0x41, which uses up the key (a_control_write_spends_disable_key). If the frame ends at 0x40 instead, the end pulse clears the key. Every way a frame can end produces integrity_OK or txn_abort. (b) 303, 292, 324 and 323 need a write strobe (wr_en) on the same clock as integrity_OK or txn_abort. spi_slave strobes a data byte on the last SCK edge of the next byte. A byte-boundary end (integrity_OK, or an abort for a bad CRC) comes at least one filtered SCK half-period later, because CS_n may only move while SCK is low (a_cs_moves_with_sck_low). A CS_n rise mid-byte comes even later. An SCK-timeout abort meets a strobe only when an SCK edge lands on the timeout clock. That is the 70-80 clock stall window, where spi_slave's own a_dead_entered_at_boundary already fails on the real design, and the existing stall-boundary tests deliberately skip it. Writing a test there would fail check_sva on the unmodified RTL. Stimulus needed: Only a reg_file-level harness that drives addr/wr_en/wdata/integrity_OK/txn_abort directly can reach these, for example: wr_en to 0x40 with DISABLE_KEY_ID, then wr_en to 0x03, 0x4F or 0x40 (wrong value) before any CONTROL write; or wr_en to 0x40, 0x4F, 0x41 or 0x03 on the same clock as integrity_OK or txn_abort. The existing assertions would then kill all eight mutants. The SCK-timeout route through spi_slave first needs the a_dead_entered_at_boundary disagreement resolved by the designer.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -3147,4 +3147,44 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (keyed commits that leave trip_run unwritten, and an S_OFF-only acceptance after a refusal)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1aj (gap group 1, a keyed commit
+         that does not write trip_run, and an accepted commit of S_OFF-only
+         registers alone): no new assertion. a_only_written_thresholds_change
+         already demands that trip_run stays put at a commit whose trip_run
+         temp is not dirty, and a_write_rejected_matches_decision already
+         demands that write_rejected falls at every accepted commit with a
+         dirty bit. What was missing was a transaction that reaches them:
+         every keyed frame so far ran upward from the write key at 0x4F and
+         so always wrote trip_run (0x50), a live threshold. The closure tests
+         start the frame above trip_run and let the 7-bit address wrap round
+         to the write key, so the key is the last byte. These covers state
+         that each situation is now driven:
+           - an accepted keyed commit with trip_run unwritten, and one that
+             wrote trip_ss without trip_run (the test puts a stale, different
+             trip_run value in the staging temp first, with a refused write)
+           - write_rejected high from a refusal, then an accepted commit that
+             wrote only S_OFF-only registers, in S_OFF (a change) and outside
+             S_OFF (a write-back of the live values)
+*/
+
+c_keyed_commit_trip_run_unwritten:   cover property (@(posedge clk) disable iff (!rst_n)
+                                       integrity_OK && dut_unlock_armed && !chk_reject
+                                       && !dut_temp_dirty[0] && (|dut_temp_dirty));
+c_keyed_commit_trip_ss_no_trip_run:  cover property (@(posedge clk) disable iff (!rst_n)
+                                       integrity_OK && dut_unlock_armed && !chk_reject
+                                       && dut_temp_dirty[1] && !dut_temp_dirty[0]);
+c_off_only_accepted_after_refusal:   cover property (@(posedge clk) disable iff (!rst_n)
+                                       integrity_OK && dut_write_rejected && !chk_reject && chk_off_ok
+                                       && chk_off_written && (dut_temp_dirty[3:0] == 4'b0000));
+c_off_only_writeback_after_refusal:  cover property (@(posedge clk) disable iff (!rst_n)
+                                       integrity_OK && dut_write_rejected && !chk_reject && !chk_off_ok
+                                       && chk_off_written && (dut_temp_dirty[3:0] == 4'b0000));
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
@@ -5672,2 +5672,154 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (keyed commits that do
+# not write trip_run). Every keyed frame above starts at the write key 0x4F and
+# runs upward, so it always writes trip_run (0x50), a live threshold. Here the
+# frame starts ABOVE trip_run, at the first byte of a register, and lets the
+# 7-bit address wrap round so the write key at 0x4F is its last data byte:
+# trip_run is never written, and neither is anything below the start. Added
+# below the earlier fault-clear tests.
+# ------------------------------------------------------------------------------
+
+def ai_wrapped_key_last_frame(model, start, **changes):
+
+    """
+    Purpose: The data bytes of a keyed write that starts at address start (the
+             first byte of a bank register) and wraps round to end on the write
+             key at 0x4F. Every bank register from start upward is written in
+             full, with the live value from the model unless changes names it;
+             nothing below start is written. Every other address in the span
+             gets 0x00, which no register takes as a key or a change.
+    """
+    bank = dict(model.thresholds)
+    bank.update(changes)
+    values = {ADDR_WRITE_KEY: WRITE_KEY}
+    for name, info in THRESHOLD_BIODATA.items():
+        if info["address"] >= start:
+            for index, byte in enumerate(ai_le_bytes(bank[name], info["bytes"])):
+                values[info["address"] + index] = byte
+    return ai_span_frame(start, ADDR_WRITE_KEY, values)
+
+
+def ai_other_value(model, name):
+
+    """
+    Purpose: An in-range value of threshold name that differs from its live
+             value in the model: the middle of its clamp range, or one above
+             it when the live value is already the middle.
+    """
+    info   = THRESHOLD_BIODATA[name]
+    middle = (info["min"] + info["max"]) // 2
+    return middle if model.thresholds[name] != middle else middle + 1
+
+
+async def ai_stale_trip_run(dut, model, label):
+
+    """
+    Purpose: A refused, keyless write of trip_run alone with a value that
+             differs from the live one: the staging temp of trip_run now holds
+             a stale value, and write_rejected is set.
+    """
+    live  = model.thresholds["trip_run"]
+    stale = THRESHOLD_BIODATA["trip_run"]["min"] if live != THRESHOLD_BIODATA["trip_run"]["min"] \
+            else THRESHOLD_BIODATA["trip_run"]["max"]
+    await ai_threshold_row(dut, model, f"{label}: stale trip_run {stale}, no key", SUP_S_OFF,
+                           ADDR_TRIP_RUN, [stale], "no_key")
+    assert model.write_rejected == 1, f"{label}: the keyless write did not set write_rejected in the model"
+
+
+@cocotb.test()
+async def keyed_commit_without_trip_run(dut):
+
+    """
+    Purpose: Closes gap group 1 (a commit of trip_run happens only when trip_run
+             was written). Each row first puts a stale trip_run value in its
+             staging temp with a refused keyless write, then sends a keyed frame
+             in S_OFF that starts at trip_ss, max_strikes, max_on_limit,
+             hiccup_base, cycles_per_step or clean_run_target and wraps round to
+             the write key: every register from the start up is changed, and
+             trip_run is not written at all. The model says "accepted" and keeps
+             trip_run. A trip_run commit that is not gated by its own dirty bit,
+             or that also follows the trip_ss write, takes the stale temp:
+             a_only_written_thresholds_change fails at the clock after the
+             commit, and the scoreboard (and the trip_run port check here)
+             disagree with the model. Covered by c_keyed_commit_trip_run_unwritten
+             and, for the trip_ss row, c_keyed_commit_trip_ss_no_trip_run.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    for start in (0x51, 0x52, 0x53, 0x54, 0x57, 0x58):
+        label = f"keyed frame from {start:#04x}"
+        await ai_stale_trip_run(dut, model, label)
+
+        trip_run_before = model.thresholds["trip_run"]
+        changes = {name: ai_other_value(model, name)
+                   for name, info in THRESHOLD_BIODATA.items() if info["address"] >= start}
+        data = ai_wrapped_key_last_frame(model, start, **changes)
+        await ai_threshold_row(dut, model, f"{label}, trip_run unwritten", SUP_S_OFF,
+                               start, data, "accepted")
+
+        assert model.thresholds["trip_run"] == trip_run_before, \
+            f"{label}: the model moved trip_run, the situation was not built"
+        trip_run_level = int(dut.trip_run.value)
+        assert trip_run_level == trip_run_before, \
+            f"{label}: trip_run = {trip_run_level} after a commit that did not write it, expected {trip_run_before}"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def off_only_acceptance_clears_refusal(dut):
+
+    """
+    Purpose: Closes gap group 1 (write_rejected is cleared by EVERY accepted
+             threshold commit, also one that wrote only S_OFF-only registers).
+             Each row first sets write_rejected with a refused keyless write of
+             trip_run, then sends a keyed frame that starts at hiccup_base,
+             cycles_per_step or clean_run_target and wraps round to the write
+             key, so no live threshold (trip_run .. max_on_limit) is written:
+               - in S_OFF with the registers changed: "accepted"
+               - in S_RUN with the registers written back as they are:
+                 "writeback", also accepted
+             The model clears write_rejected. A flag that only an accepted
+             write of a live threshold clears stays high:
+             a_write_rejected_matches_decision fails at the clock after the
+             commit, and the scoreboard (STATUS bit 7) disagrees with the
+             model. Covered by c_off_only_accepted_after_refusal and
+             c_off_only_writeback_after_refusal.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    def changed_from(start):
+        return {name: ai_other_value(model, name)
+                for name, info in THRESHOLD_BIODATA.items() if info["address"] >= start}
+
+    # (description, state, start address, changes builder, verdict)
+    rows = [
+        ("off, hiccup_base onward changed",         SUP_S_OFF, 0x54, lambda: changed_from(0x54), "accepted"),
+        ("off, cycles_per_step onward changed",     SUP_S_OFF, 0x57, lambda: changed_from(0x57), "accepted"),
+        ("off, clean_run_target changed",           SUP_S_OFF, 0x58, lambda: changed_from(0x58), "accepted"),
+        ("running, hiccup_base onward written back", SUP_S_RUN, 0x54, lambda: {},                "writeback"),
+        ("running, clean_run_target written back",  SUP_S_RUN, 0x58, lambda: {},                "writeback"),
+    ]
+
+    for description, state, start, changes, wanted in rows:
+        await ai_stale_trip_run(dut, model, description)
+
+        data = ai_wrapped_key_last_frame(model, start, **changes())
+        await ai_threshold_row(dut, model, description, state, start, data, wanted)
+        assert model.write_rejected == 0, f"{description}: the model did not clear write_rejected"
+
+        rejected_level = int(dut.u_reg_file.write_rejected.value)
+        assert rejected_level == 0, \
+            f"{description}: write_rejected = {rejected_level} after an accepted commit, expected 0"
+
+    await check_sva(dut, failures_before)
```

Agent's note: Checker: only covers were added (group 1aj, under a new 'Gap closure: groups 1 ...' line before endmodule). No existing line was changed and no signals were added. Testbench: three helpers and two cocotb tests were appended at the end of test_host_if.py, under a dashed sub-header inside the existing AI-written section. They use only the existing helpers (ai_span_frame, ai_le_bytes, ai_threshold_row, set_sup_state, RegfileModel, scoreboard_check). The wrapped frames are about 120 bytes long and use 0x00 at every address that is not a register of interest, as earlier tests do. CONTROL=0x00 with no key is ignored, SCRATCH takes 0x00, and the model predicts both. Group 1 assumes, as the test file's own comments say, that the last data byte (the write key at 0x4F) is written to reg_file when the CRC completes, before integrity_OK. The model's verdict 'accepted' depends on this, and the test asserts that verdict. Group 2 points for the designer: (1) four of the eight mutants (948.285, 951.17, 952.294, 952.83) cannot be reached through spi_slave, because CONTROL always sits between the disable key and any later address. They behave as equivalent mutants in this system and could only be killed by a reg_file-level testbench. (2) The end-of-transaction collision mutants can only be reached at the spi_slave SCK-timeout boundary, where spi_slave's a_dead_entered_at_boundary already fails on the real RTL. That should be resolved on the spi_slave side, as an RTL or checker decision, before these can be closed through the bus.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 22 turns, 1604320 in / 30554 out, $2.184

Testbench on the real RTL with the new checkers: survived, 199 SVA covers hit.
