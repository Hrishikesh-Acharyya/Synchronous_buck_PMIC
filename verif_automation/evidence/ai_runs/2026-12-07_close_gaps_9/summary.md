# Gap closure for `reg_file` - 2026-12-07 - commit 622b489

Scratch run: `2026-12-07_135858_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.1013.AIM.327, reg_file.1013.AIM.342, reg_file.1013.AIM.73 | checker_and_stimulus | a_switch_beats_armed_disable_key, a_switch_keeps_pending_control, a_switch_keeps_pending_scratch, c_switch_veto_disable_armed, c_switch_quiet_pending_control, c_switch_quiet_pending_disable, c_switch_quiet_pending_scratch, c_switch_scratch_and_control |

- group 1: The existing switch tests press with the converter enabled, or with one thing pending, and they never assert what a pending disable does after the press. The new test switch_press_with_veto_beside_pending_state holds the host veto and presses the switch on the clock each situation is met: host disable key armed (327), keyed disable pending plus pending SCRATCH (73, 342), enable pending plus pending SCRATCH (342), disable pending plus armed write key, and disable and SCRATCH committing on the press clock. After each press it checks that spi_enable is high, that the pending disable still commits (spi_enable ends low), that the write key is kept and that SCRATCH reads back. On the checker side, a_switch_beats_armed_disable_key fails if spi_enable stays low after a press with the disable key armed. a_switch_keeps_pending_control and a_switch_keeps_pending_scratch fail if en_pending or scratch_pending drops on a quiet press clock (no end pulse, write strobe, arm lapse or watchdog release). They fire at once on a press that cancels a pending change. This holds even when the value would not show it, such as a pending enable under the veto, and it does not depend on a later commit.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -3070,4 +3070,81 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (the switch press restoring spi_enable beside a pending CONTROL change, a pending SCRATCH write, an armed host disable key and a committing host disable)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1g (gap group 1, the switch press
+         beside pending transaction state):
+         The press restores spi_enable and touches nothing else.
+           - While the host holds the veto and the host disable key is armed,
+             the press still has spi_enable high on the next clock.
+           - On a press clock with nothing else moving (chk_switch_quiet), a
+             pending CONTROL change is still pending on the next clock: it is
+             left to commit, not cancelled.
+           - On the same kind of clock, a pending SCRATCH write is still
+             pending on the next clock: the press does not discard it.
+         The covers need each situation, and the pending CONTROL change and the
+         pending SCRATCH write together with the veto held.
+*/
+
+property p_switch_beats_armed_disable_key;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && en_switch_rise && dut_disable_armed && !spi_enable)
+        |=> spi_enable;
+
+endproperty
+
+a_switch_beats_armed_disable_key: assert property (p_switch_beats_armed_disable_key)
+  else begin
+
+    sva_pkg::note_failure("a_switch_beats_armed_disable_key: spi_enable low after a switch press with the host disable key armed");
+
+  end
+
+property p_switch_keeps_pending_control;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_switch_quiet && dut_en_pending)
+        |=> dut_en_pending;
+
+endproperty
+
+a_switch_keeps_pending_control: assert property (p_switch_keeps_pending_control)
+  else begin
+
+    sva_pkg::note_failure("a_switch_keeps_pending_control: a switch press cancelled a pending CONTROL change");
+
+  end
+
+property p_switch_keeps_pending_scratch;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_switch_quiet && dut_scratch_pending)
+        |=> dut_scratch_pending;
+
+endproperty
+
+a_switch_keeps_pending_scratch: assert property (p_switch_keeps_pending_scratch)
+  else begin
+
+    sva_pkg::note_failure("a_switch_keeps_pending_scratch: a switch press discarded a pending SCRATCH write");
+
+  end
+
+c_switch_veto_disable_armed:    cover property (@(posedge clk) disable iff (!rst_n)
+                                  en_switch_rise && dut_disable_armed && !spi_enable);
+c_switch_quiet_pending_control: cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_switch_quiet && dut_en_pending);
+c_switch_quiet_pending_disable: cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_switch_quiet && dut_en_pending && !dut_en_pending_val && !spi_enable);
+c_switch_quiet_pending_scratch: cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_switch_quiet && dut_scratch_pending);
+c_switch_scratch_and_control:   cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_switch_quiet && dut_scratch_pending && dut_en_pending && !spi_enable);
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
@@ -5454,2 +5454,123 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (the switch press with
+# the host veto held, met together with an armed host disable key, a pending
+# CONTROL change, a pending SCRATCH write, an armed write key and a committing
+# disable). The earlier switch tests press with the converter enabled or with
+# one thing pending; here the veto is held and several things are pending on
+# the SAME press. Added below the earlier switch tests.
+# ------------------------------------------------------------------------------
+
+async def ai_hold_veto(dut):
+
+    """
+    Purpose: A keyed disable, so the host veto is held (spi_enable low), then
+             a settle; fails if the veto did not take.
+    """
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert int(dut.spi_enable.value) == 0, "the keyed disable did not take the veto"
+
+
+@cocotb.test()
+async def switch_press_with_veto_beside_pending_state(dut):
+
+    """
+    Purpose: Closes gap group 1 (the press that restores spi_enable, combined
+             with other transaction state). Each row holds the veto, sends one
+             write and presses the switch on the clock the condition is met:
+               - the host disable key armed, CONTROL not yet written: the press
+                 must restore spi_enable, and the disable then commits
+               - a keyed disable pending together with a pending SCRATCH
+                 write: spi_enable is high after the press, then the pending
+                 disable must still commit (spi_enable ends low) and SCRATCH
+                 must read back the staged value
+               - an enable pending together with a pending SCRATCH write:
+                 spi_enable high after the press and at the end, SCRATCH read
+                 back
+               - a keyed disable pending and the write key armed: the press
+                 leaves the write key armed, the bank is accepted (trip_run
+                 reads 9) and the disable still commits
+               - the converter enabled, a disable and a SCRATCH write both
+                 committing on the clock of the press: the press wins and
+                 SCRATCH reads back
+             a_switch_beats_armed_disable_key, a_switch_wins,
+             a_switch_keeps_pending_control and a_switch_keeps_pending_scratch
+             see a press that is ignored, or that drops a pending change.
+    """
+    failures_before = await start_test(dut)
+
+    # row 1: host disable key armed, veto held
+    await ai_hold_veto(dut)
+    result = await ai_frame_with_press(
+        dut, "disable key armed under the veto", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
+        lambda: (int(dut.u_reg_file.disable_armed.value) == 1
+                 and int(dut.spi_enable.value) == 0))
+    assert result["spi_enable"] == 1, "the switch press was ignored while the host disable key was armed"
+    assert int(dut.spi_enable.value) == 0, "the keyed disable did not commit after the press"
+
+    # row 2: disable pending beside a pending SCRATCH write (the veto is still held)
+    scratch_disable = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL + 1,
+                                    {ADDR_SCRATCH: 0x5A, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00})
+    result = await ai_frame_with_press(
+        dut, "disable and SCRATCH pending", ADDR_SCRATCH, scratch_disable,
+        lambda: (int(dut.u_reg_file.en_pending.value) == 1
+                 and int(dut.u_reg_file.en_pending_val.value) == 0
+                 and int(dut.u_reg_file.scratch_pending.value) == 1
+                 and int(dut.spi_enable.value) == 0))
+    assert result["spi_enable"] == 1, "the switch press was ignored with a disable and SCRATCH pending"
+    assert int(dut.spi_enable.value) == 0, "the pending disable was cancelled by the switch press"
+    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
+    assert read_back[0] == 0x5A, f"SCRATCH read {read_back[0]:#04x} after the press, expected 0x5a"
+
+    # row 3: enable pending beside a pending SCRATCH write, veto held
+    scratch_enable = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL + 1,
+                                   {ADDR_SCRATCH: 0xA5, ADDR_CONTROL: 0x01})
+    result = await ai_frame_with_press(
+        dut, "enable and SCRATCH pending", ADDR_SCRATCH, scratch_enable,
+        lambda: (int(dut.u_reg_file.en_pending.value) == 1
+                 and int(dut.u_reg_file.scratch_pending.value) == 1
+                 and int(dut.spi_enable.value) == 0))
+    assert result["spi_enable"] == 1, "the switch press was ignored with an enable and SCRATCH pending"
+    assert int(dut.spi_enable.value) == 1, "spi_enable is low after the pending enable committed"
+    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
+    assert read_back[0] == 0xA5, f"SCRATCH read {read_back[0]:#04x} after the press, expected 0xa5"
+
+    # row 4: disable pending beside the armed write key, veto held
+    await ai_hold_veto(dut)
+    key_disable = ai_span_frame(ADDR_DISABLE_KEY, ADDR_TRIP_RUN + 1,
+                                {ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00,
+                                 ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: 9, ADDR_TRIP_RUN + 1: 20})
+    result = await ai_frame_with_press(
+        dut, "disable pending and write key armed", ADDR_DISABLE_KEY, key_disable,
+        lambda: (int(dut.u_reg_file.en_pending.value) == 1
+                 and int(dut.u_reg_file.en_pending_val.value) == 0
+                 and int(dut.u_reg_file.unlock_armed.value) == 1
+                 and int(dut.spi_enable.value) == 0))
+    assert result["spi_enable"] == 1, "the switch press was ignored with a disable pending and the write key armed"
+    assert result["unlock_armed"] == 1, "the switch press dropped the armed write key"
+    assert int(dut.spi_enable.value) == 0, "the pending disable was cancelled by the switch press"
+    trip_run_level = int(dut.trip_run.value)
+    assert trip_run_level == 9, f"the bank after the press gave trip_run = {trip_run_level}, expected 9"
+
+    # row 5: converter enabled, disable and SCRATCH committing on the press clock
+    await spi_write(dut, ADDR_CONTROL, [0x01])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert int(dut.spi_enable.value) == 1, "the plain enable did not restore spi_enable"
+    scratch_commit = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL + 1,
+                                   {ADDR_SCRATCH: 0xC3, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00})
+    result = await ai_frame_with_press(
+        dut, "disable and SCRATCH committing", ADDR_SCRATCH, scratch_commit,
+        lambda: (int(dut.spi_integrity_ok.value) == 1
+                 and int(dut.u_reg_file.en_pending.value) == 1
+                 and int(dut.u_reg_file.en_pending_val.value) == 0
+                 and int(dut.u_reg_file.scratch_pending.value) == 1))
+    assert result["spi_enable"] == 1, "a host disable committing on the clock of a switch press won"
+    assert int(dut.spi_enable.value) == 1, "spi_enable fell after the press on the commit clock"
+    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
+    assert read_back[0] == 0xC3, f"SCRATCH read {read_back[0]:#04x} after the commit, expected 0xc3"
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was compiled or simulated here, so none of this has been run. Both files are additions only. The checker section is at the end of out/sva/reg_file_sva.sv and starts with the required "Gap closure: groups 1" line. The test is appended at the end of out/tb_additions/test_host_if.py and reuses the existing ai_frame_with_press and ai_span_frame helpers. The test ends in check_sva, so the new assertions count for it.

Two assumptions to check on the run:
- a_switch_keeps_pending_control and a_switch_keeps_pending_scratch assume the real design never clears en_pending or scratch_pending on a quiet press clock. That matches the gap description, and I excluded clocks with wr_en, integrity_OK, txn_abort, arm-timer saturation or watchdog expiry.
- I only checked en_pending, not en_pending_val, to lower the chance of a false failure on the real design.

I did not write the new test into the header block of the 'AI-written tests' section. It follows the earlier AI-written switch tests at the end of the file, under its own comment block.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 19 turns, 653384 in / 17449 out, $0.596

Testbench on the real RTL with the new checkers: survived, 195 SVA covers hit.
