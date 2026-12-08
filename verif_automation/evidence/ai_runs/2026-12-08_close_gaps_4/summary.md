# Gap closure for `reg_file` - 2026-12-08 - commit 413a233

Scratch run: `2026-12-08_062432_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.743.AIM.503, reg_file.745.AIM.504 | checker_and_stimulus | a_hiccup_middle_alone_rejected, a_clean_middle_alone_rejected, c_hiccup_middle_alone, c_clean_middle_alone, middle_byte_written_alone (cocotb test) |

- group 1: Stimulus: the existing partial-write tests cover bytes 1-2 and byte 2, but no test ever wrote HICCUP_1 (0x55) or CLEAN_RUN_1 (0x59) alone. With auto-increment, a frame holding only the middle byte is a one-byte write, so it cannot carry the write key. The new test first clears write_rejected with an accepted keyed whole-bank write-back in S_OFF. It then writes one byte at 0x55, and later at 0x59, with no key, using two values for each. The model gives no_key and write_rejected=1. A design whose any-byte-written term leaves out the middle byte does not treat the frame as a threshold write, so write_rejected stays 0 and the scoreboard sees STATUS bit 7 differ. Checker: a_hiccup_middle_alone_rejected and a_clean_middle_alone_rejected say that when integrity_OK arrives with only the middle byte's dirty bit set, write_rejected is high on the next clock and the register is unchanged. This is true for any key or state, because a partial multi-byte write is always rejected. It is rebuilt from the dut_temp_dirty ports and does not read the RTL's any-signal. The two covers hit exactly this situation, one per register.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -3390,4 +3390,62 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (reg_file.743.AIM.503, reg_file.745.AIM.504: the middle byte of hiccup_base and clean_run_target written alone)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1al (gap group 1, middle bytes):
+         A commit whose only written byte of hiccup_base is HICCUP_1, or of
+         clean_run_target is CLEAN_RUN_1, writes a multi-byte register
+         partially, so the contract rejects it whatever the key and the state:
+         write_rejected is set on the next clock, and the register is left as
+         it was. The dirty bits of the register's outer bytes are low, so only
+         the middle byte can have marked the transaction as a threshold write.
+         The covers need exactly that situation, one per register.
+*/
+
+property p_hiccup_middle_alone_rejected;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK
+       && dut_temp_dirty[5] && !dut_temp_dirty[4] && !dut_temp_dirty[6])
+        |=> (dut_write_rejected && $stable(hiccup_base));
+
+endproperty
+
+a_hiccup_middle_alone_rejected: assert property (p_hiccup_middle_alone_rejected)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_hiccup_middle_alone_rejected: HICCUP_1 written alone, write_rejected=%0b hiccup_base %0d->%0d",
+      dut_write_rejected, $past(hiccup_base), hiccup_base));
+
+  end
+
+property p_clean_middle_alone_rejected;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && integrity_OK
+       && dut_temp_dirty[9] && !dut_temp_dirty[8] && !dut_temp_dirty[10])
+        |=> (dut_write_rejected && $stable(clean_run_target));
+
+endproperty
+
+a_clean_middle_alone_rejected: assert property (p_clean_middle_alone_rejected)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_clean_middle_alone_rejected: CLEAN_RUN_1 written alone, write_rejected=%0b clean_run_target %0d->%0d",
+      dut_write_rejected, $past(clean_run_target), clean_run_target));
+
+  end
+
+c_hiccup_middle_alone: cover property (@(posedge clk) disable iff (!rst_n)
+                         integrity_OK && dut_temp_dirty[5] && !dut_temp_dirty[4] && !dut_temp_dirty[6]);
+c_clean_middle_alone:  cover property (@(posedge clk) disable iff (!rst_n)
+                         integrity_OK && dut_temp_dirty[9] && !dut_temp_dirty[8] && !dut_temp_dirty[10]);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -6201,2 +6201,52 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests - gap closure: groups 1 of the reg_file gap decisions (the
+# middle byte of a multi-byte threshold written alone). The tests above are the
+# designer's and the AI-written tests before this block; this block holds the
+# tests added for the middle bytes HICCUP_1 (0x55) and CLEAN_RUN_1 (0x59). A
+# burst runs upward through the bank, so a transaction that reaches the middle
+# byte and no other byte of its register is a one-byte write at that address:
+# it cannot carry the write key, so it is a no_key refusal, and the only thing
+# that shows it was seen as touching the register is write_rejected going high.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def middle_byte_written_alone(dut):
+
+    """
+    Purpose: Closes gap group 1 (reg_file.743.AIM.503 and reg_file.745.AIM.504:
+             "some byte written" for hiccup_base or clean_run_target leaves out
+             the middle byte, so a transaction that writes only HICCUP_1 or
+             only CLEAN_RUN_1 is not seen as touching the register). Each row
+             first clears write_rejected with a keyed whole-bank write in S_OFF
+             (accepted, current values written back), then writes one byte at
+             0x55, or at 0x59, with no key. The model says no_key and sets
+             write_rejected; a design that does not see the middle byte as a
+             write leaves write_rejected low. The scoreboard sees STATUS bit 7
+             differ, and a_middle_byte_alone_rejected fires at the commit.
+             Each middle byte is written with two values, so a value that
+             happens to match the live byte is not the only case.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (description, address of the middle byte, value written)
+    middle_rows = [
+        ("HICCUP_1 alone",     0x55, 0x11),
+        ("HICCUP_1 alone, again with another value", 0x55, 0xE7),
+        ("CLEAN_RUN_1 alone",  0x59, 0x22),
+        ("CLEAN_RUN_1 alone, again with another value", 0x59, 0xB4),
+    ]
+
+    for description, address, value in middle_rows:
+        # clear write_rejected: a keyed whole-bank write-back in S_OFF is accepted
+        clear_data = [WRITE_KEY] + ai_bank_bytes(model)
+        await ai_threshold_row(dut, model, f"clear write_rejected before {description}", SUP_S_OFF,
+                               ADDR_WRITE_KEY, clear_data, "accepted")
+
+        await ai_threshold_row(dut, model, description, SUP_S_OFF, address, [value], "no_key")
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing has been simulated, so the new checks are untested. Two assumptions behind them need confirming in the gate run. First, dut_temp_dirty[5] and dut_temp_dirty[9] are set by a write to the middle byte even when the mutant's any-term misses it. If the mutant also stops marking dirty, the stimulus still shows the fault through write_rejected and the scoreboard, but the new assertions would not fire. Second, a one-byte write at 0x55 or 0x59 produces a commit pulse. A keyed write with only a middle byte cannot be built, because the key sits at 0x4F and the address auto-increments past the neighbouring bytes. The no_key route is therefore the only way to reach it. Nothing was edited in existing lines. The checker section was added just before endmodule and the tests were appended at the end of the test module.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 19 turns, 633817 in / 10301 out, $0.402

Testbench on the real RTL with the new checkers: survived, 210 SVA covers hit.
