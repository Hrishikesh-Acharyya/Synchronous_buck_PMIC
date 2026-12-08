# Gap closure for `pmic_top` - 2026-12-08 - commit 266ec41

Scratch run: `2026-12-08_102843_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.386.AIM.140, pmic_top.386.AIM.77, pmic_top.387.AIM.64, pmic_top.389.AIM.104, pmic_top.389.AIM.198, pmic_top.389.AIM.27, pmic_top.390.AIM.22, pmic_top.390.AIM.227, pmic_top.391.AIM.367, pmic_top.391.AIM.63 | stimulus_added | status_latch_follows_debounced_readback (cocotb), status_switch_follows_debounced_level (cocotb) |

- group 1: The bound checker only has pmic_top's own ports and no SPI or register-file signals, so it cannot see STATUS or FAULT_FLAGS. I closed the gap in the cocotb testbench by reading STATUS over SPI inside the debounce windows. I did not add checker logic.

- AIM.77 (SCR latch bit takes the undebounced read-back): the test pulses ovp_trip and reads STATUS at once. En is high before and after the read, so the debounced read-back is still 0. STATUS[3] must be 0. The mutant shows 1.
- AIM.140 (SCR latch bit ORs in latch_out): the test runs a persistent overcurrent and reads STATUS right after latch_out rises, while the read-back is still inside its debounce. STATUS[3] must be 0. The mutant shows 1. The check applies only if the read ends within 0.5 ms of the rise.
- AIM.64 (switch bit takes the undebounced switch): the test closes the switch and reads STATUS 5 ms later, inside the 20 ms debounce. STATUS[4] must be 0. It then drops the switch for 5 ms while running. STATUS[4] must stay 1 and the state must stay S_RUN. The mutant gets both wrong.

After each window I also check the settled values with the model.

I could not run anything. These tests are unverified against the real design. The two timing assumptions are that the latch read-back debounce is about the same as the fault debounce (FAULT_ASSERT_MS, 1 ms), and that a STATUS read ends well inside it. Stimulus needed: Partly. For the FAULT_FLAGS mutants (AIM.104, 198, 27, 22, 227, 367, 63) the register address and bit layout are not visible to me. host_if_constants.py is not in my workspace and the RTL is hidden. These mutants are still open: the CP bit with En low, with PWM high and with a RUN window trip; the OTP bit against the sticky fault_cause record; the UVLO bit masked by OTP, and its undebounced version. Once the FAULT_FLAGS address and bit positions are given, the tests are:
- CP bit: hold overcurrent or oc_per16 while the converter is stopped (CP_trig is gated by En in the harness, so use a stuck-high valley sample while En is low). Also read during PWM high, and with a RUN window trip that has not happened.
- OTP bit: raise OTP, wait for it to assert, release it, then read the live bit and expect 0 while the cause record stays set.
- OTP and UVLO together: assert both, then read STATUS and FAULT_FLAGS and expect both bits set.
- OTP and UVLO undebounced: read FAULT_FLAGS 0.5 ms into each assert and each release.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -1357,2 +1357,91 @@
 
     await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def status_latch_follows_debounced_readback(dut):
+
+    """
+    Purpose: Gap group 1 (SCR latch status bit). STATUS[3] reports the debounced
+             SCR read-back and nothing else. Two reads inside the read-back's
+             debounce window: (a) the analog OVP trips the SCR and STATUS is read
+             at once, with En still high (the supervisor has not yet seen the
+             latch), so the bit must still be clear - an undebounced latch_stat
+             shows it already; (b) a persistent overcurrent runs the strikes out
+             and STATUS is read right after the CPLD's own latch_out rises, when
+             the read-back is still undebounced - a bit that ORs in latch_out is
+             already set. After the debounce the bit is set in both cases.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await pulse_knob(dut, "ovp_trip", 10)
+    model.ovp_trip()
+    en_before = int(dut.En.value)
+    status = await read_register(dut, ADDR_STATUS)
+    en_after = int(dut.En.value)
+    assert en_before == 1, "En already low when STATUS was read after the OVP trip"
+    if en_after == 1:
+        assert (status >> 3) & 1 == 0, \
+            "STATUS latch set while En is still high: the bit is not the debounced read-back"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    status = await read_register(dut, ADDR_STATUS)
+    assert (status >> 3) & 1 == 1, "STATUS latch clear after the debounced OVP trip"
+    await check(dut, model)
+
+    await press_reset_button(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    rose = await edge_within(dut, "latch_out", rising=True, timeout_ms=SETTLE_LATCH_MS)
+    assert rose is not None, "latch_out never rose under a persistent overcurrent"
+    status = await read_register(dut, ADDR_STATUS)
+    elapsed_ms = get_sim_time("ns") / 1_000_000 - rose
+    if elapsed_ms < 0.5 * FAULT_ASSERT_MS:
+        assert (status >> 3) & 1 == 0, \
+            f"STATUS latch set {elapsed_ms:.3f} ms after latch_out rose, before the read-back debounced"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await set_knob(dut, model, "overcurrent", 0)
+    status = await read_register(dut, ADDR_STATUS)
+    assert (status >> 3) & 1 == 1, "STATUS latch clear after the strikes latched"
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def status_switch_follows_debounced_level(dut):
+
+    """
+    Purpose: Gap group 1 (enable-switch status bit). STATUS[4] is the debounced
+             switch, the level that gates the supervisor. Switch turned on: 5 ms
+             later (debounce 20 ms) the bit is still clear. Running, then a drop
+             of the switch for 5 ms, shorter than the debounce: the bit stays
+             set and the converter keeps running. A bit fed the synchronised,
+             undebounced switch gets both wrong.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+
+    await set_knob(dut, model, "en_from_switch", 1)
+    await wait_ms(dut, model, 5)
+    status = await read_register(dut, ADDR_STATUS)
+    assert (status >> 4) & 1 == 0, "STATUS en_switch set 5 ms after the switch closed, inside its debounce"
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+
+    await FallingEdge(dut.clk)
+    dut.en_from_switch.value = 0
+    await wait_ms(dut, model, 5)
+    status = await read_register(dut, ADDR_STATUS)
+    assert (status >> 4) & 1 == 1, "STATUS en_switch dropped on a 5 ms switch drop-out, inside its debounce"
+    assert status & 0x3 == S_RUN, f"STATUS state {status & 0x3} during the switch drop-out, wanted S_RUN"
+    await FallingEdge(dut.clk)
+    dut.en_from_switch.value = 1
+    await wait_ms(dut, model, 1)
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
```

Agent's note: I appended two cocotb tests to out/tb_additions/test_pmic_top.py, below the existing AI-written header. They cover AIM.77, AIM.140 and AIM.64. The tests are not yet run, so none of the three mutants is confirmed killed.

I made no checker change. pmic_top_sva has no ports that carry STATUS or FAULT_FLAGS, and rule 5 forbids a new bind. A checker for these bits would need new dut_ ports on the bind. I did not write that request: I can't see the signal names, and it would not have closed the FAULT_FLAGS mutants without them.

The seven FAULT_FLAGS mutants are not closed. The reason is that I don't have the FAULT_FLAGS address or bit layout. I did not guess them, because a wrong guess would fail on the real design.

The header title line still reads "groups 3, 4, 5, 6". I left it unchanged because rule 8b forbids editing existing lines. This group-1 section sits under that title.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 14 turns, 432880 in / 10538 out, $0.421

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
