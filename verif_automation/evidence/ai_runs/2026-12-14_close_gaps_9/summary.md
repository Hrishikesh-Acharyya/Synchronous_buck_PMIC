# Gap closure for `pmic_top` - 2026-12-14 - commit d93f4f4

Scratch run: `2026-12-14_142321_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.393.AIM.368, pmic_top.394.AIM.362, pmic_top.396.AIM.193, pmic_top.420.AIM.247, pmic_top.420.AIM.282, pmic_top.420.AIM.306, pmic_top.420.AIM.341, pmic_top.421.AIM.108, pmic_top.421.AIM.261, pmic_top.421.AIM.339, pmic_top.421.AIM.8, pmic_top.421.AIM.93 | stimulus_added | a_telemetry_counters_off_and_soft_start, a_telemetry_counters_in_hiccup, a_telemetry_counters_disabled_latched_capped, a_telemetry_fcount_ss_held_in_run |

- group 1: Stimulus: four cocotb tests appended under the AI-written header (batch A block). DUTY_COUNT (0x13) and PREV_PERIOD (0x14) are read over SPI in S_OFF straight after reset, in S_SS (40 ms ramp, gate still cut), in S_HICCUP (5 ms hiccup base, 10 ms cool-down, STATUS confirms S_HICCUP), after a keyed host disable, latched after a persistent overcurrent, and in S_RUN with a 100-clock modulator pulse cut to 84 at the gate. Before each read the modulator on-time is moved (37, 66 or 100 clocks), and the readings are compared exactly with the modulator's own on-time and 111-clock period (both registers read one below the clocks counted). FCOUNT_SS (0x16) is read in S_RUN after a soft start with 13 of every 16 cycles faulted (TRIP_RUN raised to 16): every 32-cycle window holds 26, so it must read 26, and 26 again 5 ms later. Kills: S_OFF/host-disabled/hiccup/latched reads catch pwm_stats held in reset or unfed outside switching (420.AIM.247/282/306/341, 421.AIM.108/339) and the En- or S_RUN-gated register views (393.AIM.368, 394.AIM.362); the S_SS and above-ceiling reads catch the PWM_out feed (421.AIM.8); 37 vs the inverted 74 catches 421.AIM.93; the S_RUN read of FCOUNT_SS catches 396.AIM.193. All four pass on the real RTL. 421.AIM.261 (raw Osc_in instead of the synchronised PWM) is not reached: see stimulus_needed. Stimulus needed: pmic_top.421.AIM.261 only: the harness drives Osc_in on the clock grid, so the raw pin and the synchronised PWM have the same widths and period and differ only by the synchroniser's two-clock latency, which DUTY_COUNT/PREV_PERIOD over SPI do not show without encoding the SPI capture clock. Closing it needs either a harness knob that moves Osc_in edges off the clock grid or a sub-clock glitch the synchroniser must remove (pmic_top_harness.sv is read-only here), or a bound check that pwm_stats' input is the synchronised modulator net (a pwm_stats_sva port, outside this test file).

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,270 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# Batch A - gap group 1 of the pmic_top gap decisions: "telemetry counters read
+# only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD,
+# FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host
+# disable, and duty and period are not compared with the modulator's own pulse
+# widths".
+#
+# AI-written, below the same header as the tests above; everything above the
+# header is the designer's. These tests read DUTY_COUNT and PREV_PERIOD in
+# S_OFF (never enabled, host-disabled, latched), in S_SS, in S_HICCUP and in
+# S_RUN above the ceiling, each time after moving the modulator's on-time, and
+# compare them exactly with the modulator's own pulse width and period as the
+# harness drives them. FCOUNT_SS is read in S_RUN after a soft start that saw
+# faulted cycles. The register addresses are fixed below: host_if_constants
+# has no names for them, so a lookup by name would skip the checks.
+# ==============================================================================
+
+# _A_ON_OFF: modulator on-time while the converter is off - not the nominal 50,
+#            so a measurement frozen at the last S_RUN width reads wrong, and
+#            not half the period, so the inverted pulse (74 clocks) differs too
+_A_ON_OFF = 37
+# _A_ON_ALT: a second on-time, above the early soft-start ceiling, so a gate
+#            pulse cut by the ramp is shorter than the modulator's
+_A_ON_ALT = 66
+# _A_SLOW_CYCLES_PER_STEP: ramp cycles per step for a soft start of about 40 ms,
+#                          long enough to read the counters inside S_SS
+_A_SLOW_CYCLES_PER_STEP = 255
+# _A_LONG_HICCUP_BASE: a 5 ms hiccup base in clocks, so the first cool-down
+#                      (10 ms) outlasts the counter reads made inside it
+_A_LONG_HICCUP_BASE = 250_000
+# _A_SETTLE_CLKS: clocks for the measurement to follow a new on-time - three
+#                 modulator periods
+_A_SETTLE_CLKS = 3 * 111
+# _A_SS_FAULTS_PER16: faulted cycles of every 16 during the soft start - 26 of
+#                     32, under the 28-of-32 soft-start trip
+_A_SS_FAULTS_PER16 = TRIP_SS_DEFAULT // 2 - 1
+
+
+# _A_ADDR_DUTY_COUNT, _A_ADDR_PREV_PERIOD, _A_ADDR_FCOUNT_SS: the telemetry
+#   registers. host_if_constants names none of them, so they were located by
+#   reading the register map over SPI while moving the modulator's on-time and
+#   faulting the soft start (0x13 follows the on-time, 0x14 the period, 0x16
+#   the soft-start fault count). Between STRIKE_LEVEL (0x12) and TIME (0x18).
+_A_ADDR_DUTY_COUNT, _A_ADDR_PREV_PERIOD, _A_ADDR_FCOUNT_SS = 0x13, 0x14, 0x16
+# _A_COUNT_OFFSET: DUTY_COUNT and PREV_PERIOD hold the last index of their
+#                  count, one below the clocks counted: a 50-clock pulse reads
+#                  49 and the 111-clock period 110. The same offset in both.
+_A_COUNT_OFFSET = 1
+
+
+async def _a_write_timer_bank(dut, model, hiccup_base_clks, cycles_per_step):
+
+    """
+    Purpose: One keyed frame writing the whole bank as configure_fast_timers
+             does, but with the given hiccup base and ramp cycles per step (both
+             S_OFF-only, so written before the switch is turned on). The model
+             takes the same timers.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+    from top_constants import FAST_CLEAN_RUN
+
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
+            + bytes_le(hiccup_base_clks, 3) + [cycles_per_step] + bytes_le(FAST_CLEAN_RUN, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+    model.fast_timers()
+    model.hiccup_base_ms  = hiccup_base_clks * CLK_PERIOD_NS / 1_000_000
+    model.cycles_per_step = cycles_per_step
+
+
+async def _a_set_modulator(dut, on_clks):
+
+    """
+    Purpose: Move the modulator's on-time just after one of its rising edges,
+             so the change adds no edge of its own, and let three periods pass
+             for the measurement to follow.
+    """
+    await RisingEdge(dut.Osc_in)
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = on_clks
+    await ClockCycles(dut.clk, _A_SETTLE_CLKS)
+
+
+async def _a_expect_duty_and_period(dut, on_clks, where):
+
+    """
+    Purpose: Read DUTY_COUNT and PREV_PERIOD and compare them exactly with the
+             modulator's own on-time and period, as the harness drives them.
+    """
+    from top_constants import OSC_PERIOD_CLKS
+    duty   = await read_register(dut, _A_ADDR_DUTY_COUNT)
+    period = await read_register(dut, _A_ADDR_PREV_PERIOD)
+    dut._log.info(f"{where}: DUTY_COUNT {duty}, PREV_PERIOD {period}, modulator {on_clks}/{OSC_PERIOD_CLKS}")
+    assert duty == on_clks - _A_COUNT_OFFSET, \
+        f"{where}: DUTY_COUNT {duty}, the modulator's on-time is {on_clks} clocks (reads {on_clks - _A_COUNT_OFFSET})"
+    assert period == OSC_PERIOD_CLKS - _A_COUNT_OFFSET, \
+        f"{where}: PREV_PERIOD {period}, the modulator's period is {OSC_PERIOD_CLKS} clocks (reads {OSC_PERIOD_CLKS - _A_COUNT_OFFSET})"
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def a_telemetry_counters_off_and_soft_start(dut):
+
+    """
+    Purpose: Gap group 1 (DUTY_COUNT and PREV_PERIOD in S_OFF and S_SS). Straight
+             after reset, the converter never enabled (S_OFF, En low, PWM_out
+             low), the modulator's on-time is moved to 37 clocks: DUTY_COUNT
+             must show 37 clocks and PREV_PERIOD 111 (each read one below, see
+             _A_COUNT_OFFSET). Then a 40 ms soft start: in S_SS, with the gate
+             pulse still cut by the ramp, the on-time is moved to 66 and the
+             counters must show 66 and 111. A pwm_stats held in reset
+             or not fed while En is low or outside S_SS/S_RUN, one fed PWM_out
+             or the inverted modulator, a DUTY_COUNT shown only while En is high
+             and a PREV_PERIOD shown only in S_RUN all read another value.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    await wait_ms(dut, model, 0.5)
+    await _a_set_modulator(dut, _A_ON_OFF)
+    assert int(dut.En.value) == 0 and int(dut.PWM_out.value) == 0, "converter not off after reset"
+    await _a_expect_duty_and_period(dut, _A_ON_OFF, "S_OFF after reset")
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_OFF, f"STATUS state {status & 0x3} after reset, wanted S_OFF"
+
+    await _a_write_timer_bank(dut, model, 50_000, _A_SLOW_CYCLES_PER_STEP)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 3)
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3}, wanted S_SS in a slowed ramp"
+    await _a_set_modulator(dut, _A_ON_ALT)
+    gate = await measure_pulse(dut, "PWM_out")
+    assert gate < _A_ON_ALT, f"gate pulse {gate} clocks in S_SS, not cut short of the modulator's {_A_ON_ALT}"
+    await _a_expect_duty_and_period(dut, _A_ON_ALT, "S_SS")
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_SS, "the ramp ended inside the counter reads"
+
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def a_telemetry_counters_in_hiccup(dut):
+
+    """
+    Purpose: Gap group 1 (DUTY_COUNT and PREV_PERIOD in S_HICCUP). With a 5 ms
+             hiccup base, one overcurrent trip gives a 10 ms cool-down. Inside
+             it (STATUS shows S_HICCUP, En low) the modulator's on-time is moved
+             to 37 clocks and the counters must show 37 and 111. A pwm_stats
+             held in reset through the cool-down or while En is low, or not fed
+             outside S_SS/S_RUN, reads 0 or the old 50. The converter then
+             retries to S_RUN as the model expects.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    await _a_write_timer_bank(dut, model, _A_LONG_HICCUP_BASE, 1)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    await _a_expect_duty_and_period(dut, OSC_ON_NOMINAL, "S_RUN")
+
+    cool_down = await trip_once(dut, model)
+    assert cool_down >= 9, f"the model expects a {cool_down} ms cool-down, wanted 10"
+    await wait_ms(dut, model, 0.3)
+    assert int(dut.En.value) == 0, "En high 0.3 ms after a trip, not in a cool-down"
+    await _a_set_modulator(dut, _A_ON_OFF)
+    await _a_expect_duty_and_period(dut, _A_ON_OFF, "S_HICCUP")
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == 3, f"STATUS state {status & 0x3} after the counter reads, wanted S_HICCUP"
+    assert int(dut.En.value) == 0, "the cool-down ended inside the counter reads"
+
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await settle(dut, model, cool_down + 1)
+    await check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def a_telemetry_counters_disabled_latched_capped(dut):
+
+    """
+    Purpose: Gap group 1 (DUTY_COUNT and PREV_PERIOD after a host disable, above
+             the ceiling and after a latch). (a) Keyed host disable: S_OFF, the
+             on-time moved to 37 - the counters show 37 and 111. (b) Back in
+             S_RUN, a 100-clock modulator pulse that pwm_mask cuts to 84: the
+             counters read the modulator's 100, not the gate's. (c) A persistent
+             overcurrent latches the strikes; latched, the on-time moved to 66 -
+             the counters show 66 and 111. A pwm_stats cleared while the host
+             enable is clear or while the latch is set, or fed PWM_out, reads
+             another value.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.5)
+    await check(dut, model)
+    await _a_set_modulator(dut, _A_ON_OFF)
+    assert int(dut.En.value) == 0, "En high with the host enable clear"
+    await _a_expect_duty_and_period(dut, _A_ON_OFF, "host-disabled")
+
+    await _a_set_modulator(dut, OSC_ON_NOMINAL)
+    await host_enable(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    await _a_set_modulator(dut, OSC_ON_ABOVE_CEILING)
+    gate = await measure_pulse(dut, "PWM_out")
+    assert gate == MAX_ON_COUNTS + 1, f"PWM_out pulse {gate} clocks, ceiling {MAX_ON_COUNTS} + 1"
+    await _a_expect_duty_and_period(dut, OSC_ON_ABOVE_CEILING, "S_RUN above the ceiling")
+    await _a_set_modulator(dut, OSC_ON_NOMINAL)
+
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    await wait_ms(dut, model, SETTLE_LATCH_MS)
+    await set_knob(dut, model, "overcurrent", 0)
+    await check(dut, model)
+    assert model.latch_out == 1 and int(dut.latch_out.value) == 1, "the strikes did not latch"
+    await _a_set_modulator(dut, _A_ON_ALT)
+    await _a_expect_duty_and_period(dut, _A_ON_ALT, "latched")
+
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def a_telemetry_fcount_ss_held_in_run(dut):
+
+    """
+    Purpose: Gap group 1 (FCOUNT_SS through S_RUN). TRIP_RUN is raised to 16, so
+             the run window cannot trip, and 13 of every 16 cycles are faulted
+             through the soft start (26 of 32, under the 28-of-32 trip): the
+             converter ramps through to S_RUN with no strike, and the soft-start
+             window has counted faults. Every 32-cycle window of the pattern
+             holds exactly 26 faulted cycles, so in S_RUN, after the faults are
+             removed, FCOUNT_SS must read 26, and 26 again 5 ms later: the
+             soft-start count is frozen and readable through S_RUN. A FCOUNT_SS
+             shown only in S_SS reads 0 there.
+    """
+    from top_constants import WINDOW_SS
+
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+    await write_live_thresholds(dut, trip_run=WINDOW_RUN)
+
+    dut.oc_per16.value = _A_SS_FAULTS_PER16
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    dut.oc_per16.value = 0
+    await wait_ms(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 0
+
+    first = await read_register(dut, _A_ADDR_FCOUNT_SS)
+    await wait_ms(dut, model, 5)
+    second = await read_register(dut, _A_ADDR_FCOUNT_SS)
+    dut._log.info(f"FCOUNT_SS in S_RUN: {first}, then {second}")
+    assert first == 2 * _A_SS_FAULTS_PER16, \
+        f"FCOUNT_SS {first} in S_RUN, the soft start ended with {2 * _A_SS_FAULTS_PER16} of its {WINDOW_SS} cycles faulted"
+    assert second == first, f"FCOUNT_SS moved from {first} to {second} in S_RUN, where it is frozen"
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_RUN, f"STATUS state {status & 0x3} at the FCOUNT_SS reads, wanted S_RUN"
+
+    await check_sva(dut, failures_before)
```

Agent's note: host_if_constants names no DUTY_COUNT, PREV_PERIOD or FCOUNT_SS address: the earlier AI tests counters_readable_in_every_state and counters_in_off_and_soft_start look them up by name (counter_address) and silently skip every counter check, and counters_readable_in_every_state's FCOUNT_SS != 0 check never runs (it would fail after a fault-free soft start, where FCOUNT_SS reads 0). The new tests fix the addresses (0x13, 0x14, 0x16), located by reading the register map over SPI in the trials; the designer may want to add named constants to host_if_constants and confirm the map. Both counters read one below the clocks counted (50-clock pulse reads 49, the 111-clock period 110); the tests use that encoding explicitly - please confirm it is intended. FTIME has no mutant in this batch; it is read by the existing fault_time_is_episode_start. [Coordinator: outcome word(s) [(1, 'closed')] were not in the schema's list and were changed to stimulus_added, which is what the group's tests are.]

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
