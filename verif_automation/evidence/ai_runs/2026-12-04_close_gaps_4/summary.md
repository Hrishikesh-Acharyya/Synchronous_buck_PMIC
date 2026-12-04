# Gap closure for `reg_file` - 2026-12-04 - commit 1ff00e8

Scratch run: `2026-12-04_013334_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | stimulus_added | a_key_readbacks (existing), a_status_flag_bits (existing), key_registers_read_in_short_key_frames watcher: 0x40 reads disable_armed, 0x4F reads unlock_armed |
| 2 | reg_file.910.SIB.1, reg_file.911.SDL.1, reg_file.911.SIB.1, reg_file.912.SDL.1, reg_file.912.SIB.1 | stimulus_added | a_reset_values (existing), a_snapshot_reset (existing), reset_with_enable_pending_and_write_key: en_pending, unlock_armed and temp_dirty are non-zero before the reset and zero after it |

- group 1: The checker side is already in the repo (a_key_readbacks compares rdata with {7'b0, disable_armed} at 0x40 and {7'b0, unlock_armed} at 0x4F on every clock), so the work is stimulus. I appended key_registers_read_in_short_key_frames. It sends frames where the key is the only or last data byte: the disable key alone at 0x40, as the second byte from 0x3F, the write key alone at 0x4F, as the second byte from 0x4E, and the disable key followed by CONTROL. In these frames no CONTROL write follows the key to release it. A falling-edge watcher compares rdata with the armed flags whenever the address is 0x40 or 0x4F, so a missing or zeroed 0x40 case, a swap of its two operands, or a 0x4F readback that also follows disable_armed would fail. I could not run anything, and I do not know whether the slave leaves spi_addr on 0x40 or 0x4F while the disable key is armed, so the test logs those hit counts and does not assert them. If the address is always already past 0x40/0x4F when disable_armed rises, mutants 571.* and 570.AIM.269 cannot be killed from the port side. The earlier rounds' comment says the same: the CONTROL write at 0x41 always releases the key.

- group 2: I appended reset_with_enable_pending_and_write_key. It reuses ai_reset_in_frame, with one frame that leaves en_pending (CONTROL enable at 0x41), unlock_armed (write key at 0x4F, reached through 13 unmapped bytes) and dirty threshold bits pending together. The reset comes three bits into the CRC. The test asserts each flag is non-zero just before the reset, then zero after it, and a_reset_values checks them while rst_n is low. It runs once with the veto held and once after the watchdog has released. A reset that does not clear unlock_armed or en_pending, or that clears the wrong register (910, 911 and 912 SIB/SDL), fails these checks. Reset tests for the disable key and for SCRATCH/CONTROL pending already exist in the repo (reset_mid_transaction_reg_file and reset_with_disable_key_armed).

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -2280,2 +2280,110 @@
 
     await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def key_registers_read_in_short_key_frames(dut):
+
+    """
+    Purpose: Closes gap group 1 (DISABLE_KEY and WRITE_KEY readbacks with a
+             key armed), third attempt. The earlier tests only reach the key
+             registers with the write key armed. Here the key byte is the
+             LAST (or only) data byte of the frame, so the key is armed while
+             the frame waits for its CRC and the address may still be on a key
+             register, with no CONTROL write after it to release the disable
+             key. Frames: the disable key alone at 0x40, the disable key as
+             the second byte from 0x3F, the write key alone at 0x4F, the
+             write key as the second byte from 0x4E, and the disable key at
+             0x40 followed by CONTROL. A falling-edge watcher compares the
+             readback with the armed flags on every clock the address is 0x40
+             or 0x4F: 0x40 must read disable_armed alone and 0x4F must read
+             unlock_armed alone. It counts the clocks where the disable key
+             was armed on a key register; whether any occur is logged, not
+             asserted, because the slave decides when the address moves. The
+             bound a_key_readbacks checks the same on every clock.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # hits: samples seen with the address on a key register and a key armed
+    hits = {"disable_at_0x40": 0, "disable_at_0x4F": 0, "write_at_0x4F": 0}
+    errors = []
+    watching = [True]      # a one-item list, so the watcher below can stop
+
+    async def watch_key_readbacks():
+        while watching[0]:
+            await FallingEdge(dut.clk)
+            address = int(dut.spi_addr.value)
+            if address not in (ADDR_WRITE_KEY, ADDR_DISABLE_KEY):
+                continue
+            unlock_armed  = int(dut.u_reg_file.unlock_armed.value)
+            disable_armed = int(dut.u_reg_file.disable_armed.value)
+            read_value    = int(dut.spi_rdata.value)
+            if address == ADDR_DISABLE_KEY:
+                if disable_armed:
+                    hits["disable_at_0x40"] += 1
+                if read_value != disable_armed:
+                    errors.append(f"0x40 read {read_value:#04x} with disable_armed={disable_armed}")
+            else:
+                if disable_armed:
+                    hits["disable_at_0x4F"] += 1
+                if unlock_armed:
+                    hits["write_at_0x4F"] += 1
+                if read_value != unlock_armed:
+                    errors.append(f"0x4F read {read_value:#04x} with unlock_armed={unlock_armed} disable_armed={disable_armed}")
+
+    cocotb.start_soon(watch_key_readbacks())
+
+    # (description, start address, data bytes)
+    key_frames = [
+        ("disable key alone at 0x40",            ADDR_DISABLE_KEY,     [DISABLE_KEY]),
+        ("disable key second byte from 0x3F",    ADDR_DISABLE_KEY - 1, [0x00, DISABLE_KEY]),
+        ("write key alone at 0x4F",              ADDR_WRITE_KEY,       [WRITE_KEY]),
+        ("write key second byte from 0x4E",      ADDR_WRITE_KEY - 1,   [0x00, WRITE_KEY]),
+        ("disable key then CONTROL",             ADDR_DISABLE_KEY,     [DISABLE_KEY, 0x01]),
+    ]
+
+    for description, address, data in key_frames:
+        dut._log.info(f"key frame: {description}")
+        await spi_write(dut, address, data)
+        model.apply_write(address, data)
+        await ClockCycles(dut.clk, IDLE_CLKS)
+
+    watching[0] = False
+    await FallingEdge(dut.clk)
+    dut._log.info(f"key register samples with a key armed: {hits}")
+
+    assert not errors, "key register readback wrong: " + "; ".join(errors[:4])
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def reset_with_enable_pending_and_write_key(dut):
+
+    """
+    Purpose: Closes gap group 2 (reset in the middle of a transaction), second
+             attempt. One frame leaves three kinds of pending state at once:
+             an enable written to CONTROL 0x41 (en_pending), then 13 unmapped
+             bytes to the write key at 0x4F (unlock_armed) and three threshold
+             bytes (dirty bits). The reset is pulled three bits into the CRC,
+             after a baseline that left the veto held and the timestamp
+             snapshot non-zero. A reset that leaves any one of the three
+             alone shows as a flag still high afterwards, and a_reset_values
+             sees the same registers while rst_n is low. The frame is then
+             repeated once after a baseline whose watchdog has expired
+             (wd_restored set, spi_enable high), so the reset also meets
+             that state.
+    """
+    failures_before = await start_test(dut)
+
+    await ai_reset_in_frame(dut, "reset with enable pending, write key armed and dirty bits",
+                            ADDR_CONTROL, [0x01] + [0x00] * 13 + [WRITE_KEY, 0x05, 0x07, 0x02],
+                            False, ["en_pending", "unlock_armed", "temp_dirty"])
+
+    await ai_reset_in_frame(dut, "same frame, released watchdog",
+                            ADDR_CONTROL, [0x01] + [0x00] * 13 + [WRITE_KEY, 0x05, 0x07, 0x02],
+                            True, ["en_pending", "unlock_armed", "temp_dirty"])
+
+    await check_sva(dut, failures_before)
```

Agent's note: The out/ files started out identical to the repo's, which already holds three rounds of group 1 and group 2 checkers and tests. This run adds only two cocotb tests, appended at the end of out/tb_additions/test_host_if.py, below the existing AI-written header. I did not change out/sva/reg_file_sva.sv, because the checks for these gaps (a_key_readbacks, a_status_flag_bits, a_reset_values, a_snapshot_reset) are already there and what was missing was stimulus. I could not run anything, so neither test is simulated. Both use only helpers the file already has: ai_reset_in_frame, the same falling-edge watcher pattern as the earlier key test, spi_write, RegfileModel and scoreboard_check. They write nothing to the DUT and read internal signals only. The main risk is group 1's 0x40 and 0x4F cases. They can only be killed if the slave keeps spi_addr on 0x40 or 0x4F while disable_armed is set. The designer's decision on mutants 570.AIM.269 and 571.* should rest on the new test's logged hit counts: if disable_at_0x40 and disable_at_0x4F are both 0, those mutants are equivalent at the ports. Group 2 relies on the earlier reset tests also being promoted.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 9 turns, 237879 in / 5612 out, $0.348; attempt 2: 10 turns, 243630 in / 9360 out, $0.358; attempt 3: 11 turns, 421374 in / 13720 out, $0.494

Testbench on the real RTL with the new checkers: survived, 93 SVA covers hit.
