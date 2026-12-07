# Gap closure for `reg_file` - 2026-12-07 - commit 6744839

Scratch run: `2026-12-07_110845_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.920.AIM.346, reg_file.920.AIM.50, reg_file.920.CTD.1, reg_file.920.SIB.1, reg_file.922.AIM.165, reg_file.926.AIM.135, reg_file.927.AIM.179, reg_file.927.AIM.199, reg_file.926.SDL.1, reg_file.926.SIB.1 | checker_and_stimulus | a_arm_timer_counts_while_armed, a_arm_timer_idle_without_key, a_arm_lapse_takes_only_keys, c_arm_counts_veto, c_arm_counts_disable_only, c_arm_counts_other_write, c_arm_idle_en_pending, c_arm_lapse_disable_armed, c_arm_lapse_en_pending, c_arm_lapse_scratch_pending |

- group 1: The existing a_arm_timer_lapses_keys only fires once the timer saturates. The arm-timer mutants never reach that point, and the testbench never drives a real lapse. This is because spi_slave's 100-clock SCK timeout ends any stall long before 2^16 clocks.

CHECKERS (added in a marked closure section, nothing existing touched)
- a_arm_timer_counts_while_armed: with either key armed on two clocks running, no end pulse, no write to 0x40/0x41/0x4F and the timer short of saturation, the timer is exactly +1 on the next clock. This fails for:
  - 346: the timer stops while spi_enable is low.
  - 920 CTD.1 and 920 SIB.1: the timer does not run for the disable key alone.
  - 922 AIM.165: an ordinary write strobe restarts the timer. The covers need a write to a non-key address while the write key is armed.
- a_arm_timer_idle_without_key: with no key armed on two clocks and no key-address write, the timer never goes up. This fails for 920 AIM.50: it runs while a CONTROL change is pending with nothing armed.
- a_arm_lapse_takes_only_keys: on the clock after a lapse, BOTH keys are down, and en_pending, en_pending_val and scratch_pending are unchanged. This fails for:
  - 926 SDL.1, 926 SIB.1 and 926 AIM.135: the disable key survives the lapse.
  - 927 AIM.179 and 927 AIM.199: the lapse drops a pending CONTROL change or SCRATCH write.

STIMULUS (three new cocotb tests, appended)
- arm_timer_under_veto_and_other_writes: arms the disable key and the write key under the veto, sends a multi-byte threshold frame, and sends a CONTROL change pending with nothing armed.
- arm_lapse_keeps_pending_writes: one 170-byte frame at a half period of 1000 ns (SCK never stalls, so no slave timeout), run under the veto. SCRATCH is pending, then CONTROL enable is pending, then the write key is armed. The timer runs out about 82 bytes later with both writes pending. The test asserts the keys are cleared, the pending flags survive, the enable commits and SCRATCH reads 0x5A.
- arm_lapse_with_disable_key_armed: the disable key can only stay armed for the one byte before a CONTROL write, so the write key is armed first. The disable key lands at byte 113 and CONTROL at byte 114. After byte 114 the test reads arm_timer and sets the half period of byte 115 so the timer saturates mid-byte with disable_armed set. It then asserts both keys are down and spi_enable stays high; with the mutant, the CONTROL = 0 write would disable the converter.

Based on the arm-timer mutant descriptions, I assumed the timer counts every clock while armed and is restarted only by writes to the key addresses. If the real timer also restarts on other writes, a_arm_timer_counts_while_armed would fire on the real design.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1990,4 +1990,143 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (arm timer: counts while a key is armed, only then, and its lapse touches only the keys)
+
+// chk_arm_armed: either key is armed - the timer's only reason to run
+logic chk_arm_armed;
+
+// chk_arm_key_write: a write strobe to one of the three addresses that may
+//                    arm, re-arm or consume a key. The timer may legally
+//                    restart there; on any other write it must not.
+logic chk_arm_key_write;
+
+assign chk_arm_armed     = dut_disable_armed || dut_unlock_armed;
+assign chk_arm_key_write = wr_en && ((addr == ADDR_DISABLE_KEY) || (addr == ADDR_CONTROL)
+                                  || (addr == ADDR_WRITE_KEY));
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1m (gap group 1, the timer runs
+         while a key is armed):
+         With either key armed on two clocks running, no end pulse, no write
+         strobe to a key address and the timer short of saturation, the timer
+         is exactly one higher on the next clock. So it counts whatever the
+         state of spi_enable (a key armed under the bus-silence veto must still
+         lapse), counts with the host disable key armed alone, and is not
+         restarted by a write strobe to any other address (bus activity must
+         not keep a key alive). Each cover needs one of those situations.
+*/
+
+property p_arm_timer_counts_while_armed;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_arm_armed && $past(chk_arm_armed) && !(&dut_arm_timer)
+                  && !chk_arm_key_write && !integrity_OK && !txn_abort)
+        |=> (dut_arm_timer == ($past(dut_arm_timer) + ARM_TIMEOUT_W'(1)));
+
+endproperty
+
+a_arm_timer_counts_while_armed: assert property (p_arm_timer_counts_while_armed)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_arm_timer_counts_while_armed: arm timer went %0d -> %0d with a key armed (disable=%0b unlock=%0b spi_enable=%0b wr_en=%0b)",
+      $past(dut_arm_timer), dut_arm_timer, dut_disable_armed, dut_unlock_armed, spi_enable, wr_en));
+
+  end
+
+c_arm_counts_veto:         cover property (@(posedge clk) disable iff (!rst_n)
+                             chk_arm_armed && $past(chk_arm_armed) && !(&dut_arm_timer)
+                             && !chk_arm_key_write && !integrity_OK && !txn_abort && !spi_enable);
+c_arm_counts_disable_only: cover property (@(posedge clk) disable iff (!rst_n)
+                             dut_disable_armed && !dut_unlock_armed && $past(chk_arm_armed)
+                             && !(&dut_arm_timer) && !chk_arm_key_write && !integrity_OK && !txn_abort);
+c_arm_counts_other_write:  cover property (@(posedge clk) disable iff (!rst_n)
+                             dut_unlock_armed && $past(chk_arm_armed) && !(&dut_arm_timer)
+                             && wr_en && !chk_arm_key_write && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1n (gap group 1, the timer is
+         idle with nothing armed):
+         With no key armed on two clocks running, no end pulse and no write
+         strobe to a key address, the timer does not go up on the next clock.
+         A pending CONTROL change or SCRATCH write is not a key, and must not
+         start it. The cover needs a CONTROL change pending with nothing armed.
+*/
+
+property p_arm_timer_idle_without_key;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && !chk_arm_armed && !$past(chk_arm_armed)
+                  && !chk_arm_key_write && !integrity_OK && !txn_abort)
+        |=> (dut_arm_timer <= $past(dut_arm_timer));
+
+endproperty
+
+a_arm_timer_idle_without_key: assert property (p_arm_timer_idle_without_key)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_arm_timer_idle_without_key: arm timer went %0d -> %0d with no key armed (en_pending=%0b scratch_pending=%0b)",
+      $past(dut_arm_timer), dut_arm_timer, dut_en_pending, dut_scratch_pending));
+
+  end
+
+c_arm_idle_en_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                         !chk_arm_armed && $past(!chk_arm_armed) && dut_en_pending
+                         && !chk_arm_key_write && !integrity_OK && !txn_abort);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1o (gap group 1, a lapse takes
+         the keys and nothing else):
+         On a clock with a key armed, the timer saturated, no write strobe and
+         no end pulse, the next clock has BOTH keys disarmed (the host disable
+         key as well as the threshold key), and a pending CONTROL change (with
+         its value) and a pending SCRATCH write are exactly as they were: the
+         expiry of a key is no reason to drop the write the host is in the
+         middle of. The covers need a lapse with the host disable key armed,
+         with a CONTROL change pending and with a SCRATCH write pending.
+*/
+
+property p_arm_lapse_takes_only_keys;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_arm_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort)
+        |=> (!dut_disable_armed && !dut_unlock_armed
+             && (dut_en_pending == $past(dut_en_pending))
+             && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val)))
+             && (dut_scratch_pending == $past(dut_scratch_pending)));
+
+endproperty
+
+a_arm_lapse_takes_only_keys: assert property (p_arm_lapse_takes_only_keys)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_arm_lapse_takes_only_keys: after a lapse armed=%0b/%0b (was %0b/%0b) en_pending %0b->%0b scratch_pending %0b->%0b",
+      dut_disable_armed, dut_unlock_armed, $past(dut_disable_armed), $past(dut_unlock_armed),
+      $past(dut_en_pending), dut_en_pending, $past(dut_scratch_pending), dut_scratch_pending));
+
+  end
+
+c_arm_lapse_disable_armed:   cover property (@(posedge clk) disable iff (!rst_n)
+                               dut_disable_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort);
+c_arm_lapse_en_pending:      cover property (@(posedge clk) disable iff (!rst_n)
+                               chk_arm_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort
+                               && dut_en_pending);
+c_arm_lapse_scratch_pending: cover property (@(posedge clk) disable iff (!rst_n)
+                               chk_arm_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort
+                               && dut_scratch_pending);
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
@@ -3838,2 +3838,218 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (the key arm timer):
+# the timer must run while a key is armed whatever spi_enable says, run for the
+# host disable key as well as the write key, ignore ordinary write strobes, sit
+# still with nothing armed, and its lapse must drop both keys and nothing else.
+# The slave's SCK timeout (100 clocks) ends any stall, so a lapse (2^16 clocks)
+# is reached only by a long frame that keeps SCK moving. Added below the
+# earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+async def ai_watch_arm_lapse(dut, seen):
+
+    """
+    Purpose: Watch, on every falling clk edge, for the arm timer at its top
+             value with a key armed. At the first such edge store the keys
+             and the pending flags in seen["before"]; one falling edge later
+             (the lapse has been taken) store them again in seen["after"].
+             Then return.
+    """
+    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1
+
+    def snapshot():
+        return {"disable_armed":    int(dut.u_reg_file.disable_armed.value),
+                "unlock_armed":     int(dut.u_reg_file.unlock_armed.value),
+                "en_pending":       int(dut.u_reg_file.en_pending.value),
+                "scratch_pending":  int(dut.u_reg_file.scratch_pending.value)}
+
+    while True:
+        await FallingEdge(dut.clk)
+        timer_level = int(dut.u_reg_file.arm_timer.value)
+        armed_level = int(dut.u_reg_file.disable_armed.value) | int(dut.u_reg_file.unlock_armed.value)
+        if timer_level == timer_top and armed_level == 1:
+            seen["before"] = snapshot()
+            await FallingEdge(dut.clk)
+            seen["after"] = snapshot()
+            return
+
+
+@cocotb.test()
+async def arm_timer_under_veto_and_other_writes(dut):
+
+    """
+    Purpose: Closes gap group 1 (the arm timer counts while a key is armed,
+             in every state, and only then). Under a keyed-disable veto
+             (spi_enable low) a second keyed disable is sent, so the host
+             disable key is armed alone for a whole byte, then a threshold
+             frame [write key, trip_run, trip_ss, max_strikes, max_on] with
+             several ordinary write strobes while the key is armed, then a
+             CONTROL = enable frame with one more byte, so a CONTROL change is
+             pending with no key armed. The scoreboard compares every
+             register with the model. a_arm_timer_counts_while_armed sees a
+             timer that stops under the veto, ignores the disable key or is
+             restarted by the ordinary writes; a_arm_timer_idle_without_key
+             sees a timer that runs for a pending CONTROL change.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    keyed_disable = [DISABLE_KEY, 0x00]
+
+    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
+    model.apply_write(ADDR_DISABLE_KEY, keyed_disable)
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the veto is not held, the situation was not reached"
+
+    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
+    model.apply_write(ADDR_DISABLE_KEY, keyed_disable)
+    await scoreboard_check(dut, model)
+
+    threshold_frame = [WRITE_KEY, 9, 20, 2, 60]
+    await spi_write(dut, ADDR_WRITE_KEY, threshold_frame)
+    model.apply_write(ADDR_WRITE_KEY, threshold_frame)
+    await scoreboard_check(dut, model)
+
+    enable_frame = [0x01, 0x00]
+    await spi_write(dut, ADDR_CONTROL, enable_frame)
+    model.apply_write(ADDR_CONTROL, enable_frame)
+    await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def arm_lapse_keeps_pending_writes(dut):
+
+    """
+    Purpose: Closes gap group 1 (a lapse drops the keys and nothing else, and
+             the timer runs under the veto). Under a keyed-disable veto, one
+             long write frame is sent at 1 MHz / 2 (SCK keeps moving, so the
+             slave never times out), starting at SCRATCH:
+               byte   0 (0x03) SCRATCH = 0x5A                -> scratch_pending
+               byte  62 (0x41) CONTROL = enable              -> en_pending
+               byte  76 (0x4F) the write key                 -> unlock_armed
+             then zeros through the threshold bank and on, the key's timer
+             running out about 82 bytes later, with both writes still pending.
+             SCRATCH is written again at byte 128 with the same value, so the
+             wrap of the address cannot disturb the result. At the lapse the
+             write key must go, the SCRATCH write and the CONTROL change must
+             stay; the frame then ends with a good CRC, so the enable commits
+             (spi_enable high again) and SCRATCH reads 0x5A. A timer that
+             does not run under the veto never lapses (the test reports that
+             it was not reached); a lapse that drops a pending write loses the
+             enable or the SCRATCH value. a_arm_lapse_takes_only_keys sees the
+             clock after the lapse.
+    """
+    failures_before = await start_test(dut)
+
+    keyed_disable = [DISABLE_KEY, 0x00]
+    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the veto is not held, the situation was not reached"
+
+    # data[k] goes to address (0x03 + k) & 0x7F
+    data = [0x00] * 170
+    data[0]   = 0x5A
+    data[62]  = 0x01
+    data[76]  = WRITE_KEY
+    data[128] = 0x5A
+
+    seen = {"before": None, "after": None}
+    cocotb.start_soon(ai_watch_arm_lapse(dut, seen))
+
+    await spi_transfer(dut, build_write_frame(ADDR_SCRATCH, data), half_period_ns=1000)
+    await ClockCycles(dut.clk, IDLE_CLKS)
+
+    assert seen["before"] is not None, "the arm timer never ran out with a key armed under the veto"
+    before, after = seen["before"], seen["after"]
+    assert before["unlock_armed"] == 1, f"unlock_armed was not set when the timer ran out: {before}"
+    assert before["en_pending"] == 1 and before["scratch_pending"] == 1, \
+        f"the CONTROL change and the SCRATCH write were not both pending at the lapse: {before}"
+    assert after["unlock_armed"] == 0 and after["disable_armed"] == 0, \
+        f"a key is still armed one clock after the timer ran out: {after}"
+    assert after["en_pending"] == 1, "the lapse dropped the pending CONTROL change"
+    assert after["scratch_pending"] == 1, "the lapse dropped the pending SCRATCH write"
+
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 1, "the pending enable was lost: spi_enable still low after the frame"
+    scratch_read = await spi_read(dut, ADDR_SCRATCH, 1)
+    assert scratch_read[0] == 0x5A, f"SCRATCH reads {scratch_read[0]:#04x}, expected 0x5A"
+    await ClockCycles(dut.clk, IDLE_CLKS)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def arm_lapse_with_disable_key_armed(dut):
+
+    """
+    Purpose: Closes gap group 1 (the host disable key lapses with the timer).
+             The disable key can only be armed for the one byte that follows
+             it (a CONTROL write consumes it), so the write key is armed first
+             and the frame is paced so the shared timer runs out inside that
+             byte: one write from the write key at 0x4F, zeros up to the
+             disable key at 0x40 (byte 113, the address wrapping), then
+             CONTROL = 0 (byte 114) and one more byte (byte 115). Bytes 0-114
+             go out at 720 ns per half period; the timer is then read and the
+             half period of byte 115 chosen so the timer tops out in the
+             middle of it, with the disable key armed. After the lapse the
+             CONTROL write finds no key and is ignored, so spi_enable must
+             stay high; a lapse that leaves the disable key armed lets the
+             write turn the converter off. If the window is missed (the timer
+             was not where this test needs it) nothing is asserted, and the
+             test says so in the log. a_arm_lapse_takes_only_keys sees the
+             clock after the lapse.
+    """
+    failures_before = await start_test(dut)
+
+    # data[k] goes to address (0x4F + k) & 0x7F
+    data = [0x00] * 116
+    data[0]   = WRITE_KEY
+    data[113] = DISABLE_KEY
+    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))
+
+    # head: the command and data bytes 0-114; byte 115 follows, then the CRC
+    head_bits = 8 * (1 + 115)
+
+    seen = {"before": None, "after": None}
+    cocotb.start_soon(ai_watch_arm_lapse(dut, seen))
+
+    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1
+    base_half_ns = 720
+
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, frame[:head_bits], half_period_ns=base_half_ns)
+
+    disable_level = int(dut.u_reg_file.disable_armed.value)
+    timer_level   = int(dut.u_reg_file.arm_timer.value)
+    remaining     = timer_top - timer_level
+    window_open   = (disable_level == 1) and (160 <= remaining <= 720)
+    if window_open:
+        # the byte's 8 bits take 16 half periods; lapse in the middle of it
+        half_clks = remaining // 8
+    else:
+        dut._log.warning(f"arm lapse window missed: disable_armed={disable_level}, "
+                         f"timer={timer_level}, remaining={remaining} clocks")
+        half_clks = base_half_ns // CLK_PERIOD_NS
+
+    await ai_send_bits(dut, frame[head_bits:head_bits + 8], half_period_ns=half_clks * CLK_PERIOD_NS)
+    await ai_send_bits(dut, frame[head_bits + 8:], half_period_ns=base_half_ns)
+    # CS_n may rise only after SCK has been low for a half-period
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, IDLE_CLKS)
+
+    if window_open and seen["before"] is not None and seen["before"]["disable_armed"] == 1:
+        after = seen["after"]
+        assert after["disable_armed"] == 0 and after["unlock_armed"] == 0, \
+            f"a key is still armed one clock after the timer ran out: {after}"
+        spi_enable_level = int(dut.spi_enable.value)
+        assert spi_enable_level == 1, "the disable took effect after the lapse: the disable key outlived its timer"
+    else:
+        dut._log.warning("arm lapse with the disable key armed was not reached; nothing asserted")
+
+    await check_sva(dut, failures_before)
```

Agent's note: I could not run anything, so none of this has been compiled or simulated.

- **Timer assumptions.** The RTL is hidden, so a_arm_timer_counts_while_armed rests on three assumptions: the timer increments by one every clock while a key is armed; it is restarted only by writes to 0x40/0x41/0x4F, or at a transaction end; and it holds or clears when no key is armed. The 922 AIM.165 description supports the second one. The first and third come from the 346 and 50 descriptions. If the real timer differs, for example by reloading one clock after arming, the new assertions will fail on the real design and the gate will reject them. In that case, loosen them with an extra `$past` clock.
- **Disable-key lapse test.** arm_lapse_with_disable_key_armed depends on the timer not restarting when the disable key is written at byte 113. It paces itself from a live read of arm_timer. If the window is missed, it logs a warning and asserts nothing. The gate's cover check on c_arm_lapse_disable_armed will show whether the window was hit. If it was not hit, the disable-key lapse mutants (926 SDL.1, 926 SIB.1, 926 AIM.135) are not closed by stimulus. In that case they can only be killed by a_arm_timer_counts_while_armed, plus the timer-run mutants (920 CTD.1 and 920 SIB.1), which the ordinary keyed disables already cover.
- **Unclosable case.** A host disable key that stays armed alone for 2^16 clocks cannot happen through the pins. A CONTROL write consumes the key within one byte, and the slave's SCK timeout is 100 clocks.
- **Docstring.** The docstring of arm_lapse_keeps_pending_writes says "1 MHz / 2". The half period is 1000 ns, which is 500 kHz.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 18 turns, 779586 in / 46281 out, $1.025

Testbench on the real RTL with the new checkers: survived, 144 SVA covers hit.
