# Gap closure for `reg_file` - 2026-12-08 - commit 58ca04f

Scratch run: `2026-12-08_041534_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.951.AIM.480, reg_file.952.AIM.481 | stimulus_added | write_key_register_refuses_disable_key, disable_key_register_refuses_write_key |

- group 1: No new checker. a_unlock_key_rises_only_on_key and a_disable_key_rises_only_on_key already require the exact magic byte at the right address whenever a key arms. The testbench only wrote near misses of each key, never the other register's real key. I appended two cocotb tests. One writes 0xD1 to 0x4F in front of a threshold bank, which must be refused as no key. The other writes 0xA7 to 0x40 followed by CONTROL=disable, which must leave spi_enable high. Each test also runs the real key as a control. A mutant that accepts either byte arms the key, so the existing assertions and the scoreboard/model comparison fail. I could not run any of this. It needs a simulator run (make close_mutate) to confirm both mutants die.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -6031,2 +6031,72 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (each key register
+# refuses the OTHER key's magic byte). The near-miss tests above write values
+# close to each key; these write the other register's real key value, which is
+# a legal byte at the neighbouring register and so is the one wrong value a
+# shared match could accept. Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def write_key_register_refuses_disable_key(dut):
+
+    """
+    Purpose: Closes gap group 1 (WRITE_KEY must not accept the disable key
+             value). The disable key value 0xD1 is written to 0x4F in front of
+             a changed trip_run and trip_ss: the bank must stay locked, so the
+             write is refused as no key and nothing moves. A last row with the
+             real write key is accepted. The scoreboard compares every register
+             with the model; a_unlock_key_rises_only_on_key sees unlock_armed
+             rise on 0xD1, and a_no_key_no_change the commit that follows.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    assert DISABLE_KEY != WRITE_KEY, "the two keys must differ for this test to mean anything"
+    await ai_threshold_row(dut, model, "disable key value at the write key register", SUP_S_OFF,
+                           ADDR_WRITE_KEY, [DISABLE_KEY, 9, 20], "no_key")
+    await ai_threshold_row(dut, model, "the real write key", SUP_S_OFF,
+                           ADDR_WRITE_KEY, [WRITE_KEY, 9, 20], "accepted")
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def disable_key_register_refuses_write_key(dut):
+
+    """
+    Purpose: Closes gap group 1 (DISABLE_KEY must not accept the write key
+             value). The threshold unlock value 0xA7 is written to 0x40 and
+             CONTROL = disable is written after it, once alone and once in one
+             burst. The key must not arm, so the disable is ignored and
+             spi_enable stays high. The scoreboard compares every register with
+             the model; a_disable_key_rises_only_on_key sees disable_armed rise
+             on 0xA7 and a_pending_disable_needs_key the recorded disable.
+             A last row with the real key disables the converter, and CONTROL =
+             enable closes the test.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    assert WRITE_KEY != DISABLE_KEY, "the two keys must differ for this test to mean anything"
+    await ai_sequence_row(dut, model, "write key value at the disable key register, CONTROL in a burst",
+                          ADDR_DISABLE_KEY, [WRITE_KEY, 0x00])
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 1, "the write key value armed the host disable: the converter is disabled"
+
+    await ai_sequence_row(dut, model, "write key value at the disable key register",
+                          ADDR_DISABLE_KEY, [WRITE_KEY])
+    await ai_sequence_row(dut, model, "CONTROL = disable after it", ADDR_CONTROL, [0x00])
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 1, "the write key value armed the host disable: the converter is disabled"
+
+    await ai_sequence_row(dut, model, "the real disable key", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
+    spi_enable_level = int(dut.spi_enable.value)
+    assert spi_enable_level == 0, "the real disable key was not honoured"
+
+    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])
+
+    await check_sva(dut, failures_before)
```

Agent's note: I did not change out/sva/reg_file_sva.sv. Only the two tests were appended to out/tb_additions/test_host_if.py, below the existing AI-written section. They reuse ai_threshold_row and ai_sequence_row, and every earlier line is untouched. I did not run anything, so the pass on the real RTL and the mutant kills are unconfirmed. The new tests use the file's existing constants WRITE_KEY, DISABLE_KEY, ADDR_DISABLE_KEY, ADDR_WRITE_KEY, ADDR_CONTROL and SUP_S_OFF. I took these from how earlier tests in the file use them, not from the import lines. The file already declares the checker's contract, so the pre-existing key assertions cover the fault once this stimulus is driven.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 15 turns, 400147 in / 5307 out, $0.279

Testbench on the real RTL with the new checkers: survived, 200 SVA covers hit.
