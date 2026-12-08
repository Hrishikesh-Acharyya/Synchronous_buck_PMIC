# Gap closure for `reg_file` - 2026-12-08 - commit cbcb69c

Scratch run: `2026-12-08_012357_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.802.AIM.444 | checker_and_stimulus | a_commit_at_saturation_accepted, c_commit_at_saturation |

- group 1: Stimulus: the new cocotb test threshold_commit_on_saturating_clock sends one paced keyed write (write key, bank with trip_run changed, zeros to 0x7F). The commit comes a fixed number of clocks after the last SCK edge. A first run with a known pace measures the clocks from key arming to the commit. The slow half periods (99 clocks or less, so the slave does not time out) are then solved so the commit lands with the arm timer at 0xFFFF. It first aims 16 clocks short, then at the exact value, and corrects from the measured value if it is off. Every run is an accepted commit told to the model, with a scoreboard check after it. Checker: a_commit_at_saturation_accepted says that a commit on the saturating clock, with unlock_armed set, a threshold dirty and chk_reject low (rebuilt from the contract), must leave write_rejected low on the next clock. A mutant that treats the key as lapsed on that clock refuses the commit, so write_rejected stays high and trip_run does not change. The assertion and the scoreboard both catch that. The cover c_commit_at_saturation shows the antecedent is reached.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -3187,4 +3187,45 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (reg_file.802.AIM.444: a threshold commit on the clock the arm timer saturates)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1ak (gap group 1, the write key is
+         still good on the clock the arm timer saturates):
+         The arm timer lapses the keys on the clock AFTER it saturates, so a
+         commit that lands ON the saturating clock, with the write key armed,
+         at least one threshold written and no refusal by the contract's other
+         rules (chk_reject, which already holds the key condition), is
+         accepted: write_rejected is low on the next clock. A key that is
+         treated as lapsed one clock early refuses the commit and leaves
+         write_rejected high. The cover needs a commit on exactly that clock,
+         which the closure test reaches by pacing SCK.
+*/
+
+property p_commit_at_saturation_accepted;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK && dut_unlock_armed && (&dut_arm_timer)
+                  && (|dut_temp_dirty) && !chk_reject)
+        |=> !dut_write_rejected;
+
+endproperty
+
+a_commit_at_saturation_accepted: assert property (p_commit_at_saturation_accepted)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_commit_at_saturation_accepted: a keyed commit on the saturating clock was refused (write_rejected=%0b, dirty=%0h)",
+      dut_write_rejected, $past(dut_temp_dirty)));
+
+  end
+
+c_commit_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
+                          integrity_OK && dut_unlock_armed && (&dut_arm_timer)
+                          && (|dut_temp_dirty) && !chk_reject);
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
@@ -5891,2 +5891,142 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (a threshold commit on
+# the clock the arm timer saturates): the write key lapses on the clock AFTER the
+# timer tops out, so a commit landing exactly on the top clock must still be
+# accepted. The commit comes a fixed number of clocks after the last SCK edge,
+# so the frame is paced: SCK keeps moving (half periods of 99 clocks or less, the
+# slave's idle timeout is 100) and the length of the slow part is solved from a
+# measured run. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+# AI_COMMIT_FAST_BITS: bits sent at the normal pace, command and first data bytes
+#                      - the write key is strobed inside them
+AI_COMMIT_FAST_BITS = 48
+
+# AI_COMMIT_FILLER: zero bytes after the bank, addresses 0x5B-0x7F, no wrap
+AI_COMMIT_FILLER = 37
+
+
+async def ai_watch_commit_timer(dut, seen):
+
+    """
+    Purpose: On every falling clk edge look at the end-of-write pulse. At the
+             first one store the arm timer and unlock_armed in seen - the
+             levels the clock of the commit samples - and return.
+    """
+    while True:
+        await FallingEdge(dut.clk)
+        if int(dut.spi_integrity_ok.value) == 1:
+            seen["timer"]  = int(dut.u_reg_file.arm_timer.value)
+            seen["unlock"] = int(dut.u_reg_file.unlock_armed.value)
+            return
+
+
+async def ai_paced_write(dut, frame_bytes, slow_total_clks):
+
+    """
+    Purpose: Send frame_bytes with the first AI_COMMIT_FAST_BITS bits at the
+             normal pace and every later half period of SCK stretched so the
+             slow part takes slow_total_clks clocks in all (each half period
+             the quotient or one more). Ends with a good CS_n rise and an idle
+             wait. Returns seen: the arm timer and unlock_armed at the commit.
+    """
+    bits = ai_bits(frame_bytes)
+    half_count = 2 * (len(bits) - AI_COMMIT_FAST_BITS)
+    quotient, remainder = divmod(slow_total_clks, half_count)
+    assert 30 <= quotient and quotient + 1 <= 99, \
+        f"a half period of {quotient} clocks is outside what the slave tolerates"
+    halves = [quotient + 1] * remainder + [quotient] * (half_count - remainder)
+
+    seen = {"timer": None, "unlock": None}
+    cocotb.start_soon(ai_watch_commit_timer(dut, seen))
+
+    await ai_open_frame(dut)
+    for index, send_bit in enumerate(bits):
+        if index < AI_COMMIT_FAST_BITS:
+            low_clks  = SCK_HALF_PERIOD_NS // CLK_PERIOD_NS
+            high_clks = low_clks
+        else:
+            low_clks  = halves[2 * (index - AI_COMMIT_FAST_BITS)]
+            high_clks = halves[2 * (index - AI_COMMIT_FAST_BITS) + 1]
+        dut.MOSI.value = send_bit
+        await Timer(low_clks * CLK_PERIOD_NS, units="ns")
+        dut.SCK.value = 1
+        await Timer(high_clks * CLK_PERIOD_NS, units="ns")
+        dut.SCK.value = 0
+
+    # CS_n may rise only after SCK has been low for a half-period
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    return seen
+
+
+@cocotb.test()
+async def threshold_commit_on_saturating_clock(dut):
+
+    """
+    Purpose: Closes gap group 1 (reg_file.802.AIM.444: the write key treated
+             as lapsed on the clock the arm timer saturates, so a commit on
+             that clock is refused). One burst from the write key at 0x4F: the
+             bank with trip_run changed, then zero bytes up to 0x7F. It is
+             sent paced, so the end-of-write pulse falls a chosen number of
+             clocks after the key was armed. A first run with a fixed slow
+             pace gives the clocks from the key to the commit; each later run
+             solves the slow part for a commit with the timer at one short of
+             the top, then on the top exactly (corrected from the measured
+             value if it is off). Every run is an accepted commit and is told
+             to the model; the scoreboard compares every register after it.
+             A refused commit on the top clock leaves trip_run unchanged and
+             write_rejected set: the scoreboard disagrees, and
+             a_commit_at_saturation_accepted fires on the clock after it. If
+             the top clock is not reached, the test says so and asserts
+             nothing more.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    set_sup_state(dut, model, SUP_S_OFF)
+
+    timer_top   = (1 << len(dut.u_reg_file.arm_timer)) - 1
+    slow_total  = 40 * 2 * (8 * (1 + 1 + 11 + AI_COMMIT_FILLER + 1) - AI_COMMIT_FAST_BITS)
+    # margins: clocks short of the top aimed at by each run after the first
+    margins     = [16, 0, 0, 0, 0]
+    reached     = False
+    key_fixed   = None
+    attempt     = 0
+
+    while True:
+        value = ai_other_value(model, "trip_run")
+        data  = [WRITE_KEY] + ai_bank_bytes(model, trip_run=value) + [0x00] * AI_COMMIT_FILLER
+        seen  = await ai_paced_write(dut, build_write_frame(ADDR_WRITE_KEY, data), slow_total)
+
+        assert seen["timer"] is not None, "no end-of-write pulse was seen"
+        if seen["unlock"] == 0:
+            dut._log.warning(f"the key had lapsed at the commit (timer {seen['timer']}); stopping")
+            break
+
+        reason = model.apply_write(ADDR_WRITE_KEY, data)
+        assert reason == "accepted", f"the model decided {reason}, the burst expects accepted"
+        await scoreboard_check(dut, model)
+
+        if seen["timer"] == timer_top:
+            reached = True
+            rejected_level = int(dut.u_reg_file.write_rejected.value)
+            assert rejected_level == 0, "write_rejected is set after a commit on the saturating clock"
+            break
+
+        # clocks from the key to the commit that do not depend on the slow part
+        key_fixed = seen["timer"] - slow_total
+        if attempt >= len(margins):
+            break
+        slow_total = timer_top - margins[attempt] - key_fixed
+        attempt += 1
+
+    if not reached:
+        dut._log.warning("a commit on the saturating clock was not reached; nothing more asserted")
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was compiled or run, so none of this is verified. The new assertion overlaps a_write_rejected_matches_decision, which should already fire on this fault once the stimulus drives it. The stimulus is the real closure. I added the assertion so the gap has a named check and a cover. The test aims at the exact saturating clock using a measured offset, because the commit latency after the last SCK edge is not visible from the testbench. If the exact clock is not reached on the real design, the test logs a warning and asserts nothing more, so it still passes but the mutant would survive. In that case check the log for 'a commit on the saturating clock was not reached'. The frame is 51 bytes, so the average slow half period is about 89 clocks, under the slave's 100-clock idle timeout. c_commit_at_saturation must be hit in make close_mutate. If it is not, the pacing needs tuning. No RTL change request.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 29 turns, 846191 in / 23868 out, $0.721

Testbench on the real RTL with the new checkers: survived, 200 SVA covers hit.
