# Gap closure for `spi_slave` - 2026-12-03 - commit 3b4ba9e

Scratch run: `2026-12-03_183614_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | spi_slave.170.CSK.1, spi_slave.170.BDL.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.173.SDL.1, spi_slave.214.CSK.1, spi_slave.216.SDL.1, spi_slave.412.SDL.1, spi_slave.413.SDL.1, spi_slave.413.CST.1, spi_slave.544.CSK.1, spi_slave.544.BDL.1, spi_slave.547.SDL.1, spi_slave.547.SIB.1, spi_slave.548.SDL.1, spi_slave.548.SIB.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1, spi_slave.761.CSK.1, spi_slave.761.SIB.1, spi_slave.761.BDL.1, spi_slave.763.SDL.1, spi_slave.764.SDL.1 | needs_stimulus | - |
| 2 | spi_slave.344.SIB.1, spi_slave.344.SIB.2, spi_slave.355.CTD.2, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.502.SIB.2, spi_slave.624.AIM.18, spi_slave.691.DLY.1, spi_slave.691.SIB.1, spi_slave.693.CST.1, spi_slave.697.AIM.51, spi_slave.697.SIB.1, spi_slave.697.SIB.3 | needs_stimulus | - |
| 3 | spi_slave.450.AIM.24, spi_slave.576.AIM.63, spi_slave.573.CSK.1, spi_slave.573.CTD.2, spi_slave.573.CTN.2, spi_slave.573.ROR.2, spi_slave.573.CST.1, spi_slave.573.BDL.1, spi_slave.580.AIM.38, spi_slave.580.AIM.48, spi_slave.576.SDL.1, spi_slave.576.STK.1, spi_slave.576.STK.2, spi_slave.576.VNG.1, spi_slave.576.BSL.1, spi_slave.580.CSK.2 | checker_written | a_miso_still_outside_read, c_miso_quiet_antecedent, c_miso_quiet_turn, c_miso_quiet_dead |
| 4 | spi_slave.779.AIM.16 | needs_stimulus | - |

- group 1: a_outputs_idle_in_reset already checks every output (state, oe, out, wr_en, rd_first, rd_byte_done, integrity_ok, txn_abort, addr) while rst_n is low, and the other checks cover the state after release. It would fire on every reset-value mutant listed, but only if a reset occurs during an operation. The testbench resets once at time 0 with the bus idle, so every reset register already holds its reset value. No checker can see these faults until reset is driven mid-operation. The testbench is a cocotb folder, so I can't insert stimulus. Stimulus needed: In the cocotb test, assert rst_n low in the middle of a write (after the command and at least one data byte, SCK mid-byte). Do the same in the middle of a read data byte with MISO driven high. Release reset with CS still low, and also do one with CS high. Hold reset for several clk cycles. Keep sampling all outputs during reset and for a few clocks after release. Then run a complete good write and a complete read, so any wrongly retained state (wdata, idle_counter, integrity_ok, txn_abort, sck_d/cs_n_d) shows up.

- group 2: The existing checks would fail on these faults if the situations were driven: a_cs_moves_with_sck_low, a_dead_entered_at_boundary, a_silence_forces_dead, and the cs_fall, framing and state-entry properties. The testbench never drives an SCK edge on the same clock as a CS edge, SCK toggling while CS is high, a frame longer than 15 bytes, or SCK stalled high. A new checker would only repeat those rules, and the testbench is cocotb, so I can't add the stimulus. Any 'saturating byte counter' check would restate what the stimulus does, not check the design. Stimulus needed: (a) Drive SCK rise and CS fall/rise on the same clk edge, in both orders, and one SCK edge one clk after CS rise/fall. (b) Toggle SCK several times while CS is high, then start a normal frame and check it is unaffected. (c) Send a write or read burst of at least 17 bytes, so byte_count passes 15 and wraps if it isn't saturating. (d) Stall SCK high mid-byte for more than SCK_IDLE_TIMEOUT_CLKS+2 clks, and stall it low too. Check that S_DEAD is entered at exactly the boundary in both cases. Also keep SCK high for a long time right after a rising edge and after a late edge, to test that a high level alone doesn't re-arm the timer. Run this with the shrunken timeout.

- group 3: a_miso_still_outside_read requires sdio_out to be stable whenever the FSM has been in S_CMD, S_WRITE, S_TURN or S_DEAD for the last two clocks. The one exception is the clock after the last SCK fall of the turnaround byte, where the first read bit is launched. If the MISO load/shift logic also runs in the turnaround byte (580.AIM.38), in S_DEAD (580.AIM.48), or in all states (580.CSK.2), sdio_out moves at a wrong fall whenever the shift register is non-zero. The same goes for a load at the wrong bit count in S_TURN (573.CTD.2/CTN.2/ROR.2/CST.1). The two-clock settle is there so a transition clock is never judged. I did not run it. The assumption that sdio_out holds still in S_CMD, S_WRITE, S_TURN and S_DEAD comes from the header and the existing MISO checks, not from the RTL. If the RTL clears sdio_out on state entry later than two clocks after, this assertion will fail on the real design and the gate will reject it. Not closed by this checker: 573.CSK.1 and 573.BDL.1 (the load never happens), 576.* (the launched bit's value) and 450.AIM.24 (wdata). They need `rdata` or `wdata`, which are not checker ports, and the stimulus drives only addresses the scoreboard already checks. Those are value claims, so I wrote a port request in out/pkg_request.md for dut_rdata and dut_wdata and left them open. Stimulus needed: For the group-3 mutants that remain, the cocotb scoreboard must read the first MISO bit after the turnaround and compare it with the register's MSB. Use a register whose MSB differs from the last bit of the previous read. Read it right after a read that was aborted mid-byte, so tx_shift holds old data. Also run a read that times out (stall SCK) in S_READ and then keeps clocking, so the S_DEAD shift mutant can show.

- group 4: integrity_ok depends on a CRC-8 the checker file leaves to the scoreboard's independent model. The polynomial and init value are not in the checker or the shared helpers. A checker that recomputes the CRC would have to guess them, and a wrong guess would fail the real design. So the 'top bit ignored' mutant can only be killed by a frame whose remainder is 0x80 together with the scoreboard's integrity_ok comparison. The testbench is cocotb, so I can't insert that frame. Stimulus needed: Send a write whose data bytes make the CRC remainder (before the CRC byte is appended) 0x80, so the sent CRC byte is the correct one with the top bit set. Expect integrity_ok. Also send the same frame with CRC byte 0x00, which must give txn_abort and no commit. A run with the remainder 0x80 and a wrong CRC (e.g. 0x00) must not commit.

## Checker additions

```diff
--- a/sva/telemetry/spi_slave_sva.sv
+++ b/sva/telemetry/spi_slave_sva.sv
@@ -1025,4 +1025,67 @@
 */
 
+// Gap closure: groups 3 of the spi_slave gap decisions
+
+// chk_quiet_state: the FSM is in a state where MISO is not being shifted -
+//                  command, write, turnaround or poisoned S_DEAD
+logic chk_quiet_state;
+
+// chk_turn_last_fall: the one falling SCK edge outside S_READ where MISO may
+//                     change - the last fall of the turnaround byte, where the
+//                     first read bit is launched
+logic chk_turn_last_fall;
+
+assign chk_quiet_state    = (dut_spi_state == S_CMD) || (dut_spi_state == S_WRITE) ||
+                            (dut_spi_state == S_TURN) || (dut_spi_state == S_DEAD);
+assign chk_turn_last_fall = (dut_spi_state == S_TURN) && !sck && sck_q && (chk_bit_count == 3'd7);
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 10 (closes gap group 3):
+         MISO does not move outside S_READ. Group 5 lets sdio_out change after
+         any falling SCK edge, and checks it only while sdio_oe is high, so
+         the MISO shift logic running in the turnaround byte, in S_DEAD or
+         in the command and write bytes passes unseen.
+           - While the FSM has been in command, write, turnaround or S_DEAD
+             for the last two clocks, sdio_out is stable, except in the
+             clocks after the last falling edge of the turnaround byte,
+             where the first read bit is launched. Two settled clocks are
+             required so a transition into the state is never judged.
+         Whether the launched bit is the right one is an M claim that needs
+         rdata; see out/pkg_request.md.
+*/
+
+property p_miso_still_outside_read;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n, 2) && $past(chk_quiet_state) && $past(chk_quiet_state, 2) &&
+     !$past(chk_turn_last_fall) && !$past(chk_turn_last_fall, 2))
+        |-> $stable(sdio_out);
+
+endproperty
+
+a_miso_still_outside_read: assert property (p_miso_still_outside_read)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_miso_still_outside_read: sdio_out went %0b -> %0b in state %0d with no turnaround launch",
+      $past(sdio_out), sdio_out, $past(dut_spi_state)));
+
+  end
+
+c_miso_quiet_antecedent: cover property (@(posedge clk) disable iff (!rst_n)
+                             $past(rst_n, 2) && $past(chk_quiet_state) && $past(chk_quiet_state, 2) &&
+                             !$past(chk_turn_last_fall) && !$past(chk_turn_last_fall, 2));
+c_miso_quiet_turn:       cover property (@(posedge clk) disable iff (!rst_n)
+                             $past(rst_n, 2) && ($past(dut_spi_state) == S_TURN) &&
+                             ($past(dut_spi_state, 2) == S_TURN) &&
+                             !$past(chk_turn_last_fall) && !$past(chk_turn_last_fall, 2));
+c_miso_quiet_dead:       cover property (@(posedge clk) disable iff (!rst_n)
+                             $past(rst_n, 2) && ($past(dut_spi_state) == S_DEAD) &&
+                             ($past(dut_spi_state, 2) == S_DEAD));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

dut_rdata (logic [7:0], spi_slave's rdata input) and dut_wdata (logic [7:0], spi_slave's wdata output) as new dut_ prefixed checker ports with bind_sva.sv lines. This would let the checker compare the launched first read bit and later bits with rdata[7], and check that wdata only changes as a strobe byte is released. Details are in out/pkg_request.md. No sva_pkg.sv change is needed.

Agent's note: I wrote the checker and the request file, but I couldn't compile or run anything here, so the new assertion is unverified. Only group 3 got a checker (a_miso_still_outside_read, in a closure section after group 9, with covers); groups 1, 2 and 4 are needs_stimulus. The testbench is a cocotb folder (ref/tb/host_if), so rule 8 doesn't allow me to add stimulus, and no checker could kill those mutants without it. The checker rests on one assumption about the RTL, which the gate will test: sdio_out is stable in S_CMD, S_WRITE, S_TURN and S_DEAD once the state has held for two clocks, apart from the launch after the turnaround's last fall. If the RTL clears or reloads sdio_out later than that, the assertion will fail and the gate will reject the run. The cover c_miso_quiet_dead needs S_DEAD to last at least two clocks, which the timeout stimulus should give. I made no change to existing lines (the copy preserves everything above the closure section). The 576.*, 573.CSK.1, 573.BDL.1 and 450.AIM.24 mutants stay open pending approval of the dut_rdata and dut_wdata ports.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 8 turns, 128747 in / 30130 out, $0.535

Testbench on the real RTL with the new checkers: survived, 71 SVA covers hit.
