# Gap closure for `reg_file` - 2026-12-07 - commit 7fdd22e

Scratch run: `2026-12-07_205356_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.780.AIM.380, reg_file.781.AIM.379 | stimulus_added | a_off_only_registers, a_write_rejected_matches_decision, a_rejected_commit_changes_nothing |

- group 1: The existing checker already rebuilds the S_OFF gate. chk_off_change compares the full 8-bit staged cycles_per_step byte and the full 24-bit staged hiccup_base value with the live registers. The gap was stimulus only: no test wrote a raw value that differed from the live one only in bit 7 (cycles_per_step) or only above the hiccup_base width. I added the cocotb test writeback_differs_in_unheld_bits. It does keyed bank writes outside S_OFF with cycles_per_step = live|0x80, hiccup_base = live|0x800000 and hiccup_base = live|0x100000. The model verdict is not_off, so the write is refused. A mutant that accepts such a write commits the clamped value outside S_OFF, and a_off_only_registers fails. The same rows are repeated with the live values at the top of their range (cycles_per_step 64, hiccup_base 1000000). There the raw value clamps back to the live one, no register moves, and the fault shows only as write_rejected disagreeing with the decision, which fails a_write_rejected_matches_decision. A final row writes the bank back unchanged and expects a write-back verdict. The test uses the existing helpers ai_threshold_row and ai_bank_bytes, and the scoreboard compares every register after each row.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -5824,2 +5824,69 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (write-back test over
+# the whole raw byte): outside S_OFF a keyed write of cycles_per_step or
+# hiccup_base is a write-back only when its raw staged bytes equal the live
+# register. A raw value that differs from the live one ONLY in bits the live
+# register cannot hold - bit 7 of the cycles_per_step byte, the bits above the
+# hiccup_base width - is still a change and is refused. Added below the earlier
+# group 1 tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def writeback_differs_in_unheld_bits(dut):
+
+    """
+    Purpose: Closes gap group 1 (reg_file.780.AIM.380, reg_file.781.AIM.379:
+             a staged value that differs from the live one only in the bits a
+             write-back test ignores is treated as a write-back). Every row is
+             a keyed write from 0x4F outside S_OFF, built from the live bank
+             with ONE register changed in its upper bits only:
+               - cycles_per_step raw = live | 0x80 (the live value is below
+                 128, so only bit 7 differs)
+               - hiccup_base raw = live | 0x800000 and live | 0x100000 (only
+                 bits above the register width differ)
+               - the same three with the live value at the top of its range
+                 (written in S_OFF first), so the raw value clamps back to the
+                 live one: the change is still refused, and a gate that
+                 accepts it moves no register but clears write_rejected
+               - the bank written back unchanged, accepted
+             The model says "not_off" for each changed row. A gate that
+             accepts one commits the clamped raw value outside S_OFF (fails
+             a_off_only_registers; the scoreboard also disagrees), or, in the
+             clamp rows, fails a_write_rejected_matches_decision. The frame
+             is a full bank, so every byte of both registers is written.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    def frame(**changes):
+        return [WRITE_KEY] + ai_bank_bytes(model, **changes)
+
+    # (description, state, changes builder, verdict)
+    rows = [
+        ("running, cycles_per_step bit 7 only",
+         SUP_S_RUN, lambda: dict(cycles_per_step=model.thresholds["cycles_per_step"] | 0x80),   "not_off"),
+        ("running, hiccup_base bit 23 only",
+         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x800000),       "not_off"),
+        ("running, hiccup_base bit 20 only",
+         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x100000),       "not_off"),
+        ("off, both raised to the top of their range",
+         SUP_S_OFF, lambda: dict(hiccup_base=1000000, cycles_per_step=64),                      "accepted"),
+        ("running, cycles_per_step bit 7 only, live at the top",
+         SUP_S_RUN, lambda: dict(cycles_per_step=model.thresholds["cycles_per_step"] | 0x80),   "not_off"),
+        ("running, hiccup_base bit 23 only, live at the top",
+         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x800000),       "not_off"),
+        ("running, hiccup_base bit 20 only, live at the top",
+         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x100000),       "not_off"),
+        ("running, bank written back as read",
+         SUP_S_RUN, lambda: {},                                                                 "writeback"),
+    ]
+
+    for description, state, changes, wanted in rows:
+        await ai_threshold_row(dut, model, description, state, ADDR_WRITE_KEY,
+                               frame(**changes()), wanted)
+
+    await check_sva(dut, failures_before)
```

Agent's note: I only appended the new test to out/tb_additions/test_host_if.py. out/sva/reg_file_sva.sv is the unchanged copy, with no new checks, and nothing was run here. The checker needs no new assertions because chk_off_change and the three existing assertions above already cover both mutants once the situation is driven. The hiccup_base rows assume HICCUP_BASE_W is at most 23. It is at least 20, since the maximum is 1000000. Bits 23 and 20 are tested separately, so the rows catch the mutant for any width from 20 to 23. In the cycles_per_step rows, raw 0x90 and 0xC0 both clamp to 64. This differs from the live value 16 in the first row, so a mutant that accepts it moves the register. In the top-of-range rows the clamp leaves the live value unchanged, so there only the write_rejected check can see the fault.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 14 turns, 458333 in / 8637 out, $0.381

Testbench on the real RTL with the new checkers: survived, 199 SVA covers hit.
