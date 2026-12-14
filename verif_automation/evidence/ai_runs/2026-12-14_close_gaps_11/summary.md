# Gap closure for `pmic_top` - 2026-12-14 - commit d93f4f4

Scratch run: `2026-12-14_142330_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.429.AIM.293, pmic_top.430.AIM.366 | stimulus_added | fault_log_otp_uvlo_both_from_reset |
| 2 | pmic_top.471.AIM.205, pmic_top.471.AIM.262, pmic_top.471.AIM.90, pmic_top.472.AIM.201, pmic_top.472.AIM.301, pmic_top.473.AIM.294, pmic_top.473.AIM.188, pmic_top.526.AIM.302 | stimulus_added | pgood_qualifies_on_pulse_ends_exact, pgood_drop_on_fault_stop_exact, pgood_strikes_to_latch_with_rail_good, pgood_holds_through_cp_excursions, pgood_low_through_slow_soft_start |

- group 1: The fault record is sticky from reset (it keeps every cause that stopped the converter until the reset button), so the earlier AI test that drove OTP alone, then UVLO alone, then both, already had both bits set before the 'both' case and could not see either mutant. The new test starts each case from a reset and an empty record (asserted 0): OTP alone and UVLO alone from S_RUN give their own non-zero, different records; then OTP and UVLO qualifying on the same clock from S_RUN must give exactly the OR of the two. With OTP recorded only when UVLO is clear (429), or UVLO only when OTP is clear (430), the same-clock record is only one cause's value and the equality fails.

- group 2: All from the harness ports. (a) pgood_qualifies_on_pulse_ends_exact (471.205/262/90): the rail comparator drops for one clock and returns 10 clocks after a modulator (Osc_in) pulse ends; PGOOD must rise exactly 4050 x 111 clocks after that pulse end plus the synchroniser lag, measured in the same test as PWM_out rise - Osc_in rise (the gate is a one-register copy of the synchronised PWM), for on-times 50, 30 and 100 (gate cut at the ceiling). Counting at high-side turn-on shifts the rise by the low phase, raw Osc_in makes it 2 clocks early, PWM_out falling edges 1 clock late (16 early when the gate is cut). (b) pgood_drop_on_fault_stop_exact (472.301): clock-by-clock samples around an OTP stop, a UVLO stop and a host disable from S_RUN with PGOOD high: PGOOD must fall exactly 1 clock after En (En is combinational on the input, the supervisor leaves S_RUN on the next edge) for every cause, switch_supply == PGOOD every clock; a UVLO-masked rail input drops PGOOD with En on the UVLO stop. (c) pgood_strikes_to_latch_with_rail_good (473.188, 526.302): three overcurrent trips each from S_RUN with PGOOD high; on a trip PGOOD must fall on the very clock En does (the supervisor's exit), not on the window trip before it; PGOOD requalifies with 1 then 2 strikes outstanding; the third trip latches, with switch_supply == PGOOD every clock and latch_out never high while PGOOD is high. (d) pgood_holds_through_cp_excursions (472.201): PGOOD high, one fully faulted cycle then 11 of every 16 cycles faulted for 2 ms (below the 12-of-16 trip): CP_trig rises more than 10 times, PGOOD must never fall and no strike is taken. (e) pgood_low_through_slow_soft_start (473.294): 255 cycles per ramp step gives a ~10 ms S_SS, longer than the 9 ms qualification; STATUS polled every 0.25 ms: PGOOD and switch_supply low at every S_SS poll, and PGOOD rises no earlier than a full qualification after the last S_SS poll; a pgood_gen qualified in S_SS raises PGOOD ~9.1 ms into the ramp (pmic_top_sva's PGOOD-only-in-S_RUN claim fires too).

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,430 @@
 
     await check_sva(dut, failures_before)
+
+
+# Groups 1 and 2 of the pmic_top gap decisions (batch D) follow:
+#   group 1 - "fault log contents untested for: OTP and UVLO together, ...":
+#             OTP and UVLO stopping the converter on the same clock, recorded
+#             together from a fresh record, neither outranking the other
+#   group 2 - "PGOOD qualification and drop are not checked to the cycle at
+#             pmic_top, and no test has CP, UVLO, a window trip, strikes
+#             outstanding or a latch while the rail is good in S_RUN, or checks
+#             PGOOD stays low in S_SS; switch_supply is not checked on a latch
+#             with the rail good"
+# The PGOOD tests read only the harness ports: Osc_in (the modulator as the
+# CPLD receives it), PWM_out, En, PGOOD, switch_supply, latch_out and CP_trig.
+
+from cocotb.triggers import ReadOnly
+from top_constants import OSC_PERIOD_CLKS as D_OSC_PERIOD_CLKS
+
+# D_PGOOD_QUAL_CYCLES: PGOOD's qualification in switching cycles - the 4050 of
+#                      PGOOD_DELAY_EXACT_MS (ms_to_sw_cycles(9))
+D_PGOOD_QUAL_CYCLES = round(PGOOD_DELAY_EXACT_MS / CYCLE_MS)
+# D_RAIL_RETURN_PHASE: clocks after a modulator pulse ends at which the rail
+#                      comparator returns, well inside the low phase, so the
+#                      pulse ends that follow are unambiguous
+D_RAIL_RETURN_PHASE = 10
+# D_ON_TIMES: modulator on-times for the qualification test - two under the
+#             ceiling and one above it, where the gate pulse is cut short
+D_ON_TIMES = [OSC_ON_NOMINAL, 30, OSC_ON_ABOVE_CEILING]
+# D_STOP_WATCH_CLKS: clocks watched clock by clock around a stop
+D_STOP_WATCH_CLKS = 3000
+# D_FAULT_LEAD_MS: how far into a fault flag's 1 ms debounce the clock-by-clock
+#                  watch starts
+D_FAULT_LEAD_MS = 0.9
+# D_FAULT_WATCH_CLKS: clocks watched from D_FAULT_LEAD_MS, past the debounce
+D_FAULT_WATCH_CLKS = ms_clocks(0.3)
+# D_STOP_PINS: the pins sampled clock by clock around a stop
+D_STOP_PINS = ["En", "PGOOD", "switch_supply", "latch_out"]
+# D_SS_SLOW_CYCLES_PER_STEP: ramp cycles per soft-start step - the slowest, a
+#                            ramp of about 10 ms, longer than the 9 ms qualification
+D_SS_SLOW_CYCLES_PER_STEP = 255
+# D_SS_POLL_MS: STATUS poll interval through that ramp
+D_SS_POLL_MS = 0.25
+# D_SS_LIMIT_MS: how long after the switch's debounce the ramp must have ended
+D_SS_LIMIT_MS = 15
+# D_CP_GAP_PERIODS: switching periods between the one faulted cycle and the
+#                   11-of-16 pattern, so no 16-cycle window holds both
+D_CP_GAP_PERIODS = 20
+# D_CP_WINDOW_MS: how long the valley comparator fires below the trip threshold
+D_CP_WINDOW_MS = 2
+
+
+async def _d_watch_pins(dut, names, clocks, samples):
+
+    """
+    Purpose: Sample the named pins once per clock, settled after each rising
+             edge, for a number of clocks; appends one dict per clock.
+    """
+    for _ in range(clocks):
+        await RisingEdge(dut.clk)
+        await ReadOnly()
+        samples.append({name: int(getattr(dut, name).value) for name in names})
+
+
+def _d_first_change(samples, name):
+
+    """
+    Purpose: Index of the first sample in which a pin differs from its value in
+             the first sample, or None if it never changes.
+    """
+    for index, sample in enumerate(samples):
+        if sample[name] != samples[0][name]:
+            return index
+    return None
+
+
+async def _d_stop_samples(dut, action, clocks):
+
+    """
+    Purpose: Run a board action while the stop pins are sampled clock by clock;
+             returns the samples, the first taken on the clock after the watch
+             starts.
+    """
+    samples = []
+    watch = cocotb.start_soon(_d_watch_pins(dut, D_STOP_PINS, clocks, samples))
+    await action()
+    await watch
+    return samples
+
+
+def _d_check_stop(samples, why, pgood_lag):
+
+    """
+    Purpose: PGOOD was high and falls exactly pgood_lag clocks after En (0: the
+             same clock), switch_supply equals PGOOD on every clock, and the
+             strike latch is never set while PGOOD is still high.
+    """
+    assert samples[0]["En"] == 1 and samples[0]["PGOOD"] == 1, \
+        f"{why}: watch started with En={samples[0]['En']} PGOOD={samples[0]['PGOOD']}, wanted both high"
+    en_fall    = _d_first_change(samples, "En")
+    pgood_fall = _d_first_change(samples, "PGOOD")
+    assert en_fall is not None, f"{why}: En never fell"
+    assert pgood_fall is not None, f"{why}: PGOOD never fell"
+    assert pgood_fall - en_fall == pgood_lag, \
+        (f"{why}: PGOOD fell {pgood_fall - en_fall} clock(s) after En, wanted {pgood_lag} - "
+         "PGOOD must fall on the clock the supervisor leaves S_RUN")
+    for index, sample in enumerate(samples):
+        assert sample["switch_supply"] == sample["PGOOD"], \
+            f"{why}: clock {index}: switch_supply={sample['switch_supply']} PGOOD={sample['PGOOD']}"
+        assert not (sample["latch_out"] and sample["PGOOD"]), \
+            f"{why}: clock {index}: strike latch set with PGOOD still high"
+
+
+async def _d_requalify(dut, model, why):
+
+    """
+    Purpose: Wait out the PGOOD qualification and check the board with PGOOD
+             expected high.
+    """
+    await wait_ms(dut, model, SETTLE_PGOOD_MS)
+    await check(dut, model, pgood_settled=True)
+    assert int(dut.PGOOD.value) == 1, f"PGOOD did not qualify {why}"
+
+
+async def _d_fresh_record(dut, model):
+
+    """
+    Purpose: Reset button, then a settled S_RUN with an empty fault record.
+    """
+    await press_reset_button(dut, model)
+    await bring_up(dut, model, pgood=False)
+    record = await read_fault_log(dut)
+    assert record == 0, f"fault log {record:#04x} after reset and start-up, before any fault"
+
+
+async def _d_clear_faults(dut, model):
+
+    """
+    Purpose: Drop OTP and UVLO and let their debounce pass.
+    """
+    await both_faults_at_once(dut, model, 0)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+
+
+async def _d_single_fault(dut, model, knob):
+
+    """
+    Purpose: From S_RUN with an empty record: one fault flag stops the
+             converter; read the fault log once it is debounced, then release.
+    """
+    await set_knob(dut, model, knob, 1)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    record = await read_fault_log(dut)
+    await _d_clear_faults(dut, model)
+    return record
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def fault_log_otp_uvlo_both_from_reset(dut):
+
+    """
+    Purpose: Gap group 1 (OTP and UVLO together). The fault record keeps every
+             cause that stopped the converter since reset, so each case starts
+             from a reset and an empty record: OTP alone and UVLO alone give
+             their own, different records; OTP and UVLO qualifying on the same
+             clock, and so stopping the converter together, give exactly the
+             union of the two. A log in which UVLO outranks OTP (OTP recorded
+             only without UVLO), or OTP outranks UVLO, loses one cause and
+             reads only the other's record.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    await _d_fresh_record(dut, model)
+    log_otp = await _d_single_fault(dut, model, "OTP_trig")
+    await _d_fresh_record(dut, model)
+    log_uvlo = await _d_single_fault(dut, model, "UVLO_trig")
+    assert log_otp != 0, "fault log empty after an over-temperature stop"
+    assert log_uvlo != 0, "fault log empty after an undervoltage stop"
+    assert log_otp != log_uvlo, f"fault log {log_otp:#04x} the same for OTP and UVLO"
+    both = log_otp | log_uvlo
+
+    await _d_fresh_record(dut, model)
+    await both_faults_at_once(dut, model, 1)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    record = await read_fault_log(dut)
+    assert record == both, \
+        f"fault log {record:#04x} with OTP and UVLO on the same clock, wanted {both:#04x} (OTP {log_otp:#04x} | UVLO {log_uvlo:#04x})"
+    await _d_clear_faults(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def pgood_qualifies_on_pulse_ends_exact(dut):
+
+    """
+    Purpose: Gap group 2 (PGOOD qualification to the cycle). pgood_gen counts
+             a qualifying switching cycle at the end of each pulse of the
+             synchronised modulator PWM. The rail comparator is dropped for
+             one clock and returns D_RAIL_RETURN_PHASE clocks after a modulator
+             pulse ends; PGOOD must rise exactly 4050 modulator periods after
+             that pulse end, plus the synchroniser lag - the same lag the gate
+             shows on a rising edge (PWM_out is a one-register copy of the
+             synchronised PWM, so PWM_out rise - Osc_in rise = that lag + 1,
+             and the counted pulse end is one register past the synchroniser
+             too). Run with on-times 50, 30 and 100 (above the ceiling, the
+             gate cut short). Counting at high-side turn-on (inverted PWM)
+             moves the rise by the low phase; counting on the raw Osc_in pin
+             makes it two clocks early; counting on falling edges of the gate
+             PWM_out makes it a clock late, and 16 clocks early once the gate
+             is cut.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await RisingEdge(dut.Osc_in)
+    osc_rise_ns = get_sim_time("ns")
+    await RisingEdge(dut.PWM_out)
+    gate_lag = round((get_sim_time("ns") - osc_rise_ns) / CLK_PERIOD_NS)
+    dut._log.info(f"gate lag behind the modulator: {gate_lag} clocks")
+
+    for on_clks in D_ON_TIMES:
+        dut.osc_on_clks.value = on_clks
+        await ClockCycles(dut.clk, 3 * D_OSC_PERIOD_CLKS)
+        await FallingEdge(dut.Osc_in)
+        pulse_end_ns = get_sim_time("ns")
+        await ClockCycles(dut.clk, D_RAIL_RETURN_PHASE - 1)
+        await set_knob(dut, model, "PGOOD_comp", 0)
+        await set_knob(dut, model, "PGOOD_comp", 1)
+        await ClockCycles(dut.clk, 5)
+        assert int(dut.PGOOD.value) == 0, f"on-time {on_clks}: PGOOD survived a one-clock rail drop-out"
+
+        rise_ms = await edge_within(dut, "PGOOD", rising=True, timeout_ms=PGOOD_DELAY_EXACT_MS + 1)
+        assert rise_ms is not None, f"on-time {on_clks}: PGOOD did not requalify"
+        after_clks = round((rise_ms * 1_000_000 - pulse_end_ns) / CLK_PERIOD_NS)
+        wanted_clks = D_PGOOD_QUAL_CYCLES * D_OSC_PERIOD_CLKS + gate_lag
+        periods, phase = divmod(after_clks - gate_lag, D_OSC_PERIOD_CLKS)
+        assert after_clks == wanted_clks, \
+            (f"on-time {on_clks}: PGOOD rose {after_clks} clocks after the pulse end before the rail "
+             f"returned ({periods} periods + {phase} clocks past the synchroniser lag of {gate_lag}), "
+             f"wanted {wanted_clks}: {D_PGOOD_QUAL_CYCLES} periods, rising with the end of a pulse")
+        await ClockCycles(dut.clk, 5)                     # pgood_LED follows a clock later
+        await check(dut, model, pgood_settled=True)
+
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    await ClockCycles(dut.clk, 3 * D_OSC_PERIOD_CLKS)
+    await check(dut, model, pgood_settled=True)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def pgood_drop_on_fault_stop_exact(dut):
+
+    """
+    Purpose: Gap group 2 (PGOOD drop to the cycle; UVLO while the rail is
+             good). From S_RUN with PGOOD high, an over-temperature stop, an
+             undervoltage stop and a keyed host disable each take En down
+             combinationally on the clock the input is seen, and the supervisor
+             leaves S_RUN on the next edge: PGOOD must fall exactly one clock
+             after En - the same clock for all three causes - and
+             switch_supply must equal PGOOD on every clock. PGOOD then
+             requalifies after each recovery. A rail-in-window input also
+             masked by the debounced UVLO drops PGOOD with En on the UVLO
+             stop, a clock before the supervisor's exit.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model)
+
+    for knob in ["OTP_trig", "UVLO_trig"]:
+        await set_knob(dut, model, knob, 1)
+        await wait_ms(dut, model, D_FAULT_LEAD_MS * FAULT_ASSERT_MS)
+        samples = await _d_stop_samples(dut, lambda: ClockCycles(dut.clk, 1), D_FAULT_WATCH_CLKS)
+        _d_check_stop(samples, f"{knob} stop", 1)
+        await wait_ms(dut, model, SETTLE_FAULT_MS)
+        await check(dut, model)
+        await set_knob(dut, model, knob, 0)
+        await settle(dut, model, SETTLE_FAULT_MS)
+        await _d_requalify(dut, model, f"after the {knob} stop")
+
+    samples = await _d_stop_samples(dut, lambda: host_disable(dut, model), D_STOP_WATCH_CLKS)
+    _d_check_stop(samples, "host disable", 1)
+    await wait_ms(dut, model, 0.1)
+    await check(dut, model)
+    await host_enable(dut, model)
+    await settle(dut, model, SETTLE_FAULT_MS)
+    await _d_requalify(dut, model, "after the host re-enable")
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def pgood_strikes_to_latch_with_rail_good(dut):
+
+    """
+    Purpose: Gap group 2 (window trip, strikes outstanding and a latch while
+             the rail is good; switch_supply on a latch). From S_RUN with
+             PGOOD high, three overcurrent episodes: the first two trip the
+             run window, take a strike each and come back; with a strike (then
+             two) outstanding PGOOD must requalify normally. On each trip
+             PGOOD falls on the very clock En does - the supervisor's exit
+             from S_RUN, which is what takes En down - not a clock before it
+             on the window trip itself. The third trip reaches MAX_STRIKES and
+             latches: switch_supply equals PGOOD on every clock around it, and
+             the strike latch is never set while PGOOD is still high.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model)
+
+    for episode in range(1, MAX_STRIKES + 1):
+        samples = await _d_stop_samples(dut, lambda: trip_once(dut, model), D_STOP_WATCH_CLKS)
+        _d_check_stop(samples, f"overcurrent trip {episode}", 0)
+        if episode < MAX_STRIKES:
+            await wait_ms(dut, model, SETTLE_HICCUP_MS * episode)
+            await check(dut, model)
+            await _d_requalify(dut, model, f"with {episode} strike(s) outstanding")
+            assert model.strikes == episode
+
+    assert model.latch_out == 1
+    assert _d_first_change(samples, "latch_out") is not None, "latch_out did not rise on the last trip"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    assert int(dut.switch_supply.value) == 0 and int(dut.PGOOD.value) == 0
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def pgood_holds_through_cp_excursions(dut):
+
+    """
+    Purpose: Gap group 2 (CP while the rail is good in S_RUN). With PGOOD high,
+             the valley-current comparator fires without tripping the run
+             window: a whole faulted switching cycle, then 11 faulted cycles of
+             every 16 for 2 ms, one short of the 12-of-16 trip. CP_trig is seen
+             high many times; PGOOD must not fall once, and no strike is
+             taken. A pgood_gen that reads a live comparator as 'rail not
+             good' drops PGOOD on the first CP_trig.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model)
+
+    cp_rises = []
+
+    async def count_cp():
+        while True:
+            await RisingEdge(dut.CP_trig)
+            cp_rises.append(get_sim_time("ns"))
+
+    counter = cocotb.start_soon(count_cp())
+    pgood_drop = cocotb.start_soon(edge_within(dut, "PGOOD", rising=False,
+                                               timeout_ms=D_CP_WINDOW_MS + 0.5))
+    await pulse_knob(dut, "overcurrent", D_OSC_PERIOD_CLKS)
+    await ClockCycles(dut.clk, D_CP_GAP_PERIODS * D_OSC_PERIOD_CLKS)
+    dut.oc_per16.value = TRIP_RUN_DEFAULT - 1
+    await wait_ms(dut, model, D_CP_WINDOW_MS)
+    dut.oc_per16.value = 0
+    dropped = await pgood_drop
+    counter.kill()
+
+    assert len(cp_rises) > 10, f"CP_trig rose only {len(cp_rises)} times: the stimulus missed the valley"
+    assert dropped is None, f"PGOOD fell at {dropped:.4f} ms while CP_trig fired below the trip threshold"
+    await check(dut, model, pgood_settled=True)
+    assert model.strikes == 0
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def pgood_low_through_slow_soft_start(dut):
+
+    """
+    Purpose: Gap group 2 (PGOOD stays low in S_SS). With 255 cycles per ramp
+             step the soft start lasts about 10 ms, longer than the 9 ms
+             qualification, with the rail good all the way. STATUS is polled
+             every 0.25 ms from the switch's debounce until it shows S_RUN:
+             at every poll that still shows S_SS PGOOD must be low, and PGOOD
+             may rise only a full qualification (4050 cycles) after the last
+             poll that showed S_SS - it counts from S_RUN entry, not from the
+             start of the ramp. A pgood_gen also qualified on S_SS raises PGOOD
+             about 9 ms into the ramp, still in S_SS (and pmic_top_sva's
+             PGOOD-only-in-S_RUN claim fires).
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+    from top_constants import FAST_HICCUP_BASE, FAST_CLEAN_RUN
+
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
+            + bytes_le(FAST_HICCUP_BASE, 3) + [D_SS_SLOW_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+    await set_knob(dut, model, "en_from_switch", 1)
+    pgood_rise = cocotb.start_soon(edge_within(dut, "PGOOD", rising=True,
+                                               timeout_ms=SWITCH_DEBOUNCE_MS + D_SS_LIMIT_MS + SETTLE_PGOOD_MS))
+    await Timer(int(SWITCH_DEBOUNCE_MS * 1_000_000), units="ns")
+
+    first_ss_ms, last_ss_ms = None, None
+    deadline_ms = get_sim_time("ns") / 1_000_000 + D_SS_LIMIT_MS
+    while get_sim_time("ns") / 1_000_000 < deadline_ms:
+        await Timer(int(D_SS_POLL_MS * 1_000_000), units="ns")
+        poll_ms = get_sim_time("ns") / 1_000_000
+        state = (await read_register(dut, ADDR_STATUS)) & 0x3
+        if state == S_RUN:
+            break
+        if state == S_SS:
+            first_ss_ms = poll_ms if first_ss_ms is None else first_ss_ms
+            last_ss_ms = poll_ms
+            assert int(dut.PGOOD.value) == 0, f"PGOOD high at {poll_ms:.4f} ms with STATUS in S_SS"
+            assert int(dut.switch_supply.value) == 0, f"switch_supply high at {poll_ms:.4f} ms in S_SS"
+    assert state == S_RUN, f"STATUS state {state} {D_SS_LIMIT_MS} ms after the debounce, the ramp never ended"
+    assert last_ss_ms is not None, "STATUS never showed S_SS"
+    dut._log.info(f"S_SS seen from {first_ss_ms:.4f} to {last_ss_ms:.4f} ms")
+
+    rose_ms = await pgood_rise
+    assert rose_ms is not None, "PGOOD did not qualify after the slow ramp"
+    assert rose_ms >= last_ss_ms + PGOOD_DELAY_EXACT_MS - CYCLE_MS, \
+        (f"PGOOD rose at {rose_ms:.4f} ms, only {rose_ms - last_ss_ms:.4f} ms after STATUS last showed S_SS "
+         f"({last_ss_ms:.4f} ms): the qualification did not start at S_RUN entry")
+    assert int(dut.switch_supply.value) == 1, "switch_supply did not follow PGOOD after the slow ramp"
+
+    await check_sva(dut, failures_before)
```

Agent's note: Six tests appended at the end of the AI-written section (batch D block, helpers prefixed _d_, constants D_); all pass on the real RTL. Observed on the real design while writing them (port-level probes): a cause that arrives after the converter has already stopped (UVLO held, then OTP) is not added to the fault record - the record holds only the causes present when a stop happens; that was taken as intended and not tested. On a strike-latch trip with PGOOD high, the real design drops PGOOD and switch_supply on the clock En falls and raises latch_out one clock later, so latch_out and PGOOD are never high together at the pins: mutant 526.302 (switch_supply also dropped by the strike latch) may be equivalent; the test drives exactly the case the designer named and checks switch_supply == PGOOD on every clock, so the mutation run will tell. Likewise 472.301 and 473.188 are killed only if the mutation moves PGOOD's fall by at least one clock relative to the supervisor's exit from S_RUN, which is what the tests check to the clock.

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
