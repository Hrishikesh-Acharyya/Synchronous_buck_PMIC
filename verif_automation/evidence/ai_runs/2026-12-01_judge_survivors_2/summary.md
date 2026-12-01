# Judgement of surviving mutants - 2026-12-01 - commit f47e81d

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 95; passed lint and sent to triage: 95; judged: 95; judged equivalent with high confidence: 31; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_spi_slave | 40 | ok | 19 judged equivalent (high confidence) |
| 002_spi_slave | 40 | ok | 12 judged equivalent (high confidence) |
| 003_spi_slave | 15 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

- `spi_slave.275.SDL.1`: spi_state_next is already defaulted to spi_state at line 251, so the S_IDLE arm assigning S_IDLE to itself is redundant.
- `spi_slave.280.SDL.1`: The default at line 251 already holds spi_state, so the S_WRITE self-assignment is redundant.
- `spi_slave.286.SDL.1`: The default at line 251 already holds spi_state, so the S_READ self-assignment is redundant.
- `spi_slave.288.CID.1`: Without the S_DEAD item, S_DEAD falls to default at line 289, which also assigns S_DEAD, so the result is identical.
- `spi_slave.288.SDL.1`: The default at line 251 already holds spi_state, so S_DEAD stays S_DEAD without the explicit assignment.
- `spi_slave.289.ENM.1`: The default branch (line 289) is only taken for the unreachable encodings 110 and 111, so changing its target to S_IDLE has no effect.
- `spi_slave.289.SDL.1`: The default branch only runs for encodings 110 and 111, which cannot be reached: spi_state resets to IDLE and next-state only produces enum values.
- `spi_slave.339.CST.1`: The reset value of bit_count is overwritten by the cs_fall clear (line 346) before any observable use, and S_IDLE ignores it.
- `spi_slave.339.SDL.1`: bit_count is internal and is cleared at line 346 on cs_fall before any state or check that reads it. cs_rise, S_TURN and S_READ cannot occur without a prior cs_fall after reset.
- `spi_slave.340.CST.1`: The reset value of byte_count is replaced by the cs_fall clear at line 347 before the only reader, the cs_rise check at line 778.
- `spi_slave.340.SDL.1`: byte_count is read only in the cs_rise check (line 778), which needs an earlier cs_fall that clears it (line 347).
- `spi_slave.407.CST.1`: The reset value of rx_shift is fully overwritten by the 7 shifts before the first rx_byte use at a byte_done, so a 7'h1 reset cannot show.
- `spi_slave.407.SDL.1`: rx_shift is not a port. It is read only in rx_byte on byte_done, which happens at the 8th counted rise after cs_fall, by which time 7 rises have already shifted it (line 427), so the reset value is gone.
- `spi_slave.408.CST.1`: The reset value of rw is replaced by the cs_fall clear at line 434 before the only read at cs_rise (line 774).
- `spi_slave.408.SDL.1`: rw is internal and is cleared on every cs_fall (line 434). It is read only at cs_rise (line 774), which needs a prior cs_fall since reset, so its reset value is never used.
- `spi_slave.410.CST.1`: The reset value of held_data is never read: line 452 is gated by held_valid, which is only set together with the load at line 457.
- `spi_slave.410.SDL.1`: held_data is internal. It reaches wdata (line 452) only when held_valid is set, and held_valid is set at line 458 together with the held_data load at line 457.
- `spi_slave.411.CST.1`: A reset value of 1 is cleared at cs_fall (line 433) before S_WRITE can read it. S_WRITE needs S_CMD, which needs cs_fall.
- `spi_slave.411.SDL.1`: held_valid is read only in S_WRITE (line 450), and every transaction clears it at cs_fall (line 433) before S_WRITE can be entered, so its reset value is never used.
- `spi_slave.497.CSK.1`: crc is read only in BLOCK 9 at cs_rise (line 779), and cs_n_d resets to 1 (line 173), so every cs_rise follows a cs_fall. Line 502 clears crc on that cs_fall, which beats sck_rise, so the reset value of crc is never observed.
- `spi_slave.499.CST.1`: Reset value 1 is overwritten by the cs_fall clear (line 504) before any cs_rise can consume crc at line 779. cs_n_d resets to 1, so cs_rise cannot occur without a prior cs_fall.
- `spi_slave.499.SDL.1`: Same argument as the line 497 mutant. crc only reaches integrity_ok/txn_abort at cs_rise, always after a cs_fall has cleared it at line 504. Its value after reset is never used.
- `spi_slave.546.CST.1`: Reset value of tx_shift is always overwritten by the S_TURN load (line 575) and the S_READ bit_count==0 reload (line 587) before line 596 can read it. It never reaches a port.
- `spi_slave.546.SDL.1`: tx_shift reaches sdio_out only via line 596, in S_READ with bit_count != 0. S_READ is entered only through S_TURN, whose load at line 575 happens first. Even that load is overwritten by the bit_count==0 reload at line 587 on the first fall in S_READ, so the reset value is never observed.
- `spi_slave.575.AIM.42`: The turn-time tx_shift load is overwritten by the bit_count==0 reload at line 587 on the first sck_fall after the turnaround's 8th rise, before any shift at line 595/596 reads it. sdio_out comes from line 576, which is unchanged.
- `spi_slave.575.SDL.1`: tx_shift loaded at the turn is overwritten by the bit_count==0 reload (line 587) on the first fall in S_READ, before line 595/596 reads it. sdio_out is set by line 576, which is unchanged.
- `spi_slave.575.STK.1`: The turn-time tx_shift value is never read. Line 587 reloads tx_shift on the first S_READ fall (bit_count==0) before any shift consumes it, and sdio_out is untouched.
- `spi_slave.575.STK.2`: The all-ones tx_shift from the turn load is overwritten at line 587 before line 596 can read it. Nothing else consumes tx_shift, so no port changes.
- `spi_slave.575.VNG.1`: The inverted tx_shift from the turn load is overwritten by the S_READ bit_count==0 reload at line 587 before any shift uses it. sdio_out comes from line 576, which is unchanged.
- `spi_slave.595.CST.1`: Falls inside a byte occur at bit_count 1..7, giving 7 shifts after the reload. A bit inserted at position 0 needs 7 shifts to reach position 6, which line 596 would read on an eighth fall. Line 587 reloads tx_shift at bit_count 0 first, so the inserted bit is never output.
- `spi_slave.683.SDL.1`: sck_timeout is internal and used only at line 265, gated by spi_state != S_IDLE. Async reset forces spi_state to S_IDLE, so a held or unknown sck_timeout during reset is ignored. The next clock after release sets it to 0 at line 689.

## Judged a real gap - the edit changes behaviour and no test noticed

- `spi_slave.170.BDL.1` (medium): An empty reset branch (line 170) leaves sck_d/cs_n_d stale through reset instead of 0/1, which can create or hide edges on the first clock after reset.
- `spi_slave.170.CSK.1` (medium): Line 170 never taking reset means sck_d/cs_n_d keep sampling sck/cs_n during reset instead of holding 0/1. The first post-reset edges can differ, and a one-clock shift in idle_counter (line 697) would move the timeout.
- `spi_slave.172.CST.1` (medium): sck_d resets to 1, so if sck is low or high at reset release a spurious sck_fall or no sck_rise appears. That can change idle_counter timing (line 697) and edge-driven behaviour.
- `spi_slave.172.SDL.1` (medium): sck_d is no longer reset, so a stale or X value can fake a sck_rise or sck_fall on the first clock after reset. That can reset idle_counter (line 697) and shift the timeout by a clock.
- `spi_slave.173.SDL.1` (medium): cs_n_d is no longer reset to 1, so after reset mid-transaction the cs_fall that restarts the frame can be missed or faked, changing the FSM state and counters.
- `spi_slave.214.CSK.1` (high): spi_state never resets, so it follows spi_state_next during reset and can stay out of S_IDLE. That changes sdio_oe (line 564) and the end-of-transaction pulses.
- `spi_slave.216.SDL.1` (high): spi_state is not reset to S_IDLE, so a reset in S_READ or S_WRITE leaves the old state or X. That affects sdio_oe and the commit behaviour.
- `spi_slave.259.SIB.2` (medium): Whenever cs_n is high and cs_rise is not, cs_n_d is also high, so the state is already S_IDLE. This holds because cs_rise forces IDLE, cs_fall needs cs_n low, and sck_timeout (line 265) is only set while cs_n is low, so it can only meet cs_n high in the cs_rise cycle. Forcing IDLE there changes nothing, and cs_fall (checked first) is unaffected.
- `spi_slave.265.CTD.2` (medium): sck_timeout needs cs_n low for about 100k clocks, and cs_fall at line 253 moves S_IDLE to S_CMD at once. S_IDLE with a timeout pending is therefore never reached; a timeout meeting cs_n high is the cs_rise cycle, where line 259 wins.
- `spi_slave.337.BDL.1` (medium): With an empty reset the counters keep stale values, but cs_fall (line 344) clears them before any use. S_IDLE does not use them, and byte_done there has no effect, so nothing observable depends on the reset value.
- `spi_slave.337.CSK.1` (medium): bit_count and byte_count are not ports and are cleared at every cs_fall (line 344). Every use needs a prior cs_fall, since cs_rise needs cs_n_d low and the states that read them come after S_CMD, so their post-reset value cannot be seen.
- `spi_slave.344.SIB.1` (medium): Clearing on cs_n high instead of the cs_fall pulse means a sck_rise in the cs_fall cycle is counted instead of cleared. bit_count and byte_count then start off by one.
- `spi_slave.344.SIB.2` (high): Clearing on cs_rise leaves the counters free to count SCK edges while CS is high. They then start the next transaction nonzero, which changes byte_done, FSM transitions and the length and boundary check.
- `spi_slave.355.CTD.2` (high): Without saturation byte_count wraps after 15 bytes. A long write can then look shorter than three bytes (line 778) and give txn_abort instead of integrity_ok.
- `spi_slave.412.SDL.1` (high): wr_en is an output. Without its reset it can stay 1 or X through reset, and it drives the addr increment at line 423.
- `spi_slave.413.CST.1` (high): wdata is an output and now resets to 8'h01 instead of 0, which is visible at the port until the first write.
- `spi_slave.413.SDL.1` (high): wdata is an output port and is no longer reset to 0, so it keeps its stale or X value after reset.
- `spi_slave.431.SIB.1` (medium): Gating on cs_n high changes line 431: the cs_fall cycle is no longer exclusive. A byte_done in the cs_rise cycle (sck_rise coinciding with CS rising, which the header does not rule out) is now skipped, dropping a wr_en release or an address increment.
- `spi_slave.431.SIB.2` (medium): Clearing held_valid and rw on cs_rise rather than cs_fall changes which cycles run the byte_done branch. A byte_done coinciding with cs_rise or cs_fall is handled differently, which can change wr_en or addr.
- `spi_slave.450.AIM.24` (high): wdata is an output, and the mutant loads it from held_data on the first data byte, when held_valid is 0. wdata then shows stale or reset data without a wr_en.
- `spi_slave.477.EDG.1` (medium): The CRC block moves to the falling clk edge, so crc is updated half a cycle early. If sck_rise and cs_rise share a cycle, the line 779 check sees the updated crc and the result can differ.
- `spi_slave.502.SIB.1` (medium): crc is now cleared whenever cs_n is high instead of on the cs_fall pulse. If sck_rise coincides with cs_fall, the original ignores that bit but the mutant folds it into crc, so CRC and integrity_ok can differ.
- `spi_slave.502.SIB.2` (high): crc is cleared at cs_rise instead of cs_fall. SCK activity while CS is high still updates crc (no cs gating at line 507), and nothing clears it at the start of the next transaction, so the CRC check at line 779 can change.
- `spi_slave.544.BDL.1` (high): Reset does nothing to tx_shift, sdio_out or sdio_oe. A stale sdio_out or sdio_oe is visible at the ports after a reset during a read.
- `spi_slave.544.CSK.1` (high): Reset no longer clears sdio_out, sdio_oe or tx_shift. A reset in mid-read leaves sdio_out stale on the port, and sdio_oe can follow the else logic during reset.
- `spi_slave.547.SDL.1` (high): sdio_out is a port and is no longer cleared by reset. A reset after a 1 was driven leaves sdio_out high until the next load.
- `spi_slave.547.SIB.1` (high): sdio_out loses its reset clear (sdio_oe is just cleared twice). The stale sdio_out value after reset is visible on the port.
- `spi_slave.548.SDL.1` (high): sdio_oe is held rather than cleared while rst_n is low. A reset during S_READ leaves the output enable high during reset, which is visible at the port.
- `spi_slave.548.SIB.1` (high): sdio_oe is no longer cleared on reset, and sdio_out is cleared twice. A reset during S_READ leaves sdio_oe high while reset is asserted.
- `spi_slave.573.BDL.1` (high): The body is emptied, so sdio_out is not loaded at the end of the turnaround. This is the same as never taking the branch, and the port differs in the window before the S_READ reload.
- `spi_slave.573.CSK.1` (high): The turnaround load never runs, so sdio_out (line 576) does not take rdata[7]. The port differs in the window after the turn byte ends and sdio_oe is already high.
- `spi_slave.573.CST.1` (high): The load happens at bit_count==6 instead of 7. sdio_out takes rdata[7] one fall early, and the original's last-fall load is missing.
- `spi_slave.573.CTD.2` (high): The load now fires on every sck_fall in S_TURN, not just the last one. sdio_out is driven to rdata[7] during the turnaround, where the original holds it low.
- `spi_slave.573.CTN.2` (high): The load fires on falls with bit_count != 7 and not on the last fall. sdio_out changes during the turnaround and misses the intended load.
- `spi_slave.573.ROR.2` (high): The condition is inverted, so the load happens on the wrong falls in S_TURN. sdio_out is changed early and not at bit_count 7.
- `spi_slave.576.AIM.63` (high): sdio_out gets the old tx_shift[7] instead of rdata[7] from the turn load. The port shows the wrong bit from that fall until the next reload at line 588.
- `spi_slave.576.BSL.1` (high): sdio_out takes rdata[6] instead of rdata[7] at the turn load. It differs whenever those two bits differ.
- `spi_slave.576.SDL.1` (high): sdio_out keeps its old value at the turn load instead of taking rdata[7]. The port shows the wrong bit until the S_READ reload at line 588.
- `spi_slave.576.STK.1` (high): sdio_out is forced to 0 at the turn load. It differs from rdata[7] whenever rdata[7] is 1, and the port is visible until the next reload.
- `spi_slave.576.STK.2` (high): sdio_out is forced to 1 at the turn load. It differs whenever rdata[7] is 0, and the port is visible until the next reload.
- `spi_slave.576.VNG.1` (high): sdio_out is inverted at the turn load, so it is always wrong in the window between the turn's last fall and the S_READ reload at line 588.
- `spi_slave.580.AIM.38` (high): The reload/shift branch now also runs on S_TURN falls where bit_count != 7. sdio_out then toggles to rdata[7] and shifted bits during the turnaround, where the original holds it low.
- `spi_slave.580.AIM.48` (high): In S_DEAD the shift logic keeps driving sdio_out on falls, whereas the original freezes it. The sdio_out port changes, although sdio_oe is low.
- `spi_slave.580.CSK.2` (high): The reload/shift branch runs in every state (IDLE, CMD, WRITE, TURN, DEAD) on sck_fall. sdio_out toggles with rdata and shifts when the original holds it.
- `spi_slave.624.AIM.18` (medium): sck_timeout is a registered pulse one clock after the silent period. If sck_fall at bit_count 7 in S_TURN lands in that same cycle, the original asserts rd_first and the mutant suppresses it.
- `spi_slave.680.BDL.1` (medium): The reset body is empty, so idle_counter keeps its value through reset. The first timeout in a transaction that starts with CS low at reset release can fire early.
- `spi_slave.680.CSK.1` (medium): idle_counter and sck_timeout are no longer reset. With CS low during reset the counter keeps counting, so the first timeout after reset can come early. The initial value is also indeterminate.
- `spi_slave.682.CST.1` (medium): idle_counter resets to 1. If CS is low and SCK silent at reset release, the timeout at line 703 fires one clock early, moving the FSM to S_DEAD one clock sooner.
- `spi_slave.682.SDL.1` (medium): idle_counter is not cleared by reset. If CS is low at reset release, the stale count shortens the first SCK-idle timeout, which then poisons the transaction to S_DEAD earlier.
- `spi_slave.683.CST.1` (medium): sck_timeout only feeds the FSM at line 265. During reset spi_state is S_IDLE and the line 265 term needs state != S_IDLE. On the first clock after release the cs_fall, cs_rise and S_IDLE paths give the same next state, and line 689 clears it. It is not a port.
- `spi_slave.691.DLY.1` (high): Delaying the CS clear by one clock changes the counter on the cs_fall cycle (0 instead of 1). The timeout therefore fires one clock later and keeps counting through the cs_rise cycle, so S_DEAD and sdio_oe timing can shift.
- `spi_slave.691.SIB.1` (high): The counter is now cleared only on the one-clock cs_fall pulse instead of being held at zero while CS is high. Counting begins one clock differently, and the counter runs while CS is high, so the timeout timing and poisoning change.
- `spi_slave.693.CST.1` (high): The counter starts a transaction at 1 instead of 0, so the line 703 timeout fires one clock earlier. That changes when the FSM goes to S_DEAD, which is visible in sdio_oe and txn_abort.
- `spi_slave.697.AIM.51` (high): While SCK is held high with CS low, the counter is re-armed every clock and the timeout never fires. The original times out and goes to S_DEAD, so this is a visible behaviour change.
- `spi_slave.697.SIB.1` (high): Re-arming on sck_d (SCK high last clock) instead of sck_rise means a stalled-high SCK never times out. The rise cycle itself also no longer clears the counter.
- `spi_slave.697.SIB.3` (high): sck_d re-arms the counter whenever SCK was high on the previous clock, so a master that stops with SCK high never trips the timeout. The original does time out in that case.
- `spi_slave.706.CST.1` (medium): Only the counter value after the first timeout pulse changes. By then the FSM is in S_DEAD, which only cs_fall or cs_rise (priority over line 265) can leave. A later timeout pulse maps to S_DEAD anyway, and CS high clears the counter (line 693).
- `spi_slave.706.SDL.1` (medium): Without the clear the counter stays at the limit, so sck_timeout repeats every clock. The first pulse is identical and puts the FSM in S_DEAD (line 267), which only cs_fall or cs_rise can leave. Both of those are masked or overridden before the timeout term, so the repeated pulses change nothing.
- `spi_slave.761.BDL.1` (high): With the reset body emptied, integrity_ok and txn_abort are never cleared by reset. They stay X or stale while rst_n is low, because the else branch (line 768) is only entered when rst_n is high.
- `spi_slave.761.CSK.1` (low): The reset branch is never taken, so the else branch runs under reset. Outputs normally still read 0, but if reset asserts on a cs_rise cycle (cs_n_d not yet reset) integrity_ok or txn_abort can pulse during reset. Not provably unobservable.
- `spi_slave.761.SIB.1` (high): The reset condition becomes CS low instead of reset low, so the pulses are forced to 0 whenever CS is low. Reset itself no longer clears them, and the commit and abort decisions on cs_rise change.
- `spi_slave.763.SDL.1` (high): integrity_ok is no longer reset. It stays X at power-up and holds any stale 1 through reset, because the else branch that clears it at line 771 does not run while rst_n is low.
- `spi_slave.764.SDL.1` (high): txn_abort is no longer reset. It stays X at power-up and holds any stale 1 through reset, because the else branch that clears it at line 772 does not run while rst_n is low.
- `spi_slave.779.AIM.16` (high): A residual crc of 8'h80 now passes the check on line 779. A write with a bad CRC whose remainder is 0x80 would commit (integrity_ok) instead of aborting.
