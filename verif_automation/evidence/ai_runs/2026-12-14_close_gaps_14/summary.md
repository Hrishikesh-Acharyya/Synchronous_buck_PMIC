# Gap closure for `pmic_top` - 2026-12-14 - commit 621fbdd

Scratch run: `2026-12-14_145259_close_gaps`. Models: not reported. Gate: **FAILED**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.491.AIM.135, pmic_top.496.AIM.68, pmic_top.497.AIM.164, pmic_top.499.AIM.361 | stimulus_added | led_red1_blink_half_period_through_hiccup, led_red1_solid_from_cpld_latch_out |
| 2 | pmic_top.248.AIM.161, pmic_top.254.AIM.15, pmic_top.254.AIM.187, pmic_top.267.AIM.182, pmic_top.388.AIM.194, pmic_top.388.AIM.342, pmic_top.388.AIM.369 | stimulus_added | switch_press_restores_host_enable_next_clock, switch_press_restore_waits_for_debounce, switch_press_restores_host_enable_while_faulted, switch_press_collides_with_host_disable |

- group 1: Cocotb stimulus at the harness ports, checked at the LED pins. led_red1_blink_half_period_through_hiccup programs a 1 s clean-run window and a 5 ms hiccup base, takes one strike, waits for Red_LED1 to light, and at once takes a second strike: through the 20 ms cool-down (STATUS read as S_HICCUP) and the soft-start retry (STATUS read as S_SS) Red_LED1 must stay lit, and pgood_LED must equal PGOOD (both low); Green_LED is dark in the cool-down. The lit half-period must end 125 ms (to two clocks) after it began. A blink counter that counts 56250 clocks (pmic_top.491.AIM.135) ends it after about 1.1 ms; a Red_LED1 that shows strikes only in S_RUN (pmic_top.497.AIM.164) goes dark at the hiccup entry. led_red1_solid_from_cpld_latch_out runs the strikes out with a persistent overcurrent in the first, dark half of the blink (Red_LED1 logged 0 at the rise on the real design) and requires Red_LED1 solid within 2 clocks of latch_out rising and steady for 2 ms, then pgood_LED = PGOOD = 0; a Red_LED1 fed the debounced SCR read-back (pmic_top.496.AIM.68) stays dark for about 1 ms. Both pass on the real RTL. pmic_top.499.AIM.361 (green LED lit in soft start) is NOT closed: the real design already lights Green_LED in S_SS, so the test for it (led_green_dark_in_soft_start) fails on the real RTL and is held back as a suspected RTL bug - see note.

- group 2: Cocotb stimulus at the harness ports; spi_enable is read through STATUS[5] and En at its pin. switch_press_restores_host_enable_next_clock makes the same press twice at the same modulator phase, first with the host enabled, then after a keyed host disable; the press must restore the host enable and En must rise exactly one clock later than the first time (measured 20000050 vs 20000070 ns). A registered press pulse (pmic_top.248.AIM.161) makes it two clocks; a host enable ORed with the pulse at the top (pmic_top.267.AIM.182) makes it zero. switch_press_restore_waits_for_debounce, host disabled: 5 ms into the switch debounce STATUS spi_enable and en_switch are still clear and En low, after it both are set and the converter runs; opening the switch and a 5 ms bounce leave spi_enable clear. A detector comparing the delayed debounced switch with the undebounced one (pmic_top.254.AIM.15) restores at the raw edge. switch_press_restores_host_enable_while_faulted presses with the host disabled and a live OTP, a live UVLO, then an OVP-latched SCR: STATUS spi_enable must read set each time, and the converter starts when the fault clears; kills pmic_top.388.AIM.194 and pmic_top.388.AIM.369. switch_press_collides_with_host_disable calibrates, with the converter running, the host-disable commit (frame start to En fall: 32750 ns) and the switch edge (pin to En fall: 20000030 ns; the debounce is the same for both edges), then times a keyed disable to commit one clock after, on, and one clock before the clock on which reg_file takes the press (the clock after the debounced rise): spi_enable must end 0, 1, 1. A pulse suppressed while the host enable is still set (pmic_top.254.AIM.187) loses the collision. All four pass on the real RTL. pmic_top.388.AIM.342 (press reaches reg_file only in S_OFF) is not closed and is unclosable from the ports - see note.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,459 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# Gap closure, batch F: groups 1 and 2 of the pmic_top gap decisions (this run)
+#
+#   Group 1 - "LED pins not checked at pmic_top: the strike blink period,
+#             Green_LED in soft start, Red_LED1 blinking during the hiccup and
+#             retry, Red_LED1 before the SCR read-back follows latch_out, and
+#             pgood_LED against PGOOD outside S_RUN are untested"
+#   Group 2 - "the switch press restoring a host-disabled enable is never
+#             exercised: no test presses or releases the switch while
+#             CONTROL.enable is clear and checks spi_enable and En, collides a
+#             press with a host disable, or presses during a fault, a latch,
+#             S_SS or S_HICCUP"
+#
+# Written by the gap-closure agent from the testbench, the supervisor model and
+# the designer's gap descriptions; the tests above this block are untouched.
+# Stimulus through the harness ports only; helpers and constants of this block
+# carry the _f_ / _F_ prefix.
+# ==============================================================================
+
+# _F_BLINK_HALF_MS: Red_LED1's strike blink half-period - 125 ms (fault_LED)
+_F_BLINK_HALF_MS = 125
+# _F_BLINK_TOL_MS: slack on a measured half-period - two clocks
+_F_BLINK_TOL_MS = 2 * CLK_PERIOD_NS / 1_000_000
+# _F_HICCUP_BASE: a 5 ms hiccup base in clocks (the reset value), so strike 2
+#                 cools down for 20 ms - long enough to look at, well inside a
+#                 125 ms blink half-period
+_F_HICCUP_BASE = 250_000
+# _F_SLOW_STEP: cycles per soft-start step for a ramp long enough to look at
+#               (the reset value: about 2.5 ms)
+_F_SLOW_STEP = DEFAULT_CYCLES_PER_STEP
+# _F_CLEAN_RUN_LONG: the reset clean-run window, 1 s of switching cycles - so a
+#                    strike outlives two blink half-periods
+_F_CLEAN_RUN_LONG = 450_000
+# _F_LATCH_SHOW_CLKS: clocks from latch_out rising to Red_LED1 solid - fault_LED
+#                     takes latch_out directly, so a registered output at most
+_F_LATCH_SHOW_CLKS = 2
+# _F_LOOK_STEP_MS: sampling step while watching the LEDs through a cool-down
+_F_LOOK_STEP_MS = 0.25
+# _F_STATE_HICCUP: STATUS[1:0] in S_HICCUP (supervisor_model S_HICCUP)
+_F_STATE_HICCUP = 3
+# _F_INSIDE_DEBOUNCE_MS: a time well inside the 20 ms switch debounce
+_F_INSIDE_DEBOUNCE_MS = 5
+# _F_SETTLE_HOST_MS: time for a host-enable change to be read back and acted on
+_F_SETTLE_HOST_MS = 2
+
+
+async def _f_program_timers(dut, model, hiccup_base=_F_HICCUP_BASE, cycles_per_step=_F_SLOW_STEP,
+                            clean_run=_F_CLEAN_RUN_LONG, max_strikes=MAX_STRIKES):
+
+    """
+    Purpose: One keyed frame writing the whole bank (S_OFF only, so the
+             converter must be off), with the given hiccup base (clocks),
+             cycles per ramp step and clean-run window (switching cycles),
+             the run/SS thresholds and MAX_ON at their reset values; the model
+             takes the same timers.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, max_strikes, MAX_ON_COUNTS]
+            + bytes_le(hiccup_base, 3) + [cycles_per_step] + bytes_le(clean_run, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+    model.fast_timers()
+    model.hiccup_base_ms  = hiccup_base * CLK_PERIOD_NS / 1_000_000
+    model.cycles_per_step = cycles_per_step
+    model.clean_run_ms    = clean_run * CYCLE_MS
+    model.max_strikes     = max_strikes
+
+
+async def _f_edge_ns(dut, signal_name, rising, timeout_ms):
+
+    """
+    Purpose: edge_within, in whole ns (None if no edge came in time).
+    """
+    at = await edge_within(dut, signal_name, rising, timeout_ms)
+    return None if at is None else round(at * 1_000_000)
+
+
+def _f_now_ns():
+    return round(get_sim_time("ns"))
+
+
+async def _f_at_falling_edge(dut, t_ns):
+
+    """
+    Purpose: Resume on the falling clock edge at simulation time t_ns.
+    """
+    wait = t_ns - _f_now_ns()
+    assert wait >= CLK_PERIOD_NS, f"target time {t_ns} ns is not ahead of now ({_f_now_ns()} ns)"
+    await Timer(wait - CLK_PERIOD_NS // 2, units="ns")
+    await FallingEdge(dut.clk)
+    assert _f_now_ns() == t_ns, f"resumed at {_f_now_ns()} ns, wanted the falling edge at {t_ns} ns"
+
+
+async def _f_status_bits(dut):
+
+    """
+    Purpose: STATUS read over SPI: (state, en_switch, spi_enable).
+    """
+    status = await read_register(dut, ADDR_STATUS)
+    return status & 0x3, (status >> 4) & 1, (status >> 5) & 1
+
+
+def _f_pgood_led_follows(dut, where):
+
+    """
+    Purpose: pgood_LED shows PGOOD, and outside S_RUN both are low.
+    """
+    pgood, led = int(dut.PGOOD.value), int(dut.pgood_LED.value)
+    assert led == pgood, f"{where}: pgood_LED {led} but PGOOD {pgood}"
+    assert pgood == 0, f"{where}: PGOOD high outside S_RUN"
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def led_red1_blink_half_period_through_hiccup(dut):
+
+    """
+    Purpose: Gap group 1 (strike blink period, Red_LED1 in the hiccup and the
+             retry, pgood_LED against PGOOD outside S_RUN). One strike is
+             taken with the 1 s clean-run window, so Red_LED1 blinks. At the
+             start of a lit half-period a second strike is taken: through its
+             20 ms cool-down (STATUS S_HICCUP) and the 2.5 ms soft-start retry
+             (STATUS S_SS) Red_LED1 must stay lit - the strikes are still
+             outstanding - while pgood_LED follows PGOOD, both dark (and
+             Green_LED is dark in the cool-down). The lit half-period must end
+             exactly 125 ms after it began. A blink counter sized in switching
+             cycles (1.1 ms), or a Red_LED1 that shows strikes only in S_RUN,
+             ends it early.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await _f_program_timers(dut, model)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+
+    await trip_once(dut, model)                          # strike 1: Red_LED1 blinks
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+
+    lit_at = await _f_edge_ns(dut, "Red_LED1", rising=True, timeout_ms=2 * _F_BLINK_HALF_MS)
+    assert lit_at is not None, "Red_LED1 never lit with a strike outstanding"
+    dark_at = cocotb.start_soon(_f_edge_ns(dut, "Red_LED1", rising=False,
+                                           timeout_ms=_F_BLINK_HALF_MS + 1))
+
+    cool_down = await trip_once(dut, model)              # strike 2, at the start of the lit half
+    assert cool_down > 0 and model.strikes == 2
+    await wait_ms(dut, model, cool_down / 2)
+    state, _, _ = await _f_status_bits(dut)
+    assert state == _F_STATE_HICCUP, f"STATUS state {state} mid cool-down, wanted S_HICCUP"
+    assert int(dut.Red_LED1.value) == 1, "Red_LED1 dark in S_HICCUP with two strikes outstanding"
+    assert int(dut.Green_LED.value) == 0, "Green_LED lit in S_HICCUP"
+    _f_pgood_led_follows(dut, "S_HICCUP")
+
+    retry_at = await _f_edge_ns(dut, "En", rising=True, timeout_ms=cool_down)
+    assert retry_at is not None, "no retry after the cool-down"
+    state, _, _ = await _f_status_bits(dut)
+    assert state == S_SS, f"STATUS state {state} just after the retry began, wanted S_SS"
+    assert int(dut.Red_LED1.value) == 1, "Red_LED1 dark in the soft-start retry with strikes outstanding"
+    _f_pgood_led_follows(dut, "S_SS")
+
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert int(dut.Green_LED.value) == 1
+
+    dark = await dark_at
+    assert dark is not None, f"Red_LED1 still lit {_F_BLINK_HALF_MS + 1} ms after it lit"
+    half_ms = (dark - lit_at) / 1_000_000
+    assert abs(half_ms - _F_BLINK_HALF_MS) <= _F_BLINK_TOL_MS, \
+        f"Red_LED1 lit half-period {half_ms:.6f} ms, wanted {_F_BLINK_HALF_MS} ms, unbroken by the hiccup and retry"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def led_red1_solid_from_cpld_latch_out(dut):
+
+    """
+    Purpose: Gap group 1 (Red_LED1 before the SCR read-back follows
+             latch_out). A persistent overcurrent runs the strikes out early
+             in the first, dark half of the blink, so Red_LED1 is low when the
+             strike counter's latch_out rises. Red_LED1 must be solid within
+             two clocks of latch_out - fault_LED shows the CPLD's own latch -
+             and stay so; the SCR read-back's 1 ms debounce has not finished
+             yet. A Red_LED1 fed the debounced read-back stays dark for that
+             millisecond. Then pgood_LED and PGOOD are both low.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    rose = cocotb.start_soon(_f_edge_ns(dut, "latch_out", rising=True, timeout_ms=SETTLE_LATCH_MS))
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    rose_at = await rose
+    assert rose_at is not None, "latch_out never rose under a persistent overcurrent"
+    red1_at_rise = int(dut.Red_LED1.value)
+    dut._log.info(f"latch_out rose at {rose_at} ns with Red_LED1 {red1_at_rise} (dark half of the blink)")
+    await ClockCycles(dut.clk, _F_LATCH_SHOW_CLKS)
+    assert int(dut.Red_LED1.value) == 1, \
+        f"Red_LED1 not solid {_F_LATCH_SHOW_CLKS} clocks after latch_out rose (it was {red1_at_rise} at the rise)"
+    went_dark = await edge_within(dut, "Red_LED1", rising=False, timeout_ms=2 * FAULT_ASSERT_MS)
+    assert went_dark is None, "Red_LED1 dropped after latch_out rose"
+
+    await set_knob(dut, model, "overcurrent", 0)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    _f_pgood_led_follows(dut, "latched")
+
+    await check_sva(dut, failures_before)
+
+
+async def _f_press_on_modulator_edge(dut, model):
+
+    """
+    Purpose: Close the enable switch on the falling clock edge after a
+             modulator rising edge, so two presses see the same modulator
+             phase; tell the model. Returns the press time in ns.
+    """
+    await RisingEdge(dut.Osc_in)
+    await FallingEdge(dut.clk)
+    pressed_at = _f_now_ns()
+    dut.en_from_switch.value = 1
+    model.set_switch(1)
+    return pressed_at
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def switch_press_restores_host_enable_next_clock(dut):
+
+    """
+    Purpose: Gap group 2 (press while CONTROL.enable is clear: spi_enable and
+             En). The same switch press, at the same modulator phase, twice:
+             first with the host enabled, then after a keyed host disable.
+             The second press must re-enable the host enable (STATUS
+             spi_enable set, the converter starts) and En must rise exactly
+             one clock later than the first time - reg_file restores
+             spi_enable on the clock after the debounced rise, and the
+             supervisor sees it there. A press pulse registered once more
+             starts it two clocks late; a host enable ORed with the press
+             pulse at the top starts it with no delay at all.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+
+    pressed_at = await _f_press_on_modulator_edge(dut, model)
+    en_at = await _f_edge_ns(dut, "En", rising=True, timeout_ms=SETTLE_START_MS)
+    assert en_at is not None, "En did not rise after the switch press"
+    latency_enabled = en_at - pressed_at
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+
+    await set_knob(dut, model, "en_from_switch", 0)
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.1)
+    await check(dut, model)
+    _, _, host = await _f_status_bits(dut)
+    assert host == 0, "STATUS spi_enable set after the keyed host disable"
+
+    pressed_at = await _f_press_on_modulator_edge(dut, model)
+    en_at = await _f_edge_ns(dut, "En", rising=True, timeout_ms=SETTLE_START_MS)
+    assert en_at is not None, "a switch press did not restart a host-disabled converter"
+    latency_restored = en_at - pressed_at
+    dut._log.info(f"press to En: {latency_enabled} ns host enabled, {latency_restored} ns host disabled")
+    assert latency_restored - latency_enabled == CLK_PERIOD_NS, \
+        f"En rose {(latency_restored - latency_enabled) // CLK_PERIOD_NS} clocks later after a press that " \
+        f"restored the host enable than after a plain press, wanted 1"
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.host_enable == 1
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def switch_press_restore_waits_for_debounce(dut):
+
+    """
+    Purpose: Gap group 2 (press and release while CONTROL.enable is clear).
+             With the host disabled: closing the switch re-enables the host
+             enable only at the debounced rise - 5 ms after the switch closed
+             STATUS still shows spi_enable and en_switch clear and En low;
+             after the debounce both are set and the converter starts. A
+             release does not restore it either: the host is disabled again,
+             the switch opened (spi_enable stays clear), and a 5 ms bounce of
+             the switch - shorter than the debounce - leaves it clear. A press
+             detector that compares the delayed debounced switch with the
+             undebounced one restores the host enable at the raw edge.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.1)
+    await check(dut, model)
+
+    await set_knob(dut, model, "en_from_switch", 1)
+    await wait_ms(dut, model, _F_INSIDE_DEBOUNCE_MS)
+    _, switch_seen, host = await _f_status_bits(dut)
+    assert switch_seen == 0, "STATUS en_switch set inside the switch debounce"
+    assert host == 0, f"STATUS spi_enable restored {_F_INSIDE_DEBOUNCE_MS} ms into the switch debounce"
+    assert int(dut.En.value) == 0, "En high before the switch press debounced"
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    assert model.host_enable == 1 and model.state() == S_RUN
+
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.1)
+    await set_knob(dut, model, "en_from_switch", 0)
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    _, _, host = await _f_status_bits(dut)
+    assert host == 0, "STATUS spi_enable restored by opening the switch"
+
+    await glitch_knob(dut, "en_from_switch", 1, ms_clocks(_F_INSIDE_DEBOUNCE_MS))
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    _, _, host = await _f_status_bits(dut)
+    assert host == 0, f"STATUS spi_enable restored by a {_F_INSIDE_DEBOUNCE_MS} ms switch bounce"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def switch_press_restores_host_enable_while_faulted(dut):
+
+    """
+    Purpose: Gap group 2 (press during a fault and a latch). The switch press
+             re-enables a host-disabled converter whatever else holds it off:
+             pressed with the host disabled and a live (debounced) OTP, then
+             with a live UVLO, then with the SCR latched by the analog OVP,
+             STATUS spi_enable must read set after the press; when the fault
+             clears the converter starts with no host command. A press that
+             is ignored while a fault or the latch read-back is live leaves
+             spi_enable clear.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+
+    for knob in ["OTP_trig", "UVLO_trig"]:
+        dut._log.info(f"press with {knob} live and the host disabled")
+        await host_disable(dut, model)
+        await wait_ms(dut, model, 0.1)
+        await set_knob(dut, model, knob, 1)
+        await wait_ms(dut, model, SETTLE_FAULT_MS)
+        await check(dut, model)
+        await set_knob(dut, model, "en_from_switch", 1)
+        await wait_ms(dut, model, SETTLE_START_MS)
+        await check(dut, model)
+        _, _, host = await _f_status_bits(dut)
+        assert host == 1, f"switch press with {knob} live left STATUS spi_enable clear"
+        assert int(dut.En.value) == 0, f"En high with {knob} live"
+        await set_knob(dut, model, knob, 0)
+        await settle(dut, model, SETTLE_FAULT_MS)
+        await check(dut, model)
+        assert model.state() == S_RUN
+        await set_knob(dut, model, "en_from_switch", 0)
+        await wait_ms(dut, model, SETTLE_START_MS)
+        await check(dut, model)
+
+    dut._log.info("press with the SCR latched and the host disabled")
+    await pulse_knob(dut, "ovp_trip", 10)
+    model.ovp_trip()
+    await host_disable(dut, model)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    _, _, host = await _f_status_bits(dut)
+    assert host == 1, "switch press with the SCR latched left STATUS spi_enable clear"
+    assert int(dut.En.value) == 0 and int(dut.Red_LED1.value) == 1
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def switch_press_collides_with_host_disable(dut):
+
+    """
+    Purpose: Gap group 2 (a press colliding with a host disable). reg_file
+             applies the switch press last, so a keyed host disable that
+             commits on the very clock reg_file takes the press (the clock
+             after the debounced switch rise) loses: spi_enable stays set and
+             the converter starts. Calibration, with the converter running:
+             the clocks from the start of a host-disable frame to En falling
+             (spi_enable's commit), and from opening the switch to En falling
+             (the debounced edge - the switch debounce is the same for both
+             edges). Then three presses with the host enabled, each with a
+             host disable timed to commit one clock after, on, and one clock
+             before the press clock: spi_enable must end clear, set, set. A
+             press pulse that is suppressed while the host enable is still
+             set loses the collision.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_DISABLE_KEY, DISABLE_KEY, ADDR_CONTROL
+
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await FallingEdge(dut.clk)
+    frame_at = _f_now_ns()
+    fell = cocotb.start_soon(_f_edge_ns(dut, "En", rising=False, timeout_ms=1))
+    await host_disable(dut, model)
+    fell_at = await fell
+    assert fell_at is not None, "En did not fall on the keyed host disable"
+    commit_ns = fell_at - frame_at
+    await host_enable(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+
+    fell = cocotb.start_soon(_f_edge_ns(dut, "En", rising=False, timeout_ms=SETTLE_START_MS))
+    await FallingEdge(dut.clk)
+    opened_at = _f_now_ns()
+    dut.en_from_switch.value = 0
+    model.set_switch(0)
+    fell_at = await fell
+    assert fell_at is not None, "En did not fall after the switch opened"
+    debounce_ns = fell_at - opened_at
+    dut._log.info(f"host disable commits {commit_ns} ns after the frame starts; "
+                  f"switch edge seen {debounce_ns} ns after the pin")
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+
+    for offset in (-1, 0, 1):
+        # offset: clocks from the host disable's commit to the clock on which
+        # reg_file takes the press - the clock after the debounced switch rise
+        await FallingEdge(dut.clk)
+        pressed_at = _f_now_ns()
+        dut.en_from_switch.value = 1
+        await _f_at_falling_edge(dut, pressed_at + debounce_ns + CLK_PERIOD_NS - commit_ns
+                                 - offset * CLK_PERIOD_NS)
+        await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+        await Timer(_F_SETTLE_HOST_MS * 1_000_000, units="ns")
+        _, switch_seen, host = await _f_status_bits(dut)
+        wanted = int(offset >= 0)
+        assert switch_seen == 1, "STATUS en_switch clear after the press debounced"
+        assert host == wanted, \
+            f"press reached reg_file {offset} clock(s) after the host disable committed: STATUS spi_enable {host}, " \
+            f"wanted {wanted} ({'the press wins' if wanted else 'the later disable wins'})"
+        assert int(dut.En.value) == wanted, f"En {int(dut.En.value)} with spi_enable {host}"
+        # back to switch open, host enabled
+        await FallingEdge(dut.clk)
+        dut.en_from_switch.value = 0
+        await Timer(SETTLE_START_MS * 1_000_000, units="ns")
+        await spi_write(dut, ADDR_CONTROL, [0x01])
+        await ClockCycles(dut.clk, 100)
+        assert int(dut.En.value) == 0
+
+    await check_sva(dut, failures_before)
```

Agent's note: Insertions only: one block appended at the end of test_pmic_top.py, after the existing AI-written tests; module-level helpers and constants carry the _f_ / _F_ prefix; stimulus through the harness ports only. Two mutants are left open. (1) pmic_top.499.AIM.361 - suspected RTL bug: on the real design Green_LED rises one clock after En at the start of soft start and stays lit through a stalled S_SS (STATUS 0x31, Green_LED 1), although the supervisor model predicts Green_LED = S_RUN only and the mutant's own description treats a green LED lit during the ramp as the fault. So the real design already behaves like that mutant. Either fault_LED's running input includes S_SS (an RTL bug) or the contract and model are wrong and the mutant is equivalent; the designer decides. The test, its failing output and the probe are in the batch's suspected_rtl_bugs.md. (2) pmic_top.388.AIM.342 - unclosable at the ports: a debounced switch rise needs the debounced switch low for the 20 ms before it, and a low debounced switch forces S_OFF (probed: a switch-off during a hiccup cool-down and during a stalled S_SS both read S_OFF in STATUS well inside 20 ms). So the press always lands in S_OFF, where the mutant behaves like the design. Presses during S_SS or S_HICCUP, which the gap lists, cannot be made. The blink tests rely on the blink phase observed on the real design: 125 ms half-periods counted from reset and not restarted by a strike.

## Gate failures

- 3. out/tb_additions/test_pmic_top.py line 2259: `_f_now_ns` has no docstring with a `Purpose:` block, as every function in the file has
