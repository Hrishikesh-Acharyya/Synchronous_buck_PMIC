# Gap closure for `reg_file` - 2026-12-04 - commit 721ab60

Scratch run: `2026-12-04_010440_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.570.AIM.269, reg_file.570.SDL.1, reg_file.570.STK.1, reg_file.570.CCS.1, reg_file.570.SIB.1, reg_file.571.AIM.311, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 | unclosable | - |

- group 1: out/ was an exact copy of ref/. ref already holds a_key_readbacks (p_key_readbacks) and the long-write test key_and_control_flags_third_pass, yet 570 SDL/STK/CCS/SIB and 571.AIM.311 still survive. I could not run anything, so I do not know why. The new test is cocotb-only, appended at the end under the existing AI header. It does the same 129-byte write from 0x4F, which arms the write key and passes 0x40 and then 0x4F. On every falling clk edge it reads spi_addr, spi_rdata and u_reg_file.unlock_armed and disable_armed. It asserts that 0x4F reads 1 with the write key armed. That kills the 570 SDL, STK, CCS and SIB mutants. It also asserts that 0x40 reads 0 with only the write key armed, which kills 571.AIM.311. It asserts that both situations were actually reached, so a stimulus that never gets there fails visibly. If the real design fails that assertion, the cause is the stimulus, not a checker. I added no checker lines. This check partly restates a_key_readbacks, but it runs through the wrapper nets and does not depend on the bind. DUT-side names to verify: u_reg_file.unlock_armed and u_reg_file.disable_armed.

- group 1: Not closable from the host side: 570.AIM.269 (0x4F reads set when only the disable key is armed) and 571.CID.1, 571.SDL.1, 571.STK.1, 571.CCS.1 (0x40 must read 1 with the disable key armed). Their faults show only if disable_armed is 1 while the address is 0x40 (or, for 570.AIM.269, 0x4F). disable_armed is set only by a key write at 0x40. The next write is at 0x41, and a CONTROL write always releases the key, as the model in reg_file_model.py and the contract in a_disable_key_falls_known_ways show. A transaction end, an abort or a timeout also releases it. So the key is never armed at 0x40 or 0x4F, and the readback of 0x40 is 0 whatever the bug. A checker for these would be dead code. Their equivalence is for the designer to confirm. If the RTL could be changed so the address wraps with the key kept, that would be an entry in rtl_change_requests.md.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -2005,2 +2005,66 @@
     await scoreboard_check(dut, model)
     await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def key_registers_read_with_write_key_armed(dut):
+
+    """
+    Purpose: Closes gap group 1 (key register readbacks, WRITE_KEY and
+             DISABLE_KEY with only the write key armed). The earlier rounds
+             relied on the bound a_key_readbacks alone and the mutants lived,
+             so this test also watches the readback itself, on every falling
+             clk edge, through the wrapper's own nets. One write of 129 bytes
+             from the write key 0x4F arms it; 114 bytes later the address
+             passes 0x40 and 129 bytes later 0x4F again, both with the write
+             key armed and the disable key not. There:
+               - 0x4F must read 1 (bit 0 is the write key, never the disable
+                 key and never constant 0)
+               - 0x40 must read 0 (the disable key is not armed: the write key
+                 must not show there)
+             The test fails if the address never reaches 0x4F with the key
+             armed, so the situation cannot go quietly undriven. The disable
+             key cannot be armed at 0x40 or 0x4F by any host write: the CONTROL
+             write at 0x41 always releases it, so that case has no stimulus.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # hits: samples seen with the address on a key register and the write key armed
+    hits = {"write_key_reg": 0, "disable_key_reg": 0}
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
+            if address == ADDR_WRITE_KEY and unlock_armed:
+                hits["write_key_reg"] += 1
+                if read_value != 0x01:
+                    errors.append(f"0x4F read {read_value:#04x} with the write key armed, expected 0x01")
+            if address == ADDR_DISABLE_KEY and unlock_armed and not disable_armed:
+                hits["disable_key_reg"] += 1
+                if read_value != 0x00:
+                    errors.append(f"0x40 read {read_value:#04x} with only the write key armed, expected 0x00")
+
+    cocotb.start_soon(watch_key_readbacks())
+
+    data = [WRITE_KEY] + [0x00] * 127 + [WRITE_KEY]
+    await spi_write(dut, ADDR_WRITE_KEY, data)
+    model.apply_write(ADDR_WRITE_KEY, data)
+    await ClockCycles(dut.clk, IDLE_CLKS)
+    watching[0] = False
+    await FallingEdge(dut.clk)
+
+    assert not errors, "key register readback wrong: " + "; ".join(errors[:4])
+    assert hits["write_key_reg"] > 0, "the address never reached 0x4F with the write key armed"
+    assert hits["disable_key_reg"] > 0, "the address never reached 0x40 with the write key armed"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: I did not run anything, so I don't know why these mutants survive. out/ was identical to ref/, and ref/ already has a_key_readbacks and the 129-byte write that should reach 0x4F and 0x40. The 129-byte write may not reach those addresses with the key armed, for example if the arm timer lapses or spi_slave's byte-count saturation (the 15-byte limit) stops the address advancing. The new test fails with a clear message if so. The two cocotb accesses to check are u_reg_file.unlock_armed and u_reg_file.disable_armed, plus the wrapper nets spi_addr and spi_rdata.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 10 turns, 313688 in / 10428 out, $0.452; attempt 2: 14 turns, 472554 in / 9434 out, $0.438; attempt 3: 16 turns, 667096 in / 16624 out, $0.551

Testbench on the real RTL with the new checkers: survived, 91 SVA covers hit.
