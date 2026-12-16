# Gap closure for `pmic_top` - 2026-12-15 - commit 76c4d7f

Scratch run: `2026-12-15_202746_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.421.AIM.261 | stimulus_added | i_duty_count_takes_a_pulse_on_its_own_clock (cocotb test: one-byte DUTY_COUNT reads placed one clock either side of the clock where a changed modulator pulse is taken, over four alternating on-times) |
| 2 | pmic_top.388.AIM.342 | unclosable | - |
| 3 | pmic_top.140.AIM.105 | stimulus_added | i_latch_readback_debounces_the_scr_pin_alone (cocotb test: STATUS latch bit read one clock either side of the read-back debounce boundary measured from the SCR pin, with the SCR set by the CPLD's own latch_out) |
| 4 | pmic_top.288.AIM.356 | stimulus_added | i_host_disable_on_the_run_trip_clock (cocotb test: a host disable committed on the same clock as a RUN window trip that ends a clean run; the state must be OFF, the strike kept and the fault record must hold the overcurrent bit) |
| 5 | pmic_top.313.AIM.328, pmic_top.315.AIM.268, pmic_top.315.AIM.325 | stimulus_added | i_host_disable_on_the_run_trip_clock (same test as group 4): kills 315.AIM.268 |
| 6 | pmic_top.325.AIM.350 | unclosable | - |
| 7 | pmic_top.526.AIM.302 | unclosable | - |

- group 1: The mutant measures on the raw Osc_in pin instead of the synchronised PWM, so DUTY_COUNT takes each new pulse width two clocks earlier. Every existing read lands far from that edge. The test changes the modulator's on-time for one pulse at a known rising edge and starts a DUTY_COUNT read so that its sampling point falls on the clock just before, and then just at, the clock where the real design takes the new width (16150 ns and 16130 ns before the pulse's falling edge, measured on the design). The early read must still show the previous width and the later one the new width. On the mutant the early read already shows the new width.

- group 2:  Stimulus needed: None reachable: argued equivalent. The switch-press pulse comes from the same debounced switch signal that drives the supervisor's en_SW. A press is the switch going low and back high, and while the debounced switch is low the supervisor is forced to S_OFF, so every press pulse already arrives while the supervisor is in S_OFF. Gating it on S_OFF changes nothing.

- group 3: In the harness the SCR is set by latch_out on the next clock, so the mutant's OR of latch_out into the read-back only moves the debounce start one clock earlier. The test drives the strike count out as fast as the thresholds allow (TRIP_SS 1, MAX_STRIKES 1), times the latch_stat pin edge, and starts STATUS reads whose sampling point lands one clock before and one clock after the end of the 1 ms debounce (983830 ns and 983850 ns after the pin, measured on the design). The earlier read must show the latch bit clear. On the mutant it is already set.

- group 4: A host disable and a RUN window trip on the same clock: the OFF condition wins in the supervisor, but fault_arbiter's trip still reaches fault_cause and strike_counter. The mutant holds fault_arbiter in reset as soon as the host enable clears, so on that clock the trip is lost: no overcurrent bit in the fault record and no strike. The test measures the trip-to-En and disable-to-En delays on the same converter first, then sets TRIP_RUN 1 and one-clock modulator pulses, counts the clean run up to one cycle short of CLEAN_RUN, and places the disable frame so it commits on the trip clock. It checks the En pin falls on the predicted clock, STATE is OFF, STRIKE_LEVEL is still 1 and the fault record has the overcurrent bit.

- group 5: 315.AIM.268 breaks the clean run on the soft-start trip instead of the RUN trip. In the group 4 test the RUN trip lands on the last cycle of a clean run, so the real design keeps the strike while the mutant lets the clean run finish and clears it; STRIKE_LEVEL then reads 0. 313.AIM.328 and 315.AIM.325 look equivalent. 313.AIM.328: hiccup_done is registered and clears the clock after hiccup_active falls, so ORing it in only stretches the same hiccup pulse by a clock; fault_arbiter clears its CP history outside S_SS and S_RUN, so the earliest new trip comes several clocks into the next soft start, after the stretched pulse has ended, and it makes one rising edge as on the real design. 315.AIM.325: window_trip_SS is only high in S_SS, where run_active is low and the clean counter is already held clear, so adding it to the break condition changes nothing. Stimulus needed: 313.AIM.328 and 315.AIM.325: none reachable, argued equivalent (see approach).

- group 6:  Stimulus needed: None reachable: argued equivalent. reg_file clamps a host-written MAX_ON to at least MIN_ON_COUNTS (12), so soft_start never sees a zero limit and the fallback to the default ceiling never runs.

- group 7:  Stimulus needed: None reachable: argued equivalent. The changeover drive is PGOOD, which needs run_active (S_RUN). latch_out only rises from S_HICCUP, when PGOOD is already low, and a latched supervisor stays in S_OFF until the reset button, so PGOOD is never high while the latch is set.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -5220,2 +5220,314 @@
 
     await check_sva(dut, failures_before)
+
+
+# ---------------------------------------------------------------------------
+# Gap closure, pmic_top, 2026-12-15 (groups 1, 3, 4 and 5 of this run)
+#   i_duty_count_takes_a_pulse_on_its_own_clock         421.AIM.261
+#   i_latch_readback_debounces_the_scr_pin_alone        140.AIM.105
+#   i_host_disable_on_the_run_trip_clock                288.AIM.356, 315.AIM.268
+# Groups 2, 6 and 7, and 313.AIM.328 and 315.AIM.325 of group 5, are argued
+# equivalent in the answer and left for the designer's decision.
+# ---------------------------------------------------------------------------
+from host_if_constants import ADDR_FAULT_CAUSE
+from top_constants import OSC_PERIOD_CLKS
+
+
+
+# _I_ADDR_DUTY_COUNT: DUTY_COUNT, as located by the batch A tests (0x13)
+_I_ADDR_DUTY_COUNT = 0x13
+# _I_DUTY_ON_CLKS: two on-times the modulator alternates between, so every
+#                  measured pulse changes the register
+_I_DUTY_ON_CLKS = (37, 66)
+# _I_DUTY_LEAD_CYCLES: modulator periods between the reference rising edge and
+#                      the pulse whose width is changed, room for the read frame
+#                      to start before that pulse ends
+_I_DUTY_LEAD_CYCLES = 20
+# _I_DUTY_READ_NEW_NS / _I_DUTY_READ_OLD_NS: start of a one-byte DUTY_COUNT read
+#   (CS_n falling) relative to the modulator's falling edge that ends the
+#   changed pulse. Measured on the design: a read starting 16130 ns before that
+#   edge returns the new width, one starting a clock earlier (16150 ns) the old
+#   one. The read's own sampling point sits about 16 us into the frame, so the
+#   boundary is where DUTY_COUNT takes the new value, a fixed number of clocks
+#   after the modulator's pin edge.
+_I_DUTY_READ_NEW_NS = -16_130
+_I_DUTY_READ_OLD_NS = -16_150
+
+
+async def _i_read_at(dut, cs_fall_ns, address, count=1):
+
+    """
+    Purpose: A read whose frame starts (CS_n falls) at cs_fall_ns, a falling
+             clock edge: the SPI driver starts on the first falling edge after
+             it is called. One int, low byte first.
+    """
+    await Timer(cs_fall_ns - 15 - get_sim_time("ns"), "ns")
+    return await read_register(dut, address, count)
+
+
+async def _i_duty_read_around_fall(dut, on_clks, offset_ns):
+
+    """
+    Purpose: Make one modulator pulse on_clks wide, _I_DUTY_LEAD_CYCLES periods
+             after the next rising edge, and read DUTY_COUNT with the frame
+             starting offset_ns from that pulse's falling edge. Returns the value
+             read and the falling edge's time, checked against its prediction.
+    """
+    await RisingEdge(dut.Osc_in)
+    rise = get_sim_time("ns") + _I_DUTY_LEAD_CYCLES * OSC_PERIOD_CLKS * CLK_PERIOD_NS
+    fall = rise + on_clks * CLK_PERIOD_NS
+    task = cocotb.start_soon(_i_read_at(dut, fall + offset_ns, _I_ADDR_DUTY_COUNT))
+    await Timer(rise + CLK_PERIOD_NS // 2 - get_sim_time("ns"), "ns")
+    dut.osc_on_clks.value = on_clks
+    await FallingEdge(dut.Osc_in)
+    assert get_sim_time("ns") == fall, f"modulator fell at {get_sim_time('ns')} ns, predicted {fall} ns"
+    value = await task
+    await ClockCycles(dut.clk, 3 * OSC_PERIOD_CLKS)
+    return value
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def i_duty_count_takes_a_pulse_on_its_own_clock(dut):
+
+    """
+    Purpose: Gap group 1 (duty and period compared with the modulator's own
+             pulses). DUTY_COUNT is measured on the synchronised modulator, so it
+             takes a new pulse width a fixed number of clocks after the pulse's
+             falling edge at the pin. With the modulator alternating between two
+             on-times, a read placed one clock before that moment must still
+             return the previous width and one placed on it the new width, in
+             both directions and on repeated pulses. A measurement taken from the
+             raw, unsynchronised Osc_in pin moves two clocks earlier and returns
+             the new width too soon.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = _I_DUTY_ON_CLKS[0]
+    await ClockCycles(dut.clk, 3 * OSC_PERIOD_CLKS)
+
+    previous = _I_DUTY_ON_CLKS[0]
+    for step in range(4):
+        new = _I_DUTY_ON_CLKS[(step + 1) % 2]
+        early = await _i_duty_read_around_fall(dut, new, _I_DUTY_READ_OLD_NS)
+        assert early == previous - 1, \
+            (f"DUTY_COUNT read {early} one clock before the {new}-clock pulse is taken, "
+             f"wanted the previous pulse's {previous - 1}: the count follows the raw pin")
+        dut.osc_on_clks.value = previous
+        await ClockCycles(dut.clk, 3 * OSC_PERIOD_CLKS)
+        on_time = await _i_duty_read_around_fall(dut, new, _I_DUTY_READ_NEW_NS)
+        assert on_time == new - 1, \
+            f"DUTY_COUNT read {on_time} on the clock the {new}-clock pulse is taken, wanted {new - 1}"
+        previous = new
+
+    await check_sva(dut, failures_before)
+
+
+
+
+# _I_LATCH_READ_SET_NS / _I_LATCH_READ_CLEAR_NS: start of a STATUS read (CS_n
+#   falling) after the SCR's latch_stat pin rises, for a read that must see
+#   STATUS[3] set, and one a clock earlier that must still see it clear.
+#   Measured on the design with the SCR set by the CPLD's own latch_out: the
+#   1 ms read-back debounce plus the read's sampling point about 16 us into the
+#   frame puts the boundary 983850 ns after the pin edge.
+_I_LATCH_READ_SET_NS = 983_850
+_I_LATCH_READ_CLEAR_NS = 983_830
+
+
+async def _i_latch_by_strike(dut, model):
+
+    """
+    Purpose: From a reset, run the strikes out as fast as the thresholds allow -
+             one strike latches (MAX_STRIKES 1) and one faulted soft-start sample
+             trips (TRIP_SS 1) - so the CPLD's latch_out sets the SCR. Returns
+             the time the latch_stat pin rose.
+    """
+    await press_reset_button(dut, model)
+    await configure_fast_timers(dut)
+    await write_live_thresholds(dut, trip_ss=1, max_strikes=1)
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    dut.en_from_switch.value = 1
+    await RisingEdge(dut.latch_out)
+    out_ns = get_sim_time("ns")
+    await RisingEdge(dut.latch_stat)
+    pin_ns = get_sim_time("ns")
+    assert pin_ns - out_ns == CLK_PERIOD_NS, \
+        f"the SCR pin rose {pin_ns - out_ns} ns after latch_out, the harness sets it on the next clock"
+    return pin_ns
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def i_latch_readback_debounces_the_scr_pin_alone(dut):
+
+    """
+    Purpose: Gap group 3 (latch_stat checked to follow the SCR alone). STATUS[3]
+             is the debounced read-back of the SCR pin, so when the CPLD's own
+             strike latch sets the SCR, the bit sets a fixed time after the
+             latch_stat pin rises - the same 1 ms debounce as for any other SCR
+             trip - and not earlier. A read placed one clock before that moment
+             must find the bit clear, one on it set. A read-back that also takes
+             the CPLD's latch_out before debouncing starts its debounce three
+             clocks before the SCR pin is seen, and sets the bit early.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    for offset_ns, wanted in ((_I_LATCH_READ_CLEAR_NS, 0), (_I_LATCH_READ_SET_NS, 1),
+                              (_I_LATCH_READ_CLEAR_NS, 0)):
+        pin_ns = await _i_latch_by_strike(dut, model)
+        status = await _i_read_at(dut, pin_ns + offset_ns, ADDR_STATUS)
+        assert (status >> 3) & 1 == wanted, \
+            (f"STATUS latch bit {(status >> 3) & 1} in a read starting {offset_ns} ns after the SCR pin "
+             f"rose, wanted {wanted}: the read-back must debounce the SCR pin alone")
+        assert int(dut.latch_out.value) == 1 and int(dut.En.value) == 0, "the strike latch let go before the read"
+
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    await press_reset_button(dut, model)
+    await check_sva(dut, failures_before)
+
+
+
+# _I_ON_CLKS: a one-clock modulator pulse, so the clean-run cycle boundary (the
+#             modulator's falling edge) comes on the clock right after the
+#             run-window sample taken at its rising edge
+_I_ON_CLKS = 1
+# _I_RAMP_CYCLES: modulator cycles of the fast soft start, counted in falling
+#                 edges from En rising: one ceiling step per cycle from the floor
+_I_RAMP_CYCLES = (MAX_ON_COUNTS - MIN_ON_COUNTS) * 1
+# _I_RUN_CYCLES_FIRST: cycles into S_RUN before the calibration trip
+_I_RUN_CYCLES_FIRST = 10
+# _I_LEAD_CYCLES: modulator cycles between the moment the host disable is
+#                 scheduled and the trip it has to meet; the disable frame takes
+#                 about 15 cycles to commit
+_I_LEAD_CYCLES = 30
+# _I_ADDR_CLEAN_RUN: CLEAN_RUN, three bytes, low byte first
+_I_ADDR_CLEAN_RUN = 0x58
+# _I_FAULT_OC: the overcurrent bit of the fault record
+_I_FAULT_OC = 0x01
+
+
+async def _i_falls(dut, count):
+
+    """
+    Purpose: Wait for count falling edges of the modulator; the time of the last.
+    """
+    for _ in range(count):
+        await FallingEdge(dut.Osc_in)
+    return get_sim_time("ns")
+
+
+async def _i_falls_after_en(dut, count):
+
+    """
+    Purpose: Wait for En to rise, then for count falling edges of the modulator;
+             the time of the last.
+    """
+    await RisingEdge(dut.En)
+    return await _i_falls(dut, count)
+
+
+async def _i_disable_at(dut, model, cs_fall_ns):
+
+    """
+    Purpose: A keyed host disable whose frame starts (CS_n falls) at cs_fall_ns,
+             a falling clock edge: the SPI driver starts on the first falling
+             edge after it is called.
+    """
+    await Timer(cs_fall_ns - 15 - get_sim_time("ns"), "ns")
+    await host_disable(dut, model)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def i_host_disable_on_the_run_trip_clock(dut):
+
+    """
+    Purpose: Gap groups 4 and 5 (a host disable mid-window; the clean-run cycle
+             edge with a window trip). A host disable commits on the very clock
+             on which a run-window trip completes, on the cycle that would
+             complete the clean run, with one strike outstanding. The disable
+             wins (S_OFF, no hiccup), but the window trip is still a real
+             overcurrent on a running converter: the fault record must hold the
+             overcurrent bit, and the trip must break the clean run, so the
+             strike is kept. A fault arbiter reset by the host disable loses both;
+             a clean run broken by the soft-start trip instead loses the strike.
+             The trip-to-En and disable-to-En delays are measured first on the
+             same converter, so the two are placed on one clock by the pins.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut)
+    await write_live_thresholds(dut, trip_run=1)
+    target = await read_register(dut, _I_ADDR_CLEAN_RUN, 3)
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = _I_ON_CLKS
+    dut.en_from_switch.value = 1
+
+    # 1. a run-window trip alone: modulator rise to En falling
+    await RisingEdge(dut.En)
+    await _i_falls(dut, _I_RAMP_CYCLES + _I_RUN_CYCLES_FIRST)
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    await RisingEdge(dut.Osc_in)
+    rise_ns = get_sim_time("ns")
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    await FallingEdge(dut.En)
+    trip_to_en = get_sim_time("ns") - rise_ns
+    assert 0 < trip_to_en < 20 * CLK_PERIOD_NS, \
+        f"En fell {trip_to_en} ns after the faulted sample, not within 20 clocks of the trip"
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == STATUS_STATE_HICCUP, f"STATUS state {status & 0x3} after the trip, wanted S_HICCUP"
+
+    # 2. a host disable alone, in S_RUN after the retry: CS_n falling to En falling
+    await RisingEdge(dut.En)
+    await _i_falls(dut, _I_RAMP_CYCLES + _I_RUN_CYCLES_FIRST)
+    task = cocotb.start_soon(host_disable(dut, model))
+    await FallingEdge(dut.CS_n)
+    cs_ns = get_sim_time("ns")
+    await FallingEdge(dut.En)
+    disable_to_en = get_sim_time("ns") - cs_ns
+    await task
+    strikes = await read_register(dut, ADDR_STRIKE_LEVEL)
+    assert strikes == 1, f"STRIKE_LEVEL {strikes} after one trip and a host disable, wanted 1"
+    await read_register(dut, ADDR_FAULT_CAUSE, 4)
+    record = await read_register(dut, ADDR_FAULT_CAUSE)
+    assert record == 0, f"fault record {record:#04x} after the clearing read, wanted 0"
+
+    # 3. the two on one clock, on the cycle that completes the clean run
+    # the converter can start before the enable frame has returned, so the
+    # count from En rising is armed first
+    counted = cocotb.start_soon(_i_falls_after_en(dut, _I_RAMP_CYCLES + target - 1 - _I_LEAD_CYCLES))
+    await host_enable(dut, model)
+    t0 = await counted
+    trip_rise = t0 + (_I_LEAD_CYCLES * OSC_PERIOD_CLKS + OSC_PERIOD_CLKS - _I_ON_CLKS) * CLK_PERIOD_NS
+    # the host disable pulls En down on the clock it commits, the trip a clock
+    # after its window count crosses, through the state register: the disable
+    # lands on the trip's clock when its En edge comes one clock earlier
+    en_fall = trip_rise + trip_to_en - CLK_PERIOD_NS
+    task = cocotb.start_soon(_i_disable_at(dut, model, en_fall - disable_to_en))
+    await _i_falls(dut, _I_LEAD_CYCLES)
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    await RisingEdge(dut.Osc_in)
+    assert get_sim_time("ns") == trip_rise, \
+        f"modulator rose at {get_sim_time('ns')} ns, predicted {trip_rise} ns"
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    await FallingEdge(dut.En)
+    assert get_sim_time("ns") == en_fall, \
+        f"En fell at {get_sim_time('ns')} ns, wanted {en_fall} ns: the disable did not commit on the trip's clock"
+    await task
+
+    status = await read_register(dut, ADDR_STATUS)
+    assert status & 0x3 == S_OFF, \
+        f"STATUS state {status & 0x3}: the host disable did not win over the trip on the same clock"
+    strikes = await read_register(dut, ADDR_STRIKE_LEVEL)
+    assert strikes == 1, \
+        f"STRIKE_LEVEL {strikes}, wanted 1: the window trip on the last clean-run cycle must break the clean run"
+    record = await read_register(dut, ADDR_FAULT_CAUSE)
+    assert record & _I_FAULT_OC, \
+        f"fault record {record:#04x} without the overcurrent bit: the window trip on the disable's clock was lost"
+
+    await check_sva(dut, failures_before)
```

Agent's note: Checked in the agent's own scratch copy before this answer: each new test passes on the real RTL and fails on its mutant (421.AIM.261, 140.AIM.105, 288.AIM.356, 315.AIM.268). The read offsets and the trip and disable delays are measured on the real design and pinned as named constants in the tests, so a real timing change in the CPLD's read path will also fail them. The RTL and the mutated lines were read to build the tests.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0

Testbench on the real RTL with the new checkers: survived, 9 SVA covers hit.
