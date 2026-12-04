# Gap closure for `reg_file` - 2026-12-04 - commit 914bc52

Scratch run: `2026-12-04_075428_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | unclosable | a_key_readbacks, a_status_flag_bits, a_control_flag_bits, a_control_bits_by_source, a_time0_first_byte_live, a_time1_first_byte_live, a_time2_first_byte_live, a_bus_err_bytes_read_back, a_fault_clear_on_first_byte |
| 2 | reg_file.1006.AIM.241, reg_file.1006.AIM.247, reg_file.1006.AIM.263, reg_file.1006.AIM.355, reg_file.1012.AIM.123 | checker_and_stimulus | a_wd_restored_cleared_by_disable_on_expiry_clock, c_wd_expired_on_disable_commit |

- group 1: The read-mux items of this group are already checked bit by bit by the checks listed, and the stimulus for them is in the closure tests of earlier rounds. I added nothing new. The five listed mutants all depend on disable_armed being high while the address is 0x40 (AIM.269 and the DISABLE_KEY mutants) or 0x4F (AIM.269). No host write gets there. The key at 0x40 is taken as the address moves on to 0x41. The write to CONTROL at 0x41 always releases it, and every transaction end or abort clears it. a_key_readbacks therefore reads the same value from the mutant and the original at every reachable clock. I could not verify this from the RTL, which I cannot see. The earlier key-frame test exercises the nearest reachable cases but only logs the hit count. Stimulus needed: A frame that holds disable_armed high while spi_addr is 0x40 or 0x4F. As far as I can tell the slave and reg_file cannot produce one, and that would make these mutants equivalent. If the designer can show a legal sequence, a_key_readbacks already checks it. Only stimulus would be missing.

- group 2: reg_file.1012.AIM.123 is new here. Its case, a host disable committing on the clock the veto expires, was left out of the earlier rounds. The new property says that when the veto has expired, integrity_OK is up and a disable is pending, wd_restored is low on the next clock. The mutant leaves the flag set by the release. The new test watchdog_expires_on_disable_commit_clock holds the veto, stops 1 ms short of the timeout and sends a second keyed disable. It moves timestamp_ms inside the integrity_OK clock and reads wd_restored one falling edge later. I left spi_enable unchecked because the contract does not say which of the two events moves it, and I skip the scoreboard for the same reason. AIM.241, AIM.247, AIM.263 and AIM.355 are covered by the existing a_wd_release_keeps_pending_state, a_wd_release_keeps_arm_timer, a_watchdog_restores and a_watchdog_restores_key_armed, each with its test. I did not change them.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1699,4 +1699,41 @@
 */
 
+// Gap closure: groups 2 of the reg_file gap decisions (watchdog expiry on the clock a host disable commits)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 2l (gap group 2, expiry on the
+         clock a host disable commits):
+         wd_restored falls on every committed host disable (a_wd_restored_falls_only_on_host_disable
+         states the other direction). When the veto runs out on the very clock
+         a keyed disable commits, the host's disable is the later event and
+         has the last word on the flag: the next clock has wd_restored low,
+         not left set by the release. The flag is the only thing stated here,
+         because the contract leaves open which of the two moves spi_enable.
+         The cover needs exactly that clock, driven by moving timestamp_ms on
+         the clock integrity_OK is up with a disable pending.
+*/
+
+property p_wd_restored_cleared_by_disable_on_expiry_clock;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && chk_wd_expired && integrity_OK && dut_en_pending && !dut_en_pending_val)
+        |=> !dut_wd_restored;
+
+endproperty
+
+a_wd_restored_cleared_by_disable_on_expiry_clock: assert property (p_wd_restored_cleared_by_disable_on_expiry_clock)
+  else begin
+
+    sva_pkg::note_failure("a_wd_restored_cleared_by_disable_on_expiry_clock: wd_restored still set after a host disable committed on the clock the veto expired");
+
+  end
+
+c_wd_expired_on_disable_commit: cover property (@(posedge clk) disable iff (!rst_n)
+                                  chk_wd_expired && integrity_OK && dut_en_pending && !dut_en_pending_val);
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
@@ -2871,2 +2871,61 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
+# watchdog, fourth round (added to the section above; the tests above this
+# line are unchanged):
+#                     group 2 - watchdog_expires_on_disable_commit_clock: the
+#                               veto runs out on the clock a second keyed
+#                               disable commits
+# ==============================================================================
+
+
+@cocotb.test()
+async def watchdog_expires_on_disable_commit_clock(dut):
+
+    """
+    Purpose: Closes gap group 2 (a committing host disable on the clock the
+             watchdog releases the veto). Under a keyed disable the counter is
+             left 1 ms short of the timeout, then a second keyed disable
+             [disable key, CONTROL = 0] is sent and timestamp_ms is moved to
+             the timeout on the falling edge inside the clock integrity_OK is
+             up, with the disable pending. The host's disable is the later
+             event: on the next clock wd_restored must be low, not left set by
+             the release. A disable that no longer clears the flag on that
+             clock leaves it high. a_wd_restored_cleared_by_disable_on_expiry_clock
+             sees the clock; the flag is also read here, one clock after the
+             commit. No scoreboard pass follows: which of the two moves
+             spi_enable on that clock is left open by the contract.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    t_expiry = await ai_veto_one_ms_short(dut, model, 1000)
+
+    # seen: what the watcher below found; a dict so it can update the values
+    seen = {"disable_pending": False, "restored_after": None}
+
+    async def move_counter_on_commit():
+        await RisingEdge(dut.spi_integrity_ok)
+        await FallingEdge(dut.clk)
+        commit_up       = int(dut.spi_integrity_ok.value) == 1
+        pending_level   = int(dut.u_reg_file.en_pending.value)
+        pending_enable  = int(dut.u_reg_file.en_pending_val.value)
+        seen["disable_pending"] = commit_up and (pending_level == 1) and (pending_enable == 0)
+        dut.timestamp_ms.value = t_expiry
+        # the clock edge that follows takes the commit; one falling edge later
+        # its result is on the flag
+        await FallingEdge(dut.clk)
+        seen["restored_after"] = int(dut.u_reg_file.wd_restored.value)
+
+    cocotb.start_soon(move_counter_on_commit())
+    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    await ClockCycles(dut.clk, IDLE_CLKS)
+
+    assert seen["disable_pending"], "the counter was not moved inside the clock of the disable commit"
+    assert seen["restored_after"] == 0, \
+        "wd_restored still set after a host disable committed on the clock the veto expired"
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was compiled or simulated, so the gate has to judge both additions. I added to out/sva/reg_file_sva.sv and out/tb_additions/test_host_if.py. The checker has a new closure-section line, one property, one assertion and one cover, 2l. The test file has a new header block and one appended test. No existing line was changed.

The new assertion assumes the original design clears wd_restored when a host disable commits on the release clock, because the mutant description says the disable "no longer clears" it. If the original actually lets the release win on that clock, a_wd_restored_cleared_by_disable_on_expiry_clock and the test's wd_restored assertion would fail the real design and be rejected. In that case AIM.123 would be equivalent.

The test reads reg_file's en_pending_val net by name. If that name differs in the RTL, the test errors and the designer must correct it.

Group 1: the key-readback mutants look equivalent, as explained above.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 16 turns, 555400 in / 13199 out, $0.591

Testbench on the real RTL with the new checkers: survived, 110 SVA covers hit.
