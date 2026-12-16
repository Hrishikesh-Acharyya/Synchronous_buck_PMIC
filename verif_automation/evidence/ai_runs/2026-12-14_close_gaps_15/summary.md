# Gap closure for `pmic_top` - 2026-12-14 - commit 621fbdd

Scratch run: `2026-12-14_145302_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.263.AIM.223, pmic_top.263.AIM.224, pmic_top.264.AIM.178, pmic_top.270.AIM.222, pmic_top.140.AIM.105 | stimulus_added | g_window_sample_instant_and_trip_latency, g_ramp_end_handover_to_the_clock, g_first_run_sample_and_fcount_ss_after_ramp, g_ramp_ended_by_max_on_on_the_trip_clock |
| 2 | pmic_top.287.AIM.170, pmic_top.288.AIM.356, pmic_top.289.AIM.354, pmic_top.290.AIM.181, pmic_top.293.AIM.89, pmic_top.294.AIM.60, pmic_top.295.AIM.177 | stimulus_added | g_window_sample_instant_and_trip_latency, g_window_thresholds_raised_run_and_low_ss, g_first_run_sample_and_fcount_ss_after_ramp, g_ramp_end_handover_to_the_clock, g_ramp_ended_by_max_on_on_the_trip_clock |

- group 1: Pin-level, to the clock. 224: one-clock overcurrent pulses at the 5-clock sample instant; the run window's 12th and the retry ramp's soft-start 28th must drop En the same number of clocks after the completing sample (a RUN trip retimed through a flop is one clock later). 223/178: g_ramp_end_handover_to_the_clock runs the modulator above the ceiling so gate widths number the ramp cycles; on the retry ramp 27 faulted samples, then the last ramp cycle's low phase is cut to one clock (osc_on_clks) with CP high, so the 28th sample is counted on the last S_SS clock (FCOUNT_SS = 28) and its trip reaches the supervisor one clock after SS_done: no hiccup on the real design; a supervisor that sees SS_done a clock late or holds S_SS while CP is high takes the trip and hiccups. g_first_run_sample_and_fcount_ss_after_ramp (osc 108 of 111) checks the first sample after the ramp is the run window's (trip on exactly the 12th) - 178 gives it to S_SS. 270: a live MAX_ON write below the ceiling ends the ramp at any clock; FCOUNT_SS bisection finds the write start at which a sample is the last counted in S_SS, then 28 faulted samples ending there: at that start no hiccup, one clock later SS_done and the trip meet on the same clock (shown by those two outcomes) and the trip must win - the 270 mask hands over to S_RUN. Soft-start trips on a retry ramp are in the first two tests. 140 (latch_out ORed into the SCR read-back) is not closed: see note.

- group 2: 287/293/294: each faulted cycle is ONE clock of overcurrent; at 5 clocks before the first edge that sees the modulator high (BLANK_CLKS) the 12th trips S_RUN, at 3, 4, 6 and 7 clocks nothing trips - a 7-clock lookback, a boundary from the registered gate PWM (one clock late) or the raw CP pin all sample elsewhere. 289: TRIP_RUN written to 14: 13 of 16 for 2 ms must not trip, 14 must. 290: TRIP_RUN 16, TRIP_SS 12: 10 of 32 in a ramp passes, 12 of 32 trips (a floor at TRIP_RUN lets it through). 295: FCOUNT_SS (0x16) must read the ramp's last-window fault count in S_RUN (10; 28 in the handover tests), and with the modulator at 108 of 111 the first sample after the ramp, which looks back into the last S_SS clock, must count (run trip on exactly the 12th) - clearing windows and CP history on the last S_SS clock loses both; the MAX_ON-ended same-clock trip is also lost. Soft-start trips on a retry ramp: covered. 288 (arbiter held in reset while CONTROL.enable is clear) is not closed: see note.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,545 @@
 
     await check_sva(dut, failures_before)
+
+
+# Groups 1 and 2 of the pmic_top gap decisions (batch G) follow: the supervisor
+# handshakes to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the
+# window trip), soft-start overcurrent on a retry ramp and at the end of the
+# ramp, and the overcurrent window near its sampling instant (blanking,
+# sampling edge, synchroniser), with thresholds above the default or trip_ss
+# below trip_run, and FCOUNT_SS after the ramp. Every stimulus goes through the
+# harness's ports: the overcurrent knob, timed to the clock against the
+# modulator's own edges, and osc_on_clks, which shapes the modulator.
+
+# _G_BLANK_CLKS: fault_arbiter's valley-sample lookback - the CP level this many
+#                clocks before the first clock edge that sees the modulator high
+#                is the cycle's sample (the module's 5-clock, 100 ns default)
+_G_BLANK_CLKS = 5
+# _G_OFF_SAMPLE_CLKS: CP pulse positions that must NOT be the sample: one and two
+#                     clocks either side of the lookback
+_G_OFF_SAMPLE_CLKS = [_G_BLANK_CLKS - 2, _G_BLANK_CLKS - 1, _G_BLANK_CLKS + 1, _G_BLANK_CLKS + 2]
+# _G_OSC_HIGH: an osc_on_clks above the period - the modulator held high
+_G_OSC_HIGH = 255
+# _G_TRIP_RUN_RAISED: a RUN trip threshold above the 12-of-16 default
+_G_TRIP_RUN_RAISED = TRIP_RUN_DEFAULT + 2
+# _G_TRIP_SS_LOW: a soft-start trip threshold below the RUN threshold in force
+_G_TRIP_SS_LOW = 12
+# _G_SS_FAULTS_AT_END: faulted samples in the last ramp cycles of the FCOUNT_SS check
+_G_SS_FAULTS_AT_END = 10
+# _G_FCOUNT_SS_DEFAULT: FCOUNT_SS, the soft-start window count frozen at the end
+#                       of the ramp, if host_if_constants names no address for it
+_G_FCOUNT_SS_DEFAULT = 0x16
+
+
+def _g_ramp_width(cycle):
+
+    """
+    Purpose: Gate pulse width, in clocks, of soft-start cycle `cycle` (1 = the
+             first after En rises) with the modulator above the ceiling: the
+             ceiling starts one step above MIN_ON and steps once per cycle with
+             the fast timers, and the gate is cut at ceiling + 1. The last
+             ramp cycle is the one cut at MAX_ON clocks.
+    """
+    return MIN_ON_COUNTS + 1 + cycle
+
+
+async def _g_pulse_before_turn_on(dut, clocks_before):
+
+    """
+    Purpose: Called on a modulator rising edge: one clock of overcurrent, seen
+             by the clock edge `clocks_before` clocks before the first edge that
+             sees the modulator's next turn-on. Returns at that turn-on, with
+             its simulation time in ns.
+    """
+    from top_constants import OSC_PERIOD_CLKS
+    await ClockCycles(dut.clk, OSC_PERIOD_CLKS - clocks_before)
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    await RisingEdge(dut.clk)
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    await RisingEdge(dut.Osc_in)
+    return get_sim_time("ns")
+
+
+async def _g_sample_pulses(dut, clocks_before, cycles):
+
+    """
+    Purpose: From the next modulator turn-on, one-clock overcurrent pulses at
+             `clocks_before` before each of the following `cycles` turn-ons,
+             until En falls. Returns (n, latency): the number of pulses placed
+             before the trip - the sample that completed the window - and En's
+             fall in clocks after that sample's turn-on; (None, None) if En
+             never fell.
+    """
+    await RisingEdge(dut.Osc_in)
+    fall = []
+
+    async def watch():
+        await FallingEdge(dut.En)
+        fall.append(get_sim_time("ns"))
+
+    watcher = cocotb.start_soon(watch())
+    rises = []
+    for _ in range(cycles):
+        rises.append(await _g_pulse_before_turn_on(dut, clocks_before))
+        if fall:
+            break
+    if not fall:
+        await ClockCycles(dut.clk, 10)
+    watcher.kill()
+    if not fall:
+        return None, None
+    n = len([t for t in rises if t <= fall[0]])
+    return n, round((fall[0] - rises[n - 1]) / CLK_PERIOD_NS)
+
+
+async def _g_restart_ramp(dut, model):
+
+    """
+    Purpose: A fresh soft start with no strike: host disable, then enable.
+    """
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.1)
+    await host_enable(dut, model)
+
+
+async def _g_wait_ramp_pulse(dut, width):
+
+    """
+    Purpose: Wait for the end of the next gate pulse exactly `width` clocks
+             wide; False if the gate stops pulsing first.
+    """
+    for _ in range(4 * MAX_ON_COUNTS):
+        if await edge_within(dut, "PWM_out", rising=True, timeout_ms=2 * CYCLE_MS) is None:
+            return False
+        rise_ns = get_sim_time("ns")
+        await FallingEdge(dut.PWM_out)
+        if round((get_sim_time("ns") - rise_ns) / CLK_PERIOD_NS) == width:
+            return True
+    return False
+
+
+async def _g_count_turn_ons(counter):
+
+    """
+    Purpose: Count modulator turn-ons into counter[0] until killed.
+    """
+    while True:
+        await RisingEdge(counter[1].Osc_in)
+        counter[0] += 1
+
+
+def _g_fcount_ss_address():
+
+    """
+    Purpose: The FCOUNT_SS register address: host_if_constants' name for it,
+             else 0x16.
+    """
+    address = counter_address("ADDR_FCOUNT_SS", "ADDR_FCOUNT", "ADDR_SS_FCOUNT")
+    return _G_FCOUNT_SS_DEFAULT if address is None else address
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def g_window_sample_instant_and_trip_latency(dut):
+
+    """
+    Purpose: Gap groups 2 (CP pulses near the sampling instant: blanking,
+             sampling edge, synchroniser) and 1 (S_RUN to S_HICCUP on the window
+             trip, to the clock; a soft-start trip on a retry ramp). Each
+             faulted cycle is a single clock of overcurrent, so only an arbiter
+             that samples exactly there counts it:
+               - in S_RUN, pulses 3, 4, 6 and 7 clocks before the modulator's
+                 turn-on never trip; at 5 clocks (BLANK_CLKS) the 12th pulse
+                 trips. A 7-clock lookback, a cycle boundary taken one clock
+                 late from the gate PWM, or the raw CP pin in place of its
+                 synchronised copy all sample elsewhere and never trip;
+               - the retry ramp after that strike is tripped the same way by
+                 its 28th pulse (TRIP_SS), and En falls the same number of
+                 clocks after the completing sample in both windows. A RUN
+                 trip retimed through a flop before the supervisor lands one
+                 clock later than the soft-start one.
+             The bound checkers and check() see the rest.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    for clocks_before in _G_OFF_SAMPLE_CLKS:
+        n, _ = await _g_sample_pulses(dut, clocks_before, WINDOW_RUN + 2)
+        assert n is None, \
+            f"one-clock CP pulses {clocks_before} clocks before the turn-on tripped the run window " \
+            f"after {n}: the sample is {_G_BLANK_CLKS} clocks before it"
+    await check(dut, model)
+    assert model.strikes == 0
+
+    n, run_latency = await _g_sample_pulses(dut, _G_BLANK_CLKS, WINDOW_RUN + 2)
+    assert n == TRIP_RUN_DEFAULT, \
+        f"CP pulses at the {_G_BLANK_CLKS}-clock sample instant tripped S_RUN after {n}, wanted {TRIP_RUN_DEFAULT}"
+    model.overcurrent_trip()
+
+    retry = await edge_within(dut, "En", rising=True, timeout_ms=3 * FAST_HICCUP_MS)
+    assert retry is not None, "no retry ramp after the first strike"
+    n, ss_latency = await _g_sample_pulses(dut, _G_BLANK_CLKS, TRIP_SS_DEFAULT + 4)
+    assert n == TRIP_SS_DEFAULT, \
+        f"CP pulses on the retry ramp tripped S_SS after {n}, wanted {TRIP_SS_DEFAULT}"
+    model.overcurrent_trip()
+    assert run_latency == ss_latency, \
+        f"En fell {run_latency} clocks after the run window's completing sample, " \
+        f"{ss_latency} after the soft-start window's: the two exits are not on the same clock"
+
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 2
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def g_window_thresholds_raised_run_and_low_ss(dut):
+
+    """
+    Purpose: Gap group 2 (trip thresholds above the default, trip_ss below
+             trip_run). Live TRIP_RUN raised to 14: 13 faulted cycles of every
+             16 run on for 2 ms without a trip, 14 trip - a RUN threshold
+             capped at the 12 default trips on the 13. Then TRIP_RUN at 16 and
+             TRIP_SS at 12, below it: a soft start with 10 of every 32 cycles
+             faulted ramps through, one with 12 of 32 trips - a soft-start
+             threshold floored at the RUN threshold (16) lets it through.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await write_live_thresholds(dut, trip_run=_G_TRIP_RUN_RAISED)
+    dut.oc_per16.value = _G_TRIP_RUN_RAISED - 1
+    await wait_ms(dut, model, 2)
+    dut.oc_per16.value = 0
+    await check(dut, model)
+    assert model.strikes == 0, "model out of step"
+
+    dut.oc_per16.value = _G_TRIP_RUN_RAISED
+    model.overcurrent_trip()
+    await ClockCycles(dut.clk, ms_clocks(0.1))
+    dut.oc_per16.value = 0
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 1
+
+    await write_live_thresholds(dut, trip_run=WINDOW_RUN, trip_ss=_G_TRIP_SS_LOW)
+    for per16 in [_G_TRIP_SS_LOW // 2 - 1, _G_TRIP_SS_LOW // 2]:
+        dut._log.info(f"soft start with {per16} of every 16 cycles faulted, TRIP_SS {_G_TRIP_SS_LOW}")
+        await host_disable(dut, model)
+        await wait_ms(dut, model, 0.1)
+        dut.oc_per16.value = per16
+        await host_enable(dut, model)
+        if 2 * per16 >= _G_TRIP_SS_LOW:
+            model.overcurrent_trip()
+        await ClockCycles(dut.clk, ms_clocks(0.12))
+        dut.oc_per16.value = 0
+        await settle(dut, model, 0.5)
+        await check(dut, model)
+    assert model.strikes == 2
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def g_ramp_end_handover_to_the_clock(dut):
+
+    """
+    Purpose: Gap group 1 (S_SS to S_RUN on SS_done, to the clock; soft-start
+             overcurrent on a retry ramp, at the end of the ramp, with CP high
+             at the end of the ramp). The modulator runs above the ceiling, so
+             each ramp cycle's gate width tells which cycle it is, and the
+             ramp completes as the last cycle (cut at MAX_ON) turns off.
+               1. 28 faulted samples ending with the last ramp cycle's sample:
+                  the soft-start window trips in that cycle - one strike.
+               2. On the retry ramp, 27 faulted samples up to the last ramp
+                  cycle; the modulator then stays off for one clock only and
+                  turns on again, with CP still high. That turn-on's sample is
+                  counted on the last S_SS clock - FCOUNT_SS reads 28 - but
+                  the soft-start trip it completes reaches the supervisor one
+                  clock after SS_done, when it has already entered S_RUN: no
+                  hiccup. A supervisor that sees SS_done a clock late, or
+                  that holds S_SS while the valley comparator is high, is
+                  still in S_SS when that trip arrives and hiccups. The run
+                  window then starts empty: 12 faulted samples trip it.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
+    await ClockCycles(dut.clk, 300)
+
+    last_cycle = MAX_ON_COUNTS - MIN_ON_COUNTS - 1
+    await _g_restart_ramp(dut, model)
+    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle - TRIP_SS_DEFAULT)), \
+        "ramp pulse widths not as the fast ramp steps them"
+    counter = [0, dut]
+    count_task = cocotb.start_soon(_g_count_turn_ons(counter))
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    model.overcurrent_trip()
+    fell = await edge_within(dut, "En", rising=False, timeout_ms=(TRIP_SS_DEFAULT + 4) * CYCLE_MS)
+    count_task.kill()
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    assert fell is not None, "28 faulted samples ending on the last ramp cycle did not trip the soft-start window"
+    assert counter[0] == TRIP_SS_DEFAULT, \
+        f"soft-start trip after {counter[0]} faulted samples, wanted {TRIP_SS_DEFAULT} (the last ramp cycle's)"
+
+    assert await edge_within(dut, "En", rising=True, timeout_ms=3 * FAST_HICCUP_MS) is not None, \
+        "no retry ramp after the strike"
+    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle - TRIP_SS_DEFAULT + 1)), \
+        "retry ramp pulse widths not as the fast ramp steps them"
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle)), \
+        "the retry ramp stopped before its last cycle with 27 faulted samples"
+    await FallingEdge(dut.Osc_in)                         # the last ramp cycle turns off
+    await RisingEdge(dut.clk)                             # one clock sees it off
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = _G_OSC_HIGH                   # and on again
+    await ClockCycles(dut.clk, 20)
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
+    dut.overcurrent.value = 0
+    assert int(dut.En.value) == 1, \
+        "the sample taken one clock after the ramp completed tripped the soft-start window"
+
+    fcount = await read_register(dut, _g_fcount_ss_address())
+    assert fcount == TRIP_SS_DEFAULT, \
+        f"FCOUNT_SS {fcount} after the ramp: the turn-on one clock after the ramp's last " \
+        f"cycle should be the soft-start window's {TRIP_SS_DEFAULT}th faulted sample"
+
+    n, _ = await _g_sample_pulses(dut, _G_BLANK_CLKS, WINDOW_RUN)
+    assert n == TRIP_RUN_DEFAULT, \
+        f"run window tripped after {n} faulted samples in S_RUN, wanted {TRIP_RUN_DEFAULT}"
+    model.overcurrent_trip()
+
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 2
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def g_first_run_sample_and_fcount_ss_after_ramp(dut):
+
+    """
+    Purpose: Gap groups 2 (FCOUNT_SS after the ramp; the window scope on the
+             last S_SS clock) and 1 (CP high at the end of the ramp). The
+             modulator leaves 3 clocks of low phase (108 of 111), so the
+             sample of the first cycle after the ramp looks back into the
+             last ramp cycle, across the S_SS to S_RUN handover.
+               1. Faults on the last 10 ramp samples only: in S_RUN FCOUNT_SS
+                  reads 10, the frozen soft-start count. An arbiter that
+                  clears its windows on the last S_SS clock reads 0.
+               2. Faults from the first sample after the ramp on: the run
+                  window trips on exactly the 12th. An arbiter that clears its
+                  CP history on the last S_SS clock loses the first sample,
+                  and a supervisor that holds S_SS while CP is high gives it
+                  to the soft-start window; either trips a sample late.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    dut.osc_on_clks.value = OSC_ON_NEAR_FULL
+    await ClockCycles(dut.clk, 300)
+    last_cycle = MAX_ON_COUNTS - MIN_ON_COUNTS - 1
+
+    await _g_restart_ramp(dut, model)
+    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle - _G_SS_FAULTS_AT_END)), \
+        "ramp pulse widths not as the fast ramp steps them"
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle)), "the ramp stopped before its last cycle"
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    await settle(dut, model, 0.2)
+    await check(dut, model)
+    fcount = await read_register(dut, _g_fcount_ss_address())
+    assert fcount == _G_SS_FAULTS_AT_END, \
+        f"FCOUNT_SS {fcount} after a ramp whose last {_G_SS_FAULTS_AT_END} samples were faulted"
+
+    await _g_restart_ramp(dut, model)
+    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle)), "the ramp stopped before its last cycle"
+    counter = [0, dut]
+    count_task = cocotb.start_soon(_g_count_turn_ons(counter))
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    model.overcurrent_trip()
+    fell = await edge_within(dut, "En", rising=False, timeout_ms=(WINDOW_RUN + 4) * CYCLE_MS)
+    count_task.kill()
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    assert fell is not None, "a persistent overcurrent from the end of the ramp never tripped the run window"
+    assert counter[0] == TRIP_RUN_DEFAULT, \
+        f"run window tripped on the {counter[0]}th sample after the ramp, wanted the {TRIP_RUN_DEFAULT}th"
+
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 1
+    await check_sva(dut, failures_before)
+
+
+# _G_SLOW_CYCLES_PER_STEP: ramp cycles per step for the MAX_ON-ended ramps - slow
+#                          enough that the ramp is still running when the write lands
+_G_SLOW_CYCLES_PER_STEP = 8
+# _G_RAMP_LEAD_CYCLES: ramp cycles run before the reference turn-on (ceiling ~27)
+_G_RAMP_LEAD_CYCLES = 120
+# _G_MAX_ON_LOW: a live MAX_ON below the ceiling the ramp has reached: the ramp
+#                ends as the write lands
+_G_MAX_ON_LOW = 20
+# _G_COARSE_FAULTS: samples, counted from the reference turn-on, faulted in the
+#                   probe that finds which sample the handover falls after
+_G_COARSE_FAULTS = range(24, 44)
+# _G_WRITE_LEAD_CYCLES: whole modulator periods between the reference turn-on and
+#                       the MAX_ON write, so 28 samples fit before the handover
+_G_WRITE_LEAD_CYCLES = 10
+
+
+async def _g_write_slow_ramp_bank(dut, cycles_per_step):
+
+    """
+    Purpose: One keyed frame writing the bank with the S_OFF-only cycles per
+             ramp step set - everything else as configure_fast_timers has it.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+    from top_constants import FAST_HICCUP_BASE, FAST_CLEAN_RUN
+
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
+            + bytes_le(FAST_HICCUP_BASE, 3) + [cycles_per_step] + bytes_le(FAST_CLEAN_RUN, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+
+
+async def _g_faults_from(dut, faulted, last):
+
+    """
+    Purpose: Called on a modulator turn-on (sample 0): for samples 1 to last,
+             one clock of overcurrent at the sample instant of each one in
+             `faulted`.
+    """
+    for sample in range(1, last + 1):
+        if sample in faulted:
+            await _g_pulse_before_turn_on(dut, _G_BLANK_CLKS)
+        else:
+            await RisingEdge(dut.Osc_in)
+
+
+async def _g_ramp_ended_by_write(dut, model, start_clks, faulted):
+
+    """
+    Purpose: One slow ramp ended by a live MAX_ON write: restart the ramp with
+             MAX_ON at its default, let it run, and on a modulator turn-on (the
+             reference, sample 0) fault the samples in `faulted` while the
+             MAX_ON write starts _G_WRITE_LEAD_CYCLES periods and `start_clks`
+             clocks after the reference.
+             Returns (FCOUNT_SS read afterwards, whether En fell).
+    """
+    await host_disable(dut, model)
+    await write_live_thresholds(dut)
+    await RisingEdge(dut.Osc_in)
+    await FallingEdge(dut.clk)
+    await host_enable(dut, model)
+    await ClockCycles(dut.clk, _G_RAMP_LEAD_CYCLES * 111)
+    await RisingEdge(dut.Osc_in)
+    reference = get_sim_time("ns")
+    fell = []
+
+    async def watch():
+        await FallingEdge(dut.En)
+        fell.append(get_sim_time("ns"))
+
+    watcher = cocotb.start_soon(watch())
+    faults = cocotb.start_soon(_g_faults_from(dut, set(faulted), max(_G_COARSE_FAULTS) + 2))
+    from top_constants import OSC_PERIOD_CLKS
+    start_ns = reference + (_G_WRITE_LEAD_CYCLES * OSC_PERIOD_CLKS + start_clks + 1) * CLK_PERIOD_NS
+    await Timer(int(start_ns - CLK_PERIOD_NS // 2 - get_sim_time("ns")), units="ns")
+    await write_live_thresholds(dut, max_on=_G_MAX_ON_LOW)
+    await faults
+    watcher.kill()
+    fcount = await read_register(dut, _g_fcount_ss_address())
+    return fcount, bool(fell)
+
+
+async def _g_handover_offset(dut, model):
+
+    """
+    Purpose: Find, by FCOUNT_SS, the MAX_ON write start (clocks past the
+             reference turn-on and the lead periods) at which the ramp's end is just late enough for
+             a given sample to be counted in S_SS. Returns (sample, offset):
+             with the write started at `offset` that sample is the last the
+             soft-start window counts, one clock earlier it is not.
+    """
+    fcount, fell = await _g_ramp_ended_by_write(dut, model, 111, _G_COARSE_FAULTS)
+    assert not fell, "the coarse probe tripped"
+    assert 0 < fcount < len(_G_COARSE_FAULTS), \
+        f"FCOUNT_SS {fcount}: the MAX_ON write did not end the ramp inside the faulted samples"
+    sample = min(_G_COARSE_FAULTS) + fcount - 1
+    low, high = 0, 111
+    while high - low > 1:
+        middle = (low + high) // 2
+        fcount, fell = await _g_ramp_ended_by_write(dut, model, middle, {sample})
+        assert not fell, "a single faulted sample tripped"
+        if fcount:
+            high = middle
+        else:
+            low = middle
+    fcount, _ = await _g_ramp_ended_by_write(dut, model, low, {sample})
+    assert fcount == 0, f"FCOUNT_SS {fcount} with the write at {low}: the handover is not monotonic in it"
+    return sample, high
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def g_ramp_ended_by_max_on_on_the_trip_clock(dut):
+
+    """
+    Purpose: Gap group 1 (soft-start overcurrent on the clock the ramp
+             completes). A live MAX_ON write below the ceiling ends a running
+             ramp when it lands, at any clock, so the ramp's end can be put on
+             the clock the soft-start window trips. With the ramp slowed:
+               1. FCOUNT_SS, read in S_RUN, finds the write start at which one
+                  sample is the last the soft-start window counts (one clock
+                  earlier it is not counted): the ramp then completes on the
+                  clock after that sample is counted.
+               2. With 28 faulted samples ending at it and that write start,
+                  the trip reaches the supervisor the clock after S_RUN was
+                  entered: no hiccup, FCOUNT_SS 28.
+               3. With the write one clock later, SS_done and the trip reach
+                  the supervisor on the same clock: the trip wins, a hiccup and
+                  a strike. A supervisor that masks the soft-start trip with
+                  SS_done hands over to S_RUN instead; one whose soft-start
+                  scope ends at SS_done loses the trip.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    await host_disable(dut, model)
+    await _g_write_slow_ramp_bank(dut, _G_SLOW_CYCLES_PER_STEP)
+
+    sample, offset = await _g_handover_offset(dut, model)
+    dut._log.info(f"sample {sample} is the last counted in S_SS with the MAX_ON write {offset} clocks on")
+    window = set(range(sample - TRIP_SS_DEFAULT + 1, sample + 1))
+
+    fcount, fell = await _g_ramp_ended_by_write(dut, model, offset, window)
+    assert not fell, "the trip completed by the last S_SS sample, a clock after SS_done, caused a hiccup"
+    assert fcount == TRIP_SS_DEFAULT, f"FCOUNT_SS {fcount}, wanted {TRIP_SS_DEFAULT}"
+
+    fcount, fell = await _g_ramp_ended_by_write(dut, model, offset + 1, window)
+    assert fell, "a soft-start trip on the clock the ramp completed handed over to S_RUN instead of hiccuping"
+    model.overcurrent_trip()
+
+    await settle(dut, model, 1)
+    await check(dut, model)
+    assert model.strikes == 1
+    await host_disable(dut, model)
+    await configure_fast_timers(dut, model)
+    await host_enable(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: All five tests appended under the existing AI-written header, batch G block; they passed on the real RTL (trial runs, TESTCASE-narrowed). Not closable from this suite: (a) pmic_top.140.AIM.105 - in pmic_top_harness the SCR is set by latch_out on the next clock and only the reset button (which also resets the CPLD) clears it, so latch_out is never high with the SCR clear and the ORed read-back differs by about a clock inside a 1 ms debounce; closing it needs a harness knob that leaves the SCR unset when latch_out fires (a failed-open SCR), or a pmic_top_sva claim that latch_stat_sync_db rises only after the latch_stat pin has been high for the full debounce, to the clock (pin latch_stat would bind by .* - designer's call). (b) pmic_top.288.AIM.356 - every host disable takes the supervisor to S_OFF on the next clock, where the windows, CP history and FCOUNT_SS are already cleared on the real design (FCOUNT_SS reads 0 after a host disable; no window count survives a stop), and CP_trig is gated by En, so holding fault_arbiter in reset while CONTROL.enable is clear looks equivalent at the pins; it would need a view of the arbiter's state or a case where CONTROL.enable is clear while the converter still switches. Observations from the real design: the ramp completes on the modulator's turn-OFF edge (S_RUN 4 clocks after it) while window trips act 4 clocks after a turn-on; a sample counted on the last S_SS clock can bring the soft-start count to 28 (FCOUNT_SS 28) with no hiccup, because its trip reaches the supervisor the clock after S_RUN is entered - consistent with 'S_RUN on SS_done', but the designer may want to confirm that is intended. A live MAX_ON write below the ceiling ends a ramp at once, even with the modulator stopped. FCOUNT_SS is read at 0x16 (host_if_constants names none of ADDR_FCOUNT_SS / ADDR_FCOUNT / ADDR_SS_FCOUNT; 0x16 is the register that held the soft-start fault count in a read of 0x10-0x2F) - please replace with the real constant name if one exists. The trial runs also read the timing of the real design at the pins (sample instant, trip latency, handover clock) to place the stimulus; every assertion is relational or from the documented constants.

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
