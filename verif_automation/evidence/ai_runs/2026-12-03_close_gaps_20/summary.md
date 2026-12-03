# Gap closure for `spi_slave` - 2026-12-03 - commit b06a30a

Scratch run: `2026-12-03_202835_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | spi_slave.170.CSK.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1 | stimulus_added | reset_restarts_idle_timeout |
| 2 | spi_slave.344.SIB.1, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.624.AIM.18 | unclosable | - |
| 3 | spi_slave.450.AIM.24 | stimulus_added | wdata_holds_between_strobes |

- group 1: The ref testbench already had reset_mid_transaction from an earlier run. I added reset_restarts_idle_timeout for the idle-counter reset branch (mutants 680/682). It cuts a command after 3 bits, leaves SCK idle for 70 clocks, pulls rst_n with CS_n low and releases it with CS_n still low. 43 clocks after release the slave must still be in S_CMD. A counter that kept its value through reset would reach S_DEAD early, which this test and a_dead_entered_at_boundary would both catch. I did not add a separate stimulus for the sck_d reset (mutants 170/172). I could not find a legal one: releasing reset with SCK high puts an SCK edge on the same clock as the CS fall, and I judged that risky for the real design. Those mutants may stay open. I could not run anything, so none of this is simulator-verified.

- group 2: No new test. The ref testbench already has framing_corners (SCK pulses with CS high, a stall right after CS fall, SCK stalled high, frames over 15 bytes), and its checker already has a_dead_entered_at_boundary and a_silence_forces_dead. I found nothing further I can add. A new mutant-killing check would have to restate those stimuli. An SCK edge on the same clock as a CS edge is forbidden by a_cs_moves_with_sck_low, which has no disable in force there, so driving it fails the real design. The 624.AIM.18 'placeholder' mutant has no description I can act on. If these mutants still survive, the designer should look at whether they are equivalent.

- group 3: Mutant 450.AIM.24 loads wdata from the delay line on the first data byte too. Directly after reset both wdata and the delay line are 0, so the existing test (first write only) cannot see it. The new test runs three writes (0x5A, 0x33, 0xC6) back to back. A falling-edge watcher records wdata at each wr_en strobe and fails if wdata changes on any clock without wr_en. In the second and third writes, wdata is the previous write's last byte and the delay line holds the previous frame's CRC, so the mutant would move wdata before the first strobe. The checker cannot see wdata because it is not a port of spi_slave_sva, so this is stimulus plus a testbench assertion. The sdio_out checks for the turnaround, S_DEAD and first-bit window (the other part of group 3's description) are already in the ref checker (a_miso_still_outside_read) and testbench (miso_first_bit_and_wdata).

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -1523,2 +1523,81 @@
 
     await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def wdata_holds_between_strobes(dut):
+
+    """
+    Purpose: Closes gap group 3, the wdata mutant (spi_slave.450.AIM.24): wdata
+             loaded from the delay line on EVERY data byte completion, the
+             first included, when nothing valid is held yet. After reset the
+             delay line and wdata are both 0, so a first write cannot show it;
+             here three writes run back to back, so at the start of the second
+             and third the held wdata is the last strobed byte of the write
+             before, while the delay line holds the previous frame's CRC. A
+             watcher samples wr_en and wdata on every falling clock and fails
+             if wdata ever differs from the value of the last strobe (0 before
+             any) on a clock without wr_en. Each write is read back too.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # held: wdata as of the last strobe; strays: (held, seen) pairs for any
+    #       clock without wr_en where wdata moved; watching: cleared before
+    #       the scoreboard, whose reads are not under test here
+    held = [0]
+    strays = []
+    watching = [True]
+
+    async def watch_wdata_hold():
+        while watching[0]:
+            await FallingEdge(dut.clk)
+            seen_value = int(dut.spi_wdata.value)
+            if int(dut.spi_wr_en.value) == 1:
+                held[0] = seen_value
+            elif seen_value != held[0]:
+                strays.append((held[0], seen_value))
+                held[0] = seen_value
+
+    cocotb.start_soon(watch_wdata_hold())
+
+    for write_value in (0x5A, 0x33, 0xC6):
+        dut._log.info(f"wdata hold: write of {write_value:#04x}")
+        await spi_write(dut, ADDR_SCRATCH, [write_value])
+        model.apply_write(ADDR_SCRATCH, [write_value])
+        await ClockCycles(dut.clk, IDLE_CLKS)
+
+    watching[0] = False
+    await FallingEdge(dut.clk)
+    assert not strays, f"wdata moved without a wr_en strobe: (held, seen) = {[(hex(a), hex(b)) for a, b in strays]}"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def reset_restarts_idle_timeout(dut):
+
+    """
+    Purpose: Closes gap group 1 for the SCK-idle counter's reset branch. A
+             command is cut after 3 bits and SCK is left idle for 70 clocks
+             (the timeout is 100), so the idle counter is part-way up when
+             rst_n is pulled with CS_n low. The slave is released from reset
+             with CS_n still low and must count the silence afresh: 43 clocks
+             later it must still be in S_CMD. An idle counter that kept its
+             value through reset would add its 70 clocks to those 43 and send
+             the slave to S_DEAD early (a_dead_entered_at_boundary also sees
+             the early entry). The later CS_n rise must abort exactly once.
+    """
+    failures_before = await start_test(dut)
+
+    await ai_open_frame(dut)
+    await ai_send_bits(dut, ai_bits(build_write_frame(ADDR_SCRATCH, [0x5A]))[:3])
+    await Timer(70 * CLK_PERIOD_NS, units="ns")
+    part_state = int(dut.u_spi_slave.spi_state.value)
+    assert part_state == S_CMD, f"idle: spi_state = {part_state} after 70 silent clocks, expected {S_CMD}"
+
+    await ai_reset_cycle(dut, "reset with the idle counter part-way up")
+    await ai_cs_low_aftermath(dut, "reset with the idle counter part-way up")
+
+    await check_sva(dut, failures_before)
```

Agent's note: The previous run wrote nothing. This run writes only out/tb_additions/test_host_if.py, with no change to the checker. The file is the ref testbench copied whole, with two tests appended under the existing AI header: wdata_holds_between_strobes and reset_restarts_idle_timeout. I had no copy tool, so I retyped the file and kept trailing-whitespace lines as grep reported them. If the gate reports a changed existing line, whitespace is the first place to look. I changed no RTL and could not run a simulation. Both new tests rely on assumptions about the RTL that I could not check. wdata_holds_between_strobes assumes wdata changes only on a clock with wr_en. reset_restarts_idle_timeout assumes the idle counter keeps running in S_CMD from release. If either fails on the real design, drop that test rather than loosen it. The header title line still says groups 1, 2, 3, 4. I did not edit it, to keep the insert-only rule.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 7 turns, 150780 in / 2945 out, $0.28; attempt 2: 11 turns, 509655 in / 40639 out, $0.848

Testbench on the real RTL with the new checkers: survived, 71 SVA covers hit.
