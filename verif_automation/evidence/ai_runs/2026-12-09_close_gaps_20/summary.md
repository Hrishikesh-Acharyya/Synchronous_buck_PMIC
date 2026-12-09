# Gap closure for `pmic_top` - 2026-12-09 - commit 8865123

Scratch run: `2026-12-09_010920_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.433.AIM.51, pmic_top.434.AIM.47, pmic_top.437.AIM.115, pmic_top.437.AIM.160, pmic_top.437.AIM.228 | stimulus_added | fault_log_ignores_sub_window_overcurrent, fault_log_soft_start_overcurrent, fault_log_survives_disturbances |
| 2 | pmic_top.483.AIM.210, pmic_top.485.AIM.165, pmic_top.485.AIM.248, pmic_top.485.AIM.280, pmic_top.485.AIM.364 | stimulus_added | timestamp_free_runs_through_events, timestamp_tick_length_exact |

- group 1: All five faults are visible at the pins as a changed fault-cause register (0x1D), so I added cocotb tests and no SVA. (a) 433: a 10-clock excursion, then 11 of 16 cycles faulted for 2 ms (one below the trip), takes no strike and must leave the log equal to the read taken just before. A log fed the live CP comparator shows the overcurrent cause. (b) 434: TRIP_RUN is raised to 16 so only the soft-start window can trip. A 14-of-16 fault during a host-enabled restart makes a hiccup out of S_SS. The log must then be non-zero and differ from the pre-restart read, and a soft-start cause fed from the run window records nothing. (c) 115, 160, 228: a reference over-temperature episode is read first. For each of a switch press (off then on), writes of 0xFF and 0x01 to 0x1D, a wrong-key write frame, a frame cut off after 5 SCK pulses and a frame stalled 2.5 ms past the dead-master timeout, the same episode is repeated, the disturbance applied, and the log read must equal the reference. Comparing against a reference episode avoids assuming the encoding or whether a read clears the record. The existing survive test wrote 0x00 (which W1C ignores) and sent a frame with no SCK edges, which is why those mutants survived.

- group 2: 165, 248, 280, 364: with about 30 ms on the clock, a TIME read is taken, an event happens, and a second TIME read must lie on the straight line from the first (within 2 ticks of elapsed simulation time at 1 tick per ms). The events are a read of 0x1D and FTIME with and without a record, a hiccup cool-down, a fresh switch press, and the strike latch set (read at once and 5 ms later). A restart on any of them, or a hold in reset while latched, drops the value far below the line. 210: the position of a tick boundary relative to a read's start time is found by bisection (12 reads, one per tick, resolution about 244 ns), then measured again 270 ticks later. It must not move by more than 1.5 us. A tick one clock short drifts 20 ns per tick, so 5.4 us over the span. The tick length is assumed to be exactly 1 ms (50,000 clocks) and the test asserts it.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -1828,2 +1828,350 @@
 
     await check_sva(dut, failures_before)
+
+
+# Groups 1 and 2 of the pmic_top gap decisions (fault-log contents, free-running
+# timestamp) follow.
+
+# TICK_NS: one timestamp tick, a millisecond
+TICK_NS = 1_000_000
+# TICK_PHASE_STEPS: probes of the bisection that locates a tick boundary (resolution TICK_NS / 2**12)
+TICK_PHASE_STEPS = 12
+# TICK_DRIFT_SPAN: ticks between the two boundary measurements of the rate test
+TICK_DRIFT_SPAN = 270
+# TICK_PHASE_TOL_NS: how far the boundary may move between them; a tick one clock short drifts 5.4 us
+TICK_PHASE_TOL_NS = 1_500
+# TIME_FREE_RUN_TOL: timestamp ticks of slack on a read against the elapsed time
+TIME_FREE_RUN_TOL = 2
+# CS_STALL_MS: a CS_n-low stall longer than the 2 ms dead-master timeout
+CS_STALL_MS = 2.5
+# PARTIAL_SCK_PULSES: SCK pulses of a frame that is cut off before a byte is complete
+PARTIAL_SCK_PULSES = 5
+# SCK_HALF_CLKS: clocks of each half period of a hand-driven SCK
+SCK_HALF_CLKS = 6
+
+
+async def otp_episode(dut, model):
+
+    """
+    Purpose: One over-temperature stop and recovery, settled, with the model
+             told: the fault log has a record to hold.
+    """
+    await set_knob(dut, model, "OTP_trig", 1)
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await set_knob(dut, model, "OTP_trig", 0)
+    await settle(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+
+
+async def partial_frame(dut):
+
+    """
+    Purpose: A frame cut off after a few SCK pulses: CS_n low, SCK pulsed
+             PARTIAL_SCK_PULSES times with MOSI low, then CS_n high before any
+             byte is complete.
+    """
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 0
+    for _ in range(PARTIAL_SCK_PULSES):
+        await ClockCycles(dut.clk, SCK_HALF_CLKS)
+        await FallingEdge(dut.clk)
+        dut.SCK.value = 1
+        await ClockCycles(dut.clk, SCK_HALF_CLKS)
+        await FallingEdge(dut.clk)
+        dut.SCK.value = 0
+    await ClockCycles(dut.clk, SCK_HALF_CLKS)
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, 20)
+
+
+async def stalled_frame(dut):
+
+    """
+    Purpose: A master that selects the slave and goes silent past the dead-master
+             timeout, then lets go: the slave times the frame out.
+    """
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 0
+    await Timer(int(CS_STALL_MS * 1_000_000), units="ns")
+    await FallingEdge(dut.clk)
+    dut.CS_n.value = 1
+    await ClockCycles(dut.clk, 20)
+
+
+async def wrong_key_write(dut):
+
+    """
+    Purpose: A threshold write whose key is wrong, carrying the reset values,
+             so it changes nothing even if it were accepted: a frame that ends
+             without being validated.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+
+    wrong_key = WRITE_KEY ^ 0xFF
+    await spi_write(dut, ADDR_WRITE_KEY,
+                    [wrong_key, TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS])
+    await ClockCycles(dut.clk, 20)
+
+
+async def write_to_fault_log(dut):
+
+    """
+    Purpose: Writes aimed at the fault-cause register, which is read-only: all
+             ones and a single one, the values a write-1-to-clear register takes.
+    """
+    from spi_driver import spi_write
+
+    await spi_write(dut, fault_log_address(), [0xFF])
+    await spi_write(dut, fault_log_address(), [0x01])
+
+
+async def switch_press(dut, model):
+
+    """
+    Purpose: The enable switch off past its debounce and on again past it, the
+             converter back in S_RUN: a fresh press.
+    """
+    await set_knob(dut, model, "en_from_switch", 0)
+    await wait_ms(dut, model, SETTLE_START_MS)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def fault_log_ignores_sub_window_overcurrent(dut):
+
+    """
+    Purpose: AI-written, gap group 1 (single CP excursion). The fault log records
+             an overcurrent only when fault_arbiter's run window trips, not
+             whenever the valley comparator is seen high. A 10-clock excursion
+             and then 11 faulted cycles of every 16 for 2 ms - one short of
+             the 12-of-16 trip, no strike taken - must leave the log as it was
+             read just before. A log fed the live comparator shows the
+             overcurrent cause.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    base = await read_fault_log(dut)
+
+    await pulse_knob(dut, "overcurrent", 10)
+    await wait_ms(dut, model, 0.5)
+    dut.oc_per16.value = TRIP_RUN_DEFAULT - 1
+    await wait_ms(dut, model, 2)
+    dut.oc_per16.value = 0
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 0
+
+    after = await read_fault_log(dut)
+    assert after == base, \
+        f"fault log {after:#04x} after overcurrent excursions that never tripped the window, was {base:#04x}"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def fault_log_soft_start_overcurrent(dut):
+
+    """
+    Purpose: AI-written, gap group 1 (hiccup out of S_SS). An overcurrent that
+             trips the soft-start window, with TRIP_RUN raised to 16 so the run
+             window cannot, sends the converter to a hiccup and must be
+             logged: the fault log read afterwards is not zero and not what it
+             was read as just before the restart. A log whose soft-start cause
+             is fed from the run window never records it.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await write_live_thresholds(dut, trip_run=WINDOW_RUN)
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.1)
+    base = await read_fault_log(dut)
+
+    dut.oc_per16.value = TRIP_SS_DEFAULT // 2
+    await host_enable(dut, model)
+    model.overcurrent_trip()
+    await ClockCycles(dut.clk, ms_clocks(0.12))           # 54 of the ~71 ramp cycles
+    dut.oc_per16.value = 0
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+
+    log_ss = await read_fault_log(dut)
+    assert log_ss != 0, "fault log empty after a soft-start overcurrent hiccup"
+    assert log_ss != base, f"fault log {log_ss:#04x} unchanged by a soft-start overcurrent hiccup"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def fault_log_survives_disturbances(dut):
+
+    """
+    Purpose: AI-written, gap group 1 (the record must not clear). One reference
+             over-temperature episode is read to learn what its record looks
+             like. Then, for each of: a fresh switch press, a write to the
+             fault-cause register, a write with the wrong key, a frame cut off
+             after a few SCK pulses, and a frame stalled past the dead-master
+             timeout, the same episode is made again, the disturbance follows,
+             and the register read back must equal the reference. A record
+             that a switch press, a write to 0x1D or any transaction that
+             ended unvalidated also wipes reads back empty or changed.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    base = await read_fault_log(dut)
+
+    await otp_episode(dut, model)
+    reference = await read_fault_log(dut)
+    assert reference != base, f"fault log {reference:#04x} unchanged by an over-temperature stop"
+
+    disturbances = [
+        ("switch press",          lambda: switch_press(dut, model)),
+        ("write to the fault log", lambda: write_to_fault_log(dut)),
+        ("wrong-key write",       lambda: wrong_key_write(dut)),
+        ("partial frame",         lambda: partial_frame(dut)),
+        ("stalled frame",         lambda: stalled_frame(dut)),
+    ]
+    for name, disturb in disturbances:
+        dut._log.info(f"disturbance: {name}")
+        await otp_episode(dut, model)
+        await disturb()
+        held = await read_fault_log(dut)
+        assert held == reference, f"fault log {held:#04x} after a {name}, the record was {reference:#04x}"
+
+    await check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+async def expect_free_running(dut, previous, why):
+
+    """
+    Purpose: Read the timestamp and require that it has advanced by exactly the
+             simulation time since the previous read (one tick a millisecond),
+             whatever happened in between. Returns the read, for the next
+             comparison.
+    """
+    current  = await read_timestamp(dut, False)
+    expected = previous[1] + (current[0] - previous[0]) / TICK_NS
+    assert abs(current[1] - expected) <= TIME_FREE_RUN_TOL, \
+        f"{why}: timestamp {current[1]}, free-running it would be {expected:.1f} (was {previous[1]})"
+    return current
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def timestamp_free_runs_through_events(dut):
+
+    """
+    Purpose: AI-written, gap group 2 (free-running timestamp). The timestamp
+             counts from reset and is never restarted. With about 30 ms on the
+             clock, each of these is followed by a TIME read that must lie on
+             the straight line from the read before: the host reading the
+             fault log and the fault-time bytes, with and without a record; a
+             hiccup cool-down; a fresh switch press; the strikes latching. A
+             timestamp restarted by any of them, or held in reset while the
+             latch is set, falls far below the line.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+    await wait_ms(dut, model, 10)
+    stamp = await read_timestamp(dut, False)
+    assert stamp[1] >= 20, f"timestamp {stamp[1]} ticks after more than 30 ms of run"
+
+    await read_fault_log(dut)
+    await read_register(dut, ADDR_FTIME, 3)
+    stamp = await expect_free_running(dut, stamp, "after reading the fault log with no record")
+
+    await otp_episode(dut, model)
+    await read_fault_log(dut)
+    await read_register(dut, ADDR_FTIME, 3)
+    stamp = await expect_free_running(dut, stamp, "after reading a fault record")
+
+    await trip_once(dut, model)
+    await wait_ms(dut, model, SETTLE_HICCUP_MS)
+    await check(dut, model)
+    stamp = await expect_free_running(dut, stamp, "after a hiccup cool-down")
+
+    await switch_press(dut, model)
+    stamp = await expect_free_running(dut, stamp, "after a fresh switch press")
+
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    await wait_ms(dut, model, SETTLE_LATCH_MS)
+    await set_knob(dut, model, "overcurrent", 0)
+    await check(dut, model)
+    assert model.latch_out == 1
+    stamp = await expect_free_running(dut, stamp, "with the strike latch set")
+    await wait_ms(dut, model, 5)
+    stamp = await expect_free_running(dut, stamp, "5 ms into the latched state")
+
+    await check_sva(dut, failures_before)
+
+
+async def read_time_at(dut, target_ns):
+
+    """
+    Purpose: Wait until the simulation time target_ns and start a TIME read there.
+    """
+    now = int(get_sim_time("ns"))
+    assert target_ns >= now, f"timestamp probe due at {target_ns} ns, simulation already at {now} ns"
+    if target_ns > now:
+        await Timer(target_ns - now, units="ns")
+    return await read_register(dut, ADDR_TIME, 3)
+
+
+async def measure_tick_phase(dut, origin_ns):
+
+    """
+    Purpose: Where, within a tick, a TIME read started at that offset sees the
+             next tick: a bisection over TICK_PHASE_STEPS reads, one in each
+             successive tick, at origin_ns + k ticks + a trial offset. The read
+             at the origin itself fixes the count the later reads are
+             compared with. Returns the offset in ns (resolution a few hundred
+             ns); it moves only if the tick is not exactly the tick length.
+    """
+    base = await read_time_at(dut, origin_ns)
+    lo, hi = 0, TICK_NS
+    for k in range(1, TICK_PHASE_STEPS + 1):
+        mid   = (lo + hi) // 2
+        value = await read_time_at(dut, origin_ns + k * TICK_NS + mid)
+        advanced = value - base - k
+        assert advanced in (0, 1), \
+            f"timestamp {value} at probe {k}, {base} at the origin: not one tick per millisecond"
+        if advanced:
+            hi = mid
+        else:
+            lo = mid
+    return hi
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def timestamp_tick_length_exact(dut):
+
+    """
+    Purpose: AI-written, gap group 2 (the timestamp rate). The tick is exactly
+             one millisecond of clocks. The position of a tick boundary,
+             relative to a read's start time, is found by bisection twice, 270
+             ticks apart; it must not have moved by more than 1.5 us. A
+             prescaler one clock short of the right count makes each tick one
+             clock (20 ns) short, so the boundary slips 5.4 us over the span,
+             far more than the bisection's resolution and the read's
+             clock alignment.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    origin = int(get_sim_time("ns")) + TICK_NS
+    phase_first = await measure_tick_phase(dut, origin)
+    phase_later = await measure_tick_phase(dut, origin + TICK_DRIFT_SPAN * TICK_NS)
+    dut._log.info(f"tick boundary at offset {phase_first} ns, then {phase_later} ns")
+    assert abs(phase_later - phase_first) <= TICK_PHASE_TOL_NS, \
+        f"tick boundary moved {phase_later - phase_first} ns in {TICK_DRIFT_SPAN} ticks: the tick is not exactly 1 ms"
+
+    await check_sva(dut, failures_before)
```

Agent's note: I did not run anything, so none of the new tests has been simulated.

I added five tests and four helpers. The tests are fault_log_ignores_sub_window_overcurrent, fault_log_soft_start_overcurrent, fault_log_survives_disturbances, timestamp_free_runs_through_events and timestamp_tick_length_exact. They are appended to out/tb_additions/test_pmic_top.py below the existing AI-written header, with only a comment line added after the last test. No existing line was changed. No SVA edit: the checker only sees pmic_top's own ports and cannot see the fault log or the timestamp, and a checker that only restated the testbench's stimulus would not count as closing a gap. The new tests use only the suite's helpers and port-level stimulus, and each ends with check_sva.

Assumptions that could make a new test fail on the real design:
- One timestamp tick is exactly 1 ms (50,000 clocks). Both timestamp tests rely on it, and timestamp_tick_length_exact asserts it. If the real tick is another length, both fail on the unmodified RTL and need TICK_NS corrected.
- The fault-log tests never assume the encoding or whether a read clears the record. They compare reads against each other (a reference episode, or the baseline read just before).
- A SPI frame is driven by hand with SCK idle low (mode 0), which matches start()'s idle levels. If the slave is in another mode, the cut-off frame is still a partial frame.
- If a read of 0x1D is what clears the record, the existing fault_log_survives_switch_off_and_writes test may already be inconsistent with the design. I did not touch it.

Cost: timestamp_tick_length_exact simulates about 300 ms, and the disturbance test includes two 22 ms switch phases.

Group 2 mutant 210 (prescaler handed PRESCALE_VAL minus one) is a 1-clock-per-tick error. It is only detectable through boundary drift, as above, not by a plain read-versus-elapsed comparison. If the tick turns out to be much shorter than 1 ms, that gap needs a different measurement.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 13 turns, 458226 in / 30072 out, $0.718

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
