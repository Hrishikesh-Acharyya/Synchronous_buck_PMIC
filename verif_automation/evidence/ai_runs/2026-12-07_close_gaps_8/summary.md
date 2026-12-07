# Gap closure for `reg_file` - 2026-12-07 - commit 1ad1958

Scratch run: `2026-12-07_133434_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.991.AIM.139, reg_file.991.AIM.292, reg_file.992.AIM.324, reg_file.990.SDL.1, reg_file.990.SIB.1, reg_file.994.AIM.323 | stimulus_added | key_only_commits_release_keys (test), a_no_state_survives_transaction (existing, now driven) |
| 2 | reg_file.1013.AIM.182, reg_file.1013.AIM.183, reg_file.1013.AIM.20, reg_file.1013.AIM.32 | checker_and_stimulus | a_switch_rise_keeps_keys, a_switch_beats_pending_control, a_switch_beats_disable_commit, c_switch_with_disable_key, c_switch_with_write_key, c_switch_pending_enable_veto, c_switch_pending_disable_veto, c_switch_on_disable_commit |

- group 1: Added the test key_only_commits_release_keys. It sends the write key alone and the disable key alone, each once with good CRC and once with a bad CRC. It also sends SCRATCH first with a key last, and SCRATCH first with the disable key last, using the 7-bit address wrap. After each frame it reads disable_armed, unlock_armed, en_pending, en_pending_val and scratch_pending and asserts they are 0. It then runs the scoreboard and two probes a leaked key would pass: a plain CONTROL=0x00, which must be ignored, and a keyless threshold write, which must be refused. This should kill 139 (key-only leaves the unlock armed), 990.SDL.1 and 990.SIB.1 (disable_armed not cleared at the end of a transaction), if they are visible at all. The existing a_no_state_survives_transaction and a_disable_key_falls_known_ways would also fail on them. I did not write a new checker for these, because that would only restate the existing one. I did not drive the same-clock mutants 991.AIM.292, 992.AIM.324 and 994.AIM.323. They need a write strobe (key, CONTROL or SCRATCH) on the same clock as integrity_OK or txn_abort. Through the SPI pins, spi_slave strobes the last data byte at least about 9 clocks before the end pulse. The only near-coincident case is the SCK-timeout window of 70-80 stall clocks, which the existing tests already leave out because the designer's spi_slave checker flags it on the real design. If that window is a real spi_slave defect, it is a candidate for rtl_change_requests.md. If it is not, the three same-clock mutants cannot be driven from the ports. Those three are therefore reported as unclosable/needs_stimulus, not forced. None of this was simulated, so whether the other mutants die is for make close_mutate to say. Stimulus needed: For 991.AIM.292, 992.AIM.324 and 994.AIM.323: a legal bus sequence that puts a write strobe (WRITE_KEY, CONTROL or SCRATCH) on the same clock as integrity_OK or txn_abort. Nothing reachable from the ports does this, apart from the 70-80 clock stall window that the designer's spi_slave checker rejects. They need either a spi_slave change or the designer's decision to accept that window.

- group 2: en_switch_rise is a top-level port, so a press can be placed on any clock. A falling-edge watcher in the testbench (ai_switch_press_when) reads reg_file's flags and drives a one-clock press when the condition holds, so it lands on the next rising edge together with that state.

The new tests are:
- switch_press_beside_armed_keys: press while disable_armed is set, then while unlock_armed is set. The test asserts the key is still armed on the next clock and that the disable and the threshold then commit. This kills 182 and 183.
- switch_press_beside_pending_control: under a keyed-disable veto, press while an enable is pending, then while a keyed disable is pending. It asserts spi_enable is high on the clock after the press. It also presses while SCRATCH is pending and reads SCRATCH back. This kills 20.
- switch_press_on_disable_commit_clock: a keyed disable frame with the press driven on the clock where spi_integrity_ok is high and the disable is pending. It asserts spi_enable stays high. This kills 32.

The new checks in the closure section of reg_file_sva.sv are:
- p_switch_rise_keeps_keys: on a quiet press clock (no end pulse, no write strobe, no arm-timer lapse, no watchdog expiry) disable_armed and unlock_armed are stable. This catches 182 and 183.
- p_switch_beats_pending_control: a press with a CONTROL change pending under the veto gives spi_enable high next clock. This catches 20.
- p_switch_beats_disable_commit: a press on the commit clock of a pending disable gives spi_enable high next clock. This catches 32.

The last two are subsets of a_switch_wins, stated apart so the covers can name each situation. Each of the five covers is aimed at a clock the new tests drive. I did not assert en_pending or the final spi_enable after a pending-disable press, because the contract does not fix them.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -2978,4 +2978,96 @@
 */
 
+// Gap closure: groups 2 of the reg_file gap decisions (the physical enable switch beside an armed key, a pending CONTROL change and a host disable commit)
+
+// chk_switch_quiet: the switch rises on a clock where nothing else the checker
+//                   knows could move a key: no end pulse, no write strobe, no
+//                   arm-timer lapse and no watchdog release
+logic chk_switch_quiet;
+
+assign chk_switch_quiet = en_switch_rise && !integrity_OK && !txn_abort && !wr_en
+                        && !(&dut_arm_timer) && !chk_wd_expired;
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2a (gap group 2, the switch press
+         beside other transaction state):
+         The physical enable switch restores spi_enable and nothing else of the
+         transaction in flight.
+           - Pressed while a key is armed (the host disable key, the write key)
+             it leaves both keys as they were on the next clock: the host that
+             armed them still has them until the transaction ends.
+           - Pressed while a CONTROL change is pending and the host veto is
+             held, spi_enable is high on the next clock - the pending change
+             does not hold it back.
+           - Pressed on the clock a pending host disable commits, it beats the
+             disable: spi_enable is high on the next clock.
+         The second and third are cases of a_switch_wins, stated apart so the
+         covers can name the situation. The covers need the press on each of
+         these clocks: with the disable key armed, with the write key armed,
+         with the veto held and a CONTROL change pending (an enable and a
+         disable), and on the commit clock of a disable.
+*/
+
+property p_switch_rise_keeps_keys;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_switch_quiet)
+        |=> $stable({dut_disable_armed, dut_unlock_armed});
+
+endproperty
+
+a_switch_rise_keeps_keys: assert property (p_switch_rise_keeps_keys)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_switch_rise_keeps_keys: a switch press moved the keys, disable_armed %0b->%0b unlock_armed %0b->%0b",
+      $past(dut_disable_armed), dut_disable_armed, $past(dut_unlock_armed), dut_unlock_armed));
+
+  end
+
+property p_switch_beats_pending_control;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && en_switch_rise && dut_en_pending && !spi_enable)
+        |=> spi_enable;
+
+endproperty
+
+a_switch_beats_pending_control: assert property (p_switch_beats_pending_control)
+  else begin
+
+    sva_pkg::note_failure("a_switch_beats_pending_control: spi_enable low after a switch press with a CONTROL change pending");
+
+  end
+
+property p_switch_beats_disable_commit;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && en_switch_rise && integrity_OK && dut_en_pending && !dut_en_pending_val)
+        |=> spi_enable;
+
+endproperty
+
+a_switch_beats_disable_commit: assert property (p_switch_beats_disable_commit)
+  else begin
+
+    sva_pkg::note_failure("a_switch_beats_disable_commit: a host disable that committed on the clock of a switch press won");
+
+  end
+
+c_switch_with_disable_key:      cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_switch_quiet && dut_disable_armed);
+c_switch_with_write_key:        cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_switch_quiet && dut_unlock_armed);
+c_switch_pending_enable_veto:   cover property (@(posedge clk) disable iff (!rst_n)
+                                  en_switch_rise && dut_en_pending && dut_en_pending_val && !spi_enable);
+c_switch_pending_disable_veto:  cover property (@(posedge clk) disable iff (!rst_n)
+                                  en_switch_rise && dut_en_pending && !dut_en_pending_val && !spi_enable);
+c_switch_on_disable_commit:     cover property (@(posedge clk) disable iff (!rst_n)
+                                  en_switch_rise && integrity_OK && dut_en_pending && !dut_en_pending_val);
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
@@ -5230,2 +5230,226 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, groups 1 and 2 of the reg_file gap decisions (key-only
+# transactions, and the physical enable switch pressed beside the transaction
+# state). en_switch_rise is a port of the testbench top, so a press can be put
+# on ANY clock of a frame: a watcher looks at reg_file's flags on every falling
+# clk edge and drives the one-clock press as soon as its condition holds, so the
+# press lands on the next rising edge together with the state it is meant to
+# meet. Added below the earlier group 1 and 2 tests.
+# ------------------------------------------------------------------------------
+
+async def ai_switch_press_when(dut, condition, result):
+
+    """
+    Purpose: Watch on falling clk edges until condition() is true, then drive
+             en_switch_rise high for exactly one rising edge (set on this
+             falling edge, cleared on the next) and record, in result, what
+             spi_enable and the two keys read on the falling edge after the
+             press. Does nothing more once it has fired, and stops quietly if
+             the caller sets result["stop"].
+    """
+    while not result["stop"]:
+        await FallingEdge(dut.clk)
+        if result["stop"]:
+            return
+        if condition():
+            dut.en_switch_rise.value = 1
+            await FallingEdge(dut.clk)
+            dut.en_switch_rise.value = 0
+            result["spi_enable"]    = int(dut.spi_enable.value)
+            result["disable_armed"] = int(dut.u_reg_file.disable_armed.value)
+            result["unlock_armed"]  = int(dut.u_reg_file.unlock_armed.value)
+            result["fired"]         = True
+            return
+
+
+async def ai_frame_with_press(dut, description, address, data, condition):
+
+    """
+    Purpose: Send one write while ai_switch_press_when waits for condition,
+             then let the bus settle and require that the press happened.
+             Returns the watcher's record of the clock after the press.
+    """
+    result = {"stop": False, "fired": False}
+    cocotb.start_soon(ai_switch_press_when(dut, condition, result))
+    await spi_write(dut, address, data)
+    result["stop"] = True
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert result["fired"], f"{description}: the situation for the switch press never came up"
+    return result
+
+
+@cocotb.test()
+async def key_only_commits_release_keys(dut):
+
+    """
+    Purpose: Closes gap group 1 (a key written with no other write to consume
+             it: no key may outlive the transaction that carried it). Rows:
+               - the write key alone, then the disable key alone, each as the
+                 only data byte
+               - the same two with a corrupted CRC (an abort)
+               - SCRATCH first and the write key last (the span between them
+                 is zeros), and SCRATCH first and the disable key last
+             After each row the test reads that no key and no pending state is
+             left, then drives the two probes a leaked key would pass: a plain
+             CONTROL = 0x00 (must be ignored, the converter stays on) and a
+             threshold write with no key (must be refused). The scoreboard
+             compares every register with the model after each step.
+             a_no_state_survives_transaction sees a key held over the end.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    scratch_then_write_key   = ai_span_frame(ADDR_SCRATCH, ADDR_WRITE_KEY,
+                                             {ADDR_SCRATCH: 0x44, ADDR_WRITE_KEY: WRITE_KEY})
+    scratch_then_disable_key = ai_span_frame(ADDR_SCRATCH, ADDR_DISABLE_KEY,
+                                             {ADDR_SCRATCH: 0x55, ADDR_DISABLE_KEY: DISABLE_KEY})
+
+    # (description, start address, data bytes, crc_ok)
+    key_rows = [
+        ("write key alone",                    ADDR_WRITE_KEY,   [WRITE_KEY],            True),
+        ("disable key alone",                  ADDR_DISABLE_KEY, [DISABLE_KEY],          True),
+        ("write key alone, bad CRC",           ADDR_WRITE_KEY,   [WRITE_KEY],            False),
+        ("disable key alone, bad CRC",         ADDR_DISABLE_KEY, [DISABLE_KEY],          False),
+        ("SCRATCH, then the write key last",   ADDR_SCRATCH,     scratch_then_write_key,   True),
+        ("SCRATCH, then the disable key last", ADDR_SCRATCH,     scratch_then_disable_key, True),
+    ]
+
+    for description, address, data, crc_ok in key_rows:
+        dut._log.info(f"key-only row: {description}")
+
+        await spi_write(dut, address, data, corrupt_crc=not crc_ok)
+        model.apply_write(address, data, crc_ok=crc_ok)
+        await ClockCycles(dut.clk, IDLE_CLKS)
+
+        for name in ["disable_armed", "unlock_armed", "en_pending", "en_pending_val", "scratch_pending"]:
+            level = int(getattr(dut.u_reg_file, name).value)
+            assert level == 0, f"{description}: {name} = {level} after the transaction, expected 0"
+
+        await scoreboard_check(dut, model)
+
+        await ai_sequence_row(dut, model, f"{description}: plain CONTROL = 0x00 afterwards",
+                              ADDR_CONTROL, [0x00, 0x00])
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == 1, f"{description}: a key outlived the transaction, the plain disable was honoured"
+
+        await ai_threshold_row(dut, model, f"{description}: threshold write with no key afterwards",
+                               SUP_S_OFF, ADDR_TRIP_RUN, [11], "no_key")
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def switch_press_beside_armed_keys(dut):
+
+    """
+    Purpose: Closes gap group 2 (the switch press with a key armed). The
+             converter is enabled, so the press has nothing to restore; what
+             it must NOT do is touch the keys. Two frames:
+               - [disable key][CONTROL = 0x00]: the press is made while
+                 disable_armed is set, before the CONTROL byte is strobed. The
+                 key must still be armed on the clock after the press, and the
+                 disable must then commit (spi_enable ends low).
+               - [write key][trip_run = 9]: the press is made while
+                 unlock_armed is set, before the threshold byte is strobed.
+                 The key must still be armed after the press, and the
+                 threshold must be accepted (trip_run reads 9).
+             a_switch_rise_keeps_keys and a_disable_key_falls_known_ways /
+             a_unlock_key_falls_known_ways see a key dropped by the press.
+    """
+    failures_before = await start_test(dut)
+
+    result = await ai_frame_with_press(dut, "disable key armed", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
+                                       lambda: int(dut.u_reg_file.disable_armed.value) == 1)
+    assert result["disable_armed"] == 1, "the switch press dropped the armed host disable key"
+    assert int(dut.spi_enable.value) == 0, "the host disable did not commit after the press"
+
+    result = await ai_frame_with_press(dut, "write key armed", ADDR_WRITE_KEY, [WRITE_KEY, 9],
+                                       lambda: int(dut.u_reg_file.unlock_armed.value) == 1)
+    assert result["unlock_armed"] == 1, "the switch press dropped the armed write key"
+    trip_run_level = int(dut.trip_run.value)
+    assert trip_run_level == 9, f"the threshold write after the press gave trip_run = {trip_run_level}, expected 9"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def switch_press_beside_pending_control(dut):
+
+    """
+    Purpose: Closes gap group 2 (the switch press with a CONTROL change or a
+             SCRATCH write pending). The host holds the veto (a keyed disable).
+               - [CONTROL = enable][pad]: the press is made while the enable is
+                 pending. spi_enable must be high on the clock after the press,
+                 not only at the commit.
+               - the veto again, then [disable key][CONTROL = disable][pad]:
+                 the press is made while the keyed disable is pending;
+                 spi_enable must be high on the clock after the press (what the
+                 commit then does is the checkers' contract, not asserted here)
+               - [SCRATCH = 0x5A][pad] with the press while SCRATCH is
+                 pending: the write must still be committed and read back.
+             a_switch_wins and a_switch_beats_pending_control see a press that
+             is ignored while a change is pending.
+    """
+    failures_before = await start_test(dut)
+
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert int(dut.spi_enable.value) == 0, "the keyed disable did not take the veto"
+
+    result = await ai_frame_with_press(
+        dut, "enable pending under the veto", ADDR_CONTROL, [0x01, 0x00],
+        lambda: int(dut.u_reg_file.en_pending.value) == 1 and int(dut.spi_enable.value) == 0)
+    assert result["spi_enable"] == 1, "the switch press was ignored while an enable was pending"
+    assert int(dut.spi_enable.value) == 1, "spi_enable is low after the pending enable committed"
+
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    assert int(dut.spi_enable.value) == 0, "the second keyed disable did not take the veto"
+
+    result = await ai_frame_with_press(
+        dut, "disable pending under the veto", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
+        lambda: (int(dut.u_reg_file.en_pending.value) == 1
+                 and int(dut.u_reg_file.en_pending_val.value) == 0
+                 and int(dut.spi_enable.value) == 0))
+    assert result["spi_enable"] == 1, "the switch press was ignored while a disable was pending"
+
+    scratch_value = 0x5A
+    await ai_frame_with_press(
+        dut, "SCRATCH pending", ADDR_SCRATCH, [scratch_value, 0x00],
+        lambda: int(dut.u_reg_file.scratch_pending.value) == 1)
+    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
+    assert read_back[0] == scratch_value, \
+        f"SCRATCH read {read_back[0]:#04x} after a press while it was pending, expected {scratch_value:#04x}"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def switch_press_on_disable_commit_clock(dut):
+
+    """
+    Purpose: Closes gap group 2 (a host disable committing on the clock of a
+             switch press). The converter is enabled and a keyed disable frame
+             is sent; the watcher waits for the clock where integrity_ok is
+             high with the disable pending and drives the press for that same
+             rising edge. The press must win: spi_enable is high on the clock
+             after and stays high. a_switch_wins and
+             a_switch_beats_disable_commit see a disable that wins.
+    """
+    failures_before = await start_test(dut)
+
+    result = await ai_frame_with_press(
+        dut, "disable commit clock", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
+        lambda: (int(dut.spi_integrity_ok.value) == 1
+                 and int(dut.u_reg_file.en_pending.value) == 1
+                 and int(dut.u_reg_file.en_pending_val.value) == 0))
+    assert result["spi_enable"] == 1, "a host disable committing on the clock of a switch press won"
+    assert int(dut.spi_enable.value) == 1, "spi_enable fell after the press on the commit clock"
+
+    await check_sva(dut, failures_before)
```

Agent's note: I could not simulate anything, so none of this is verified; the gate and make close_mutate decide.

Several risks on the real design:
- The press tests assume spi_integrity_ok is a one-clock registered pulse visible on a falling clk edge. If it is not, switch_press_on_disable_commit_clock fails at the 'situation never came up' assert.
- switch_press_beside_pending_control assumes a press does not cancel a pending SCRATCH write. It reads SCRATCH back as 0x5A.
- switch_press_beside_armed_keys assumes the disable and the threshold both commit after the press. If the real RTL differs, the contract assertions will say so.
- The closure covers need the press on the exact clocks the tests aim at. If a cover is not hit, the gate will say which one.

The same-clock mutants in group 1 (991.AIM.292, 992.AIM.324, 994.AIM.323) are the likeliest candidates for rtl_change_requests.md. The AI_STALL_CLKS window of 70-80 clocks, where a_dead_entered_at_boundary fires, is the only place a write strobe approaches the end of the transaction. If the designer accepts that window as legal, a sweep of single stall values there would drive the coincidence. Until then I treat these three as not closable from the checker or from legal stimulus.

If 139, 990.SDL.1 and 990.SIB.1 still survive after key_only_commits_release_keys, they are probably equivalent: the clear is redundant with another one, and only a same-clock write could tell them apart. That is a guess; I could not see the RTL.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 27 turns, 1356873 in / 42042 out, $1.082

Testbench on the real RTL with the new checkers: survived, 190 SVA covers hit.
