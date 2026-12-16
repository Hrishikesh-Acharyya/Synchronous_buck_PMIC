# Gap closure for `pmic_top` - 2026-12-16 - commit e5eacd6

Scratch run: `2026-12-16_145541_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.387.AIM.376 | stimulus_added | k_status_switch_bit_on_the_debounce_edge_clock (cocotb test: STATUS read whose capture lands on the clock the debounced switch rises) |

- group 1: STATUS bit 4 must show the debounced switch on the very clock it changes. The test first times a read of PMIC_ID to learn the fixed delay from starting a read to the clock its byte is captured, then times a first switch-on from S_OFF to the rise of En, which is the clock after the debounced switch rises. In a second identical switch-on it starts a STATUS read so the capture lands on the clock where the debounced switch is already high and the supervisor is still in S_OFF, and checks bit 4 is set with state S_OFF. A bit fed one clock late reads clear there; a read one clock early or late fails on the real design too, so the timing checks itself.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -5568,2 +5568,109 @@
     await check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# K_MISO_ID_ADDR / K_MISO_ID: a register whose bit 7 is set, so the first MISO
+#                             rise of its read marks when the data went out
+from host_if_constants import ADDR_PMIC_ID as K_MISO_ID_ADDR, PMIC_ID as K_MISO_ID
+from host_if_constants import SCK_HALF_PERIOD_NS as K_SCK_HALF_NS
+from cocotb.triggers import with_timeout as k_with_timeout
+
+
+def _k_now_ns():
+
+    """
+    Purpose: Simulation time in whole ns.
+    """
+    return int(round(get_sim_time("ns")))
+
+
+async def _k_rise_time_ns(signal, timeout_ms):
+
+    """
+    Purpose: Time in ns of the next rising edge of signal; fails the test
+             if it does not come within timeout_ms.
+    """
+    await k_with_timeout(RisingEdge(signal), int(timeout_ms * 1_000_000), "ns")
+    return _k_now_ns()
+
+
+async def _k_timed_read(dut, address):
+
+    """
+    Purpose: A one-byte read, called on a falling clk edge (the caller's
+             job), so its capture clock sits a fixed number of clocks after
+             the call. Returns the byte.
+    """
+    return await read_register(dut, address)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def k_status_switch_bit_on_the_debounce_edge_clock(dut):
+
+    """
+    Purpose: STATUS[4] is the debounced switch itself, not a copy of it one
+             clock late. The debounced switch rises on one clock and the
+             supervisor leaves S_OFF on the next, so a STATUS read captured on
+             exactly that first clock must show the switch bit set while the
+             state field still reads S_OFF. A bit fed from a one-clock-late
+             copy reads clear there, and one clock later both read set with
+             S_SS, so only that single clock tells them apart.
+             How the read is aimed: (1) a read of PMIC_ID (bit 7 set) times
+             the read's capture clock. MISO turns on at the turnaround byte's
+             last SCK rise, and the byte the host receives is the one
+             spi_slave loads on the SCK fall half a period after that (it
+             loads the first byte once on the turnaround byte's last fall
+             and again here, at the first byte boundary of S_READ). (2) A first switch-on from a settled S_OFF
+             times switch-to-En, and En rises on the clock after the
+             debounced switch did. (3) The switch is let go and allowed to
+             debounce low again, and the same switch-on is repeated with the
+             STATUS read started so it captures on the clock edge En rises
+             on, which takes the value STATUS had in the clock before it. Being off by one clock either way fails the
+             test too (bit clear, or state S_SS), so a pass shows the read
+             was aimed right.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await configure_fast_timers(dut, model)
+
+    # (1) read capture latency: call time to the clock the byte is captured on
+    miso_rise = cocotb.start_soon(_k_rise_time_ns(dut.MISO, 1))
+    await FallingEdge(dut.clk)
+    call_ns = _k_now_ns()
+    ident = await _k_timed_read(dut, K_MISO_ID_ADDR)
+    assert ident == K_MISO_ID, f"PMIC_ID read {ident:#04x}, wanted {K_MISO_ID:#04x}: the calibration read failed"
+    capture_ns = (await miso_rise) + K_SCK_HALF_NS
+    read_lead_ns = capture_ns - call_ns
+
+    # (2) first switch-on from S_OFF: switch drive to En rise
+    await set_knob(dut, model, "en_from_switch", 1)
+    drive_ns = _k_now_ns()
+    en_ns = await _k_rise_time_ns(dut.En, SWITCH_DEBOUNCE_MS + 2)
+    switch_to_en_ns = en_ns - drive_ns
+
+    # back to a settled S_OFF with the switch debounced low
+    await set_knob(dut, model, "en_from_switch", 0)
+    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 2)
+    await check(dut, model)
+
+    # (3) the same switch-on, with the STATUS read capturing on the edge En rises on
+    lead_clks, rem = divmod(switch_to_en_ns - read_lead_ns, CLK_PERIOD_NS)
+    assert rem == 0 and lead_clks > 0, \
+        f"read timing does not fit: switch to En {switch_to_en_ns} ns, read lead {read_lead_ns} ns"
+    await set_knob(dut, model, "en_from_switch", 1)
+    drive_ns = _k_now_ns()
+    en_rise = cocotb.start_soon(_k_rise_time_ns(dut.En, SWITCH_DEBOUNCE_MS + 2))
+    await ClockCycles(dut.clk, lead_clks)
+    await FallingEdge(dut.clk)
+    status = await _k_timed_read(dut, ADDR_STATUS)
+    en_ns = await en_rise
+    assert en_ns - drive_ns == switch_to_en_ns, \
+        f"switch to En took {en_ns - drive_ns} ns the second time, {switch_to_en_ns} ns the first: the read was not aimed"
+    assert status & 0x3 == S_OFF, \
+        f"STATUS {status:#04x} on the debounced switch's first clock: state {status & 0x3}, wanted S_OFF ({S_OFF}) - read captured late"
+    assert (status >> 4) & 1 == 1, \
+        f"STATUS {status:#04x} on the debounced switch's first clock: en_switch bit clear while the debounced switch is already high (state still S_OFF)"
+
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0

Testbench on the real RTL with the new checkers: survived, 7 SVA covers hit.
