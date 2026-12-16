# Gap closure for `pmic_top` - 2026-12-14 - commit 621fbdd

Scratch run: `2026-12-14_145305_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.457.STK.2 | needs_stimulus | - |
| 2 | pmic_top.350.AIM.107 | unclosable | - |
| 3 | pmic_top.300.AIM.190, pmic_top.300.AIM.221, pmic_top.302.AIM.155, pmic_top.302.AIM.267, pmic_top.302.AIM.352 | stimulus_added | hiccup_cool_down_exact_each_level, hiccup_cool_down_max_base_top_level |

- group 1: The mutant sits in the g_no_telemetry branch, elaborated only when TELEMETRY_EN=0. The mutation run builds tb_top (TELEMETRY_EN=1), where that branch does not exist, so no test in this file can reach it; in the notel build only reset_is_safe runs, since every other test needs SPI and carries skip=not TELEMETRY. Stimulus needed: Add the tb_top_notel build to pmic_top's mutation target, and run in it a test without SPI (decorated to run when TELEMETRY is 0) that holds a persistent overcurrent on the reset timers (5 ms base: 10 ms and 20 ms cool-downs) and checks that the latch trips exactly at the third strike and not later. Caveat: if STRIKE_W is 2 bits, all-ones equals MAX_STRIKES_DEFAULT = 3 and the mutant is equivalent.

- group 2: A z on MISO outside the read-data phase reads as 0 in Verilator's 2-state simulation, the same value the design drives, so no cocotb test or bound assertion in the Verilator run can tell them apart. It is visible only in a 4-state simulator: the mutation target needs the Icarus iv_top flow, whose miso_xz monitor flags z/x on MISO.

- group 3: Each cool-down is timed at the pins, from En's fall at the trip to its rise at the retry, in clocks, and compared exactly with (base << strike level) + a fixed 2-clock retry latency. hiccup_cool_down_exact_each_level holds the overcurrent, so every retry trips again in its soft start, and measures strike 1 and 2 on the fast 1 ms base and then, after a reset, on an odd host base of 60 001 clocks, before checking the latch. A base handed over one clock short or long moves a cool-down by 2**level clocks; a hiccup_done registered once more moves every one by 1 clock. hiccup_cool_down_max_base_top_level takes strike 1, has the host write the largest legal base (1 000 000 clocks, 20 ms) in S_OFF, then times the strike-2 cool-down: it must be 4 000 002 clocks. A base capped at 5 ms gives 1 000 002, and a counter sized from the 5 ms default cannot reach 4 000 000. Both pass on the real RTL (trial runs: 100002/200002, 120004/240006 and 4000002 clocks).

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -2176,2 +2176,224 @@
 
     await check_sva(dut, failures_before)
+
+
+# ==============================================================================
+# Batch H - gap closure: the hiccup cool-down, timed to the clock
+#
+# Gap group 3 (designer's words): "hiccup cool-down length is checked only
+# within a range: needs a clock-exact cool-down at each strike level, a
+# host-written base above 5 ms (up to 20 ms) at the top strike level, and an
+# overcurrent in the retry soft start". The tests below time each cool-down
+# from En's fall at the trip to En's rise at the retry, in clocks, with the
+# overcurrent held so every retry trips again in its soft start.
+#
+# Not closed here (see the run's answer): gap group 1, "lines in the
+# g_no_telemetry branch are elaborated only in the SPI-less build
+# (TELEMETRY_EN=0)", and gap group 2, "MISO driven z outside S_READ shows only
+# in a 4-state simulator" - neither is reachable from the TELEMETRY_EN=1
+# Verilator run these tests belong to.
+# ==============================================================================
+
+# _H_RETRY_LATENCY_CLKS: clocks En stays low beyond the cool-down itself - the
+#                        fixed path from the trip to the S_HICCUP entry, and
+#                        from the cool-down's end to S_SS driving En again.
+#                        The same at every strike level and every base:
+#                        2 clocks, pinned from the unmodified design's run (the
+#                        same at strike 1 and 2, as the claim requires).
+_H_RETRY_LATENCY_CLKS = 2
+# _H_ODD_BASE: a host hiccup base that is not a whole number of ms and is odd,
+#              so an off-by-one in the base shows at once (about 1.2 ms)
+_H_ODD_BASE = 60_001
+# _H_MAX_BASE: the largest legal host hiccup base - 20 ms of clocks
+_H_MAX_BASE = 1_000_000
+
+
+def _h_clocks_now():
+
+    """
+    Purpose: Simulation time as a whole number of supervisor clocks.
+    """
+    return round(get_sim_time("ns") / CLK_PERIOD_NS)
+
+
+async def _h_write_hiccup_base(dut, model, hiccup_base):
+
+    """
+    Purpose: In S_OFF, one keyed frame writing the whole bank with the fast
+             timers but the hiccup base set to hiccup_base, read back, and the
+             model told. The base is S_OFF-only, so the caller stops the
+             converter first.
+    """
+    from spi_driver import spi_write
+    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
+    from board import bytes_le
+    from top_constants import FAST_CYCLES_PER_STEP, FAST_CLEAN_RUN
+
+    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
+            + bytes_le(hiccup_base, 3) + [FAST_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
+    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
+    readback = await read_register(dut, ADDR_HICCUP, 3)
+    assert readback == hiccup_base, f"HICCUP read back {readback}, wrote {hiccup_base}"
+    model.fast_timers()
+    model.hiccup_base_ms = hiccup_base * CLK_PERIOD_NS / 1_000_000
+
+
+async def _h_cool_down_clocks(dut, trip_clk, timeout_ms):
+
+    """
+    Purpose: Wait for the retry (En rising) after a trip at trip_clk; the
+             clocks En stayed low, or None if no retry came in time.
+    """
+    retry = await edge_within(dut, "En", rising=True, timeout_ms=timeout_ms)
+    if retry is None:
+        return None
+    return _h_clocks_now() - trip_clk
+
+
+async def _h_next_trip_clock(dut, why):
+
+    """
+    Purpose: Wait for En to fall (a trip) within 1 ms; its time in clocks.
+    """
+    trip = await edge_within(dut, "En", rising=False, timeout_ms=1)
+    assert trip is not None, f"no trip within 1 ms: {why}"
+    return _h_clocks_now()
+
+
+async def _h_persistent_cool_downs(dut, base_clks, levels):
+
+    """
+    Purpose: With the converter in S_RUN, hold the overcurrent and time each
+             cool-down: the first trip from S_RUN, then for every strike level
+             in levels the clocks En stays low, and the retry soft start
+             tripping again. Returns {level: clocks low}.
+    """
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    trip_clk = await _h_next_trip_clock(dut, "first trip from S_RUN")
+    measured = {}
+    for level in levels:
+        wanted_ms = base_clks * (1 << level) * CLK_PERIOD_NS / 1_000_000
+        low = await _h_cool_down_clocks(dut, trip_clk, 2 * wanted_ms + 1)
+        assert low is not None, f"no retry after strike {level} (base {base_clks} clocks)"
+        measured[level] = low
+        dut._log.info(f"base {base_clks}: cool-down at strike {level} kept En low {low} clocks")
+        trip_clk = await _h_next_trip_clock(dut, f"retry soft start after strike {level} held overcurrent")
+    return measured
+
+
+def _h_check_exact(measured, base_clks):
+
+    """
+    Purpose: Every cool-down is base << level clocks plus the same fixed
+             retry latency - to the clock.
+    """
+    for level, low in measured.items():
+        wanted = (base_clks << level) + _H_RETRY_LATENCY_CLKS
+        assert low == wanted, \
+            (f"strike {level}, base {base_clks}: En low {low} clocks, wanted "
+             f"{base_clks} << {level} + {_H_RETRY_LATENCY_CLKS} = {wanted} ({low - wanted:+d})")
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def hiccup_cool_down_exact_each_level(dut):
+
+    """
+    Purpose: Batch H, gap group 3 (the clock-exact cool-down). A persistent
+             overcurrent from S_RUN: each cool-down - from En's fall at the
+             trip to its rise at the retry - is the hiccup base shifted by the
+             strike level, plus the fixed retry latency, to the clock, at
+             strike 1 and strike 2; each retry trips again in its soft start,
+             and the third entry latches. Done with the fast 1 ms base, then
+             again after a reset with an odd host base (60 001 clocks). A base
+             handed to hiccup_timer one clock short or long moves each
+             cool-down by 2**level clocks; a cool-down end acted on a clock
+             late moves every one by one clock. Seen by the exact compare.
+    """
+    from top_constants import FAST_HICCUP_BASE
+
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    measured = await _h_persistent_cool_downs(dut, FAST_HICCUP_BASE, [1, 2])
+    _h_check_exact(measured, FAST_HICCUP_BASE)
+    assert await edge_within(dut, "En", rising=True, timeout_ms=10) is None, "En returned after the latch"
+    model.persistent_overcurrent()
+    await set_knob(dut, model, "overcurrent", 0)
+    await check(dut, model)
+    assert model.latch_out == 1
+
+    # the same with an odd host base: switch off, reset (drains the latch),
+    # program the base in S_OFF, switch on
+    await set_knob(dut, model, "en_from_switch", 0)
+    await press_reset_button(dut, model)
+    await _h_write_hiccup_base(dut, model, _H_ODD_BASE)
+    await set_knob(dut, model, "en_from_switch", 1)
+    await settle(dut, model, SETTLE_START_MS)
+    await check(dut, model)
+    assert model.state() == S_RUN
+
+    measured = await _h_persistent_cool_downs(dut, _H_ODD_BASE, [1, 2])
+    _h_check_exact(measured, _H_ODD_BASE)
+    assert await edge_within(dut, "En", rising=True, timeout_ms=10) is None, "En returned after the latch"
+    model.persistent_overcurrent()
+    await set_knob(dut, model, "overcurrent", 0)
+    await check(dut, model)
+    assert model.latch_out == 1
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test(skip=not TELEMETRY)
+async def hiccup_cool_down_max_base_top_level(dut):
+
+    """
+    Purpose: Batch H, gap group 3 (a host base above 5 ms at the top strike
+             level). One trip on the fast base takes strike 1; the host then
+             stops the converter, writes the largest legal hiccup base (20 ms,
+             1 000 000 clocks) and restarts it. A second trip takes strike 2,
+             the top level that still retries: the cool-down must be
+             4 000 000 clocks plus the fixed retry latency (80 ms), to the
+             clock, and the converter returns to S_RUN with two strikes. A base
+             capped at the 5 ms default gives 20 ms; a cool-down counter
+             sized from the 5 ms default cannot count to 4 000 000 and ends
+             early or never. Seen by the exact compare. The overcurrent is
+             released once En has fallen, so the retry does not trip strike 3
+             (see the run's note on the 20 ms base at the latching entry).
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await trip_once(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 1
+
+    await host_disable(dut, model)
+    await wait_ms(dut, model, 0.2)
+    await check(dut, model)
+    await _h_write_hiccup_base(dut, model, _H_MAX_BASE)
+    await host_enable(dut, model)
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 1 and model.state() == S_RUN
+
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 1
+    trip_clk = await _h_next_trip_clock(dut, "strike 2 from S_RUN")
+    cool_down_ms = model.overcurrent_trip()
+    await FallingEdge(dut.clk)
+    dut.overcurrent.value = 0
+    assert cool_down_ms == 4 * 20, f"model expects a {cool_down_ms} ms cool-down at strike 2"
+    low = await _h_cool_down_clocks(dut, trip_clk, 2 * cool_down_ms + 1)
+    assert low is not None, f"no retry after strike 2 (base {_H_MAX_BASE} clocks)"
+    dut._log.info(f"base {_H_MAX_BASE}: cool-down at strike 2 kept En low {low} clocks")
+    _h_check_exact({2: low}, _H_MAX_BASE)
+
+    await settle(dut, model, 0.5)
+    await check(dut, model)
+    assert model.strikes == 2 and model.state() == S_RUN
+
+    await check_sva(dut, failures_before)
```

Agent's note: The 2-clock retry latency is pinned from the unmodified design's run; the claim it rests on is that it is the same at every strike level and base, which the runs confirm. Suspected issue for the designer (kept out of out/): with the legal 20 ms host base and a persistent overcurrent, the latching third entry makes hiccup_timer_sva's a_contract_interval_fits fail ('interval 8000000 clocks (base 1000000, strike 3) does not fit a 22-bit counter'). Either the timer is started or presented on the latching entry, or the contract is checked without a start request. hiccup_cool_down_max_base_top_level therefore releases the overcurrent after the strike-2 trip. Groups 1 and 2 need changes to the mutation target (tb_top_notel, iv_top), not to this test file.

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
