# Gap closure for `reg_file` - 2026-12-04 - commit 05b43ae

Scratch run: `2026-12-04_090131_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.742.AIM.76, reg_file.743.AIM.112, reg_file.744.AIM.46, reg_file.745.AIM.113, reg_file.781.AIM.29, reg_file.781.AIM.90, reg_file.781.SIB.1, reg_file.781.CTD.3, reg_file.782.AIM.57, reg_file.782.AIM.91 | stimulus_added | off_only_change_per_register (new cocotb test) |

- group 1: The mutants 781.AIM.29, 781.AIM.90, 781.SIB.1, 781.CTD.3, 782.AIM.57 and 782.AIM.91 all wrongly accept a keyed write that changes hiccup_base or clean_run_target outside S_OFF. The existing checks already see that: a_off_only_registers fires when the live register moves. a_write_rejected_matches_decision fires when the commit is accepted but nothing moves (the clamp-to-live cases). The testbench never drove those situations. The new test off_only_change_per_register writes the full bank with one S_OFF-only register changed in S_RUN. The rows cover a hiccup top-byte-only change, a clean top-byte-only change, a clean low-byte change, a hiccup change with the frame cut after hiccup_base, a hiccup change with the frame cut after cycles_per_step, and raw all-ones and raw 0 values that clamp to the live value. The live value is first put at the range top or bottom with an S_OFF write. A write-back of the unchanged bank is checked at both ends. The model decides the expected reason and the scoreboard compares every register and write_rejected after each row. I changed no checker. Two of the existing covers (c_rejected_not_off, c_writeback_with_change) are hit by these rows. The covers added earlier do not separate the top-byte or short-frame shapes, so I added none. Mutants 742.AIM.76, 743.AIM.112, 744.AIM.46 and 745.AIM.113 are not closed. The mutants in this group that this test aims at are the six listed first.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -3343,2 +3343,94 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (S_OFF gate seen per
+# register): what changed in an S_OFF-only register outside S_OFF, and where the
+# frame ends, decides whether the gate refuses it. Added below the group 2 tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def off_only_change_per_register(dut):
+
+    """
+    Purpose: Closes gap group 1 (the S_OFF gate on hiccup_base and
+             clean_run_target, register by register). Every row is a keyed
+             write from 0x4F outside S_OFF, built from the live bank with ONE
+             S_OFF-only register changed; the model says it is refused (the
+             gate compares the raw staged bytes with the live value, whole
+             register, not the clamped value):
+               - hiccup_base changed in its top byte only, then clean_run_target
+                 the same: a gate that looks at the low two bytes alone accepts
+               - clean_run_target changed in its low byte: a gate that has lost
+                 the clean-run term accepts
+               - hiccup_base changed with the frame cut after it, or after
+                 cycles_per_step, so no clean_run_target byte is written: a
+                 gate that tests the hiccup change only when clean bytes are
+                 present accepts
+               - live value at the top of the range (all-ones raw write in
+                 S_OFF first) and at the bottom (raw 0), then a raw value that
+                 clamps back to the live one: still a change, refused; a gate
+                 that compares the clamped value accepts and write_rejected
+                 stays low
+               - the bank written back unchanged is accepted, in both cases
+             An acceptance moves a live register outside S_OFF and fails
+             a_off_only_registers; an acceptance that moves nothing (the clamp
+             rows) fails a_write_rejected_matches_decision; the scoreboard
+             compares every register and write_rejected after each row.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    def bank(**changes):
+        values = dict(model.thresholds)
+        values.update(changes)
+        data = [WRITE_KEY]
+        for name, info in THRESHOLD_BIODATA.items():
+            data += [(values[name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]
+        return data
+
+    # hiccup_end / cycles_end: frame lengths (key + bytes) that stop after the
+    #                          last hiccup_base byte, and after cycles_per_step
+    hiccup_end = 1 + 4 + 3
+    cycles_end = hiccup_end + 1
+
+    rows = [
+        ("running, hiccup_base top byte only",
+         SUP_S_RUN, lambda: bank(hiccup_base=model.thresholds["hiccup_base"] + 0x10000),     "not_off"),
+        ("running, clean_run_target top byte only",
+         SUP_S_RUN, lambda: bank(clean_run_target=model.thresholds["clean_run_target"] + 0x10000), "not_off"),
+        ("running, clean_run_target low byte only",
+         SUP_S_RUN, lambda: bank(clean_run_target=model.thresholds["clean_run_target"] + 1), "not_off"),
+        ("running, hiccup_base changed, frame ends after it",
+         SUP_S_RUN, lambda: bank(hiccup_base=model.thresholds["hiccup_base"] + 1)[:hiccup_end], "not_off"),
+        ("running, hiccup_base changed, frame ends after cycles_per_step",
+         SUP_S_RUN, lambda: bank(hiccup_base=model.thresholds["hiccup_base"] + 1)[:cycles_end], "not_off"),
+        ("off, both raise to all-ones raw: live at the top of the range",
+         SUP_S_OFF, lambda: bank(hiccup_base=0xFFFFFF, clean_run_target=0xFFFFFF),           "accepted"),
+        ("running, hiccup_base raw all-ones clamps to the live value",
+         SUP_S_RUN, lambda: bank(hiccup_base=0xFFFFFF),                                      "not_off"),
+        ("running, clean_run_target raw all-ones clamps to the live value",
+         SUP_S_RUN, lambda: bank(clean_run_target=0xFFFFFF),                                 "not_off"),
+        ("running, bank written back as read",
+         SUP_S_RUN, lambda: bank(),                                                          "writeback"),
+        ("off, both raw 0: live at the bottom of the range",
+         SUP_S_OFF, lambda: bank(hiccup_base=0, clean_run_target=0),                         "accepted"),
+        ("running, hiccup_base raw 0 clamps to the live value",
+         SUP_S_RUN, lambda: bank(hiccup_base=0),                                             "not_off"),
+        ("running, clean_run_target raw 0 clamps to the live value",
+         SUP_S_RUN, lambda: bank(clean_run_target=0),                                        "not_off"),
+        ("running, bank written back as read, at the bottom",
+         SUP_S_RUN, lambda: bank(),                                                          "writeback"),
+    ]
+
+    for description, state, frame, wanted in rows:
+        dut._log.info(f"off-only row: {description}")
+        set_sup_state(dut, model, state)
+        data = frame()
+        await spi_write(dut, ADDR_WRITE_KEY, data)
+        reason = model.apply_write(ADDR_WRITE_KEY, data)
+        assert reason == wanted, f"{description}: model decided {reason}, the row expects {wanted}"
+        await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
```

Agent's note: Only out/tb_additions/test_host_if.py changed: one cocotb test, off_only_change_per_register, appended at the end under the existing AI-written section. out/sva/reg_file_sva.sv is an unchanged copy. I did not run it, so nothing is verified. I could not see the RTL.

Not closed: 742.AIM.76, 744.AIM.46, 743.AIM.112 and 745.AIM.113 (hiccup_base/CLEAN_RUN completeness and hiccup_any/clean_any). I'm calling these unclosable from the bus, as far as I can tell. They change the completeness or any-written decision for bytes 1 or 2 of a three-byte register. Without the write key every threshold write is refused anyway, so the mutant and the real design agree. Writing the key at 0x4F and then bytes 1 or 2 without byte 0 is not possible, because the write address only counts upward from 0x4F and passes through byte 0 (0x54 for hiccup_base, 0x58 for clean_run_target). The key is dropped at the end of a transaction, at arm-timer expiry, or on a rewrite of 0x4F. None of these can hide byte 0 while keeping bytes 1 or 2 and the key. The bytes 1-2-only and byte 2 alone rows already in single_register_writes run keyless, so they cannot tell the mutants apart. The dirty bits are not changed by these mutants, so no checker on the ports can see them. If the designer knows a bus sequence that arms the key and skips byte 0, the existing assertions would catch these once it is driven.

The simulator, not this answer, decides which of the other six mutants die.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 15 turns, 584036 in / 15653 out, $0.545

Testbench on the real RTL with the new checkers: survived, 119 SVA covers hit.
