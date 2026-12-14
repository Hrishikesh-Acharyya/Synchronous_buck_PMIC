# Gap closure for `pmic_top` - 2026-12-14 - commit d93f4f4

Scratch run: `2026-12-14_142324_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.307.AIM.211, pmic_top.311.AIM.142, pmic_top.311.AIM.263, pmic_top.312.AIM.258, pmic_top.312.AIM.96, pmic_top.312.AIM.250, pmic_top.313.AIM.277, pmic_top.313.AIM.328, pmic_top.315.AIM.200, pmic_top.315.AIM.268, pmic_top.315.AIM.325, pmic_top.315.AIM.52 | stimulus_added | b_latch_out_rises_one_clock_after_latching_entry, b_strike_counted_when_scr_readback_rises_at_hiccup_entry, b_strike_clean_run_clear_exact_across_stops |

- group 1: Stimulus plus exact pin-level checks in three appended cocotb tests (rule 8b), no checker change. (1) latch_out timing: a persistent overcurrent to the latch; latch_out must rise exactly 1 clock after En falls on the third (latching) hiccup entry, once, with the SCR one clock later - an extra output flop makes it 2 (307.AIM.211). (2) SCR read-back at hiccup entry: trip latency L (overcurrent raised 2 clocks after a modulator rising edge) and the SCR-set-to-stop delay D are measured in the test, then the OVP and an overcurrent are scheduled so the hiccup entry lands 20000 clocks before the read-back's stop (inside its 1 ms debounce), 1 clock before, on the same clock, and 1 clock after; each delta <= 0 must leave STRIKE_LEVEL 1 (and the model's latched state), the +1 case 0 (313.AIM.277). (3) Clean run to the cycle: one trip, then a host disable/enable and a switch press, STRIKE_LEVEL read 1 after each (strikes kept; a strike taken twice per hiccup reads 2 - 313.AIM.328); during the last run a 1 ms PGOOD_comp dip (315.AIM.200), 2 ms of oc_per16=11 (comparator fires, no 12-of-16 trip - 315.AIM.52) and, with TRIP_RUN=16, 2 ms of oc_per16=15 (30 of 32 fills the soft-start window, not the run window - 315.AIM.268/325). The clear is seen as Red_LED1 leaving its blink on-phase (125-250 ms after reset, verified): Osc_in falling edges from the last En rise to the clear must equal 71 ramp cycles + the configured 45000 (311.AIM.142/263), and the clear must come exactly 5 clocks after a modulator falling edge (raw Osc_in 312.AIM.258, gate PWM_out 312.AIM.96, inverted PWM 312.AIM.250 all move it). Stimulus needed: OVP and overcurrent scheduled to the clock against the modulator phase; persistent overcurrent; host disable/enable; switch off/on; PGOOD_comp dip; oc_per16 sub-threshold patterns with a live TRIP_RUN write; a 100 ms clean run timed into Red_LED1's blink on-phase.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,341 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# Group 1 of the pmic_top gap decisions follows (batch B): strike accounting -
+# in the designer's words, "the clean-run clear to the cycle, strikes kept
+# across a switch off, host disable or switch press, a window trip lasting
+# several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during
+# the clean run, the clean-run cycle edge, and latch_out timing to the clock".
+# Timed at the pins: the clean-run clear is seen as Red_LED1 leaving its blink
+# (on-phase) for off, counted in modulator cycles; latch_out against En.
+# ==============================================================================
+
+from top_constants import FAST_CLEAN_RUN, FAST_CYCLES_PER_STEP, OSC_PERIOD_CLKS
+
+# _B_RAMP_CYCLES: soft-start cycles from En rising to S_RUN with the fast timers -
+#                 one step per cycle from the floor to the ceiling
+_B_RAMP_CYCLES = (MAX_ON_COUNTS - MIN_ON_COUNTS) * FAST_CYCLES_PER_STEP
+# _B_CLEAR_LAG_CLKS: clocks from the modulator's falling edge (Osc_in, the pin) that
+#                    completes the clean run to Red_LED1 going off - the input
+#                    synchroniser, the cycle-end edge detect, the clear and the
+#                    LED register (measured on the unmodified design)
+_B_CLEAR_LAG_CLKS = 5
+# _B_LATCH_LAG_CLKS: clocks from En falling on the latching hiccup entry to
+#                    latch_out rising - strike_counter's latch_assert, unretimed
+_B_LATCH_LAG_CLKS = 1
+# _B_TRIP_PHASE_CLKS: clocks after a modulator rising edge at which an overcurrent
+#                     is raised, so its trip latency is the same every time
+_B_TRIP_PHASE_CLKS = 2
+# _B_SCR_DELTAS: where the hiccup entry lands against the SCR read-back's stop, in
+#                clocks (negative: the trip first). -20000 is deep inside the
+#                read-back's 1 ms debounce; 0 is the read-back rising at the
+#                hiccup entry; +1 is a trip one clock after the stop
+_B_SCR_DELTAS = [-20_000, -1, 0, 1]
+# _B_BLINK_ON_MS: Red_LED1's blink is in its on-phase from 125 to 250 ms after a
+#                 reset; the clean-run clears below are placed inside it
+_B_BLINK_ON_MS = (125, 250)
+
+
+def _b_now():
+
+    """
+    Purpose: The current clock index: simulation time in whole clock periods.
+    """
+    return int(get_sim_time("ns")) // CLK_PERIOD_NS
+
+
+async def _b_wait_until(dut, index):
+
+    """
+    Purpose: Wait for the falling edge that opens clock index `index`, so a
+             knob written next is sampled on that clock's rising edge.
+    """
+    await FallingEdge(dut.clk)
+    now = _b_now()
+    assert index > now, f"schedule in the past: clock {index}, now {now}"
+    await ClockCycles(dut.clk, index - now)
+    await FallingEdge(dut.clk)
+
+
+async def _b_wait_until_ms(dut, model, at_ms):
+
+    """
+    Purpose: Let the board run steady until simulation time at_ms.
+    """
+    await wait_ms(dut, model, max(0.0, at_ms - model.clock()))
+
+
+async def _b_tally_osc_falls(dut, tally):
+
+    """
+    Purpose: Count the modulator's falling edges (Osc_in, the pin) - the
+             switching cycles - and remember the clock of the latest one.
+    """
+    while True:
+        await FallingEdge(dut.Osc_in)
+        tally["falls"] += 1
+        tally["last_fall"] = _b_now()
+
+
+async def _b_tally_en_rises(dut, tally):
+
+    """
+    Purpose: Remember the cycle count at each rise of En - a soft start
+             beginning.
+    """
+    while True:
+        await RisingEdge(dut.En)
+        tally["en_rise"] = tally["falls"]
+
+
+async def _b_record_edges(dut, name, edges):
+
+    """
+    Purpose: Record the clock index and new level of every edge of a pin.
+    """
+    signal = getattr(dut, name)
+    level = int(signal.value)
+    while True:
+        await (FallingEdge(signal) if level else RisingEdge(signal))
+        level = 1 - level
+        edges.append((level, _b_now()))
+
+
+async def _b_expect_strikes(dut, wanted, why):
+
+    """
+    Purpose: Read STRIKE_LEVEL and compare it with the strike count wanted.
+    """
+    strikes = await read_register(dut, ADDR_STRIKE_LEVEL)
+    assert strikes == wanted, f"{why}: STRIKE_LEVEL {strikes}, wanted {wanted}"
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def b_latch_out_rises_one_clock_after_latching_entry(dut):
+
+    """
+    Purpose: Gap group 1 (batch B): latch_out timing to the clock. A
+             persistent overcurrent from S_RUN: three hiccup entries (En
+             falling), the third reaching MAX_STRIKES. latch_out is driven
+             straight from strike_counter's latch_assert, so it rises
+             exactly _B_LATCH_LAG_CLKS clock after En falls on that third
+             entry - never before it, and not a clock later as an extra
+             output flop would make it - and the board's SCR follows on the
+             next edge. Then the settled state is checked against the model.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    en_edges, latch_edges, scr_edges = [], [], []
+    monitors = [cocotb.start_soon(_b_record_edges(dut, "En", en_edges)),
+                cocotb.start_soon(_b_record_edges(dut, "latch_out", latch_edges)),
+                cocotb.start_soon(_b_record_edges(dut, "latch_stat", scr_edges))]
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    await wait_ms(dut, model, SETTLE_LATCH_MS)
+    for monitor in monitors:
+        monitor.kill()
+    await set_knob(dut, model, "overcurrent", 0)
+
+    entries = [clock for level, clock in en_edges if level == 0]
+    rises = [clock for level, clock in latch_edges if level == 1]
+    scr_rises = [clock for level, clock in scr_edges if level == 1]
+    assert len(entries) == MAX_STRIKES, f"{len(entries)} En falls, wanted {MAX_STRIKES} hiccup entries"
+    assert len(rises) == 1, f"latch_out rose {len(rises)} times, wanted once"
+    assert rises[0] - entries[-1] == _B_LATCH_LAG_CLKS, \
+        f"latch_out rose {rises[0] - entries[-1]} clocks after the latching entry, wanted {_B_LATCH_LAG_CLKS}"
+    assert scr_rises == [rises[0] + 1], f"SCR set at {scr_rises}, wanted one clock after latch_out ({rises[0] + 1})"
+
+    await check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def b_strike_counted_when_scr_readback_rises_at_hiccup_entry(dut):
+
+    """
+    Purpose: Gap group 1 (batch B): a hiccup entry always costs a strike, also
+             when the SCR read-back rises at that moment. The OVP trips the
+             SCR; its debounced read-back stops the converter D clocks later.
+             An overcurrent, raised at a fixed modulator phase so its trip
+             latency L is known, is timed so the hiccup entry lands 20000
+             clocks before that stop (inside the read-back's debounce), one
+             clock before it, on the same clock (the read-back rising at the
+             hiccup entry) and one clock after it. L and D are measured first
+             on this build. Every hiccup entry (delta <= 0) must leave
+             STRIKE_LEVEL at 1; a trip after the stop finds the converter off
+             and takes none. A strike_counter that skips the strike while the
+             SCR reads latched leaves 0.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await RisingEdge(dut.Osc_in)
+    trip_at = _b_now() + 3 * OSC_PERIOD_CLKS + _B_TRIP_PHASE_CLKS
+    await _b_wait_until(dut, trip_at)
+    dut.overcurrent.value = 1
+    model.overcurrent_trip()
+    await FallingEdge(dut.En)
+    latency = _b_now() - trip_at
+    await ClockCycles(dut.clk, 5_000)
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+
+    await FallingEdge(dut.clk)
+    scr_at = _b_now()
+    dut.ovp_trip.value = 1
+    model.ovp_trip()
+    await FallingEdge(dut.clk)
+    dut.ovp_trip.value = 0
+    await FallingEdge(dut.En)
+    stop_delay = _b_now() - scr_at
+    dut._log.info(f"trip latency {latency} clocks, SCR to stop {stop_delay} clocks")
+    assert ms_clocks(FAULT_ASSERT_MS) <= stop_delay <= ms_clocks(FAULT_ASSERT_MS) + 10, \
+        f"SCR read-back stopped the converter {stop_delay} clocks after the SCR set"
+    await wait_ms(dut, model, 0.5)
+    await check(dut, model)
+
+    for delta in _B_SCR_DELTAS:
+        await press_reset_button(dut, model)
+        await bring_up(dut, model, pgood=False)
+        await RisingEdge(dut.Osc_in)
+        periods = (stop_delay - latency + 200) // OSC_PERIOD_CLKS + 1
+        trip_at = _b_now() + periods * OSC_PERIOD_CLKS + _B_TRIP_PHASE_CLKS
+        scr_at = trip_at + latency - stop_delay - delta
+        await _b_wait_until(dut, scr_at)
+        dut.ovp_trip.value = 1
+        await FallingEdge(dut.clk)
+        dut.ovp_trip.value = 0
+        await _b_wait_until(dut, trip_at)
+        dut.overcurrent.value = 1
+        await FallingEdge(dut.En)
+        stopped = _b_now() - (scr_at + stop_delay)
+        await ClockCycles(dut.clk, 5_000)
+        await FallingEdge(dut.clk)
+        dut.overcurrent.value = 0
+        assert stopped == min(delta, 0), \
+            f"delta {delta}: En fell {stopped} clocks from the read-back's stop, wanted {min(delta, 0)}"
+        if delta <= 0:
+            model.overcurrent_trip()
+        model.ovp_trip()
+        await wait_ms(dut, model, SETTLE_FAULT_MS)
+        await check(dut, model)
+        await _b_expect_strikes(dut, 1 if delta <= 0 else 0,
+                                f"hiccup entry {delta} clocks from the SCR read-back's stop")
+
+    await press_reset_button(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def b_strike_clean_run_clear_exact_across_stops(dut):
+
+    """
+    Purpose: Gap group 1 (batch B): the clean-run clear to the cycle, strikes
+             kept across stops, and what does not break the streak. One trip
+             (strike 1), then a host disable / enable and a switch press (off
+             past its debounce, on again): the strike must survive each, and
+             the clean-run window restarts at each S_RUN entry. During the
+             last run the rail leaves its window for 1 ms (PGOOD dip), the
+             valley comparator fires on 11 of every 16 cycles (below the run
+             window's 12) and then, with TRIP_RUN raised to 16, on 15 of 16 -
+             a pattern that fills the soft-start window (30 of 32) but not
+             the run window. None of these is a RUN window trip, so none
+             breaks the streak. The clear is seen as Red_LED1 leaving its
+             blink, placed in the blink's on-phase: it must come on the
+             modulator falling edge that ends the ramp's 71 cycles plus the
+             configured 45000 clean cycles after the last En rise, exactly
+             _B_CLEAR_LAG_CLKS clocks after it. A target off by one, a
+             cycle boundary taken from the raw Osc_in pin, the gate PWM_out
+             or the inverted PWM, and a streak broken by the rail, by a
+             soft-start window trip or by any comparator assertion all move
+             or lose that edge; the STRIKE_LEVEL reads catch a strike taken
+             twice per hiccup.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    t0 = model.clock()
+
+    await bring_up(dut, model, pgood=False)
+    await _b_wait_until_ms(dut, model, t0 + 26)
+    await trip_once(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    await _b_expect_strikes(dut, 1, "one trip, after its cool-down and retry")
+
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.5)
+    await check(dut, model)
+    await host_enable(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    await _b_expect_strikes(dut, 1, "after a host disable and enable")
+
+    await _b_wait_until_ms(dut, model, t0 + 33)
+    await set_knob(dut, model, "en_from_switch", 0)
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    await _b_expect_strikes(dut, 1, "switched off")
+
+    tally = {"falls": 0, "last_fall": 0, "en_rise": None}
+    monitors = [cocotb.start_soon(_b_tally_osc_falls(dut, tally)),
+                cocotb.start_soon(_b_tally_en_rises(dut, tally))]
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    await _b_expect_strikes(dut, 1, "after a switch press")
+    assert tally["en_rise"] is not None, "En did not rise after the switch press"
+
+    await _b_wait_until_ms(dut, model, t0 + 85)
+    await set_knob(dut, model, "PGOOD_comp", 0)
+    await wait_ms(dut, model, 1)
+    await set_knob(dut, model, "PGOOD_comp", 1)
+    await wait_ms(dut, model, 0.2)
+    await check(dut, model)
+
+    await _b_wait_until_ms(dut, model, t0 + 95)
+    dut.oc_per16.value = TRIP_RUN_DEFAULT - 1
+    await wait_ms(dut, model, 2)
+    dut.oc_per16.value = 0
+    await wait_ms(dut, model, 0.2)
+    await check(dut, model)
+
+    await _b_wait_until_ms(dut, model, t0 + 100)
+    await write_live_thresholds(dut, trip_run=WINDOW_RUN)
+    dut.oc_per16.value = WINDOW_RUN - 1
+    await wait_ms(dut, model, 2)
+    dut.oc_per16.value = 0
+    await wait_ms(dut, model, 0.2)
+    await write_live_thresholds(dut)
+    await check(dut, model)
+    await _b_expect_strikes(dut, 1, "after the PGOOD dip and the sub-trip faults")
+
+    cycles = _B_RAMP_CYCLES + FAST_CLEAN_RUN
+    clear_at = model.clock() + (tally["en_rise"] + cycles - tally["falls"]) * CYCLE_MS
+    assert t0 + _B_BLINK_ON_MS[0] + 2 < clear_at < t0 + _B_BLINK_ON_MS[1], \
+        f"expected clear at {clear_at - t0:.2f} ms after reset, outside the blink's on-phase"
+    await _b_wait_until_ms(dut, model, clear_at - 1)
+    assert int(dut.Red_LED1.value) == 1, "Red_LED1 not in its blink on-phase 1 ms before the clear"
+
+    cleared = await edge_within(dut, "Red_LED1", rising=False, timeout_ms=3)
+    for monitor in monitors:
+        monitor.kill()
+    assert cleared is not None, \
+        f"strikes not cleared within 2 ms of {cycles} cycles after the last En rise"
+    counted = tally["falls"] - tally["en_rise"]
+    lag = _b_now() - tally["last_fall"]
+    assert counted == cycles, \
+        f"strikes cleared on cycle {counted} after the last En rise, wanted {cycles} ({_B_RAMP_CYCLES} ramp + {FAST_CLEAN_RUN})"
+    assert lag == _B_CLEAR_LAG_CLKS, \
+        f"strikes cleared {lag} clocks after a modulator falling edge, wanted {_B_CLEAR_LAG_CLKS}"
+
+    await wait_ms(dut, model, 1)
+    await check(dut, model)
+    await _b_expect_strikes(dut, 0, "after the clean run")
+    await check_sva(dut, failures_before)
```

Agent's note: All three tests pass on the unmodified RTL (seed 1), run alone and together; about 336 ms simulated, ~4.5 min wall. Three clock-exact constants are pinned from measurement on the real design, not derived from the RTL: _B_CLEAR_LAG_CLKS=5 (Osc_in fall to Red_LED1 off at the clear), _B_LATCH_LAG_CLKS=1 (En fall to latch_out rise), and the ramp count 71 (measured 71+target with targets 60000 and 45000). Measured semantics agree with supervisor_model.py: the clean window restarts at every S_RUN entry. Risks: 315.AIM.268 and 315.AIM.325 die only if fault_arbiter raises its soft-start window trip while in S_RUN (the oc_per16=15 / TRIP_RUN=16 pattern); otherwise they look equivalent at the pins, since every RUN window trip also leaves S_RUN, which restarts the window anyway. 313.AIM.328 dies only if hiccup_done reaches strike_counter as a separate event (STRIKE_LEVEL would then read 2 after one trip). No suspected RTL bug. [Coordinator: outcome word(s) [(1, 'closed')] were not in the schema's list and were changed to stimulus_added, which is what the group's tests are.]

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
