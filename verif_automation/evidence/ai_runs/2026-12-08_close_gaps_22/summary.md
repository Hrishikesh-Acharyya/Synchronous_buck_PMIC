# Gap closure for `pmic_top` - 2026-12-08 - commit 0bbc39d

Scratch run: `2026-12-08_220509_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.421.AIM.261, pmic_top.421.AIM.339, pmic_top.421.AIM.8, pmic_top.421.AIM.93 | stimulus_added | counters_in_off_and_soft_start, counters_readable_in_every_state (existing) |
| 2 | pmic_top.428.AIM.358, pmic_top.429.AIM.293, pmic_top.429.AIM.65, pmic_top.430.AIM.366, pmic_top.430.AIM.49, pmic_top.431.AIM.74 | stimulus_added | fault_log_otp_and_uvlo_together, fault_log_survives_switch_off_and_writes, fault_log_ignores_undebounced_flags |

- group 1: The checker's ports do not include DUTY_COUNT or PREV_PERIOD, so a checker can't close this group and I wrote none. I added a cocotb test that reads DUTY_COUNT and PREV_PERIOD over SPI and compares them with the modulator's own pulse width and period. It reads in S_OFF right after reset, in S_SS (ramp slowed to 255 cycles per step so it is still running), and in S_RUN with a pulse above the ceiling, where PWM_out is cut to MAX_ON+1 but the reading must stay 100. Mutants this should kill: 339 (measures only in S_SS and S_RUN) reads wrong in S_OFF. 8 (masked PWM_out) reads the cut width in S_SS and above the ceiling, and zero in S_OFF. 93 (inverted PWM) reads the low time. Mutant 261 (raw Osc_in): the harness drives Osc_in from the clk domain, so the raw and synchronised widths are equal. I expect it to survive, but I haven't run it. Stimulus needed: For 261: an asynchronous modulator input, or a way to see the 2-clock sync latency in the counters. The harness has neither, and SPI reads are far slower than the latency.

- group 2: The checker has no port for fault_cause, so I wrote no SVA and added cocotb tests that read the log register over SPI. The address is host_if_constants' name for it, else 0x1D. I don't know the bit encoding, so every check compares readings with each other. (1) OTP alone and UVLO alone each differ from the baseline and from each other. OTP and UVLO driven on the same clock must log a superset of both single values. This is for 293 and 366, where one cause masks the other. (2) After an OTP stop, turning the switch off, a write to the log address and an aborted frame must all leave the log unchanged. This is for 358, where the log is held in reset while the switch is off. (3) OTP and UVLO pulses of 0.8 ms, under the 1 ms debounce, leave the log at its baseline. An OVP trip read at once, while En is still high, also leaves it at baseline, and after the debounce the log changes. This is for 65, 49 and 74, which use undebounced flags. These tests assume the log is a bit-per-cause register that keeps its value after the fault clears, and that the settled baseline after bring_up does not already contain the OTP or UVLO bits. If either assumption is wrong, the tests could fail on the real design, or a mutant could survive. I haven't run them.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -1586,2 +1586,244 @@
     await check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# SS_SLOW_CYCLES_PER_STEP: soft-start cycles per ramp step, long enough that the
+#                          ramp (about 40 ms) outlasts the counter reads
+SS_SLOW_CYCLES_PER_STEP = 255
+# ADDR_FAULT_LOG_DEFAULT: the fault-cause register, 0x1D, if host_if_constants names none
+ADDR_FAULT_LOG_DEFAULT = 0x1D
+
+
+def fault_log_address():
+
+    """
+    Purpose: The fault-cause register address: host_if_constants' name for it,
+             else 0x1D.
+    """
+    address = counter_address("ADDR_FAULT_CAUSE", "ADDR_FAULT_LOG", "ADDR_FAULT")
+    return ADDR_FAULT_LOG_DEFAULT if address is None else address
+
+
+async def read_fault_log(dut):
+
+    """
+    Purpose: One read of the fault-cause register.
+    """
+    return await read_register(dut, fault_log_address())
+
+
+async def both_faults_at_once(dut, model, value):
+
+    """
+    Purpose: OTP and UVLO driven on the same falling edge, so both qualify in
+             the same clock.
+    """
+    await FallingEdge(dut.clk)
+    dut.OTP_trig.value  = value
+    dut.UVLO_trig.value = value
+    model.set_otp(value)
+    model.set_uvlo(value)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def counters_in_off_and_soft_start(dut):
+
+    """
+    Purpose: Gap group 1 (DUTY_COUNT, PREV_PERIOD in S_OFF and S_SS and above the
+             ceiling). The modulator measurement is the synchronised modulator
+             pulse, whatever the state and whatever the gate does: (a) in S_OFF
+             straight after reset, never enabled; (b) in S_SS, with the ramp
+             slowed so it is still running, where the gate pulse is still cut
+             short of the modulator's; (c) in S_RUN with a modulator pulse
+             above the ceiling, where the gate is cut to MAX_ON + 1 but the
+             reading must stay the modulator's. A measurement of the gate
+             pulse, of the inverted modulator, or one made only in some states
+             reads another width.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+    from top_constants import FAST_CLEAN_RUN
+
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    await wait_ms(dut, model, 1)
+    assert int(dut.En.value) == 0
+    await expect_modulator_counters(dut, OSC_ON_NOMINAL, "S_OFF after reset")
+
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
+            + bytes_le(50_000, 3) + [SS_SLOW_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 3)
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3}, wanted S_SS in a slowed ramp"
+    await expect_modulator_counters(dut, OSC_ON_NOMINAL, "S_SS")
+    dut.osc_on_clks.value = OSC_ON_ALT
+    await ClockCycles(dut.clk, 400)
+    await expect_modulator_counters(dut, OSC_ON_ALT, "S_SS, modulator changed")
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_SS, "the ramp ended inside the counter reads"
+
+    await host_disable(dut, model)
+    await set_knob(dut, model, "en_from_switch", 0)
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await configure_fast_timers(dut, model)
+    await host_enable(dut, model)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
+    await ClockCycles(dut.clk, 400)
+    width = await measure_pulse(dut, "PWM_out")
+    assert width == MAX_ON_COUNTS + 1, f"PWM_out pulse {width} clocks, ceiling {MAX_ON_COUNTS} + 1"
+    await expect_modulator_counters(dut, OSC_ON_ABOVE_CEILING, "S_RUN above the ceiling")
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def fault_log_otp_and_uvlo_together(dut):
+
+    """
+    Purpose: Gap group 2 (OTP and UVLO together). With OTP alone and UVLO alone
+             the fault-cause register takes a different value from the settled
+             baseline, and the two differ. With both faults qualifying in the
+             same clock the register holds every bit either one gave: neither
+             cause may outrank or mask the other. The register is compared with
+             its own readings, so the test does not depend on the encoding.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    base = await read_fault_log(dut)
+
+    await set_knob(dut, model, "OTP_trig", 1)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    log_otp = await read_fault_log(dut)
+    await set_knob(dut, model, "OTP_trig", 0)
+    await settle(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+
+    await set_knob(dut, model, "UVLO_trig", 1)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    log_uvlo = await read_fault_log(dut)
+    await set_knob(dut, model, "UVLO_trig", 0)
+    await settle(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+
+    assert log_otp != base, f"fault log {log_otp:#04x} unchanged by an over-temperature stop"
+    assert log_uvlo != base, f"fault log {log_uvlo:#04x} unchanged by an undervoltage stop"
+    assert log_otp != log_uvlo, f"fault log {log_otp:#04x} the same for OTP and UVLO"
+
+    await both_faults_at_once(dut, model, 1)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    log_both = await read_fault_log(dut)
+    assert log_both & log_otp == log_otp, \
+        f"fault log {log_both:#04x} with OTP and UVLO together lost the OTP bits {log_otp:#04x}"
+    assert log_both & log_uvlo == log_uvlo, \
+        f"fault log {log_both:#04x} with OTP and UVLO together lost the UVLO bits {log_uvlo:#04x}"
+    await both_faults_at_once(dut, model, 0)
+    await settle(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def fault_log_survives_switch_off_and_writes(dut):
+
+    """
+    Purpose: Gap group 2 (the record must not clear). After an over-temperature
+             stop the fault-cause register holds its value when the enable
+             switch is then turned off and the debounce has passed, when a write
+             is aimed at its address, and when a write frame is aborted. A
+             record held in reset while the switch is off, or one a write clears,
+             reads back changed.
+    """
+    from spi_driver import spi_write
+
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    base = await read_fault_log(dut)
+
+    await set_knob(dut, model, "OTP_trig", 1)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    log_otp = await read_fault_log(dut)
+    assert log_otp != base, f"fault log {log_otp:#04x} unchanged by an over-temperature stop"
+
+    await set_knob(dut, model, "en_from_switch", 0)
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    log_off = await read_fault_log(dut)
+    assert log_off == log_otp, f"fault log {log_off:#04x} after the switch went off, was {log_otp:#04x}"
+
+    await spi_write(dut, fault_log_address(), [0x00])
+    log_write = await read_fault_log(dut)
+    assert log_write == log_otp, f"fault log {log_write:#04x} after a write to its address, was {log_otp:#04x}"
+
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 0
+    await ClockCycles(dut.clk, 20)
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, 20)
+    log_abort = await read_fault_log(dut)
+    assert log_abort == log_otp, f"fault log {log_abort:#04x} after an aborted frame, was {log_otp:#04x}"
+
+    await set_knob(dut, model, "OTP_trig", 0)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def fault_log_ignores_undebounced_flags(dut):
+
+    """
+    Purpose: Gap group 2 (debounced causes only). The fault-cause register is
+             fed the same debounced flags the supervisor acts on. Over-temperature
+             and undervoltage pulses of 0.8 ms, shorter than the 1 ms debounce,
+             leave it at its baseline. After the analog OVP trips the SCR, a
+             read made at once, while En is still high and the read-back has not
+             yet debounced, still shows the baseline; after the debounce it
+             shows the OVP cause. A log fed the synchronised, undebounced flags
+             changes on the glitch or on the early read.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    base = await read_fault_log(dut)
+
+    for knob in ["OTP_trig", "UVLO_trig"]:
+        await glitch_knob(dut, knob, 1, ms_clocks(0.8 * FAULT_ASSERT_MS))
+        await wait_ms(dut, model, 0.5)
+        await check(dut, model)
+        after = await read_fault_log(dut)
+        assert after == base, f"fault log {after:#04x} after a sub-debounce {knob} pulse, was {base:#04x}"
+
+    await pulse_knob(dut, "ovp_trip", 10)
+    model.ovp_trip()
+    en_before = int(dut.En.value)
+    early = await read_fault_log(dut)
+    en_after = int(dut.En.value)
+    assert en_before == 1, "En already low when the fault log was read after the OVP trip"
+    if en_after == 1:
+        assert early == base, \
+            f"fault log {early:#04x} shows the OVP before its read-back debounced, was {base:#04x}"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    late = await read_fault_log(dut)
+    assert late != base, f"fault log {late:#04x} unchanged after the debounced OVP trip"
+
+    await check_sva(dut, failures_before)
```

Agent's note: I wrote only out/tb_additions/test_pmic_top.py, by appending below the existing AI header. No existing line changed. Both groups are stimulus-only, because the checker pmic_top_sva has no port for DUTY_COUNT, PREV_PERIOD or fault_cause, so I made no change to the SVA. Nothing has been run. The new tests are counters_in_off_and_soft_start, fault_log_otp_and_uvlo_together, fault_log_survives_switch_off_and_writes and fault_log_ignores_undebounced_flags. They depend on two unseen things: the fault-cause register address (the constants file isn't in my workspace, so I fall back to 0x1D) and the log's reset and clear behaviour. The designer should check both before promoting. The fault-log tests also don't cover the extra cases from the gap text (OVP and UVLO combinations, a hiccup out of S_SS, a single CP excursion), because I can't predict the encoding for those. No RTL change request."

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 13 turns, 403271 in / 15813 out, $0.451

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
