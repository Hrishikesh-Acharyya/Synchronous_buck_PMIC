# Gap closure for `pmic_top` - 2026-12-14 - commit 621fbdd

Scratch run: `2026-12-14_150711_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.97.CST.1, pmic_top.165.CST.1 | unclosable | - |
| 2 | pmic_top.321.AIM.95, pmic_top.325.AIM.350, pmic_top.326.AIM.355, pmic_top.331.AIM.310, pmic_top.332.AIM.162, pmic_top.332.AIM.326, pmic_top.332.AIM.336, pmic_top.332.AIM.357 | stimulus_added | gate_ramp_steps_after_each_pulse, gate_ramp_slower_than_default_step, gate_max_on_zero_write, gate_pwm_through_overcurrent_to_latch, gate_pwm_through_host_disable |

- group 1: Not closable from the cocotb suite. CP_trig is not a free port: pmic_top_harness drives it as cycle_faulted && En && !PWM_out, so it is low through every reset and in S_OFF, and its opposite level cannot be held across a reset release. MOSI can be held high across the release, but the filtered MOSI is consumed only on a sampled SCK edge inside a frame, and SCK and CS_n pass through their own synchroniser/filter, so no SCK sample can land in the first clocks after release; the filter's reset value leaves no trace at any top-level port or in any register. The Makefile builds with --public-depth 1, so the tests cannot read the synchronised nets, and input_sync_sva / input_debounce_sva take RESET_VALUE from the very instance parameter the mutants change, so they follow the fault. Stimulus needed: A checker-side closure: new dut_ ports on pmic_top_sva for the CP synchroniser output and the filtered MOSI (a bind_sva.sv line, rule 6 request to the designer), with an assertion of their documented reset values (CP sync 1, MOSI filter 0) on the first clocks after rst_n rises, the inputs held at the opposite level. For CP_trig that also needs a harness knob to hold CP_trig high independent of En (e.g. a cp_force input on pmic_top_harness), as the current harness can never present it high at reset release.

- group 2: Stimulus plus exact checks at the pins. Osc_in and PWM_out are recorded edge by edge and every gate pulse is compared to the clock with the modulator pulse that caused it (latency 3 clocks: two synchroniser stages and pwm_mask's register). Ramp tests enter S_SS with the modulator stopped and start it at a period boundary (phase found from a falling edge of the free-running modulator), so the first ramp pulse is known: with a pulse above every ceiling, gate pulse k must be cut at min(MIN_ON + k div cycles_per_step, MAX_ON) + 1 clocks - one cycle per step (steps after the pulse ends, not at turn-on) and 20 cycles per step (above the default of 16, read back first). MAX_ON written 0: read back the clamped limit (below 83) and require S_RUN gate pulses of limit + 1, never 84. Gate pass-through tests use an on-time below the soft-start floor and require every gate pulse whole and on time through a persistent overcurrent (CP_trig high with En high, S_RUN and S_SS window trips, cool-downs, the latch) and through a host disable and re-enable; En edges are checked so CP_trig was live while pulses ran.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,378 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# Gap group 2 of the pmic_top gap decisions (batch E) follows: the ramp and gate
+# path, untested for "ramp steps against the modulator edges to the clock,
+# MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default,
+# PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or
+# a host disable while En is still high". Group 1 (synchroniser and filter reset
+# values) is not closed here: the synchronised values never reach a top-level
+# port - see the run's answer.
+#
+# Every gate pulse is recorded edge by edge and compared with the modulator
+# pulse that caused it, to the clock: PWM_out rises _E_GATE_LATENCY_CLKS after
+# Osc_in (two synchroniser stages and pwm_mask's output register) and is the
+# modulator's pulse, cut to the soft-start ceiling + 1 clocks when longer.
+# ==============================================================================
+
+# _E_GATE_LATENCY_CLKS: Osc_in edge to PWM_out edge - the modulator's two
+#                       synchroniser stages, then pwm_mask's registered output
+_E_GATE_LATENCY_CLKS = 3
+# _E_OSC_UNDER_FLOOR: a modulator on-time below the soft-start floor
+#                     (MIN_ON_COUNTS), so pwm_mask passes it whole in every
+#                     state - the gate pulse must be the modulator's exactly
+_E_OSC_UNDER_FLOOR = 10
+# _E_SLOW_CYCLES_PER_STEP: a ramp step length above the reset default of 16
+_E_SLOW_CYCLES_PER_STEP = 20
+# _E_SLOW_STEPS_CHECKED: ramp steps whose pulse count the slow-ramp test checks
+_E_SLOW_STEPS_CHECKED = 4
+# _E_OSC_PERIOD_CLKS: the modulator period in clocks (pmic_top_harness)
+from top_constants import OSC_PERIOD_CLKS as _E_OSC_PERIOD_CLKS
+
+
+def _e_pulses(edges):
+
+    """
+    Purpose: (rise_ns, fall_ns) pairs from a list of (time_ns, level) edges; a
+             pulse whose rise was not recorded is dropped.
+    """
+    pulses, rise = [], None
+    for time_ns, level in edges:
+        if level:
+            rise = time_ns
+        elif rise is not None:
+            pulses.append((rise, time_ns))
+            rise = None
+    return pulses
+
+
+async def _e_record_edges(dut, signal_name, store):
+
+    """
+    Purpose: Append (time_ns, level) for every change of a top-level port,
+             until killed.
+    """
+    from cocotb.triggers import Edge
+    signal = getattr(dut, signal_name)
+    while True:
+        await Edge(signal)
+        store.append((get_sim_time("ns"), int(signal.value)))
+
+
+class _ERecorder():
+
+    """
+    Purpose: Records Osc_in, PWM_out and En edges in the background between
+             start() and stop().
+    """
+
+    def __init__(self, dut):
+        """Purpose: Hold the DUT and an empty edge list for Osc_in, PWM_out and En."""
+        self.dut   = dut
+        self.edges = {"Osc_in": [], "PWM_out": [], "En": []}
+        self.tasks = []
+
+    def start(self):
+        """Purpose: Start one edge recorder per watched pin."""
+        self.tasks = [cocotb.start_soon(_e_record_edges(self.dut, name, store))
+                      for name, store in self.edges.items()]
+
+    def stop(self):
+        """Purpose: Stop the recorders and return the modulator and gate pulses seen."""
+        for task in self.tasks:
+            task.kill()
+        return _e_pulses(self.edges["Osc_in"]), _e_pulses(self.edges["PWM_out"])
+
+
+def _e_clocks(time_ns):
+    """Purpose: A simulation time in ns as a whole number of system clocks."""
+    return round(time_ns / CLK_PERIOD_NS)
+
+
+def _e_expect_gate_follows(osc, pwm, where):
+
+    """
+    Purpose: Every gate pulse is the modulator pulse that caused it, whole and
+             _E_GATE_LATENCY_CLKS later, and there is no other gate pulse.
+             The first and last modulator pulses of the recording are left
+             out, as they may be cut by its ends. Fails with the first
+             mismatches.
+    """
+    lag = _E_GATE_LATENCY_CLKS * CLK_PERIOD_NS
+    inner = osc[1:-1]
+    assert len(inner) >= 5, f"{where}: only {len(inner)} modulator pulses recorded"
+    gate = set(pwm)
+    missing = [(_e_clocks(r), _e_clocks(f - r)) for r, f in inner if (r + lag, f + lag) not in gate]
+    first, last = inner[0][0] + lag, inner[-1][1] + lag
+    wanted = {(r + lag, f + lag) for r, f in inner}
+    extra = [(_e_clocks(r), _e_clocks(f - r)) for r, f in pwm
+             if first <= r <= last and (r, f) not in wanted]
+    assert not missing and not extra, \
+        (f"{where}: gate pulses differ from the modulator's, delayed {_E_GATE_LATENCY_CLKS} clocks - "
+         f"modulator pulses (start clock, width) with no matching gate pulse {missing[:6]}; "
+         f"gate pulses with no matching modulator pulse {extra[:6]}")
+
+
+def _e_expect_ramp(osc, pwm, cycles_per_step, count, where):
+
+    """
+    Purpose: The first count gate pulses of a soft start whose first modulator
+             pulse is osc[0]: gate pulse k starts _E_GATE_LATENCY_CLKS after
+             modulator pulse k, and is cut at the ceiling in force for it plus
+             one clock. The ceiling starts at the floor and steps up by one
+             after every cycles_per_step pulses have ended, until MAX_ON.
+    """
+    assert len(osc) >= count and len(pwm) >= count, \
+        f"{where}: {len(osc)} modulator and {len(pwm)} gate pulses recorded, wanted {count}"
+    wrong = []
+    for k in range(count):
+        ceiling = min(MIN_ON_COUNTS + k // cycles_per_step, MAX_ON_COUNTS)
+        latency = _e_clocks(pwm[k][0] - osc[k][0])
+        width   = _e_clocks(pwm[k][1] - pwm[k][0])
+        if latency != _E_GATE_LATENCY_CLKS or width != ceiling + 1:
+            wrong.append(f"pulse {k}: latency {latency}, width {width}, wanted "
+                         f"{_E_GATE_LATENCY_CLKS} and {ceiling + 1}")
+    assert not wrong, f"{where}: ramp gate pulses wrong:\n" + "\n".join(wrong[:8])
+
+
+async def _e_write_off_bank(dut, cycles_per_step):
+
+    """
+    Purpose: The fast-timer bank of configure_fast_timers, but with the given
+             ramp step length - one keyed frame, written in S_OFF.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+    from top_constants import FAST_HICCUP_BASE, FAST_CLEAN_RUN
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
+            + bytes_le(FAST_HICCUP_BASE, 3) + [cycles_per_step] + bytes_le(FAST_CLEAN_RUN, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+
+
+async def _e_start_aligned_ramp(dut, model):
+
+    """
+    Purpose: Enter soft start with the modulator stopped, then start it at
+             the beginning of a period, so the first modulator pulse of the
+             ramp is a whole one and the ramp's first step is known. The
+             modulator's free-running counter keeps its phase while stopped:
+             it is found from a pulse's falling edge (position OSC_ON there)
+             and the on-time is raised in the low phase that follows.
+             Returns a recorder already running from before that pulse.
+    """
+    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
+    await FallingEdge(dut.Osc_in)
+    fall_ns = get_sim_time("ns")
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = 0
+
+    await set_knob(dut, model, "en_from_switch", 1)
+    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 1)
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3} with the modulator stopped, wanted S_SS"
+    assert int(dut.En.value) == 1 and int(dut.PWM_out.value) == 0, \
+        "soft start with the modulator stopped: wanted En high and no gate pulse"
+
+    while True:
+        await FallingEdge(dut.clk)
+        position = (OSC_ON_ABOVE_CEILING
+                    + _e_clocks(get_sim_time("ns") - CLK_PERIOD_NS // 2 - fall_ns)) % _E_OSC_PERIOD_CLKS
+        if OSC_ON_ABOVE_CEILING <= position <= _E_OSC_PERIOD_CLKS - 2:
+            break
+    recorder = _ERecorder(dut)
+    recorder.start()
+    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
+    model.ramp_restarted()
+    return recorder
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def gate_ramp_steps_after_each_pulse(dut):
+
+    """
+    Purpose: AI-written, gap group 2 (ramp steps against the modulator edges,
+             PWM_out latency). With one cycle per ramp step and a modulator
+             pulse above every ceiling, each gate pulse of the soft start is
+             cut at its ceiling + 1, so the gate widths spell out the ramp:
+             the first whole pulse of the ramp at the floor (MIN_ON_COUNTS + 1
+             clocks), each later one a clock wider, up to MAX_ON + 1, every
+             one starting exactly _E_GATE_LATENCY_CLKS after the modulator.
+             A ramp that counts its cycles and widens the ceiling as a pulse
+             turns on, instead of after it has ended, widens the very first
+             pulse; a gate path with another latency starts each pulse at
+             another clock.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+
+    recorder = await _e_start_aligned_ramp(dut, model)
+    steps = MAX_ON_COUNTS - MIN_ON_COUNTS + 1
+    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * (steps + 6))
+    osc, pwm = recorder.stop()
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    _e_expect_ramp(osc, pwm, 1, steps + 4, "one cycle per step")
+
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def gate_ramp_slower_than_default_step(dut):
+
+    """
+    Purpose: AI-written, gap group 2 (cycles_per_step above the default). The
+             host sets a ramp step length of _E_SLOW_CYCLES_PER_STEP switching
+             cycles, more than the reset default of 16; it reads back, and the
+             soft start then holds each ceiling for exactly that many gate
+             pulses - checked pulse by pulse over the first steps, with a
+             modulator pulse above every ceiling so each gate pulse shows its
+             ceiling + 1. A step length capped at the default steps after 16
+             pulses. The converter then reaches S_RUN at the time the model
+             computes from the slower ramp.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await _e_write_off_bank(dut, _E_SLOW_CYCLES_PER_STEP)
+    model.fast_timers()
+    model.cycles_per_step = _E_SLOW_CYCLES_PER_STEP
+    readback = await read_register(dut, ADDR_CYC_PER_STEP)
+    assert readback == _E_SLOW_CYCLES_PER_STEP, \
+        f"CYC_PER_STEP read back {readback}, wrote {_E_SLOW_CYCLES_PER_STEP}"
+
+    recorder = await _e_start_aligned_ramp(dut, model)
+    count = _E_SLOW_STEPS_CHECKED * _E_SLOW_CYCLES_PER_STEP + 2
+    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * (count + 3))
+    osc, pwm = recorder.stop()
+    _e_expect_ramp(osc, pwm, _E_SLOW_CYCLES_PER_STEP, count,
+                   f"{_E_SLOW_CYCLES_PER_STEP} cycles per step")
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3} early in a slowed ramp, wanted S_SS"
+
+    await settle(dut, model, 0.5)
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def gate_max_on_zero_write(dut):
+
+    """
+    Purpose: AI-written, gap group 2 (MAX_ON written as 0). A host write of
+             MAX_ON = 0 is committed as reg_file's clamped limit, which reads
+             back below the 75 % default; the next soft start takes that
+             limit as its ceiling, so in S_RUN a modulator pulse above every
+             ceiling is cut at the read-back limit + 1 clocks, and never at
+             the default MAX_ON + 1. A zero treated as "no limit set" and
+             replaced by the default ceiling at soft_start gives MAX_ON + 1.
+             The converter still completes the ramp and runs.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+
+    await write_live_thresholds(dut, max_on=0)
+    limit = await read_register(dut, ADDR_MAX_ON)
+    assert MIN_ON_COUNTS <= limit < MAX_ON_COUNTS, \
+        f"MAX_ON written as 0 read back {limit}: wanted a clamped limit below the default {MAX_ON_COUNTS}"
+
+    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    for _ in range(3):
+        width = await measure_pulse(dut, "PWM_out")
+        assert width == limit + 1, \
+            f"MAX_ON written as 0 (read back {limit}): S_RUN gate pulse {width} clocks, wanted {limit} + 1"
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+
+    await write_live_thresholds(dut)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def gate_pwm_through_overcurrent_to_latch(dut):
+
+    """
+    Purpose: AI-written, gap group 2 (PWM_out with CP, a window trip and the
+             latch while En is still high). The gate cut on a fault is En's
+             job, not pwm_mask's: through a persistent overcurrent - the
+             valley comparator CP_trig high in every low phase while En is
+             high, the S_RUN window trip, the cool-downs, the soft-start
+             retries and their 28-of-32 window trips, and then the strike
+             latch - every gate pulse is the modulator's, whole and exactly
+             _E_GATE_LATENCY_CLKS later. The modulator's on-time is below the
+             soft-start floor, so no ceiling cuts it in any state. A PWM
+             cut while CP_trig is high, while a window trip is asserted or
+             while the latch is set loses or shortens gate pulses here. En
+             must have been high across faulted cycles, so CP_trig was seen.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    dut.osc_on_clks.value = _E_OSC_UNDER_FLOOR
+    await bring_up(dut, model, pgood=False)
+
+    recorder = _ERecorder(dut)
+    recorder.start()
+    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * 8)
+    trip_start_ns = get_sim_time("ns")
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    await wait_ms(dut, model, SETTLE_LATCH_MS)
+    await set_knob(dut, model, "overcurrent", 0)
+    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * 8)
+    osc, pwm = recorder.stop()
+
+    en_falls = [t for t, level in recorder.edges["En"] if not level and t > trip_start_ns]
+    assert en_falls, "En never fell under a persistent overcurrent"
+    faulted_pulses = [p for p in pwm if trip_start_ns < p[0] < en_falls[0]]
+    assert len(faulted_pulses) >= 2, \
+        f"only {len(faulted_pulses)} gate pulses between the overcurrent and the first trip"
+    _e_expect_gate_follows(osc, pwm, "persistent overcurrent to the latch")
+
+    await check(dut, model)
+    assert model.latch_out == 1 and int(dut.latch_out.value) == 1, "the strikes did not latch"
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def gate_pwm_through_host_disable(dut):
+
+    """
+    Purpose: AI-written, gap group 2 (PWM_out with a host disable). A keyed
+             host disable stops the converter through En alone: before, during
+             and after it, and across the host re-enable and the soft start
+             that follows, every gate pulse is the modulator's, whole and
+             exactly _E_GATE_LATENCY_CLKS later (an on-time below the
+             soft-start floor, so no ceiling cuts it). pwm_mask held in reset
+             while the host enable is clear, or a modulator input gated by
+             the host enable, drops the gate pulses of the disabled stretch.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    dut.osc_on_clks.value = _E_OSC_UNDER_FLOOR
+    await bring_up(dut, model, pgood=False)
+
+    recorder = _ERecorder(dut)
+    recorder.start()
+    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * 8)
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.3)
+    assert int(dut.En.value) == 0, "En high after a host disable"
+    await host_enable(dut, model)
+    await settle(dut, model, 0.5)
+    osc, pwm = recorder.stop()
+
+    en_edges = [level for _, level in recorder.edges["En"]]
+    assert en_edges[:2] == [0, 1], f"En edges {en_edges}: wanted a fall at the disable, a rise at the enable"
+    _e_expect_gate_follows(osc, pwm, "host disable and re-enable")
+
+    await check(dut, model)
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await check_sva(dut, failures_before)
```

Agent's note: All five group-2 tests pass on the unmodified RTL (trial runs logged). MAX_ON = 0 reads back as 12 (reg_file clamps it to the soft-start floor); if the mutant 325 condition reads the clamped value rather than the raw write, no port-level stimulus can reach it and it is equivalent. Mutant 336 (cut while a window trip is asserted) is caught only if the trip is high on a clock where the synchronised modulator is high; on the real design En falls one clock after the gate pulse of the trip cycle rises, so the exact width/latency check sees a cut there. Group 1 needs a designer decision on new dut_ ports (see its stimulus_needed); nothing was requested in out/pkg_request.md. [Coordinator: outcome word(s) [(2, 'closed')] were not in the schema's list and were changed to stimulus_added, which is what the group's tests are.]

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
