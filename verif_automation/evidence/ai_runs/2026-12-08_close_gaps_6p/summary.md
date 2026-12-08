# Gap closure for `pmic_top` - 2026-12-08 - commit 9f2eec1

Scratch run: `2026-12-08_073418_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.97.CST.1, pmic_top.165.CST.1 | needs_stimulus | - |
| 2 | pmic_top.350.AIM.107 | unclosable | - |
| 3 | pmic_top.352.AIM.129 | stimulus_added | spi_pause_shorter_than_timeout (cocotb asserts: TRIP_RUN read-back after a 0.1 ms and a 1.2 ms pause) |
| 4 | pmic_top.374.AIM.299 | stimulus_added | host_access_while_disabled (HICCUP and four threshold read-backs with CONTROL.enable clear, then check()), host_access_while_latched (HICCUP and four threshold read-backs after the strike latch trips, then check()) |
| 5 | pmic_top.369.AIM.225, pmic_top.377.AIM.214, pmic_top.378.AIM.327 | stimulus_added | timestamp_burst_snapshot (every read within 8 ticks of the straight line through the first TIME read, with the tick length from a last read 25 ms later) |
| 6 | pmic_top.384.AIM.183, pmic_top.385.AIM.139 | stimulus_added | status_in_hiccup (STATUS[1:0]==3 mid cool-down, other bits at their sources, En low before and after the read) |

- group 1: No test or check written. CP_trig is the harness's own output (CP_trig = cycle_faulted && En && !PWM_out) and En is low at every reset release, so the test module cannot hold CP_trig high there; the CP_sync reset value cannot be observed from the pmic_top ports. For the MOSI filter, the reset value only shows if spi_slave samples MOSI inside the filter's flush window. CS_n and SCK go through their own synchronisers first, and without the RTL I cannot give the expected first frame, so a test would pass on the mutant as well. That would restate stimulus without a check (rule 16). Stimulus needed: u_cp_sync: a harness change in pmic_top_harness.sv (not the test module) that lets cocotb hold CP_trig high independently of En across a reset release, plus a checker or model that sees the first clocks of CP_sync after release. u_mosi_filt: a block-level test of input_sync/spi_slave that starts a frame with CS_n low and MOSI high on the release edge and compares the first sampled bits.

- group 2: MISO driven z versus driven 0 shows only in a 4-state simulator. The mutation run is Verilator (2-state), where z reads as 0, so no checker or cocotb test in this flow can see the difference. The Icarus iv_top flow's miso_xz monitor is the only place it shows.

- group 3: New test spi_pause_shorter_than_timeout. cocotb sets CS_n low, leaves SCK idle for 100 us (5000 clocks, over the mutant's 900) and for 1.2 ms (under the real 2 ms), then runs a threshold write and a read-back with the suite's helpers. A slave that times out after 18 us drops the frame, so the read-back keeps the old value and the assertion fails. A pause inside a frame needs the SPI driver's internals, which I cannot see. The test therefore pauses before the first SCK edge. It only kills the mutant if the idle counter runs while CS_n is low with no SCK edge yet; I could not confirm that without the RTL.

- group 4: Two new tests. One does a keyed host disable, then writes the S_OFF-only bank (hiccup base 75000) and the live thresholds and reads them all back. The other drives a persistent overcurrent to the latch and does the same two writes and read-backs. A design that ignores host writes once the strike latch has tripped (mutant 374) keeps the old values, so the read-back assertions fail.

- group 5: New test timestamp_burst_snapshot. It takes TIME-bank reads (0x18, 3 bytes) and 9-byte bursts from STRIKE_LEVEL (0x12) through 0x1A at spaced times. A last TIME read 25 ms later gives the tick length. Each read must then lie on the straight line through the first one, to within 8 ticks. All frames share the same address phase, so the snapshot instant is the same offset from the frame start. Mutant 377 (burst takes a stale snapshot) fails because the burst value stays at the last TIME-read value. Mutant 369 (snapshot one clock late) fails because the first byte comes from the previous read's snapshot. Mutant 378 (transfer counted early) fails if it releases the snapshot after the first byte, so later bytes come live. If it only advances an unrelated internal count, it will not show here. All three rest on assumptions I cannot check without the RTL, listed in the note.

- group 6: New test status_in_hiccup reads STATUS 0.3 ms after an overcurrent trip, inside the 2 ms cool-down. It asserts the state field is S_HICCUP and checks the pgood, latch, en_switch and spi_enable bits. Mutant 384 reports S_OFF whenever the gate driver is disabled, so the state field reads 0 and the assertion fails. Mutant 385 (STATUS pgood fed from the registered pgood_LED) differs from PGOOD for one clock around an edge. Nothing in the test module can place a PGOOD change on the clock where the STATUS byte is loaded, so the test does not close it. A wiring claim on the pmic_top nets needs two dut_ ports, requested in out/pkg_request.md. Stimulus needed: Mutant 385: no testbench stimulus closes it. The test module cannot place a PGOOD edge on the STATUS load clock. It needs the dut_rf_pgood port in out/pkg_request.md, whose net name only the designer has.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -1120,2 +1120,239 @@
     cool_down = model.overcurrent_trip()
     return cool_down + (model.ramp_ms() if cool_down else 0)
+
+
+# ==============================================================================
+# AI-written tests - gap closure: groups 3, 4, 5, 6 of the pmic_top gap decisions
+#
+# Everything above this header is the designer's. Below it are the tests added
+# by the gap-closure run, each closing one mutation gap through the testbench
+# top's ports only: a pause before the first SCK edge, host access with the
+# converter disabled or latched, a burst read across the TIME bank, STATUS in
+# S_HICCUP. They use the suite's own helpers and the model.
+# ==============================================================================
+
+# ADDR_TRIP_RUN, ADDR_TRIP_SS: reg_file live thresholds 0x50-0x53, in write order
+ADDR_TRIP_RUN, ADDR_TRIP_SS = 0x50, 0x51
+# ADDR_TIME: low byte of the 3-byte timestamp bank (0x18-0x1A)
+ADDR_TIME = 0x18
+# TIME_BURST_BYTES: a read from STRIKE_LEVEL (0x12) through the last TIME byte -
+#                   a burst that begins outside the TIME bank and ends in it
+TIME_BURST_BYTES = ADDR_TIME - ADDR_STRIKE_LEVEL + 3
+# TIME_TOL_TICKS: timestamp ticks of slack against the straight-line prediction
+TIME_TOL_TICKS = 8
+# STATUS_STATE_HICCUP: STATUS[1:0] while the supervisor is in S_HICCUP
+STATUS_STATE_HICCUP = 3
+# HICCUP_BASE_ALT: a hiccup base other than the fast one, in clocks (1.5 ms)
+HICCUP_BASE_ALT = 75_000
+
+
+async def write_off_bank(dut, hiccup_base):
+
+    """
+    Purpose: One keyed frame writing the whole bank with the S_OFF-only hiccup
+             base set to hiccup_base - every other register at the value
+             configure_fast_timers gives it.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+    from top_constants import FAST_CYCLES_PER_STEP, FAST_CLEAN_RUN
+
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
+            + bytes_le(hiccup_base, 3) + [FAST_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+
+
+async def expect_thresholds(dut, trip_run, trip_ss, max_strikes, max_on, why):
+
+    """
+    Purpose: Read the four live thresholds back and compare them with what was
+             written.
+    """
+    wanted = [(ADDR_TRIP_RUN, trip_run), (ADDR_TRIP_SS, trip_ss),
+              (ADDR_MAX_STRIKES, max_strikes), (ADDR_MAX_ON, max_on)]
+    for address, value in wanted:
+        readback = await read_register(dut, address)
+        assert readback == value, f"{why}: register 0x{address:02X} read back {readback}, wrote {value}"
+
+
+async def read_timestamp(dut, burst):
+
+    """
+    Purpose: One timestamp read: the simulation time it started at, and the
+             24-bit value. burst=False reads the TIME bank alone (0x18, 3
+             bytes); burst=True reads from STRIKE_LEVEL (0x12) through the
+             TIME bank in one frame and picks the TIME bytes out of it. Both
+             frames have the same address phase, so the first data byte - where
+             the snapshot is taken - falls the same time after the start.
+    """
+    started = get_sim_time("ns")
+    if burst:
+        raw   = await read_register(dut, ADDR_STRIKE_LEVEL, TIME_BURST_BYTES)
+        value = (raw >> (8 * (ADDR_TIME - ADDR_STRIKE_LEVEL))) & 0xFFFFFF
+    else:
+        value = await read_register(dut, ADDR_TIME, 3)
+    return started, value
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def spi_pause_shorter_than_timeout(dut):
+
+    """
+    Purpose: Gap group 3. A master that selects the slave and then stalls for
+             far less than the 2 ms dead-master timeout must not be aborted: CS_n
+             is held low for 100 us and for 1.2 ms before the frame, and the
+             frame - a threshold write, then its read-back - must still take
+             effect. A slave that times out after 900 clocks (18 us, the
+             ms_to_sw_cycles/ms_to_clks mix-up) drops the frame, and the
+             read-back shows the old value.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    for pause_ms, trip_run in [(0.1, 13), (1.2, 14)]:
+        await FallingEdge(dut.clk)
+        dut.CS_n.value = 0
+        await Timer(int(pause_ms * 1_000_000), units="ns")
+        await write_live_thresholds(dut, trip_run=trip_run)
+        readback = await read_register(dut, ADDR_TRIP_RUN)
+        assert readback == trip_run, \
+            f"after a {pause_ms} ms pause with CS_n low TRIP_RUN read back {readback}, wrote {trip_run}"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def host_access_while_disabled(dut):
+
+    """
+    Purpose: Gap group 4. With CONTROL.enable clear (a keyed host disable) the
+             host can still write and read back registers: the S_OFF-only bank
+             with a new hiccup base, and the live thresholds. Closes the
+             group's access-while-disabled half; the read-backs see a write
+             that is ignored in that state.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.1)
+    await check(dut, model)
+
+    await write_off_bank(dut, HICCUP_BASE_ALT)
+    readback = await read_register(dut, ADDR_HICCUP, 3)
+    assert readback == HICCUP_BASE_ALT, f"HICCUP read back {readback} while disabled, wrote {HICCUP_BASE_ALT}"
+
+    await write_live_thresholds(dut, trip_run=14, trip_ss=30, max_strikes=MAX_STRIKES, max_on=40)
+    await expect_thresholds(dut, 14, 30, MAX_STRIKES, 40, "host disabled")
+    await check(dut, model)
+
+    await host_enable(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def host_access_while_latched(dut):
+
+    """
+    Purpose: Gap group 4. Once the strike counter has tripped the latch the
+             host can still configure the converter: the S_OFF-only bank with a
+             new hiccup base and the live thresholds are written and read back.
+             A design that ignores host writes in a latched state leaves the old
+             values and fails the read-backs.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    await wait_ms(dut, model, SETTLE_LATCH_MS)
+    await set_knob(dut, model, "overcurrent", 0)
+    await check(dut, model)
+    assert model.latch_out == 1
+
+    await write_off_bank(dut, HICCUP_BASE_ALT)
+    readback = await read_register(dut, ADDR_HICCUP, 3)
+    assert readback == HICCUP_BASE_ALT, f"HICCUP read back {readback} while latched, wrote {HICCUP_BASE_ALT}"
+
+    await write_live_thresholds(dut, trip_run=10, trip_ss=20, max_strikes=2, max_on=40)
+    model.set_max_strikes(2)
+    await expect_thresholds(dut, 10, 20, 2, 40, "latched")
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def timestamp_burst_snapshot(dut):
+
+    """
+    Purpose: Gap group 5. The timestamp is frozen at the first data byte of
+             every read, whatever address the read starts at. TIME reads and
+             bursts from STRIKE_LEVEL through the TIME bank are taken at spaced
+             times; a last TIME read 25 ms on fixes the tick length, and every
+             read must then lie on the straight line through the first one, to
+             within a few ticks. A burst that takes a stale snapshot (only reads
+             starting in the TIME bank refresh it), a snapshot taken a clock
+             late (the first byte comes from the previous read's) or a snapshot
+             released after the first byte falls off the line.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+
+    first_ns, first_value = await read_timestamp(dut, False)
+    reads = []
+    for burst, gap_ms in [(True, 5), (False, 13), (True, 3), (True, 17), (False, 7)]:
+        await wait_ms(dut, model, gap_ms)
+        started, value = await read_timestamp(dut, burst)
+        reads.append((burst, started, value))
+    await wait_ms(dut, model, 25)
+    last_ns, last_value = await read_timestamp(dut, False)
+
+    assert last_value > first_value, f"timestamp did not advance: {first_value} then {last_value}"
+    ns_per_tick = (last_ns - first_ns) / (last_value - first_value)
+    dut._log.info(f"timestamp tick: {ns_per_tick:.1f} ns")
+    for burst, started, value in reads:
+        predicted = first_value + (started - first_ns) / ns_per_tick
+        kind = "burst" if burst else "TIME-bank"
+        assert abs(value - predicted) <= TIME_TOL_TICKS, \
+            f"{kind} read at {started} ns gave timestamp {value}, the snapshot at its first data byte is {predicted:.1f}"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def status_in_hiccup(dut):
+
+    """
+    Purpose: Gap group 6. STATUS read in the middle of a hiccup cool-down shows
+             S_HICCUP in its state field - not S_OFF, as a supervisor state
+             derived from 'gate driver disabled' would give - with the other
+             bits at their sources (no PGOOD, no latch, switch seen, host
+             enabled). The read is bracketed by En low, so the converter is
+             still cooling down.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await trip_once(dut, model)
+    await wait_ms(dut, model, 0.3)
+    assert int(dut.En.value) == 0, "En high 0.3 ms after a trip, not in a cool-down"
+    status = await read_register(dut, ADDR_STATUS)
+    assert int(dut.En.value) == 0, "En high after the STATUS read, the cool-down ended inside it"
+    assert status & 0x3 == STATUS_STATE_HICCUP, f"STATUS state {status & 0x3} during the cool-down, wanted S_HICCUP"
+    assert (status >> 2) & 1 == 0, "STATUS pgood set during the cool-down"
+    assert (status >> 3) & 1 == 0, "STATUS latch set during the cool-down"
+    assert (status >> 4) & 1 == 1, "STATUS en_switch clear with the switch on"
+    assert (status >> 5) & 1 == 1, "STATUS spi_enable clear with the host enabled"
+
+    await wait_ms(dut, model, SETTLE_HICCUP_MS)
+    await check(dut, model)
+
+    await check_sva(dut, failures_before)
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

out/pkg_request.md: dut_rf_pgood (required for mutant 385) and dut_rf_state_off (optional, 384 wiring check). Both are bind-line requests for pmic_top_sva. No sva_pkg helper is requested.

Agent's note: Nothing was compiled or run; everything below rests on assumptions I could not check without the RTL, simulator or the host_if files.

Unchanged: out/sva/pmic_top_sva.sv is the copy of the existing checker with no closure section. Every new claim needed a port whose pmic_top net name I cannot see, and a guessed name would break the (.*) bind.

What the new tests rely on:
- Timestamp (group 5):
  - The tick is constant and the timestamp is a 24-bit little-endian value at 0x18-0x1A.
  - Registers 0x13-0x17 can be read through in a burst.
  - The timestamp keeps counting and does not wrap within about 70 ms.
- Group 3: the idle counter runs while CS_n is low before the first SCK edge. If it does not, the test passes on the real design and also on mutant 352.
- Group 4: writes are accepted while CONTROL.enable is clear and while the converter is latched in S_OFF. 75000 is a valid hiccup base, and 10/14, 20/30 and 40 are valid trip_run, trip_ss and max_on values.
- Group 6: S_HICCUP reads as STATUS[1:0]=3, matching the S_* comment in supervisor_model.py.
- If any of these fails on the real design, the run will be rejected; the failing assertion message names the register or read involved.

The test module's own imports were not touched. Helper imports (spi_write, bytes_le, ADDR_WRITE_KEY and so on) are done inside write_off_bank.

Designer decisions:
- Group 1: a harness change, so CP_trig can be held high across a reset release, plus a block-level MOSI-filter test.
- Group 2: the iv_top 4-state flow, as the gap decision already says.

I did not add combined OTP+UVLO or host-disable STATUS reads. No listed mutant needs them, and they would have added unverified assertions.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 16 turns, 452943 in / 63028 out, $1.167

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
