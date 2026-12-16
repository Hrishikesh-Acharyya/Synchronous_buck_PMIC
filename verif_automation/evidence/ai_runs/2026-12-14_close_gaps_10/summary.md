# Gap closure for `pmic_top` - 2026-12-14 - commit 621fbdd

Scratch run: `2026-12-14_142327_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.369.AIM.225, pmic_top.378.AIM.327 | stimulus_added | c_burst_time_bytes_from_first_byte_snapshot |
| 2 | pmic_top.385.AIM.139, pmic_top.389.AIM.104, pmic_top.389.AIM.198, pmic_top.389.AIM.27, pmic_top.390.AIM.22, pmic_top.390.AIM.227, pmic_top.391.AIM.367, pmic_top.391.AIM.63 | stimulus_added | c_fault_flags_otp_uvlo_debounced, c_fault_flags_cp_is_live_comparator, c_status_pgood_same_clock_as_state |

- group 1: The timestamp ticks at a fixed clock of each 1 ms and the SPI frames are clock-exact, so reads started at a fixed offset into successive ticks have a known tick count; bisection over the offset finds lo and hi = lo + 1, where a TIME read's first data byte falls just before and on a tick. (a) Reads carrying the whole TIME bank that start at 0x18, 0x17, 0x15 and 0x12 (TIME's low byte the 1st, 2nd, 4th or 7th byte out) must give the same count as a TIME read at lo and at hi: a snapshot taken a clock after the first byte is loaded (369.AIM.225) gives the new count at lo. (b) The same reads started so the tick lands 50 clocks after their first data byte, before any later byte is shifted out, must give the old count while a TIME read right after gives the new one: a TIME byte taken from a snapshot released, retaken or advanced after the first byte (378.AIM.327, transfer counted a byte early) gives the new count.

- group 2: FAULT_FLAGS (0x11: [0] UVLO, [1] OTP, [2] CP) read inside the 1 ms assert debounce (bit clear) and inside the 200 us release debounce (bit still set) kills the undebounced OTP and UVLO bits (390.AIM.22, 391.AIM.63); OTP and UVLO live together must read both bits (391.AIM.367); OTP released with UVLO live must read UVLO alone (sticky OTP cause, 390.AIM.227). With the modulator held high (on-time 255) and the overcurrent knob set, the valley comparator is high continuously while the modulator PWM is high and fault_arbiter never samples, so FAULT_FLAGS must read exactly CP: masked while PWM is high (389.AIM.198) or reporting the window trip (389.AIM.27) reads clear. Then an OTP stop is placed by bisection on the read's first data byte: the first read that shows debounced OTP (En already low) must still show CP from its synchroniser; a CP bit masked by En (389.AIM.104) reads clear. STATUS: bisection places a read on the OTP stop's S_RUN exit; with PGOOD qualified, the read on the exit must show S_OFF with power-good clear and the read a clock earlier S_RUN with it set; the registered pgood_LED copy (385.AIM.139) lags a clock and reads S_OFF with power-good set.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,412 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# Batch C: groups 1 and 2 of the pmic_top gap decisions (STATUS / FAULT_FLAGS
+# against their sources; the multi-byte read snapshot) follow.
+#
+# Group 1, in the designer's words: "multi-byte read snapshot untested: no burst
+#          read checks that every byte, at addresses outside the TIME bank too,
+#          comes from the snapshot taken at the first data byte, with the source
+#          changing during the read"
+# Group 2, in the designer's words: "STATUS and FAULT_FLAGS bits are not
+#          compared with their sources over SPI: no read during a debounce
+#          window, in S_HICCUP, after a host disable, with the switch on but En
+#          low, with CP high while stopped, or with OTP and UVLO together"
+#
+# The tests drive the testbench top's ports only and use the suite's helpers
+# and the model. Several need a read whose first data byte lands on a known
+# clock. An over-temperature stop lands a fixed number of clocks after OTP_trig
+# rises (the debounce), and the timestamp ticks at a fixed clock of each
+# millisecond, while the SPI driver's frames are clock-exact; bisection over
+# the read's start finds the two adjacent offsets at which its first data byte
+# falls just before and just on the change.
+# ------------------------------------------------------------------------------
+
+# _C_ADDR_FAULT_FLAGS: reg_file FAULT_FLAGS, the byte after STATUS
+_C_ADDR_FAULT_FLAGS = ADDR_STATUS + 1
+# _C_FF_UVLO, _C_FF_OTP, _C_FF_CP: FAULT_FLAGS bits - debounced UVLO, debounced
+#                                  OTP, synchronised valley comparator (live)
+_C_FF_UVLO, _C_FF_OTP, _C_FF_CP = 0x01, 0x02, 0x04
+# _C_ST_PGOOD: STATUS power-good bit
+_C_ST_PGOOD = 0x04
+# _C_OSC_STUCK_HIGH: a modulator on-time longer than the period: Osc_in held high
+_C_OSC_STUCK_HIGH = 255
+# _C_HALF_DEBOUNCE_MS: half the 1 ms fault-assert debounce - a read here is
+#                      inside the window
+_C_HALF_DEBOUNCE_MS = 0.5 * FAULT_ASSERT_MS
+# _C_AFTER_SNAPSHOT_CLKS: how far after a read's first data byte the burst test
+#                         lets the timestamp tick - well before the next byte
+_C_AFTER_SNAPSHOT_CLKS = 50
+# _C_ADDR_TIME: low byte of the 3-byte timestamp bank (0x18-0x1A)
+_C_ADDR_TIME = 0x18
+# _C_TICK_CLKS: one timestamp tick, 1 ms of clocks
+_C_TICK_CLKS = 50_000
+# _C_TIME_BURSTS: (start address, byte count, index of TIME's low byte) of reads
+#                 that carry the whole TIME bank - one starting in it, the rest
+#                 starting outside it, so TIME's low byte is the first, second,
+#                 fourth or seventh byte shifted out
+_C_TIME_BURSTS = [(_C_ADDR_TIME, 3, 0), (_C_ADDR_TIME - 1, 4, 1), (_C_ADDR_TIME - 3, 6, 3),
+                  (ADDR_STRIKE_LEVEL, _C_ADDR_TIME - ADDR_STRIKE_LEVEL + 3, _C_ADDR_TIME - ADDR_STRIKE_LEVEL)]
+# _C_STOP_GAP_MS: wait after a probe read for the stop to have happened
+_C_STOP_GAP_MS = 0.05
+
+
+async def _c_read_bytes(dut, address, count):
+
+    """
+    Purpose: One SPI read of count bytes from address, as a list of bytes.
+    """
+    from spi_driver import spi_read
+    return list(await spi_read(dut, address, count))
+
+
+async def _c_otp_stop_delay(dut, model):
+
+    """
+    Purpose: Calibration. Raise OTP_trig on a falling edge and time, in clocks,
+             how long the debounced over-temperature takes to drop En; also time
+             one single-byte read. Then let the fault go and wait until the
+             converter is switching again. Returns (stop_clks, read_clks).
+    """
+    assert int(dut.En.value) == 1, "calibration needs En high"
+    await set_knob(dut, model, "OTP_trig", 1)
+    raised_ns = get_sim_time("ns")
+    fell_ms = await edge_within(dut, "En", rising=False, timeout_ms=SETTLE_FAULT_MS)
+    assert fell_ms is not None, "En did not fall after OTP_trig rose"
+    stop_clks = round((fell_ms * 1_000_000 - raised_ns) / CLK_PERIOD_NS)
+    started_ns = get_sim_time("ns")
+    await _c_read_bytes(dut, _C_ADDR_FAULT_FLAGS, 1)
+    read_clks = round((get_sim_time("ns") - started_ns) / CLK_PERIOD_NS)
+    await set_knob(dut, model, "OTP_trig", 0)
+    await settle(dut, model, SETTLE_FAULT_MS)
+    dut._log.info(f"OTP_trig to En low: {stop_clks} clocks; one-byte read: {read_clks} clocks")
+    return stop_clks, read_clks
+
+
+async def _c_otp_stop_read(dut, model, wait_clks, address, count):
+
+    """
+    Purpose: One probe: OTP_trig rises on a falling edge, wait_clks clocks later
+             a read of count bytes from address starts, then the stop is let
+             happen, the fault is released and the converter is let switch
+             again. Returns the bytes read.
+    """
+    assert int(dut.En.value) == 1, "a probe must start with the converter switching"
+    await set_knob(dut, model, "OTP_trig", 1)
+    await ClockCycles(dut.clk, wait_clks)
+    data = await _c_read_bytes(dut, address, count)
+    await wait_ms(dut, model, _C_STOP_GAP_MS)
+    assert int(dut.En.value) == 0, f"En still high after the probe at {wait_clks} clocks"
+    await set_knob(dut, model, "OTP_trig", 0)
+    await settle(dut, model, SETTLE_FAULT_MS)
+    return data
+
+
+async def _c_otp_boundary(dut, model, address, flipped, before_probe=None):
+
+    """
+    Purpose: Bisect the offset between OTP_trig rising and a single-byte read of
+             address starting, until two adjacent offsets are found: lo, whose
+             byte flipped(byte) says was taken before the stop, and hi = lo + 1,
+             taken at it. before_probe, if given, is awaited before each probe.
+             Returns (lo, hi, stop_clks, probes) with probes mapping each offset
+             tried to its byte.
+    """
+    stop_clks, read_clks = await _c_otp_stop_delay(dut, model)
+    lo, hi = stop_clks - read_clks, stop_clks + 10
+    probes = {}
+
+    async def probe(offset):
+        if before_probe is not None:
+            await before_probe()
+        probes[offset] = (await _c_otp_stop_read(dut, model, offset, address, 1))[0]
+        return flipped(probes[offset])
+
+    assert not await probe(lo), f"read started {read_clks} clocks before the stop already sees it: {probes[lo]:#04x}"
+    assert await probe(hi), f"read started after the stop does not see it: {probes[hi]:#04x}"
+    while hi - lo > 1:
+        mid = (lo + hi) // 2
+        if await probe(mid):
+            hi = mid
+        else:
+            lo = mid
+    dut._log.info(f"0x{address:02X}: before the stop at offset {lo} ({probes[lo]:#04x}), "
+                  f"at it from {hi} ({probes[hi]:#04x})")
+    return lo, hi, stop_clks, probes
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def c_fault_flags_otp_uvlo_debounced(dut):
+
+    """
+    Purpose: Gap group 2 (FAULT_FLAGS OTP and UVLO against their sources).
+             The two bits are the debounced flags the supervisor acts on,
+             live, and independent of each other:
+             - read 0.5 ms after OTP_trig rises, inside the 1 ms debounce: OTP
+               clear (an undebounced bit is already set); after it: set;
+             - then UVLO_trig too: 0.5 ms in, UVLO clear and OTP set; after
+               it, both set (a UVLO bit hidden under OTP reads clear);
+             - OTP_trig released: read at once, inside the 200 us release
+               debounce, OTP still set (an undebounced bit has cleared); after
+               it, OTP clear while UVLO stays set (a bit that ORs in the
+               recorded OTP cause stays set);
+             - UVLO_trig released: the same, UVLO still set at once, clear
+               after;
+             - a 0.8 ms OTP pulse: read during it, OTP clear.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == 0, f"FAULT_FLAGS {flags:#04x} with no fault"
+
+    await set_knob(dut, model, "OTP_trig", 1)
+    await wait_ms(dut, model, _C_HALF_DEBOUNCE_MS)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert int(dut.En.value) == 1, "En fell inside the OTP debounce"
+    assert flags & _C_FF_OTP == 0, f"FAULT_FLAGS {flags:#04x}: OTP set 0.5 ms into its 1 ms debounce"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP, f"FAULT_FLAGS {flags:#04x} with OTP alone debounced"
+
+    await set_knob(dut, model, "UVLO_trig", 1)
+    await wait_ms(dut, model, _C_HALF_DEBOUNCE_MS)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP, \
+        f"FAULT_FLAGS {flags:#04x} 0.5 ms into the UVLO debounce, OTP live: wanted OTP only"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP | _C_FF_UVLO, \
+        f"FAULT_FLAGS {flags:#04x} with OTP and UVLO both debounced: wanted both bits"
+    await check(dut, model)
+
+    await set_knob(dut, model, "OTP_trig", 0)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP | _C_FF_UVLO, \
+        f"FAULT_FLAGS {flags:#04x} at once after OTP_trig fell, inside the release debounce: wanted both bits"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_UVLO, \
+        f"FAULT_FLAGS {flags:#04x} after OTP released, UVLO live: wanted UVLO only"
+    await check(dut, model)
+
+    await set_knob(dut, model, "UVLO_trig", 0)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_UVLO, \
+        f"FAULT_FLAGS {flags:#04x} at once after UVLO_trig fell, inside the release debounce: wanted UVLO"
+    await settle(dut, model, SETTLE_FAULT_MS)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & (_C_FF_OTP | _C_FF_UVLO) == 0, f"FAULT_FLAGS {flags:#04x} after both faults released"
+    await check(dut, model)
+
+    await FallingEdge(dut.clk)
+    dut.OTP_trig.value = 1
+    await wait_ms(dut, model, _C_HALF_DEBOUNCE_MS)
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    await ClockCycles(dut.clk, ms_clocks(0.8 * FAULT_ASSERT_MS - _C_HALF_DEBOUNCE_MS))
+    await FallingEdge(dut.clk)
+    dut.OTP_trig.value = 0
+    assert flags & _C_FF_OTP == 0, f"FAULT_FLAGS {flags:#04x}: OTP set during a 0.8 ms pulse"
+    await wait_ms(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def c_fault_flags_cp_is_live_comparator(dut):
+
+    """
+    Purpose: Gap group 2 (FAULT_FLAGS CP: the live synchronised comparator, with
+             CP high while the modulator is high and while En is low). The
+             modulator is held high (on-time beyond the period): after the one
+             capped pulse the gate stays low, so with the overcurrent knob set
+             the valley comparator is high continuously while the modulator PWM
+             is high, and fault_arbiter, which samples at the modulator's rising
+             edges, never trips. FAULT_FLAGS must show CP - a bit masked while
+             the modulator is high, or one that reports the window trip, reads
+             clear. Then an over-temperature stop drops En while CP is high;
+             the comparator, gated by En on the board, falls with it, but its
+             synchroniser still holds it for a clock or more. Bisection places a
+             FAULT_FLAGS read so its snapshot falls on the stop: the first read
+             that shows the debounced OTP must still show CP. A CP bit masked by
+             the gate-driver enable reads clear there.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert flags & _C_FF_CP == 0, f"FAULT_FLAGS {flags:#04x}: CP set with no overcurrent"
+
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = _C_OSC_STUCK_HIGH
+    await ClockCycles(dut.clk, 4 * MAX_ON_COUNTS)
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    await ClockCycles(dut.clk, 20)
+    assert int(dut.Osc_in.value) == 1 and int(dut.PWM_out.value) == 0, "modulator not held high"
+    assert int(dut.En.value) == 1 and int(dut.CP_trig.value) == 1, "valley comparator not high while enabled"
+    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
+    assert int(dut.En.value) == 1, "the converter stopped with the modulator held high"
+    assert flags == _C_FF_CP, \
+        f"FAULT_FLAGS {flags:#04x} with CP high and the modulator high: wanted CP alone"
+
+    async def cp_high():
+        assert int(dut.CP_trig.value) == 1, "valley comparator not high before a probe"
+
+    lo, hi, _, probes = await _c_otp_boundary(
+        dut, model, _C_ADDR_FAULT_FLAGS, lambda byte: bool(byte & _C_FF_OTP), before_probe=cp_high)
+    assert probes[lo] & _C_FF_CP, f"FAULT_FLAGS {probes[lo]:#04x} just before the stop: CP clear while enabled"
+    assert probes[hi] & _C_FF_CP, \
+        f"FAULT_FLAGS {probes[hi]:#04x} on the clock the stop drops En: CP clear, the synchronised comparator is still high"
+
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    await ClockCycles(dut.clk, 10)
+    await FallingEdge(dut.clk)
+    dut.osc_on_clks.value = OSC_ON_NOMINAL
+    model.ramp_restarted()
+    await settle(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def c_status_pgood_same_clock_as_state(dut):
+
+    """
+    Purpose: Gap group 2 (STATUS power-good bit against PGOOD itself). PGOOD
+             falls on the clock the supervisor leaves S_RUN, so every STATUS
+             snapshot that shows a state other than S_RUN shows the power-good
+             bit clear. Bisection places a STATUS read so its snapshot falls on
+             an over-temperature stop; then, with PGOOD qualified, the read on
+             the stop must show S_OFF with power-good clear, and the read a
+             clock earlier S_RUN with it set. A bit fed the registered LED copy
+             lags a clock and reads S_OFF with power-good still set.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    async def running():
+        state = (await read_register(dut, ADDR_STATUS)) & 0x3
+        assert state == S_RUN, f"STATUS state {state} before a probe, wanted S_RUN"
+
+    lo, hi, _, probes = await _c_otp_boundary(
+        dut, model, ADDR_STATUS, lambda byte: (byte & 0x3) != S_RUN, before_probe=running)
+    for offset, status in probes.items():
+        assert not (status & _C_ST_PGOOD and status & 0x3 != S_RUN), \
+            f"STATUS {status:#04x} at offset {offset}: power-good set outside S_RUN"
+
+    for offset, on_stop in [(hi, True), (lo, False)]:
+        await wait_ms(dut, model, SETTLE_PGOOD_MS)
+        assert int(dut.PGOOD.value) == 1, "PGOOD not qualified before the probe"
+        status = (await _c_otp_stop_read(dut, model, offset, ADDR_STATUS, 1))[0]
+        if on_stop:
+            assert status & 0x3 != S_RUN, f"STATUS {status:#04x}: the read on the stop no longer sees it"
+            assert status & _C_ST_PGOOD == 0, \
+                f"STATUS {status:#04x} on the clock the converter left S_RUN: power-good still set"
+        else:
+            assert status & 0x3 == S_RUN and status & _C_ST_PGOOD, \
+                f"STATUS {status:#04x} a clock before the stop: wanted S_RUN with power-good"
+
+    await settle(dut, model, SETTLE_FAULT_MS)
+    await check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+
+
+async def _c_read_at(dut, target_ns, address, count):
+
+    """
+    Purpose: Wait until the simulation time target_ns and start a read of count
+             bytes from address there; the bytes.
+    """
+    now = int(get_sim_time("ns"))
+    assert target_ns > now, f"read due at {target_ns} ns, simulation already at {now} ns"
+    await Timer(target_ns - now, units="ns")
+    return await _c_read_bytes(dut, address, count)
+
+
+def _c_time_in(data, index):
+
+    """
+    Purpose: The 24-bit timestamp held by data[index:index + 3], low byte first.
+    """
+    return data[index] | (data[index + 1] << 8) | (data[index + 2] << 16)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def c_burst_time_bytes_from_first_byte_snapshot(dut):
+
+    """
+    Purpose: Gap group 1 (multi-byte read snapshot, reads that start outside
+             the TIME bank, a source changing during the read). The timestamp
+             ticks once a millisecond, at a fixed clock of each 1 ms. Reads
+             are started at a fixed offset into successive ticks, so the tick
+             count since the first read is known; bisection over the offset
+             finds the two adjacent clocks lo and hi = lo + 1 at which a TIME
+             read's first data byte falls just before and just on a tick.
+             Then:
+             (a) reads carrying the whole TIME bank, starting at 0x18, 0x17,
+                 0x15 and 0x12, are started at lo and at hi: each must give the
+                 count a TIME read gives there (old at lo, new at hi) - every
+                 one is frozen at its own first data byte, whatever the start
+                 address. A snapshot taken a clock after the first byte is
+                 loaded gives the new count at lo already.
+             (b) the same reads are started so the tick lands 50 clocks after
+                 their first data byte, before any later byte is shifted out:
+                 each must give the old count, and a TIME read right after
+                 gives the new one. A TIME byte taken live, or from a snapshot
+                 released or retaken after the first byte, gives the new count.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    tick_ns = _C_TICK_CLKS * CLK_PERIOD_NS
+
+    await RisingEdge(dut.clk)
+    origin = int(get_sim_time("ns")) + tick_ns
+    base = _c_time_in(await _c_read_at(dut, origin, _C_ADDR_TIME, 3), 0)
+    ticks = 0
+
+    async def advance_at(offset, address=_C_ADDR_TIME, count=3, index=0):
+        nonlocal ticks
+        ticks += 1
+        data = await _c_read_at(dut, origin + ticks * tick_ns + offset * CLK_PERIOD_NS, address, count)
+        return (_c_time_in(data, index) - base - ticks) & 0xFFFFFF
+
+    lo, hi = 0, _C_TICK_CLKS - 1
+    assert await advance_at(lo) == 0, "TIME read at the origin's phase a whole tick later is not one tick on"
+    assert await advance_at(hi) == 1, "no tick boundary inside one millisecond of reads"
+    while hi - lo > 1:
+        mid = (lo + hi) // 2
+        step = await advance_at(mid)
+        assert step in (0, 1), f"TIME {step} ticks off the count at offset {mid}: not one tick a millisecond"
+        if step:
+            hi = mid
+        else:
+            lo = mid
+    dut._log.info(f"a TIME read started {lo} clocks into a tick sees the old count, from {hi} the new")
+
+    for offset, wanted in [(lo, 0), (hi, 1)]:
+        for address, count, index in _C_TIME_BURSTS:
+            step = await advance_at(offset, address, count, index)
+            assert step == wanted, \
+                (f"read of {count} bytes from 0x{address:02X} started {offset} clocks into a tick: TIME "
+                 f"{step} ticks on, a TIME read started there gives {wanted}")
+
+    for address, count, index in _C_TIME_BURSTS:
+        step = await advance_at(hi - _C_AFTER_SNAPSHOT_CLKS, address, count, index)
+        after = (await read_register(dut, _C_ADDR_TIME, 3) - base - ticks) & 0xFFFFFF
+        assert after == 1, f"TIME {after} ticks on right after the read: the tick did not land inside it"
+        assert step == 0, \
+            (f"read of {count} bytes from 0x{address:02X}: TIME {step} ticks on, the tick came "
+             f"{_C_AFTER_SNAPSHOT_CLKS} clocks after its first data byte")
+
+    await check_sva(dut, failures_before)
```

Agent's note: All four new tests pass on the real RTL (RANDOM_SEED=1, run alone through the scratch tree). The FAULT_FLAGS address and bit positions and the DUTY/STATUS layout were not in the agent's material; they were taken from reading the registers through the ports (a scratch probe test, not kept) and are hard-coded as _C_ constants. Possible RTL issue for the designer, not forced into a test: group 1's wording says every byte of a burst, at addresses outside the TIME bank too, comes from the snapshot taken at the first data byte, but on the real RTL a FAULT_FLAGS (and DUTY_COUNT) byte that is not the first byte of a burst is sampled live when that byte is loaded - its OTP-stop boundary moves exactly 400 clocks (one byte time) earlier per byte position. A test of that reading fails on the real design, so it is left out of the tests; details in the batch's suspected_rtl_bugs.md. If only the TIME bank is meant to be snapshotted, no RTL change is needed and the group's wording should say so.

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
