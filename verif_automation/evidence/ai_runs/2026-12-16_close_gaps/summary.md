# Gap closure for `pmic_top` - 2026-12-16 - commit aa31b64

Scratch run: `2026-12-16_013238_close_gaps`. Models: not reported. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.272.AIM.375 | stimulus_added | j_latch_stops_the_supervisor_before_the_scr_readback (cocotb test: STATUS read right after latch_out rises on the latching hiccup entry) |

- group 1: The mutant masks the strike latch at the supervisor while hiccup_active is high, so on the latching hiccup entry the supervisor stays in S_HICCUP until the debounced SCR read-back stops it about 1 ms later; the real design goes to S_OFF on the clock after latch_out rises. The test drives a persistent overcurrent from S_RUN to MAX_STRIKES and reads STATUS as soon as latch_out rises. It checks that the SCR read-back bit is still clear, so only latch_out can have stopped the supervisor, and that the state field shows S_OFF. The mutant reads S_HICCUP.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/top/pmic_top/test_pmic_top.py
+++ b/tb/top/pmic_top/test_pmic_top.py
@@ -5532,2 +5532,38 @@
 
     await check_sva(dut, failures_before)
+
+
+# ---------------------------------------------------------------------------
+# Gap closure, pmic_top, 2026-12-16 (group 1 of this run)
+#   j_latch_stops_the_supervisor_before_the_scr_readback   272.AIM.375
+# ---------------------------------------------------------------------------
+@cocotb.test(skip=not TELEMETRY)
+async def j_latch_stops_the_supervisor_before_the_scr_readback(dut):
+
+    """
+    Purpose: The CPLD's own strike latch takes the supervisor to S_OFF on the
+             clock after latch_out rises, during the hiccup entry that earned
+             it, without waiting for the SCR read-back. A persistent
+             overcurrent from S_RUN reaches MAX_STRIKES; as soon as latch_out
+             rises, STATUS is read. The debounced SCR read-back is still
+             clear at that point (STATUS[3] = 0), so only latch_out can have
+             stopped the supervisor, and STATUS must show S_OFF, not
+             S_HICCUP. Then the settled latched state is checked against the
+             model.
+    """
+    model = SupervisorModel()
+    failures_before = await start(dut, model)
+    await bring_up(dut, model, pgood=False)
+
+    await set_knob(dut, model, "overcurrent", 1)
+    model.persistent_overcurrent()
+    await RisingEdge(dut.latch_out)
+    status = await read_register(dut, ADDR_STATUS)
+    assert (status >> 3) & 1 == 0, f"STATUS {status:#04x}: the SCR read-back already reads latched, so the read came too late"
+    assert status & 0x3 == S_OFF, \
+        f"STATUS state {status & 0x3} right after latch_out rose, wanted S_OFF ({S_OFF}): the strike latch did not stop the supervisor"
+
+    await wait_ms(dut, model, SETTLE_LATCH_MS)
+    await set_knob(dut, model, "overcurrent", 0)
+    await check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0

Testbench on the real RTL with the new checkers: survived, 6 SVA covers hit.
