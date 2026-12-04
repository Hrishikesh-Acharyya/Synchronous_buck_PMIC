# Gap closure for `reg_file` - 2026-12-04 - commit e083ad1

Scratch run: `2026-12-04_012634_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | unclosable | - |
| 2 | reg_file.619.BDL.1, reg_file.621.SDL.1, reg_file.909.SDL.1, reg_file.909.SIB.1, reg_file.910.SDL.1 | stimulus_added | reset_with_disable_key_armed (new cocotb test), ai_reset_in_frame: disable_armed is high before the reset and low after it, a_reset_values (existing, now with disable_armed high at the reset), a_snapshot_reset (existing) |

- group 1: The five mutants all need DISABLE_KEY armed while the host address is 0x40 (readback of 0x40), or armed while the address is 0x4F (the 570 mutant). The existing a_key_readbacks and a_control_bits_by_source already compare both key registers bit by bit, and key_registers_read_with_write_key_armed drives the write key armed at both addresses. The disable key is armed only by a write at 0x40, and the next write, to CONTROL at 0x41, always releases it. So from the ports no host write can have disable_armed high at address 0x40 or 0x4F: with the key at 0x40 the address has already moved on, and reaching 0x4F means passing 0x41. A checker for it could never fire. I did not write a test that only records whether the situation occurs, because it could not fail. I believe these five are equivalent under the legal bus protocol, which would be the designer's call, but I could not check this without the RTL. Stimulus needed: None can be written through the ports. It would take a way to hold disable_armed high while the address sits at 0x40 or 0x4F. A write to CONTROL always releases the key first.

- group 2: reset_mid_transaction_reg_file already puts the write key plus dirty bits, a pending disable (en_pending, wd_restored) and pending SCRATCH plus CONTROL into play at a reset. Its in_play lists omit disable_armed, and in the disable frame the CONTROL byte is strobed, which releases the key. So disable_armed was never high at a reset, and mutant reg_file.910.SDL could not show. The new test sends the frame from 0x40 as [disable key, CONTROL] and pulls rst_n three bits into the CRC. The key byte is strobed when the CONTROL byte completes and the CONTROL byte is still waiting, so disable_armed is high. The existing helper asserts it is non-zero before the reset and zero after it, and a_reset_values compares it while rst_n is low. Without the 'disable_armed <= 0' statement the key stays armed through reset and both fail. The other four mutants (619.BDL, 621.SDL, 909.SDL, 909.SIB) are covered by the existing group 2 test, which puts the write key, temp_dirty, scratch_pending and en_pending in play at a reset and asserts each is 0 afterwards. I did not add stimulus for them, and I cannot tell from here why they are still listed as surviving.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -2255,2 +2255,27 @@
     await scoreboard_check(dut, fresh_model)
     await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def reset_with_disable_key_armed(dut):
+
+    """
+    Purpose: Closes gap group 2 (reset with the DISABLE key armed). In
+             reset_mid_transaction_reg_file the disable frame carries a CONTROL
+             byte that has already reached reg_file when the reset comes, and
+             a CONTROL write releases the key, so disable_armed was never high
+             at a reset. Here the frame from 0x40 is [disable key, CONTROL]:
+             the key byte is strobed when the CONTROL byte completes, the
+             CONTROL byte waits for the CRC, and the reset is pulled three bits
+             into the CRC with disable_armed set. After the reset the key must
+             be disarmed. a_reset_values sees disable_armed while rst_n is low,
+             and ai_reset_in_frame checks it before the reset (high) and after
+             (low), then compares the registers with a fresh model.
+    """
+    failures_before = await start_test(dut)
+
+    await ai_reset_in_frame(dut, "reset with the disable key armed",
+                            ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
+                            False, ["disable_armed"])
+
+    await check_sva(dut, failures_before)
```

Agent's note: I changed only out/tb_additions/test_host_if.py. I appended one test, reset_with_disable_key_armed, at the end of the file, below the existing AI-written header. No existing line was touched and nothing was run. The test uses the existing ai_reset_in_frame helper. out/sva/reg_file_sva.sv is the unchanged copy that was already there, because the group 1 and group 2 checks already exist and the group 1 mutants cannot be reached by any checker. Group 1 is a possible equivalent: all five mutants need disable_armed high at address 0x40 or 0x4F, and a CONTROL write at 0x41 always releases the disable key, so I judged the situation unreachable through the ports. The designer may confirm this against the RTL; I did not request an RTL change. If the group 2 mutants other than 910 still survive after promotion, check the make close_mutate log. The existing tests should kill them, and the cause is not visible from the files I can read.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 12 turns, 599076 in / 11086 out, $0.495

Testbench on the real RTL with the new checkers: survived, 93 SVA covers hit.
