# Mutation record: spi_slave

`rtl-systemverilog/telemetry/spi_slave.sv`. Written by `tools/mutation/record.py` from `spi_slave.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 590 | 500 | 49 | 0 | 0 | 41 | 0 | 0 | 93.1% |
| AI-written | 67 | 65 | 0 | 0 | 0 | 2 | 0 | 0 | 97.0% |
| all | 657 | 565 | 49 | 0 | 0 | 43 | 0 | 0 | 93.5% |

Survivors: 43 - 42 decided equivalent, 1 accepted, 0 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 100.0%.

## Survivors (43)

### `spi_slave.350.SIB.2` - cs_rise -> cs_n

- before: `else if (cs_rise) begin`
- after: `else if (cs_n) begin`
- AI judgement (step 10): **equivalent**, medium confidence - Whenever cs_n is high and cs_rise is not, cs_n_d is also high, so the state is already S_IDLE. This holds because cs_rise forces IDLE, cs_fall needs cs_n low, and sck_timeout (line 265) is only set while cs_n is low, so it can only meet cs_n high in the cs_rise cycle. Forcing IDLE there changes nothing, and cs_fall (checked first) is unaffected.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.356.CTD.2` - drop the term '(spi_state != S_IDLE)'

- before: `else if (sck_timeout && (spi_state != S_IDLE)) begin`
- after: `else if (sck_timeout) begin`
- AI judgement (step 10): **equivalent**, medium confidence - sck_timeout needs cs_n low for about 100k clocks, and cs_fall at line 253 moves S_IDLE to S_CMD at once. S_IDLE with a timeout pending is therefore never reached; a timeout meeting cs_n high is the cs_rise cycle, where line 259 wins.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.366.SDL.1` - delete 'spi_state_next = S_IDLE;'

- before: `S_IDLE  : spi_state_next = S_IDLE;        // only cs_fall leaves`
- after: `S_IDLE  : ;        // only cs_fall leaves`
- AI judgement (step 10): **equivalent**, high confidence - spi_state_next is already defaulted to spi_state at line 251, so the S_IDLE arm assigning S_IDLE to itself is redundant.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.371.SDL.1` - delete 'spi_state_next = S_WRITE;'

- before: `S_WRITE : spi_state_next = S_WRITE;`
- after: `S_WRITE : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default at line 251 already holds spi_state, so the S_WRITE self-assignment is redundant.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.377.SDL.1` - delete 'spi_state_next = S_READ;'

- before: `S_READ  : spi_state_next = S_READ;`
- after: `S_READ  : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default at line 251 already holds spi_state, so the S_READ self-assignment is redundant.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.379.CID.1` - delete the case item 'S_DEAD': it takes the default branch

- before: `S_DEAD  : spi_state_next = S_DEAD;`
- after: ``
- AI judgement (step 10): **equivalent**, high confidence - Without the S_DEAD item, S_DEAD falls to default at line 289, which also assigns S_DEAD, so the result is identical.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.379.SDL.1` - delete 'spi_state_next = S_DEAD;'

- before: `S_DEAD  : spi_state_next = S_DEAD;`
- after: `S_DEAD  : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default at line 251 already holds spi_state, so S_DEAD stays S_DEAD without the explicit assignment.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.380.ENM.1` - S_DEAD -> S_IDLE

- before: `default : spi_state_next = S_DEAD;`
- after: `default : spi_state_next = S_IDLE;`
- AI judgement (step 10): **equivalent**, high confidence - The default branch (line 289) is only taken for the unreachable encodings 110 and 111, so changing its target to S_IDLE has no effect.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.380.SDL.1` - delete 'spi_state_next = S_DEAD;'

- before: `default : spi_state_next = S_DEAD;`
- after: `default : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default branch only runs for encodings 110 and 111, which cannot be reached: spi_state resets to IDLE and next-state only produces enum values.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.428.BDL.1` - empty the 2-statement body of the if at line 428

- before: `if(!rst_n) begin`
- after: `if(!rst_n) begin end`
- AI judgement (step 10): **equivalent**, medium confidence - With an empty reset the counters keep stale values, but cs_fall (line 344) clears them before any use. S_IDLE does not use them, and byte_done there has no effect, so nothing observable depends on the reset value.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.428.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n) begin`
- after: `if(1'b0) begin`
- AI judgement (step 10): **equivalent**, medium confidence - bit_count and byte_count are not ports and are cleared at every cs_fall (line 344). Every use needs a prior cs_fall, since cs_rise needs cs_n_d low and the states that read them come after S_CMD, so their post-reset value cannot be seen.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.430.CST.1` - 0 -> 1

- before: `bit_count <= 0;`
- after: `bit_count <= 1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of bit_count is overwritten by the cs_fall clear (line 346) before any observable use, and S_IDLE ignores it.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.430.SDL.1` - delete 'bit_count <= 0;'

- before: `bit_count <= 0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - bit_count is internal and is cleared at line 346 on cs_fall before any state or check that reads it. cs_rise, S_TURN and S_READ cannot occur without a prior cs_fall after reset.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.431.CST.1` - 0 -> 1

- before: `byte_count <= 0;`
- after: `byte_count <= 1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of byte_count is replaced by the cs_fall clear at line 347 before the only reader, the cs_rise check at line 778.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.431.SDL.1` - delete 'byte_count <= 0;'

- before: `byte_count <= 0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - byte_count is read only in the cs_rise check (line 778), which needs an earlier cs_fall that clears it (line 347).
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.435.SIB.1` - cs_fall -> cs_n

- before: `else if (cs_fall) begin`
- after: `else if (cs_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - Clearing on cs_n high instead of the cs_fall pulse means a sck_rise in the cs_fall cycle is counted instead of cleared. bit_count and byte_count then start off by one.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high
- designer's decision (step 35): **equivalent** - cs_fall -> cs_n / cs_rise only changes behaviour when an SCK edge lands on the same clock as a CS edge; a_cs_moves_with_sck_low forbids that on the bus, and every counter, held_valid, rw and the CRC are cleared by the CS fall before the first SCK edge of a frame either way

### `spi_slave.498.CST.1` - 7'h00 -> 7'h1

- before: `rx_shift   <= 7'h00;`
- after: `rx_shift   <= 7'h1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of rx_shift is fully overwritten by the 7 shifts before the first rx_byte use at a byte_done, so a 7'h1 reset cannot show.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.498.SDL.1` - delete 'rx_shift <= 7'h00;'

- before: `rx_shift   <= 7'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - rx_shift is not a port. It is read only in rx_byte on byte_done, which happens at the 8th counted rise after cs_fall, by which time 7 rises have already shifted it (line 427), so the reset value is gone.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.499.CST.1` - 1'b0 -> 1'b1

- before: `rw         <= 1'b0;`
- after: `rw         <= 1'b1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of rw is replaced by the cs_fall clear at line 434 before the only read at cs_rise (line 774).
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.499.SDL.1` - delete 'rw <= 1'b0;'

- before: `rw         <= 1'b0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - rw is internal and is cleared on every cs_fall (line 434). It is read only at cs_rise (line 774), which needs a prior cs_fall since reset, so its reset value is never used.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.501.CST.1` - 8'h00 -> 8'h1

- before: `held_data  <= 8'h00;`
- after: `held_data  <= 8'h1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of held_data is never read: line 452 is gated by held_valid, which is only set together with the load at line 457.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.501.SDL.1` - delete 'held_data <= 8'h00;'

- before: `held_data  <= 8'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - held_data is internal. It reaches wdata (line 452) only when held_valid is set, and held_valid is set at line 458 together with the held_data load at line 457.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.502.CST.1` - 1'b0 -> 1'b1

- before: `held_valid <= 1'b0;`
- after: `held_valid <= 1'b1;`
- AI judgement (step 10): **equivalent**, high confidence - A reset value of 1 is cleared at cs_fall (line 433) before S_WRITE can read it. S_WRITE needs S_CMD, which needs cs_fall.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.502.SDL.1` - delete 'held_valid <= 1'b0;'

- before: `held_valid <= 1'b0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - held_valid is read only in S_WRITE (line 450), and every transaction clears it at cs_fall (line 433) before S_WRITE can be entered, so its reset value is never used.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.522.SIB.1` - cs_fall -> cs_n

- before: `if (cs_fall) begin`
- after: `if (cs_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - Gating on cs_n high changes line 431: the cs_fall cycle is no longer exclusive. A byte_done in the cs_rise cycle (sck_rise coinciding with CS rising, which the header does not rule out) is now skipped, dropping a wr_en release or an address increment.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high
- designer's decision (step 35): **equivalent** - cs_fall -> cs_n / cs_rise only changes behaviour when an SCK edge lands on the same clock as a CS edge; a_cs_moves_with_sck_low forbids that on the bus, and every counter, held_valid, rw and the CRC are cleared by the CS fall before the first SCK edge of a frame either way

### `spi_slave.522.SIB.2` - cs_fall -> cs_rise

- before: `if (cs_fall) begin`
- after: `if (cs_rise) begin`
- AI judgement (step 10): **plausible**, medium confidence - Clearing held_valid and rw on cs_rise rather than cs_fall changes which cycles run the byte_done branch. A byte_done coinciding with cs_rise or cs_fall is handled differently, which can change wr_en or addr.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high
- designer's decision (step 35): **equivalent** - cs_fall -> cs_n / cs_rise only changes behaviour when an SCK edge lands on the same clock as a CS edge; a_cs_moves_with_sck_low forbids that on the bus, and every counter, held_valid, rw and the CRC are cleared by the CS fall before the first SCK edge of a frame either way

### `spi_slave.568.EDG.1` - posedge clk -> negedge clk

- before: `always_ff @(posedge clk or negedge rst_n) begin`
- after: `always_ff @(negedge clk or negedge rst_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - The CRC block moves to the falling clk edge, so crc is updated half a cycle early. If sck_rise and cs_rise share a cycle, the line 779 check sees the updated crc and the result can differ.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high
- designer's decision (step 36): **equivalent** - moving the CRC flop to the falling clk edge changes nothing the rest of the design sees: its inputs are registered on the rising edge, so the value is settled one half-cycle early and identical at the next rising edge where integrity_ok is sampled

### `spi_slave.588.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if (!rst_n) begin`
- after: `if (1'b0) begin`
- AI judgement (step 10): **equivalent**, high confidence - crc is read only in BLOCK 9 at cs_rise (line 779), and cs_n_d resets to 1 (line 173), so every cs_rise follows a cs_fall. Line 502 clears crc on that cs_fall, which beats sck_rise, so the reset value of crc is never observed.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.590.CST.1` - 8'h00 -> 8'h1

- before: `crc <= 8'h00;`
- after: `crc <= 8'h1;`
- AI judgement (step 10): **equivalent**, high confidence - Reset value 1 is overwritten by the cs_fall clear (line 504) before any cs_rise can consume crc at line 779. cs_n_d resets to 1, so cs_rise cannot occur without a prior cs_fall.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.590.SDL.1` - delete 'crc <= 8'h00;'

- before: `crc <= 8'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - Same argument as the line 497 mutant. crc only reaches integrity_ok/txn_abort at cs_rise, always after a cs_fall has cleared it at line 504. Its value after reset is never used.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.593.SIB.1` - cs_fall -> cs_n

- before: `else if (cs_fall) begin`
- after: `else if (cs_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - crc is now cleared whenever cs_n is high instead of on the cs_fall pulse. If sck_rise coincides with cs_fall, the original ignores that bit but the mutant folds it into crc, so CRC and integrity_ok can differ.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high
- designer's decision (step 35): **equivalent** - cs_fall -> cs_n / cs_rise only changes behaviour when an SCK edge lands on the same clock as a CS edge; a_cs_moves_with_sck_low forbids that on the bus, and every counter, held_valid, rw and the CRC are cleared by the CS fall before the first SCK edge of a frame either way

### `spi_slave.637.CST.1` - 8'h00 -> 8'h1

- before: `tx_shift <= 8'h00;`
- after: `tx_shift <= 8'h1;`
- AI judgement (step 10): **equivalent**, high confidence - Reset value of tx_shift is always overwritten by the S_TURN load (line 575) and the S_READ bit_count==0 reload (line 587) before line 596 can read it. It never reaches a port.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.637.SDL.1` - delete 'tx_shift <= 8'h00;'

- before: `tx_shift <= 8'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - tx_shift reaches sdio_out only via line 596, in S_READ with bit_count != 0. S_READ is entered only through S_TURN, whose load at line 575 happens first. Even that load is overwritten by the bit_count==0 reload at line 587 on the first fall in S_READ, so the reset value is never observed.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.666.AIM.42` - The first read byte, loaded at the end of the turnaround, is loaded pre-shifted

- before: `tx_shift <= rdata;`
- after: `tx_shift <= {rdata[6:0], 1'b0};`
- AI judgement (step 10): **equivalent**, high confidence - The turn-time tx_shift load is overwritten by the bit_count==0 reload at line 587 on the first sck_fall after the turnaround's 8th rise, before any shift at line 595/596 reads it. sdio_out comes from line 576, which is unchanged.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.666.SDL.1` - delete 'tx_shift <= rdata;'

- before: `tx_shift <= rdata;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - tx_shift loaded at the turn is overwritten by the bit_count==0 reload (line 587) on the first fall in S_READ, before line 595/596 reads it. sdio_out is set by line 576, which is unchanged.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.666.STK.1` - tx_shift stuck at all-zeros (was 'rdata')

- before: `tx_shift <= rdata;`
- after: `tx_shift <= '0;`
- AI judgement (step 10): **equivalent**, high confidence - The turn-time tx_shift value is never read. Line 587 reloads tx_shift on the first S_READ fall (bit_count==0) before any shift consumes it, and sdio_out is untouched.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.666.STK.2` - tx_shift stuck at all-ones (was 'rdata')

- before: `tx_shift <= rdata;`
- after: `tx_shift <= '1;`
- AI judgement (step 10): **equivalent**, high confidence - The all-ones tx_shift from the turn load is overwritten at line 587 before line 596 can read it. Nothing else consumes tx_shift, so no port changes.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.666.VNG.1` - tx_shift inverted (was 'rdata')

- before: `tx_shift <= rdata;`
- after: `tx_shift <= ~(rdata);`
- AI judgement (step 10): **equivalent**, high confidence - The inverted tx_shift from the turn load is overwritten by the S_READ bit_count==0 reload at line 587 before any shift uses it. sdio_out comes from line 576, which is unchanged.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.686.CST.1` - 1'b0 -> 1'b1

- before: `tx_shift <= {tx_shift[6:0], 1'b0};`
- after: `tx_shift <= {tx_shift[6:0], 1'b1};`
- AI judgement (step 10): **equivalent**, high confidence - Falls inside a byte occur at bit_count 1..7, giving 7 shifts after the reload. A bit inserted at position 0 needs 7 shifts to reach position 6, which line 596 would read on an eighth fall. Line 587 reloads tx_shift at bit_count 0 first, so the inserted bit is never output.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.715.AIM.18` - placeholder

- before: `rd_first = sck_fall && (spi_state == S_TURN) && (bit_count == 3'd7);`
- after: `rd_first = sck_fall && (spi_state == S_TURN) && (bit_count == 3'd7) && !sck_timeout;`
- AI judgement (step 10): **plausible**, medium confidence - sck_timeout is a registered pulse one clock after the silent period. If sck_fall at bit_count 7 in S_TURN lands in that same cycle, the original asserts rd_first and the mutant suppresses it.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high
- designer's decision (step 37): **accepted** - differs only when the last turnaround SCK fall lands on the exact clock the SCK-idle timeout fires; that frame is already going to S_DEAD, and the mutant drops the read start there - the safer way. Killing it needs a clock-exact stall test

### `spi_slave.774.CST.1` - 0 -> 1

- before: `sck_timeout <= 0;`
- after: `sck_timeout <= 1;`
- AI judgement (step 10): **equivalent**, medium confidence - sck_timeout only feeds the FSM at line 265. During reset spi_state is S_IDLE and the line 265 term needs state != S_IDLE. On the first clock after release the cs_fall, cs_rise and S_IDLE paths give the same next state, and line 689 clears it. It is not a port.
- designer's decision (step 17): **equivalent** - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition

### `spi_slave.774.SDL.1` - delete 'sck_timeout <= 0;'

- before: `sck_timeout <= 0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - sck_timeout is internal and used only at line 265, gated by spi_state != S_IDLE. Async reset forces spi_state to S_IDLE, so a held or unknown sck_timeout during reset is ignored. The next clock after release sets it to 0 at line 689.
- designer's decision (step 17): **equivalent** - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition

### `spi_slave.797.SDL.1` - delete 'idle_counter <= '0;'

- before: `idle_counter <= '0;`
- after: `;`
- AI judgement (step 10): **equivalent**, medium confidence - Without the clear the counter stays at the limit, so sck_timeout repeats every clock. The first pulse is identical and puts the FSM in S_DEAD (line 267), which only cs_fall or cs_rise can leave. Both of those are masked or overridden before the timeout term, so the repeated pulses change nothing.
- designer's decision (step 17): **equivalent** - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-12-01 03:43 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 21, accepted 18, rejected 3; `ai_runs/2026-12-01_write_mutants` |
| 2 | 2026-12-01 03:47 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 11, accepted 9, rejected 2; `ai_runs/2026-12-01_write_mutants_2` |
| 3 | 2026-12-01 03:50 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 9, accepted 9, rejected 0; `ai_runs/2026-12-01_write_mutants_3` |
| 4 | 2026-12-01 03:54 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 6, accepted 6, rejected 0; `ai_runs/2026-12-01_write_mutants_4` |
| 5 | 2026-12-01 03:58 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 9, accepted 9, rejected 0; `ai_runs/2026-12-01_write_mutants_5` |
| 6 | 2026-12-01 04:03 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 6, accepted 5, rejected 1; `ai_runs/2026-12-01_write_mutants_6` |
| 7 | 2026-12-01 04:06 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 7, accepted 6, rejected 1; `ai_runs/2026-12-01_write_mutants_7` |
| 8 | 2026-12-01 04:10 | 94fe382 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 5, accepted 5, rejected 0; `ai_runs/2026-12-01_write_mutants_8` |
| 9 | 2026-12-01 04:47 | 94fe382 | mutation run - every mutant of the module | 657 mutants: 513 killed, 49 lint, 95 survived; score 85.5% |
| 10 | 2026-12-01 04:52 | 94fe382 | AI judged survivors (claude-sonnet-5-5) | 95 judged, 31 called equivalent with high confidence; `ai_runs/2026-12-01_judge_survivors_2` |
| 11 | 2026-12-01 04:52 | 94fe382 | designer's decision: gap | spi_slave.170.CSK.1, spi_slave.170.BDL.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.173.SDL.1, spi_slave.214.CSK.1, spi_slave.216.SDL.1, spi_slave.412.SDL.1, spi_slave.413.SDL.1, spi_slave.413.CST.1, spi_slave.544.CSK.1, spi_slave.544.BDL.1, spi_slave.547.SDL.1, spi_slave.547.SIB.1, spi_slave.548.SDL.1, spi_slave.548.SIB.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1, spi_slave.761.CSK.1, spi_slave.761.SIB.1, spi_slave.761.BDL.1, spi_slave.763.SDL.1, spi_slave.764.SDL.1 - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset |
| 12 | 2026-12-01 04:52 | 94fe382 | designer's decision: equivalent | spi_slave.259.SIB.2, spi_slave.265.CTD.2, spi_slave.275.SDL.1, spi_slave.280.SDL.1, spi_slave.286.SDL.1, spi_slave.288.CID.1, spi_slave.288.SDL.1, spi_slave.289.SDL.1, spi_slave.289.ENM.1 - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition |
| 13 | 2026-12-01 04:52 | 94fe382 | designer's decision: equivalent | spi_slave.337.CSK.1, spi_slave.337.BDL.1, spi_slave.339.SDL.1, spi_slave.339.CST.1, spi_slave.340.SDL.1, spi_slave.340.CST.1, spi_slave.407.SDL.1, spi_slave.407.CST.1, spi_slave.408.SDL.1, spi_slave.408.CST.1, spi_slave.410.SDL.1, spi_slave.410.CST.1, spi_slave.411.SDL.1, spi_slave.411.CST.1, spi_slave.497.CSK.1, spi_slave.499.SDL.1, spi_slave.499.CST.1, spi_slave.546.SDL.1, spi_slave.546.CST.1 - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read |
| 14 | 2026-12-01 04:52 | 94fe382 | designer's decision: gap | spi_slave.344.SIB.1, spi_slave.344.SIB.2, spi_slave.355.CTD.2, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.502.SIB.2, spi_slave.624.AIM.18, spi_slave.691.DLY.1, spi_slave.691.SIB.1, spi_slave.693.CST.1, spi_slave.697.AIM.51, spi_slave.697.SIB.1, spi_slave.697.SIB.3 - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high |
| 15 | 2026-12-01 04:52 | 94fe382 | designer's decision: gap | spi_slave.450.AIM.24, spi_slave.576.AIM.63, spi_slave.573.CSK.1, spi_slave.573.CTD.2, spi_slave.573.CTN.2, spi_slave.573.ROR.2, spi_slave.573.CST.1, spi_slave.573.BDL.1, spi_slave.580.AIM.38, spi_slave.580.AIM.48, spi_slave.576.SDL.1, spi_slave.576.STK.1, spi_slave.576.STK.2, spi_slave.576.VNG.1, spi_slave.576.BSL.1, spi_slave.580.CSK.2 - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested |
| 16 | 2026-12-01 04:52 | 94fe382 | designer's decision: equivalent | spi_slave.575.AIM.42, spi_slave.575.SDL.1, spi_slave.575.STK.1, spi_slave.575.STK.2, spi_slave.575.VNG.1, spi_slave.595.CST.1 - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte |
| 17 | 2026-12-01 04:52 | 94fe382 | designer's decision: equivalent | spi_slave.683.SDL.1, spi_slave.683.CST.1, spi_slave.706.SDL.1, spi_slave.706.CST.1 - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition |
| 18 | 2026-12-01 04:52 | 94fe382 | designer's decision: gap | spi_slave.779.AIM.16 - no write is sent whose CRC remainder is 0x80, so a check that ignores the top CRC bit is not caught |
| 19 | 2026-12-03 18:39 | 8b2e51a | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_183614_close_gaps: 4 gap groups, 1 with a checker, 3 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_15` |
| 20 | 2026-12-03 18:57 | 8b2e51a | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_183614_close_gaps: killed spi_slave.573.CTD.2, spi_slave.573.CTN.2, spi_slave.573.ROR.2, spi_slave.573.CST.1, spi_slave.580.AIM.38, spi_slave.580.AIM.48, spi_slave.580.CSK.2; still alive spi_slave.170.CSK.1, spi_slave.170.BDL.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.173.SDL.1, spi_slave.214.CSK.1, spi_slave.216.SDL.1, spi_slave.412.SDL.1, spi_slave.413.SDL.1, spi_slave.413.CST.1, spi_slave.544.CSK.1, spi_slave.544.BDL.1, spi_slave.547.SDL.1, spi_slave.547.SIB.1, spi_slave.548.SDL.1, spi_slave.548.SIB.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1, spi_slave.761.CSK.1, spi_slave.761.SIB.1, spi_slave.761.BDL.1, spi_slave.763.SDL.1, spi_slave.764.SDL.1, spi_slave.344.SIB.1, spi_slave.344.SIB.2, spi_slave.355.CTD.2, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.502.SIB.2, spi_slave.624.AIM.18, spi_slave.691.DLY.1, spi_slave.691.SIB.1, spi_slave.693.CST.1, spi_slave.697.AIM.51, spi_slave.697.SIB.1, spi_slave.697.SIB.3, spi_slave.450.AIM.24, spi_slave.576.AIM.63, spi_slave.573.CSK.1, spi_slave.573.BDL.1, spi_slave.576.SDL.1, spi_slave.576.STK.1, spi_slave.576.STK.2, spi_slave.576.VNG.1, spi_slave.576.BSL.1, spi_slave.779.AIM.16 |
| 21 | 2026-12-03 19:08 | 8b2e51a + | designer promoted the new checkers | scratch run 2026-12-03_183614_close_gaps: sva/telemetry/spi_slave_sva.sv |
| 22 | 2026-12-03 19:09 | 8b2e51a + | mutation run - ids spi_slave.573.CTD.2,spi_slave.573.CTN.2,spi_slave.573.ROR.2,spi_slave.573.CST.1,spi_slave.580.AIM.38,spi_slave.580.AIM.48,spi_slave.580.CSK.2 | 7 mutants: 7 killed; score 100.0% |
| 23 | 2026-12-03 19:44 | 0a94c4d | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_193202_close_gaps: 4 gap groups, 4 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_18` |
| 24 | 2026-12-03 20:10 | 0a94c4d | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_193202_close_gaps: killed spi_slave.170.BDL.1, spi_slave.173.SDL.1, spi_slave.214.CSK.1, spi_slave.216.SDL.1, spi_slave.412.SDL.1, spi_slave.413.SDL.1, spi_slave.413.CST.1, spi_slave.544.CSK.1, spi_slave.544.BDL.1, spi_slave.547.SDL.1, spi_slave.547.SIB.1, spi_slave.548.SDL.1, spi_slave.548.SIB.1, spi_slave.761.CSK.1, spi_slave.761.SIB.1, spi_slave.761.BDL.1, spi_slave.763.SDL.1, spi_slave.764.SDL.1, spi_slave.344.SIB.2, spi_slave.355.CTD.2, spi_slave.502.SIB.2, spi_slave.691.DLY.1, spi_slave.691.SIB.1, spi_slave.693.CST.1, spi_slave.697.AIM.51, spi_slave.697.SIB.1, spi_slave.697.SIB.3, spi_slave.576.AIM.63, spi_slave.573.CSK.1, spi_slave.573.BDL.1, spi_slave.576.SDL.1, spi_slave.576.STK.1, spi_slave.576.STK.2, spi_slave.576.VNG.1, spi_slave.576.BSL.1, spi_slave.779.AIM.16; still alive spi_slave.170.CSK.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1, spi_slave.344.SIB.1, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.624.AIM.18, spi_slave.450.AIM.24 |
| 25 | 2026-12-03 20:16 | 699609e + | designer promoted the new checkers | scratch run 2026-12-03_193202_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 26 | 2026-12-03 20:27 | ec69508 + | mutation run - ids spi_slave.170.BDL.1,spi_slave.173.SDL.1,spi_slave.214.CSK.1,spi_slave.216.SDL.1,spi_slave.412.SDL.1,spi_slave.413.SDL.1,spi_slave.413.CST.1,spi_slave.544.CSK.1,spi_slave.544.BDL.1,spi_slave.547.SDL.1,spi_slave.547.SIB.1,spi_slave.548.SDL.1,spi_slave.548.SIB.1,spi_slave.761.CSK.1,spi_slave.761.SIB.1,spi_slave.761.BDL.1,spi_slave.763.SDL.1,spi_slave.764.SDL.1,spi_slave.344.SIB.2,spi_slave.355.CTD.2,spi_slave.502.SIB.2,spi_slave.691.DLY.1,spi_slave.691.SIB.1,spi_slave.693.CST.1,spi_slave.697.AIM.51,spi_slave.697.SIB.1,spi_slave.697.SIB.3,spi_slave.576.AIM.63,spi_slave.573.CSK.1,spi_slave.573.BDL.1,spi_slave.576.SDL.1,spi_slave.576.STK.1,spi_slave.576.STK.2,spi_slave.576.VNG.1,spi_slave.576.BSL.1,spi_slave.779.AIM.16 | 36 mutants: 36 killed; score 100.0% |
| 27 | 2026-12-03 20:33 | 0c52114 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_202835_close_gaps: 3 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_20` |
| 28 | 2026-12-03 20:35 | 0c52114 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_202835_close_gaps: killed spi_slave.450.AIM.24; still alive spi_slave.170.CSK.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1, spi_slave.344.SIB.1, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.624.AIM.18 |
| 29 | 2026-12-03 20:36 | 0c52114 + | designer promoted the new checkers | scratch run 2026-12-03_202835_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 30 | 2026-12-03 20:37 | 0c52114 + | mutation run - ids spi_slave.450.AIM.24 | 1 mutants: 1 killed; score 100.0% |
| 31 | 2026-12-03 20:59 | 5b241f3 + | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_205337_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_21` |
| 32 | 2026-12-03 21:00 | 5b241f3 + | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_205337_close_gaps: killed spi_slave.170.CSK.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1; still alive none |
| 33 | 2026-12-03 21:00 | 5b241f3 + | designer promoted the new checkers | scratch run 2026-12-03_205337_close_gaps: sva/telemetry/spi_slave_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 34 | 2026-12-03 21:02 | 5b241f3 + | mutation run - ids spi_slave.170.CSK.1,spi_slave.172.SDL.1,spi_slave.172.CST.1,spi_slave.680.CSK.1,spi_slave.680.BDL.1,spi_slave.682.SDL.1,spi_slave.682.CST.1 | 7 mutants: 7 killed; score 100.0% |
| 35 | 2026-12-03 21:22 | e534548 | designer's decision: equivalent | spi_slave.344.SIB.1, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.502.SIB.1 - cs_fall -> cs_n / cs_rise only changes behaviour when an SCK edge lands on the same clock as a CS edge; a_cs_moves_with_sck_low forbids that on the bus, and every counter, held_valid, rw and the CRC are cleared by the CS fall before the first SCK edge of a frame either way |
| 36 | 2026-12-03 21:22 | e534548 | designer's decision: equivalent | spi_slave.477.EDG.1 - moving the CRC flop to the falling clk edge changes nothing the rest of the design sees: its inputs are registered on the rising edge, so the value is settled one half-cycle early and identical at the next rising edge where integrity_ok is sampled |
| 37 | 2026-12-03 21:22 | e534548 | designer's decision: accepted | spi_slave.624.AIM.18 - differs only when the last turnaround SCK fall lands on the exact clock the SCK-idle timeout fires; that frame is already going to S_DEAD, and the mutant drops the read start there - the safer way. Killing it needs a clock-exact stall test |
| 38 | 2026-12-24 08:08 | 68a8223 | mutation run - every mutant of the module - two-pass, a fast slice first - each suite ended at its first failing test | 657 mutants: 563 killed, 49 lint, 45 survived; score 93.2% |
| 39 | 2026-12-24 19:34 | d84ae65 | mutation run - ids spi_slave.865.AIM.52,spi_slave.867.CTD.2 | 2 mutants: 2 killed; score 100.0% |
| 40 | 2026-12-29 04:02 | a681b0b | mutation run - every mutant of the module - two-pass, a fast slice first - each suite ended at its first failing test | 657 mutants: 565 killed, 49 lint, 43 survived; score 93.5% |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (67)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | sequencing | Command direction decoded from the latched rw instead of the arriving rx_byte[7] | killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register |
| 2 | 1 | wrong_event | addr auto-increments at the end of the turnaround byte as well as after each read data byte | killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register |
| 3 | 1 | missing_case | CRC does not accumulate the command byte's bits | killed | write_scratch_read_back |
| 4 | 1 | missing_case | byte_count counts only bytes completed in S_WRITE, so the command byte is not counted | killed | write_scratch_read_back |
| 5 | 1 | missing_case | A timed-out read also reaches the write commit/abort decision | killed | a_read_never_resolved, broken_frames_through_model |
| 6 | 1 | missing_case | SCK idle timeout does not poison a transaction in S_WRITE | killed | a_silence_forces_dead, random_walk |
| 7 | 1 | sequencing | sdio_oe registered from the current state rather than the next state | killed | a_miso_enable_tracks_read, read_identity_register |
| 8 | 1 | wrong_event | rd_first also pulses on the last falling edge of every read data byte | killed | a_rd_first_once, a_rd_first_on_last_turn_fall, read_identity_register |
| 9 | 1 | wrong_event | rd_byte_done also pulses on the end of the turnaround byte | killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +1 |
| 10 | 1 | reset_init | rw is no longer cleared on cs_fall, so it keeps the previous transaction's direction | killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| 11 | 1 | reset_init | held_valid survives cs_fall, so the delay line carries a byte into the next transaction | killed | a_strobe_count_excludes_crc, scratch_through_model |
| 12 | 1 | missing_case | SCK idle timeout does not poison a transaction in S_READ | killed | a_silence_forces_dead, broken_frames_through_model |
| 13 | 1 | missing_case | SCK idle timeout does not poison a transaction while the command byte is being received | killed | a_silence_forces_dead, broken_frames_through_model |
| 14 | 1 | sequencing | The command byte arms the write delay line, so held_valid is set before any data byte has arrived | killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| 15 | 1 | field | Starting address is taken from the pre-edge rx_shift instead of the completed command byte, so it is the command shifted right by one | killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| 16 | 1 | field | CRC check ignores the top bit of the CRC register | killed | crc_remainder_top_bit |
| 17 | 1 | missing_case | MISO output enable also asserted during the turnaround byte | killed | a_miso_enable_tracks_read, read_identity_register |
| 18 | 1 | other | placeholder | survived |  |
| 19 | 2 | field | CRC-8 feedback uses polynomial 0x1D (SAE J1850) instead of the documented 0x07 | killed | write_scratch_read_back |
| 20 | 2 | sequencing | Write address auto-increment fires on each completed write byte instead of on the clock after the wr_en strobe | killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, write_scratch_read_back +2 |
| 21 | 2 | sequencing | Turnaround ends on the last falling edge of the turnaround byte instead of its eighth rising edge | killed | a_read_entry, read_identity_register |
| 22 | 2 | missing_case | SCK idle timeout does not poison a transaction stuck in the read turnaround byte | killed | a_silence_forces_dead, broken_frames_through_model |
| 23 | 2 | wrong_event | rw is reloaded from bit 7 of every completed byte, not only the command byte | killed | a_read_never_resolved, read_identity_register |
| 24 | 2 | sequencing | wdata is loaded from the delay line on every data byte completion, including the first, when nothing valid is held | killed | wdata_holds_between_strobes |
| 25 | 2 | missing_case | rd_first also fires on the last falling edge of the command byte, in every frame | killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| 26 | 2 | sequencing | rd_byte_done is raised on the falling edge after a read byte's eighth rising edge instead of on the eighth rising edge itself | killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +3 |
| 27 | 2 | boundary | byte_count saturates at 2 instead of 15, so it can never reach the three-byte minimum | killed | write_scratch_read_back |
| 28 | 3 | missing_case | MISO output enable is also held on in the poisoned S_DEAD state, not only in S_READ | killed | a_miso_enable_tracks_read, broken_frames_through_model |
| 29 | 3 | sequencing | The S_DEAD check at cs_rise looks at the next state instead of the current one | killed | a_no_commit_unframed, random_walk |
| 30 | 3 | missing_case | A write poisoned by an SCK timeout (S_DEAD) no longer produces txn_abort | killed | a_write_always_resolved_across_reset, a_write_always_resolved, random_walk |
| 31 | 3 | missing_case | The write delay line keeps releasing data bytes in the poisoned S_DEAD state | killed | a_strobe_only_from_write, broken_frames_through_model |
| 32 | 3 | wrong_event | The delay line is flushed at cs_rise, releasing the held byte (the CRC) as a data write | killed | a_no_strobe_with_sck_quiet_low, a_strobe_not_with_end_pulse, write_scratch_read_back +1 |
| 33 | 3 | sequencing | sdio_oe is held one clock past the end of S_READ (CS rise or SCK timeout) because it also follows the current state | killed | a_miso_enable_tracks_read, read_identity_register |
| 34 | 3 | boundary | SCK idle timeout fires one clock earlier than the configured SCK_IDLE_TIMEOUT_CLKS | killed | a_dead_entered_at_boundary, broken_frames_through_model |
| 35 | 3 | missing_case | Write end-of-transaction decision is skipped when no data byte was ever held in the delay line | killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| 36 | 3 | missing_case | Starting address from the command byte is loaded only for read commands, not for writes | killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| 37 | 4 | sequencing | The delay line only captures a new byte into held_data when it is also releasing one, so the first data byte is never stored | killed | write_scratch_read_back |
| 38 | 4 | missing_case | The MISO load/shift logic also runs during the turnaround byte, not only in S_READ | killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| 39 | 4 | missing_case | txn_abort is only raised for a write that reached three bytes; a byte-aligned write that is too short ends silently | killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| 40 | 4 | missing_case | A transaction whose command byte never completed (CS rises in S_CMD) is no longer judged, so it is not counted as a write abort | killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| 41 | 4 | protocol | Read bytes after the first are loaded into tx_shift already shifted left, as if bit 7 had been sent by the load | killed | read_identity_register |
| 42 | 4 | protocol | The first read byte, loaded at the end of the turnaround, is loaded pre-shifted | survived |  |
| 43 | 5 | boundary | Read auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, random_walk |
| 44 | 5 | boundary | Write auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, key_and_control_flags_third_pass |
| 45 | 5 | sequencing | CRC feedback uses the previously received bit (rx_shift[0]) instead of the bit arriving on this rising edge | killed | threshold_writes_through_model |
| 46 | 5 | protocol | Receive staging register shifts toward the LSB, so bits are staged in the wrong order for rx_byte. | killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register +3 |
| 47 | 5 | protocol | rx_shift also shifts on falling SCK edges, so MOSI is staged on both clock phases instead of only the rising one. | killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| 48 | 5 | missing_case | The MISO load/shift logic keeps running in the poisoned S_DEAD state as well as in S_READ. | killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, broken_frames_through_model |
| 49 | 5 | missing_case | Read auto-increment of addr also happens in the poisoned S_DEAD state. | killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, broken_frames_through_model |
| 50 | 5 | missing_case | The command byte's starting address is loaded only for write commands, so a read command leaves addr at its previous value | killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| 51 | 5 | wrong_event | The SCK idle timeout is re-armed by SCK being high rather than by an SCK edge | killed | a_silence_forces_dead, framing_corners |
| 52 | 6 | missing_case | A read frame that ends while still in the turnaround byte (S_TURN) is judged as a write at cs_rise | killed | a_read_never_resolved, read_cut_inside_turnaround_byte |
| 53 | 6 | missing_case | rd_byte_done also pulses on completed bytes in the poisoned S_DEAD state | killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, broken_frames_through_model +1 |
| 54 | 6 | field | The starting address loaded from the command byte is one too high | killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| 55 | 6 | wrong_event | The SCK idle timeout is re-armed only by completed bytes and falling edges, not by every SCK rising edge | killed | a_sck_edge_clears_idle_counter, read_identity_register |
| 56 | 6 | boundary | The delay line is marked valid only from the second data byte on, so the first data byte after the command is never released | killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| 57 | 7 | missing_case | The command-capture branch also runs when the turnaround (dummy) byte completes, reloading rw and addr from the dummy byte | killed | a_read_never_resolved, read_identity_register |
| 58 | 7 | field | The delay line stores the pre-edge staging register (previous seven bits, zero-extended) rather than the completed byte rx_byte | killed | write_scratch_read_back |
| 59 | 7 | missing_case | A read that ends mid-byte is judged as a write at cs_rise, so it is counted as a write abort | killed | a_read_never_resolved, broken_frames_through_model |
| 60 | 7 | sequencing | rd_first is raised on the eighth rising edge of the turnaround byte instead of on the falling edge that loads the first read byte | killed | a_rd_first_on_last_turn_fall, read_identity_register |
| 61 | 7 | protocol | The MISO load/shift logic runs on both SCK edges instead of only falling edges | killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register |
| 62 | 7 | field | CRC-8 polynomial is XORed in before the shift instead of after it | killed | write_scratch_read_back |
| 63 | 8 | sequencing | The first read byte's MSB on MISO is taken from the old tx_shift instead of the freshly loaded rdata | killed | miso_first_bit_and_wdata |
| 64 | 8 | sequencing | On each later read byte boundary, MISO's first bit is taken from the stale tx_shift instead of the newly loaded rdata | killed | read_identity_register |
| 65 | 8 | boundary | Write auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, key_and_control_flags_third_pass |
| 66 | 8 | boundary | Read auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, random_walk |
| 67 | 8 | reset_init | The SCK idle counter is held rather than cleared while CS is high, so it carries a stale count into the next transaction | killed | a_idle_counter_zero_after_cs_high, read_identity_register |

Rejected by the gate in step 1 (3):

- Released write data taken from the byte just completing instead of the delayed byte held in held_data - **make lint already catches it: make lint: UNUSEDSIGNAL**
- First read byte loaded one falling edge early, on the seventh turnaround falling edge - **the same edit as spi_slave.573.CST.1**
- CRC is cleared at the end of a transaction instead of at its start - **the same edit as spi_slave.502.SIB.2**

Rejected by the gate in step 2 (2):

- CRC-8 accumulates the MOSI bit on the falling SCK edge instead of the rising edge - **the same edit as spi_slave.507.SIB.2**
- Write/read decision at cs_rise is taken from the FSM state being S_READ instead of the latched direction - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 6 (1):

- An SCK idle timeout drops the FSM to S_IDLE instead of poisoning it to S_DEAD - **the same edit as spi_slave.267.ENM.1**

Rejected by the gate in step 7 (1):

- wdata is loaded from the delay line on every data byte completion, not only when a held byte is released with wr_en - **the same edit as spi_slave.450.AIM.24**

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `spi_slave.251.EDG.1` | posedge clk -> negedge clk | 9:killed 38:killed 40:killed | a_cs_n_d_is_last_cs_n_across_reset, a_cs_n_d_is_last_cs_n, read_identity_register +6 |
| `spi_slave.261.BDL.1` | empty the 2-statement body of the if at line 261 | 9:survived 26:killed 38:killed 40:killed | a_input_regs_reset_values, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.261.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 34:killed 38:killed 40:killed | a_input_regs_reset_values, idle_bus_after_reset |
| `spi_slave.261.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, a_cs_n_d_is_last_cs_n_across_reset, read_identity_register +4 |
| `spi_slave.261.SIB.1` | rst_n -> cs_n | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, a_cs_n_d_is_last_cs_n_across_reset, read_identity_register +4 |
| `spi_slave.261.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | a_input_regs_reset_values, idle_bus_after_reset |
| `spi_slave.263.CST.1` | 0 -> 1 | 9:survived 34:killed 38:killed 40:killed | a_input_regs_reset_values, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.263.SDL.1` | delete 'sck_d <= 0;' | 9:survived 34:killed 38:killed 40:killed | a_input_regs_reset_values, a_reset_values_after_any_reset, reset_mid_transaction |
| `spi_slave.264.CST.1` | 1 -> 0 | 9:killed 38:killed 40:killed | a_input_regs_reset_values, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.264.CST.2` | 1 -> 2 | 9:lint 38:lint 40:lint | make lint: WIDTHTRUNC |
| `spi_slave.264.SDL.1` | delete 'cs_n_d <= 1;' | 9:survived 26:killed 38:killed 40:killed | a_input_regs_reset_values, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.268.EDL.1` | delete the else branch at line 268 | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, a_cs_n_d_is_last_cs_n_across_reset, read_identity_register +4 |
| `spi_slave.270.SDL.1` | delete 'sck_d <= sck;' | 9:killed 38:killed 40:killed | a_sck_d_is_last_sck_across_reset, a_sck_d_is_last_sck, read_identity_register +6 |
| `spi_slave.270.STK.1` | sck_d stuck at all-zeros (was 'sck') | 9:killed 38:killed 40:killed | a_sck_d_is_last_sck_across_reset, a_sck_d_is_last_sck, read_identity_register +6 |
| `spi_slave.270.STK.2` | sck_d stuck at all-ones (was 'sck') | 9:killed 38:killed 40:killed | a_sck_d_is_last_sck_across_reset, a_sck_d_is_last_sck, idle_bus_after_reset |
| `spi_slave.270.VNG.1` | sck_d inverted (was 'sck') | 9:killed 38:killed 40:killed | a_sck_d_is_last_sck_across_reset, a_sck_d_is_last_sck, idle_bus_after_reset |
| `spi_slave.271.SDL.1` | delete 'cs_n_d <= cs_n;' | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, a_cs_n_d_is_last_cs_n_across_reset, read_identity_register +2 |
| `spi_slave.271.SIB.1` | cs_n -> cs_fall | 9:killed 38:killed 40:killed | a_cs_n_d_is_last_cs_n_across_reset, a_cs_n_d_is_last_cs_n, idle_bus_after_reset +1 |
| `spi_slave.271.SIB.2` | cs_n -> rst_n | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, a_cs_n_d_is_last_cs_n_across_reset, read_identity_register +2 |
| `spi_slave.271.STK.1` | cs_n_d stuck at all-zeros (was 'cs_n') | 9:killed 38:killed 40:killed | a_cs_n_d_is_last_cs_n_across_reset, a_cs_n_d_is_last_cs_n, idle_bus_after_reset +1 |
| `spi_slave.271.STK.2` | cs_n_d stuck at all-ones (was 'cs_n') | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, a_cs_n_d_is_last_cs_n_across_reset, read_identity_register +2 |
| `spi_slave.271.VNG.1` | cs_n_d inverted (was 'cs_n') | 9:killed 38:killed 40:killed | a_cs_n_d_is_last_cs_n_across_reset, a_cs_n_d_is_last_cs_n, idle_bus_after_reset +1 |
| `spi_slave.285.CTD.1` | drop the term 'sck_d' | 9:killed 38:killed 40:killed | a_rd_first_once, a_rd_first_on_last_turn_fall, read_identity_register +2 |
| `spi_slave.285.CTD.2` | drop the term '~sck' | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register +4 |
| `spi_slave.285.CTN.1` | negate the term 'sck_d' | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_rd_first_on_last_turn_fall, read_identity_register +3 |
| `spi_slave.285.DLY.1` | sck_d -> sck | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_read_phase_after_rd_first, read_identity_register |
| `spi_slave.285.DLY.2` | sck -> sck_d | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_read_phase_after_rd_first, read_identity_register |
| `spi_slave.285.LCR.1` | & -> \| | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register +4 |
| `spi_slave.285.SDL.1` | delete 'sck_fall = sck_d & ~sck;' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.285.SIB.1` | assigns to sck_rise instead of sck_fall | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.285.SIB.2` | sck_d -> sck_fall | 9:lint 38:lint 40:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `spi_slave.285.SIB.3` | sck_d -> sck_rise | 9:lint 38:lint 40:lint | make lint: ALWCOMBORDER |
| `spi_slave.285.STK.1` | sck_fall stuck at all-zeros (was 'sck_d & ~sck') | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_read_phase_after_rd_first, read_identity_register |
| `spi_slave.285.STK.2` | sck_fall stuck at all-ones (was 'sck_d & ~sck') | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register +4 |
| `spi_slave.285.UOD.1` | drop the '~' before sck | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_rd_first_on_last_turn_fall, read_identity_register +5 |
| `spi_slave.285.VNG.1` | sck_fall inverted (was 'sck_d & ~sck') | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_rd_first_on_last_turn_fall, read_identity_register +5 |
| `spi_slave.286.CTD.1` | drop the term '~sck_d' | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.286.CTD.2` | drop the term 'sck' | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.286.CTN.1` | negate the term 'sck' | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.286.DLY.1` | sck_d -> sck | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_read_never_resolved, read_identity_register |
| `spi_slave.286.DLY.2` | sck -> sck_d | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_read_never_resolved, read_identity_register |
| `spi_slave.286.LCR.1` | & -> \| | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.286.SDL.1` | delete 'sck_rise = ~sck_d & sck;' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.286.SIB.1` | assigns to sck_fall instead of sck_rise | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.286.SIB.2` | sck_d -> sck_fall | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.286.SIB.3` | sck_d -> sck_rise | 9:lint 38:lint 40:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `spi_slave.286.STK.1` | sck_rise stuck at all-zeros (was '~sck_d & sck') | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_read_never_resolved, read_identity_register |
| `spi_slave.286.STK.2` | sck_rise stuck at all-ones (was '~sck_d & sck') | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.286.UOD.1` | drop the '~' before sck_d | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_addr_holds_otherwise_across_reset, read_identity_register +6 |
| `spi_slave.286.VNG.1` | sck_rise inverted (was '~sck_d & sck') | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.287.CTD.1` | drop the term 'cs_n_d' | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.287.CTD.2` | drop the term '~cs_n' | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.287.CTN.1` | negate the term 'cs_n_d' | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register +2 |
| `spi_slave.287.DLY.1` | cs_n_d -> cs_n | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.287.DLY.2` | cs_n -> cs_n_d | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.287.LCR.1` | & -> \| | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.287.SDL.1` | delete 'cs_fall = cs_n_d & ~cs_n;' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.287.SIB.1` | assigns to cs_rise instead of cs_fall | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.287.SIB.2` | cs_n -> cs_fall | 9:lint 38:lint 40:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `spi_slave.287.SIB.3` | cs_n -> rst_n | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.287.STK.1` | cs_fall stuck at all-zeros (was 'cs_n_d & ~cs_n') | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.287.STK.2` | cs_fall stuck at all-ones (was 'cs_n_d & ~cs_n') | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.287.UOD.1` | drop the '~' before cs_n | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.287.VNG.1` | cs_fall inverted (was 'cs_n_d & ~cs_n') | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.288.CTD.1` | drop the term '~cs_n_d' | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.288.CTD.2` | drop the term 'cs_n' | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise_across_reset, read_identity_register +1 |
| `spi_slave.288.CTN.1` | negate the term 'cs_n' | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise_across_reset, read_identity_register +3 |
| `spi_slave.288.DLY.1` | cs_n_d -> cs_n | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, read_identity_register |
| `spi_slave.288.DLY.2` | cs_n -> cs_n_d | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, read_identity_register |
| `spi_slave.288.LCR.1` | & -> \| | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.288.SDL.1` | delete 'cs_rise = ~cs_n_d & cs_n;' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.288.SIB.1` | assigns to cs_fall instead of cs_rise | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.288.SIB.2` | cs_n -> cs_fall | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, read_identity_register |
| `spi_slave.288.SIB.3` | cs_n -> rst_n | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise_across_reset, read_identity_register +1 |
| `spi_slave.288.STK.1` | cs_rise stuck at all-zeros (was '~cs_n_d & cs_n') | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, read_identity_register |
| `spi_slave.288.STK.2` | cs_rise stuck at all-ones (was '~cs_n_d & cs_n') | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.288.UOD.1` | drop the '~' before cs_n_d | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.288.VNG.1` | cs_rise inverted (was '~cs_n_d & cs_n') | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.296.EDG.1` | posedge clk -> negedge clk | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, a_turn_entry, read_identity_register +4 |
| `spi_slave.305.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.305.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.305.SIB.1` | rst_n -> cs_n | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.305.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.307.ENM.1` | S_IDLE -> S_CMD | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.307.SDL.1` | delete 'spi_state <= S_IDLE;' | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.313.SDL.1` | delete 'spi_state <= spi_state_next;' | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.342.SDL.1` | delete 'spi_state_next = spi_state;' | 9:lint 38:lint 40:lint | make lint: LATCH |
| `spi_slave.344.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.344.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.344.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.344.SIB.1` | cs_fall -> cs_n | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.344.SIB.2` | cs_fall -> cs_rise | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register +2 |
| `spi_slave.346.ENM.1` | S_CMD -> S_WRITE | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register +2 |
| `spi_slave.346.SDL.1` | delete 'spi_state_next = S_CMD;' | 9:killed 38:killed 40:killed | a_cs_fall_enters_cmd_across_reset, a_cs_fall_enters_cmd, read_identity_register |
| `spi_slave.350.CND.1` | if (cs_rise) -> if (!(...)) | 9:killed 38:killed 40:killed | a_idle_entered_only_on_cs_rise_across_reset, a_idle_entered_only_on_cs_rise, read_identity_register |
| `spi_slave.350.CSK.1` | if (cs_rise) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, read_identity_register |
| `spi_slave.350.CSK.2` | if (cs_rise) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_idle_entered_only_on_cs_rise_across_reset, a_idle_entered_only_on_cs_rise, read_identity_register |
| `spi_slave.350.EDL.1` | delete the else branch at line 350 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.350.SIB.1` | cs_rise -> cs_fall | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, read_identity_register |
| `spi_slave.350.SIB.2` | cs_rise -> cs_n | 9:survived 38:survived 40:survived |  |
| `spi_slave.352.ENM.1` | S_IDLE -> S_CMD | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, a_cmd_entered_only_on_cs_fall, read_identity_register |
| `spi_slave.352.SDL.1` | delete 'spi_state_next = S_IDLE;' | 9:killed 38:killed 40:killed | a_cs_rise_enters_idle, read_identity_register |
| `spi_slave.356.AIM.12` | SCK idle timeout does not poison a transaction in S_READ | 9:killed 38:killed 40:killed | a_silence_forces_dead, broken_frames_through_model |
| `spi_slave.356.AIM.13` | SCK idle timeout does not poison a transaction while the command byte is being received | 9:killed 38:killed 40:killed | a_silence_forces_dead, broken_frames_through_model |
| `spi_slave.356.AIM.22` | SCK idle timeout does not poison a transaction stuck in the read turnaround byte | 9:killed 38:killed 40:killed | a_silence_forces_dead, broken_frames_through_model |
| `spi_slave.356.AIM.6` | SCK idle timeout does not poison a transaction in S_WRITE | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.356.CND.1` | if (sck_timeout && (spi_state != S_IDLE)) -> if (!(...)) | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, idle_bus_after_reset |
| `spi_slave.356.CSK.1` | if (sck_timeout && (spi_state != S_IDLE)) -> if (1'b0): never taken | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.356.CSK.2` | if (sck_timeout && (spi_state != S_IDLE)) -> if (1'b1): always taken | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.356.CTD.1` | drop the term 'sck_timeout' | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.356.CTD.2` | drop the term '(spi_state != S_IDLE)' | 9:survived 38:survived 40:survived |  |
| `spi_slave.356.CTN.1` | negate the term 'sck_timeout' | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.356.CTN.2` | negate the term '(spi_state != S_IDLE)' | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.356.EDL.1` | delete the else branch at line 356 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.356.ENM.1` | S_IDLE -> S_CMD | 9:killed 38:killed 40:killed | a_silence_forces_dead, broken_frames_through_model |
| `spi_slave.356.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.356.ROR.1` | != -> == | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.356.SIB.1` | sck_timeout -> sck_d | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.356.SIB.2` | sck_timeout -> sck_fall | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.358.ENM.1` | S_DEAD -> S_IDLE | 9:killed 38:killed 40:killed | a_idle_entered_only_on_cs_rise_across_reset, a_idle_entered_only_on_cs_rise, random_walk |
| `spi_slave.358.SDL.1` | delete 'spi_state_next = S_DEAD;' | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.362.EDL.1` | delete the else branch at line 362 | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.366.CID.1` | delete the case item 'S_IDLE': it takes the default branch | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, idle_bus_after_reset |
| `spi_slave.366.CIS.1` | case labels S_IDLE and S_CMD swapped | 9:killed 38:killed 40:killed | a_idle_entered_only_on_cs_rise_across_reset, a_idle_entered_only_on_cs_rise, read_identity_register +1 |
| `spi_slave.366.ENM.1` | S_IDLE -> S_CMD | 9:killed 38:killed 40:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset |
| `spi_slave.366.SDL.1` | delete 'spi_state_next = S_IDLE;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.368.AIM.1` | Command direction decoded from the latched rw instead of the arriving rx_byte[7] | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register |
| `spi_slave.368.BSL.1` | rx_byte[7] -> [6] | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register |
| `spi_slave.368.BSL.2` | rx_byte[7] -> [8] | 9:lint 38:lint 40:lint | make lint: SELRANGE |
| `spi_slave.368.CID.1` | delete the case item 'S_CMD': it takes the default branch | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.368.CIS.1` | case labels S_CMD and S_WRITE swapped | 9:killed 38:killed 40:killed | a_write_entry, a_turn_entry, read_identity_register |
| `spi_slave.368.CND.1` | if (byte_done) -> if (!(...)) | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register |
| `spi_slave.368.CSK.1` | if (byte_done) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register |
| `spi_slave.368.ENM.1` | S_TURN -> S_READ | 9:killed 38:killed 40:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register |
| `spi_slave.368.ENM.2` | S_WRITE -> S_TURN | 9:killed 38:killed 40:killed | a_turn_entry, write_scratch_read_back |
| `spi_slave.368.SDL.1` | delete 'spi_state_next = rx_byte[7] ? S_TURN : S_WRITE;' | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.368.TRN.1` | swap the branches of ?: | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register |
| `spi_slave.371.CID.1` | delete the case item 'S_WRITE': it takes the default branch | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, write_scratch_read_back |
| `spi_slave.371.CIS.1` | case labels S_WRITE and S_TURN swapped | 9:killed 38:killed 40:killed | a_write_entry, a_read_phase_after_rd_first, read_identity_register +1 |
| `spi_slave.371.ENM.1` | S_WRITE -> S_TURN | 9:killed 38:killed 40:killed | a_turn_entry, write_scratch_read_back |
| `spi_slave.371.SDL.1` | delete 'spi_state_next = S_WRITE;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.376.AIM.21` | Turnaround ends on the last falling edge of the turnaround byte instead of its eighth rising edge | 9:killed 38:killed 40:killed | a_read_entry, read_identity_register |
| `spi_slave.376.CID.1` | delete the case item 'S_TURN': it takes the default branch | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.376.CIS.1` | case labels S_TURN and S_READ swapped | 9:killed 38:killed 40:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register |
| `spi_slave.376.CND.1` | if (byte_done) -> if (!(...)) | 9:killed 38:killed 40:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register |
| `spi_slave.376.CSK.1` | if (byte_done) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register |
| `spi_slave.376.ENM.1` | S_READ -> S_DEAD | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.376.SDL.1` | delete 'spi_state_next = S_READ;' | 9:killed 38:killed 40:killed | a_rd_first_once, read_identity_register |
| `spi_slave.377.CID.1` | delete the case item 'S_READ': it takes the default branch | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.377.CIS.1` | case labels S_READ and S_DEAD swapped | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, a_read_entry, read_identity_register |
| `spi_slave.377.ENM.1` | S_READ -> S_DEAD | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.377.SDL.1` | delete 'spi_state_next = S_READ;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.379.CID.1` | delete the case item 'S_DEAD': it takes the default branch | 9:survived 38:survived 40:survived |  |
| `spi_slave.379.ENM.1` | S_DEAD -> S_IDLE | 9:killed 38:killed 40:killed | a_idle_entered_only_on_cs_rise_across_reset, a_idle_entered_only_on_cs_rise, random_walk |
| `spi_slave.379.SDL.1` | delete 'spi_state_next = S_DEAD;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.380.ENM.1` | S_DEAD -> S_IDLE | 9:survived 38:survived 40:survived |  |
| `spi_slave.380.SDL.1` | delete 'spi_state_next = S_DEAD;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.402.CST.1` | 3'd7 -> 3'd6 | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.402.CTD.1` | drop the term 'sck_rise' | 9:killed 38:killed 40:killed | a_turn_entry, a_read_phase_after_rd_first, read_identity_register +4 |
| `spi_slave.402.CTD.2` | drop the term '(bit_count == 3'd7)' | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.402.CTN.1` | negate the term 'sck_rise' | 9:killed 38:killed 40:killed | a_turn_entry, a_read_phase_after_rd_first, read_identity_register +4 |
| `spi_slave.402.CTN.2` | negate the term '(bit_count == 3'd7)' | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.402.LCR.1` | & -> \| | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +5 |
| `spi_slave.402.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.402.SDL.1` | delete 'byte_done = sck_rise & (bit_count == 3'd7);' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.402.SIB.1` | sck_rise -> sck_d | 9:killed 38:killed 40:killed | a_turn_entry, a_read_phase_after_rd_first, read_identity_register +4 |
| `spi_slave.402.SIB.2` | sck_rise -> sck_fall | 9:killed 38:killed 40:killed | a_turn_entry, a_read_entry, read_identity_register +3 |
| `spi_slave.402.STK.1` | byte_done stuck at all-zeros (was 'sck_rise & (bit_count == 3'd7)') | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.402.STK.2` | byte_done stuck at all-ones (was 'sck_rise & (bit_count == 3'd7)') | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.402.VNG.1` | byte_done inverted (was 'sck_rise & (bit_count == 3'd7)') | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +6 |
| `spi_slave.406.EDG.1` | posedge clk -> negedge clk | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.428.BDL.1` | empty the 2-statement body of the if at line 428 | 9:survived 38:survived 40:survived |  |
| `spi_slave.428.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 38:survived 40:survived |  |
| `spi_slave.428.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.428.SIB.1` | rst_n -> cs_n | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.428.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.430.CST.1` | 0 -> 1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.430.SDL.1` | delete 'bit_count <= 0;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.431.CST.1` | 0 -> 1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.431.SDL.1` | delete 'byte_count <= 0;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.435.BDL.1` | empty the 2-statement body of the if at line 435 | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_follows_byte_done, broken_frames_through_model +3 |
| `spi_slave.435.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.435.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_follows_byte_done, broken_frames_through_model +3 |
| `spi_slave.435.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.435.EDL.1` | delete the else branch at line 435 | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.435.SIB.1` | cs_fall -> cs_n | 9:survived 38:survived 40:survived |  |
| `spi_slave.435.SIB.2` | cs_fall -> cs_rise | 9:survived 26:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, framing_corners +6 |
| `spi_slave.437.CST.1` | 0 -> 1 | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.437.SDL.1` | delete 'bit_count <= 0;' | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_follows_byte_done, broken_frames_through_model +3 |
| `spi_slave.438.CST.1` | 0 -> 1 | 9:killed 38:killed 40:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.438.SDL.1` | delete 'byte_count <= 0;' | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model +1 |
| `spi_slave.442.BDL.1` | empty the 2-statement body of the if at line 442 | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.442.CND.1` | if (sck_rise) -> if (!(...)) | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_miso_still_outside_read_across_reset, read_identity_register +1 |
| `spi_slave.442.CSK.1` | if (sck_rise) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.442.EDL.1` | delete the else branch at line 442 | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.442.SIB.1` | sck_rise -> sck_d | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_miso_still_outside_read_across_reset, read_identity_register +1 |
| `spi_slave.442.SIB.2` | sck_rise -> sck_fall | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_miso_still_outside_read_across_reset, read_identity_register +1 |
| `spi_slave.444.AOR.1` | + -> - | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.444.CST.1` | 1 -> 0 | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.444.CST.2` | 1 -> 2 | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.444.SDL.1` | delete 'bit_count <= bit_count + 1;' | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.444.STK.1` | bit_count stuck at all-zeros (was 'bit_count + 1') | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.444.STK.2` | bit_count stuck at all-ones (was 'bit_count + 1') | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +3 |
| `spi_slave.444.VNG.1` | bit_count inverted (was 'bit_count + 1') | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.446.AIM.27` | byte_count saturates at 2 instead of 15, so it can never reach the three-byte minimum | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.446.AIM.4` | byte_count counts only bytes completed in S_WRITE, so the command byte is not counted | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.446.CND.1` | if (byte_done && !(&byte_count)) -> if (!(...)) | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.446.CSK.1` | if (byte_done && !(&byte_count)) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.446.CTD.1` | drop the term 'byte_done' | 9:killed 38:killed 40:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.446.CTD.2` | drop the term '!(&byte_count)' | 9:survived 26:killed 38:killed 40:killed | key_and_control_flags_third_pass |
| `spi_slave.446.CTN.1` | negate the term 'byte_done' | 9:killed 38:killed 40:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.446.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.446.RDX.1` | reduction &byte_count -> \|byte_count | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.446.UOD.1` | drop the '!' before ( | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.448.AOR.1` | + -> - | 9:killed 38:killed 40:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.448.CST.1` | 1 -> 0 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.448.CST.2` | 1 -> 2 | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.448.SDL.1` | delete 'byte_count <= byte_count + 1;' | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.448.STK.1` | byte_count stuck at all-zeros (was 'byte_count + 1') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.448.STK.2` | byte_count stuck at all-ones (was 'byte_count + 1') | 9:killed 38:killed 40:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.448.VNG.1` | byte_count inverted (was 'byte_count + 1') | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.468.CCS.1` | swap 'rx_shift' and 'sdio_in' | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register +3 |
| `spi_slave.468.SDL.1` | delete 'rx_byte = {rx_shift, sdio_in};' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `spi_slave.468.SIB.1` | sdio_in -> sdio_oe | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| `spi_slave.468.SIB.2` | sdio_in -> sdio_out | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| `spi_slave.468.STK.1` | rx_byte stuck at all-zeros (was '{rx_shift, sdio_in}') | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.468.STK.2` | rx_byte stuck at all-ones (was '{rx_shift, sdio_in}') | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.468.VNG.1` | rx_byte inverted (was '{rx_shift, sdio_in}') | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register +3 |
| `spi_slave.470.EDG.1` | posedge clk -> negedge clk | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_follows_byte_done, read_identity_register +1 |
| `spi_slave.496.BDL.1` | empty the 7-statement body of the if at line 496 | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, write_scratch_read_back |
| `spi_slave.496.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, write_scratch_read_back |
| `spi_slave.496.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_write_entry, a_read_never_resolved, read_identity_register |
| `spi_slave.496.SIB.1` | rst_n -> cs_n | 9:killed 38:killed 40:killed | a_write_entry, a_read_never_resolved, read_identity_register |
| `spi_slave.496.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | a_write_entry, a_read_never_resolved, read_identity_register |
| `spi_slave.498.CST.1` | 7'h00 -> 7'h1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.498.SDL.1` | delete 'rx_shift <= 7'h00;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.499.CST.1` | 1'b0 -> 1'b1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.499.SDL.1` | delete 'rw <= 1'b0;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.500.CST.1` | 7'h00 -> 7'h1 | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.500.SDL.1` | delete 'addr <= 7'h00;' | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, write_scratch_read_back |
| `spi_slave.501.CST.1` | 8'h00 -> 8'h1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.501.SDL.1` | delete 'held_data <= 8'h00;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.502.CST.1` | 1'b0 -> 1'b1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.502.SDL.1` | delete 'held_valid <= 1'b0;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.503.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_no_strobe_with_sck_quiet_low, idle_bus_after_reset +1 |
| `spi_slave.503.SDL.1` | delete 'wr_en <= 1'b0;' | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.504.CST.1` | 8'h00 -> 8'h1 | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.504.SDL.1` | delete 'wdata <= 8'h00;' | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.507.EDL.1` | delete the else branch at line 507 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.509.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_no_strobe_with_sck_quiet_low, a_strobe_follows_byte_done, idle_bus_after_reset +2 |
| `spi_slave.509.SDL.1` | delete 'wr_en <= 1'b0;' | 9:killed 38:killed 40:killed | a_strobe_follows_byte_done, a_strobe_one_clock, write_scratch_read_back +6 |
| `spi_slave.514.AIM.20` | Write address auto-increment fires on each completed write byte instead of on the clock after the wr_en strobe | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, write_scratch_read_back +2 |
| `spi_slave.514.AIM.44` | Write auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, key_and_control_flags_third_pass |
| `spi_slave.514.AIM.65` | Write auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, key_and_control_flags_third_pass |
| `spi_slave.514.AOR.1` | + -> - | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, write_scratch_read_back |
| `spi_slave.514.CND.1` | if (wr_en) -> if (!(...)) | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, idle_bus_after_reset |
| `spi_slave.514.CSK.1` | if (wr_en) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, idle_bus_after_reset |
| `spi_slave.514.CST.1` | 7'd1 -> 7'd0 | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, write_scratch_read_back |
| `spi_slave.514.CST.2` | 7'd1 -> 7'd2 | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, write_scratch_read_back |
| `spi_slave.514.SDL.1` | delete 'addr <= addr + 7'd1;' | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, write_scratch_read_back |
| `spi_slave.514.STK.1` | addr stuck at all-zeros (was 'addr + 7'd1') | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, write_scratch_read_back |
| `spi_slave.514.STK.2` | addr stuck at all-ones (was 'addr + 7'd1') | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, write_scratch_read_back |
| `spi_slave.514.VNG.1` | addr inverted (was 'addr + 7'd1') | 9:killed 38:killed 40:killed | a_addr_steps_after_strobe_across_reset, a_addr_steps_after_strobe, write_scratch_read_back |
| `spi_slave.516.AIM.47` | rx_shift also shifts on falling SCK edges, so MOSI is staged on both clock phases instead of only the rising one. | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.516.CND.1` | if (sck_rise) -> if (!(...)) | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.516.CSK.1` | if (sck_rise) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.516.SIB.1` | sck_rise -> sck_d | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.516.SIB.2` | sck_rise -> sck_fall | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.518.AIM.46` | Receive staging register shifts toward the LSB, so bits are staged in the wrong order for rx_byte. | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register +3 |
| `spi_slave.518.BSL.1` | rx_shift[5:0] -> [6:1] | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.518.CCS.1` | swap 'rx_shift[5:0]' and 'sdio_in' | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.518.SDL.1` | delete 'rx_shift <= {rx_shift[5:0], sdio_in};' | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.518.SIB.1` | sdio_in -> sdio_oe | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.518.SIB.2` | sdio_in -> sdio_out | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.518.STK.1` | rx_shift stuck at all-zeros (was '{rx_shift[5:0], sdio_in}') | 9:killed 38:killed 40:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register +1 |
| `spi_slave.518.STK.2` | rx_shift stuck at all-ones (was '{rx_shift[5:0], sdio_in}') | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| `spi_slave.518.VNG.1` | rx_shift inverted (was '{rx_shift[5:0], sdio_in}') | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register +3 |
| `spi_slave.522.BDL.1` | empty the 2-statement body of the if at line 522 | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, scratch_through_model |
| `spi_slave.522.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register +1 |
| `spi_slave.522.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, scratch_through_model |
| `spi_slave.522.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register +1 |
| `spi_slave.522.SIB.1` | cs_fall -> cs_n | 9:survived 38:survived 40:survived |  |
| `spi_slave.522.SIB.2` | cs_fall -> cs_rise | 9:survived 38:survived 40:survived |  |
| `spi_slave.524.AIM.11` | held_valid survives cs_fall, so the delay line carries a byte into the next transaction | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, scratch_through_model |
| `spi_slave.524.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.524.SDL.1` | delete 'held_valid <= 1'b0;' | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, scratch_through_model |
| `spi_slave.525.AIM.10` | rw is no longer cleared on cs_fall, so it keeps the previous transaction's direction | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| `spi_slave.525.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| `spi_slave.525.SDL.1` | delete 'rw <= 1'b0;' | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| `spi_slave.528.AIM.23` | rw is reloaded from bit 7 of every completed byte, not only the command byte | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.528.AIM.32` | The delay line is flushed at cs_rise, releasing the held byte (the CRC) as a data write | 9:killed 38:killed 40:killed | a_no_strobe_with_sck_quiet_low, a_strobe_not_with_end_pulse, write_scratch_read_back +1 |
| `spi_slave.528.CND.1` | if (byte_done) -> if (!(...)) | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +2 |
| `spi_slave.528.CSK.1` | if (byte_done) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register +1 |
| `spi_slave.528.CSK.2` | if (byte_done) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register |
| `spi_slave.528.EDL.1` | delete the else branch at line 528 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.531.AIM.57` | The command-capture branch also runs when the turnaround (dummy) byte completes, reloading rw and addr from the dummy byte | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.531.BDL.1` | empty the 2-statement body of the if at line 531 | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.531.CSK.1` | if (spi_state == S_CMD) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.531.CSK.2` | if (spi_state == S_CMD) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register +1 |
| `spi_slave.531.ENM.1` | S_CMD -> S_WRITE | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.531.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register +1 |
| `spi_slave.533.BSL.1` | rx_byte[7] -> [6] | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.533.BSL.2` | rx_byte[7] -> [8] | 9:lint 38:lint 40:lint | make lint: SELRANGE |
| `spi_slave.533.SDL.1` | delete 'rw <= rx_byte[7];' | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.533.STK.1` | rw stuck at all-zeros (was 'rx_byte[7]') | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.533.STK.2` | rw stuck at all-ones (was 'rx_byte[7]') | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, write_scratch_read_back |
| `spi_slave.533.VNG.1` | rw inverted (was 'rx_byte[7]') | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.534.AIM.14` | The command byte arms the write delay line, so held_valid is set before any data byte has arrived | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.534.AIM.15` | Starting address is taken from the pre-edge rx_shift instead of the completed command byte, so it is the command shifted right by one | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| `spi_slave.534.AIM.36` | Starting address from the command byte is loaded only for read commands, not for writes | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| `spi_slave.534.AIM.50` | The command byte's starting address is loaded only for write commands, so a read command leaves addr at its previous value | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| `spi_slave.534.AIM.54` | The starting address loaded from the command byte is one too high | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| `spi_slave.534.BSL.1` | rx_byte[6:0] -> [7:1] | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| `spi_slave.534.SDL.1` | delete 'addr <= rx_byte[6:0];' | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| `spi_slave.534.STK.1` | addr stuck at all-zeros (was 'rx_byte[6:0]') | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, write_scratch_read_back |
| `spi_slave.534.STK.2` | addr stuck at all-ones (was 'rx_byte[6:0]') | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| `spi_slave.534.VNG.1` | addr inverted (was 'rx_byte[6:0]') | 9:killed 38:killed 40:killed | a_addr_loads_from_command_across_reset, a_addr_loads_from_command, read_identity_register |
| `spi_slave.539.AIM.31` | The write delay line keeps releasing data bytes in the poisoned S_DEAD state | 9:killed 38:killed 40:killed | a_strobe_only_from_write, broken_frames_through_model |
| `spi_slave.539.BDL.1` | empty the 3-statement body of the if at line 539 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.539.CSK.1` | if (spi_state == S_WRITE) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.539.CSK.2` | if (spi_state == S_WRITE) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_strobe_only_from_write, read_identity_register +1 |
| `spi_slave.539.EDL.1` | delete the else branch at line 539 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.539.ENM.1` | S_WRITE -> S_TURN | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.539.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_strobe_only_from_write, read_identity_register +1 |
| `spi_slave.541.AIM.24` | wdata is loaded from the delay line on every data byte completion, including the first, when nothing valid is held | 9:survived 30:killed 38:killed 40:killed | wdata_holds_between_strobes |
| `spi_slave.541.BDL.1` | empty the 2-statement body of the if at line 541 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.541.CND.1` | if (held_valid) -> if (!(...)) | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.541.CSK.1` | if (held_valid) -> if (1'b1): always taken | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.543.SDL.1` | delete 'wdata <= held_data;' | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.543.STK.1` | wdata stuck at all-zeros (was 'held_data') | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.543.STK.2` | wdata stuck at all-ones (was 'held_data') | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.543.VNG.1` | wdata inverted (was 'held_data') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.544.CST.1` | 1'b1 -> 1'b0 | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.544.SDL.1` | delete 'wr_en <= 1'b1;' | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.545.AIM.37` | The delay line only captures a new byte into held_data when it is also releasing one, so the first data byte is never stored | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.548.AIM.58` | The delay line stores the pre-edge staging register (previous seven bits, zero-extended) rather than the completed byte rx_byte | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.548.SDL.1` | delete 'held_data <= rx_byte;' | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.548.STK.1` | held_data stuck at all-zeros (was 'rx_byte') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.548.STK.2` | held_data stuck at all-ones (was 'rx_byte') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.548.VNG.1` | held_data inverted (was 'rx_byte') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.549.AIM.56` | The delay line is marked valid only from the second data byte on, so the first data byte after the command is never released | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.549.CST.1` | 1'b1 -> 1'b0 | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.549.SDL.1` | delete 'held_valid <= 1'b1;' | 9:killed 38:killed 40:killed | a_strobe_count_excludes_crc, write_scratch_read_back |
| `spi_slave.553.AIM.2` | addr auto-increments at the end of the turnaround byte as well as after each read data byte | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register |
| `spi_slave.553.AIM.49` | Read auto-increment of addr also happens in the poisoned S_DEAD state. | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, broken_frames_through_model |
| `spi_slave.553.CSK.1` | if (spi_state == S_READ) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register |
| `spi_slave.553.EDL.1` | delete the else branch at line 553 | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.553.ENM.1` | S_READ -> S_DEAD | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.553.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_addr_holds_otherwise_across_reset, a_addr_holds_otherwise, read_identity_register +2 |
| `spi_slave.555.AIM.43` | Read auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, random_walk |
| `spi_slave.555.AIM.66` | Read auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, random_walk |
| `spi_slave.555.AOR.1` | + -> - | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.555.CST.1` | 7'd1 -> 7'd0 | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.555.CST.2` | 7'd1 -> 7'd2 | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.555.SDL.1` | delete 'addr <= addr + 7'd1;' | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.555.STK.1` | addr stuck at all-zeros (was 'addr + 7'd1') | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.555.STK.2` | addr stuck at all-ones (was 'addr + 7'd1') | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.555.VNG.1` | addr inverted (was 'addr + 7'd1') | 9:killed 38:killed 40:killed | a_addr_steps_after_read_byte_across_reset, a_addr_steps_after_read_byte, read_identity_register |
| `spi_slave.568.EDG.1` | posedge clk -> negedge clk | 9:survived 38:survived 40:survived |  |
| `spi_slave.588.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 38:survived 40:survived |  |
| `spi_slave.588.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.588.SIB.1` | rst_n -> cs_n | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.588.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.590.CST.1` | 8'h00 -> 8'h1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.590.SDL.1` | delete 'crc <= 8'h00;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.593.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.593.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.593.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.593.EDL.1` | delete the else branch at line 593 | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.593.SIB.1` | cs_fall -> cs_n | 9:survived 38:survived 40:survived |  |
| `spi_slave.593.SIB.2` | cs_fall -> cs_rise | 9:survived 26:killed 38:killed 40:killed | framing_corners |
| `spi_slave.595.CST.1` | 8'h00 -> 8'h1 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.595.SDL.1` | delete 'crc <= 8'h00;' | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.598.AIM.3` | CRC does not accumulate the command byte's bits | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.598.CND.1` | if (sck_rise) -> if (!(...)) | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.598.CSK.1` | if (sck_rise) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.598.CSK.2` | if (sck_rise) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.598.EDL.1` | delete the else branch at line 598 | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.598.SIB.1` | sck_rise -> sck_d | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.598.SIB.2` | sck_rise -> sck_fall | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.600.AIM.19` | CRC-8 feedback uses polynomial 0x1D (SAE J1850) instead of the documented 0x07 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.AIM.45` | CRC feedback uses the previously received bit (rx_shift[0]) instead of the bit arriving on this rising edge | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.600.AIM.62` | CRC-8 polynomial is XORed in before the shift instead of after it | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.BSL.1` | crc[7] -> [6] | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.BSL.2` | crc[7] -> [8] | 9:lint 38:lint 40:lint | make lint: SELRANGE |
| `spi_slave.600.CND.1` | if (crc[7] ^ sdio_in) -> if (!(...)) | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.CSK.1` | if (crc[7] ^ sdio_in) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.600.CSK.2` | if (crc[7] ^ sdio_in) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.CST.1` | 1 -> 0 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.CST.2` | 1 -> 2 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.CST.3` | 8'h07 -> 8'h6 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.CST.4` | 8'h07 -> 8'h8 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.LCR.1` | ^ -> \| | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.LCR.2` | ^ -> \| | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.SDL.1` | delete 'crc <= (crc << 1) ^ 8'h07;' | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.600.SHF.1` | << -> >> | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.SIB.1` | sdio_in -> sdio_oe | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.600.SIB.2` | sdio_in -> sdio_out | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.600.STK.1` | crc stuck at all-zeros (was '(crc << 1) ^ 8'h07') | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.600.STK.2` | crc stuck at all-ones (was '(crc << 1) ^ 8'h07') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.600.VNG.1` | crc inverted (was '(crc << 1) ^ 8'h07') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.601.CST.1` | 1 -> 0 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.601.CST.2` | 1 -> 2 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.601.SDL.1` | delete 'crc <= (crc << 1);' | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.601.SHF.1` | << -> >> | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.601.STK.1` | crc stuck at all-zeros (was '(crc << 1)') | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.601.STK.2` | crc stuck at all-ones (was '(crc << 1)') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.601.VNG.1` | crc inverted (was '(crc << 1)') | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.611.EDG.1` | posedge clk -> negedge clk | 9:killed 38:killed 40:killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register +3 |
| `spi_slave.635.BDL.1` | empty the 3-statement body of the if at line 635 | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.635.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.635.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.635.SIB.1` | rst_n -> cs_n | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.635.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.637.CST.1` | 8'h00 -> 8'h1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.637.SDL.1` | delete 'tx_shift <= 8'h00;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.638.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.638.SDL.1` | delete 'sdio_out <= 1'b0;' | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.638.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.639.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_miso_enable_tracks_read, idle_bus_after_reset +1 |
| `spi_slave.639.SDL.1` | delete 'sdio_oe <= 1'b0;' | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.639.SIB.1` | assigns to sdio_out instead of sdio_oe | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.642.EDL.1` | delete the else branch at line 642 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.655.AIM.17` | MISO output enable also asserted during the turnaround byte | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.655.AIM.28` | MISO output enable is also held on in the poisoned S_DEAD state, not only in S_READ | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, broken_frames_through_model |
| `spi_slave.655.AIM.33` | sdio_oe is held one clock past the end of S_READ (CS rise or SCK timeout) because it also follows the current state | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.655.AIM.7` | sdio_oe registered from the current state rather than the next state | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.655.ENM.1` | S_READ -> S_DEAD | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.655.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, idle_bus_after_reset |
| `spi_slave.655.SDL.1` | delete 'sdio_oe <= (spi_state_next == S_READ);' | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.655.SIB.1` | assigns to sdio_out instead of sdio_oe | 9:killed 38:killed 40:killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register +3 |
| `spi_slave.655.STK.1` | sdio_oe stuck at all-zeros (was '(spi_state_next == S_READ)') | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.655.STK.2` | sdio_oe stuck at all-ones (was '(spi_state_next == S_READ)') | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, idle_bus_after_reset |
| `spi_slave.655.VNG.1` | sdio_oe inverted (was '(spi_state_next == S_READ)') | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, idle_bus_after_reset |
| `spi_slave.657.AIM.61` | The MISO load/shift logic runs on both SCK edges instead of only falling edges | 9:killed 38:killed 40:killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register |
| `spi_slave.657.CND.1` | if (sck_fall) -> if (!(...)) | 9:killed 38:killed 40:killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register +2 |
| `spi_slave.657.CSK.1` | if (sck_fall) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.657.CSK.2` | if (sck_fall) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register +2 |
| `spi_slave.657.SIB.1` | sck_fall -> sck_d | 9:killed 38:killed 40:killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register +2 |
| `spi_slave.657.SIB.2` | sck_fall -> sck_rise | 9:killed 38:killed 40:killed | a_miso_changes_on_sck_fall_across_reset, a_miso_changes_on_sck_fall, read_identity_register +2 |
| `spi_slave.664.BDL.1` | empty the 2-statement body of the if at line 664 | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.664.CND.1` | if ((spi_state == S_TURN) && (bit_count == 3'd7)) -> if (!(...)) | 9:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.CSK.1` | if ((spi_state == S_TURN) && (bit_count == 3'd7)) -> if (1'b0): never taken | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.664.CSK.2` | if ((spi_state == S_TURN) && (bit_count == 3'd7)) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.CST.1` | 3'd7 -> 3'd6 | 9:survived 22:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.CTD.1` | drop the term '(spi_state == S_TURN)' | 9:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.CTD.2` | drop the term '(bit_count == 3'd7)' | 9:survived 22:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.CTN.1` | negate the term '(spi_state == S_TURN)' | 9:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.CTN.2` | negate the term '(bit_count == 3'd7)' | 9:survived 22:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.ENM.1` | S_TURN -> S_READ | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.664.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.664.ROR.2` | == -> != | 9:survived 22:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.666.AIM.42` | The first read byte, loaded at the end of the turnaround, is loaded pre-shifted | 9:survived 38:survived 40:survived |  |
| `spi_slave.666.SDL.1` | delete 'tx_shift <= rdata;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.666.STK.1` | tx_shift stuck at all-zeros (was 'rdata') | 9:survived 38:survived 40:survived |  |
| `spi_slave.666.STK.2` | tx_shift stuck at all-ones (was 'rdata') | 9:survived 38:survived 40:survived |  |
| `spi_slave.666.VNG.1` | tx_shift inverted (was 'rdata') | 9:survived 38:survived 40:survived |  |
| `spi_slave.667.AIM.63` | The first read byte's MSB on MISO is taken from the old tx_shift instead of the freshly loaded rdata | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.667.BSL.1` | rdata[7] -> [6] | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.667.BSL.2` | rdata[7] -> [8] | 9:lint 38:lint 40:lint | make lint: SELRANGE |
| `spi_slave.667.SDL.1` | delete 'sdio_out <= rdata[7];' | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.667.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.667.STK.1` | sdio_out stuck at all-zeros (was 'rdata[7]') | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.667.STK.2` | sdio_out stuck at all-ones (was 'rdata[7]') | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.667.VNG.1` | sdio_out inverted (was 'rdata[7]') | 9:survived 26:killed 38:killed 40:killed | miso_first_bit_and_wdata |
| `spi_slave.671.AIM.38` | The MISO load/shift logic also runs during the turnaround byte, not only in S_READ | 9:survived 22:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.671.AIM.48` | The MISO load/shift logic keeps running in the poisoned S_DEAD state as well as in S_READ. | 9:survived 22:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, broken_frames_through_model |
| `spi_slave.671.CSK.1` | if (spi_state == S_READ) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.671.CSK.2` | if (spi_state == S_READ) -> if (1'b1): always taken | 9:survived 22:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.671.EDL.1` | delete the else branch at line 671 | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.671.ENM.1` | S_READ -> S_DEAD | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.671.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_miso_still_outside_read_across_reset, a_miso_still_outside_read, read_identity_register |
| `spi_slave.676.BDL.1` | empty the 2-statement body of the if at line 676 | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.676.CSK.1` | if (bit_count == 3'd0) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.676.CSK.2` | if (bit_count == 3'd0) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.676.CST.1` | 3'd0 -> 3'd1 | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.676.ROR.1` | == -> != | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.678.AIM.41` | Read bytes after the first are loaded into tx_shift already shifted left, as if bit 7 had been sent by the load | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.678.SDL.1` | delete 'tx_shift <= rdata;' | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.678.STK.1` | tx_shift stuck at all-zeros (was 'rdata') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.678.STK.2` | tx_shift stuck at all-ones (was 'rdata') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.678.VNG.1` | tx_shift inverted (was 'rdata') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.679.AIM.64` | On each later read byte boundary, MISO's first bit is taken from the stale tx_shift instead of the newly loaded rdata | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.679.BSL.1` | rdata[7] -> [6] | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.679.BSL.2` | rdata[7] -> [8] | 9:lint 38:lint 40:lint | make lint: SELRANGE |
| `spi_slave.679.SDL.1` | delete 'sdio_out <= rdata[7];' | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.679.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.679.STK.1` | sdio_out stuck at all-zeros (was 'rdata[7]') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.679.STK.2` | sdio_out stuck at all-ones (was 'rdata[7]') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.679.VNG.1` | sdio_out inverted (was 'rdata[7]') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.684.EDL.1` | delete the else branch at line 684 | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.686.BSL.1` | tx_shift[6:0] -> [7:1] | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.686.CCS.1` | swap 'tx_shift[6:0]' and '1'b0' | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.686.CST.1` | 1'b0 -> 1'b1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.686.SDL.1` | delete 'tx_shift <= {tx_shift[6:0], 1'b0};' | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.686.STK.1` | tx_shift stuck at all-zeros (was '{tx_shift[6:0], 1'b0}') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.686.STK.2` | tx_shift stuck at all-ones (was '{tx_shift[6:0], 1'b0}') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.686.VNG.1` | tx_shift inverted (was '{tx_shift[6:0], 1'b0}') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.687.BSL.1` | tx_shift[6] -> [5] | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.687.BSL.2` | tx_shift[6] -> [7] | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.687.SDL.1` | delete 'sdio_out <= tx_shift[6];' | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.687.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:killed 38:killed 40:killed | a_miso_enable_tracks_read, read_identity_register |
| `spi_slave.687.STK.1` | sdio_out stuck at all-zeros (was 'tx_shift[6]') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.687.STK.2` | sdio_out stuck at all-ones (was 'tx_shift[6]') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.687.VNG.1` | sdio_out inverted (was 'tx_shift[6]') | 9:killed 38:killed 40:killed | read_identity_register |
| `spi_slave.715.AIM.18` | placeholder | 9:survived 38:survived 40:survived |  |
| `spi_slave.715.AIM.25` | rd_first also fires on the last falling edge of the command byte, in every frame | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.AIM.60` | rd_first is raised on the eighth rising edge of the turnaround byte instead of on the falling edge that loads the first read byte | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, read_identity_register |
| `spi_slave.715.AIM.8` | rd_first also pulses on the last falling edge of every read data byte | 9:killed 38:killed 40:killed | a_rd_first_once, a_rd_first_on_last_turn_fall, read_identity_register |
| `spi_slave.715.CST.1` | 3'd7 -> 3'd6 | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, read_identity_register |
| `spi_slave.715.CTD.1` | drop the term 'sck_fall' | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.CTD.2` | drop the term '(spi_state == S_TURN)' | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.CTD.3` | drop the term '(bit_count == 3'd7)' | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.CTN.1` | negate the term 'sck_fall' | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.CTN.2` | negate the term '(spi_state == S_TURN)' | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.CTN.3` | negate the term '(bit_count == 3'd7)' | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.ENM.1` | S_TURN -> S_READ | 9:killed 38:killed 40:killed | a_read_phase_after_rd_first, a_rd_first_on_last_turn_fall, read_identity_register +1 |
| `spi_slave.715.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.LCR.2` | && -> \|\| | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.ROR.2` | == -> != | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.SDL.1` | delete 'rd_first = sck_fall && (spi_state == S_TURN) && (bit_count =' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.715.SIB.1` | sck_fall -> sck_d | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register |
| `spi_slave.715.SIB.2` | sck_fall -> sck_rise | 9:killed 38:killed 40:killed | a_rd_first_on_last_turn_fall, read_identity_register |
| `spi_slave.715.STK.1` | rd_first stuck at all-zeros (was 'sck_fall && (spi_state == S_TURN) && (bi') | 9:killed 38:killed 40:killed | a_read_phase_after_rd_first, read_identity_register |
| `spi_slave.715.STK.2` | rd_first stuck at all-ones (was 'sck_fall && (spi_state == S_TURN) && (bi') | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_rd_first_on_last_turn_fall, idle_bus_after_reset +2 |
| `spi_slave.715.VNG.1` | rd_first inverted (was 'sck_fall && (spi_state == S_TURN) && (bi') | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_rd_first_on_last_turn_fall, idle_bus_after_reset +2 |
| `spi_slave.734.AIM.26` | rd_byte_done is raised on the falling edge after a read byte's eighth rising edge instead of on the eighth rising edge itself | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +3 |
| `spi_slave.734.AIM.53` | rd_byte_done also pulses on completed bytes in the poisoned S_DEAD state | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, broken_frames_through_model +1 |
| `spi_slave.734.AIM.9` | rd_byte_done also pulses on the end of the turnaround byte | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +1 |
| `spi_slave.734.CTD.1` | drop the term 'byte_done' | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +1 |
| `spi_slave.734.CTD.2` | drop the term '(spi_state == S_READ)' | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +1 |
| `spi_slave.734.CTN.1` | negate the term 'byte_done' | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +3 |
| `spi_slave.734.CTN.2` | negate the term '(spi_state == S_READ)' | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +3 |
| `spi_slave.734.ENM.1` | S_READ -> S_DEAD | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_holds_otherwise_across_reset, read_identity_register +1 |
| `spi_slave.734.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +1 |
| `spi_slave.734.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte_across_reset, read_identity_register +3 |
| `spi_slave.734.SDL.1` | delete 'rd_byte_done = byte_done && (spi_state == S_READ);' | 9:lint 38:lint 40:lint | make lint: UNDRIVEN |
| `spi_slave.734.STK.1` | rd_byte_done stuck at all-zeros (was 'byte_done && (spi_state == S_READ)') | 9:killed 38:killed 40:killed | a_rd_byte_done_exact, a_addr_holds_otherwise_across_reset, read_identity_register +1 |
| `spi_slave.734.STK.2` | rd_byte_done stuck at all-ones (was 'byte_done && (spi_state == S_READ)') | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_rd_byte_done_exact, idle_bus_after_reset +3 |
| `spi_slave.734.VNG.1` | rd_byte_done inverted (was 'byte_done && (spi_state == S_READ)') | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_rd_byte_done_exact, idle_bus_after_reset +3 |
| `spi_slave.746.EDG.1` | posedge clk -> negedge clk | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.771.BDL.1` | empty the 2-statement body of the if at line 771 | 9:survived 34:killed 38:killed 40:killed | a_input_regs_reset_values, a_idle_counter_zero_after_cs_high, reset_mid_transaction +1 |
| `spi_slave.771.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 34:killed 38:killed 40:killed | a_input_regs_reset_values, idle_bus_after_reset |
| `spi_slave.771.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.771.SIB.1` | rst_n -> cs_n | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.771.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | a_input_regs_reset_values, idle_bus_after_reset |
| `spi_slave.773.CST.1` | 0 -> 1 | 9:survived 34:killed 38:killed 40:killed | a_input_regs_reset_values, a_idle_counter_zero_after_cs_high, idle_bus_after_reset +1 |
| `spi_slave.773.SDL.1` | delete 'idle_counter <= 0;' | 9:survived 34:killed 38:killed 40:killed | a_input_regs_reset_values, a_idle_counter_zero_after_cs_high, reset_mid_transaction +1 |
| `spi_slave.774.CST.1` | 0 -> 1 | 9:survived 38:survived 40:survived |  |
| `spi_slave.774.SDL.1` | delete 'sck_timeout <= 0;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.778.EDL.1` | delete the else branch at line 778 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.780.CST.1` | 0 -> 1 | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.780.SDL.1` | delete 'sck_timeout <= 0;' | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, random_walk |
| `spi_slave.782.CND.1` | if (cs_n) -> if (!(...)) | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, idle_bus_after_reset |
| `spi_slave.782.CSK.1` | if (cs_n) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, idle_bus_after_reset |
| `spi_slave.782.CSK.2` | if (cs_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.782.DLY.1` | cs_n -> cs_n_d | 9:survived 26:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, read_identity_register |
| `spi_slave.782.SIB.1` | cs_n -> cs_fall | 9:survived 26:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, idle_bus_after_reset |
| `spi_slave.782.SIB.2` | cs_n -> rst_n | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.784.AIM.67` | The SCK idle counter is held rather than cleared while CS is high, so it carries a stale count into the next transaction | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, read_identity_register |
| `spi_slave.784.CST.1` | 0 -> 1 | 9:survived 26:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, idle_bus_after_reset |
| `spi_slave.784.SDL.1` | delete 'idle_counter <= 0;' | 9:killed 38:killed 40:killed | a_idle_counter_zero_after_cs_high, read_identity_register |
| `spi_slave.788.AIM.51` | The SCK idle timeout is re-armed by SCK being high rather than by an SCK edge | 9:survived 26:killed 38:killed 40:killed | a_silence_forces_dead, framing_corners |
| `spi_slave.788.AIM.55` | The SCK idle timeout is re-armed only by completed bytes and falling edges, not by every SCK rising edge | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.CND.1` | if (sck_rise \|\| sck_fall) -> if (!(...)) | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.CSK.1` | if (sck_rise \|\| sck_fall) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.788.CSK.2` | if (sck_rise \|\| sck_fall) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.788.CTD.1` | drop the term 'sck_rise' | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.CTD.2` | drop the term 'sck_fall' | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.CTN.1` | negate the term 'sck_rise' | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.CTN.2` | negate the term 'sck_fall' | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.EDL.1` | delete the else branch at line 788 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.788.LCR.1` | \|\| -> && | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.788.SIB.1` | sck_rise -> sck_d | 9:survived 26:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.SIB.2` | sck_rise -> sck_fall | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.788.SIB.3` | sck_fall -> sck_d | 9:survived 26:killed 38:killed 40:killed | a_silence_forces_dead, framing_corners |
| `spi_slave.788.SIB.4` | sck_fall -> sck_rise | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.790.CST.1` | 0 -> 1 | 9:killed 38:killed 40:killed | a_idle_counter_steps, a_sck_edge_clears_idle_counter, read_identity_register |
| `spi_slave.790.SDL.1` | delete 'idle_counter <= 0;' | 9:killed 38:killed 40:killed | a_sck_edge_clears_idle_counter, a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.794.AIM.34` | SCK idle timeout fires one clock earlier than the configured SCK_IDLE_TIMEOUT_CLKS | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, broken_frames_through_model |
| `spi_slave.794.BDL.1` | empty the 2-statement body of the if at line 794 | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.794.CSK.1` | if (idle_counter == SCK_IDLE_TIMEOUT_CLKS[$bits(idle_c) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | a_idle_counter_never_past_timeout, a_silence_forces_dead, random_walk |
| `spi_slave.794.CSK.2` | if (idle_counter == SCK_IDLE_TIMEOUT_CLKS[$bits(idle_c) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.794.EDL.1` | delete the else branch at line 794 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.794.ROR.1` | == -> != | 9:killed 38:killed 40:killed | a_dead_entered_at_boundary, read_identity_register |
| `spi_slave.796.CST.1` | 1'b1 -> 1'b0 | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.796.SDL.1` | delete 'sck_timeout <= 1'b1;' | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.797.CST.1` | '0 -> '1 | 9:survived 38:killed 40:killed | a_idle_counter_never_past_timeout, a_idle_counter_steps, broken_frames_through_model |
| `spi_slave.797.SDL.1` | delete 'idle_counter <= '0;' | 9:survived 38:survived 40:survived |  |
| `spi_slave.803.AOR.1` | + -> - | 9:killed 38:killed 40:killed | a_idle_counter_never_past_timeout, a_idle_counter_steps, read_identity_register |
| `spi_slave.803.CST.1` | 1 -> 0 | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.803.CST.2` | 1 -> 2 | 9:killed 38:killed 40:killed | a_idle_counter_steps, read_identity_register |
| `spi_slave.803.SDL.1` | delete 'idle_counter <= idle_counter + 1;' | 9:killed 38:killed 40:killed | a_silence_forces_dead, random_walk |
| `spi_slave.815.EDG.1` | posedge clk -> negedge clk | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, a_write_always_resolved_across_reset, write_scratch_read_back +1 |
| `spi_slave.852.BDL.1` | empty the 2-statement body of the if at line 852 | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.852.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.852.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, write_scratch_read_back |
| `spi_slave.852.SIB.1` | rst_n -> cs_n | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.852.UOD.1` | drop the '!' before rst_n | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, write_scratch_read_back |
| `spi_slave.854.CST.1` | 0 -> 1 | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.854.SDL.1` | delete 'integrity_ok <= 0;' | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.855.CST.1` | 0 -> 1 | 9:killed 38:killed 40:killed | a_outputs_idle_in_reset, a_reset_values_after_any_reset, idle_bus_after_reset |
| `spi_slave.855.SDL.1` | delete 'txn_abort <= 0;' | 9:survived 26:killed 38:killed 40:killed | reset_mid_transaction |
| `spi_slave.859.EDL.1` | delete the else branch at line 859 | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.862.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.862.SDL.1` | delete 'integrity_ok <= 1'b0;' | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, write_scratch_read_back |
| `spi_slave.863.CST.1` | 1'b0 -> 1'b1 | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.863.SDL.1` | delete 'txn_abort <= 1'b0;' | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, scratch_through_model |
| `spi_slave.865.AIM.35` | Write end-of-transaction decision is skipped when no data byte was ever held in the delay line | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| `spi_slave.865.AIM.40` | A transaction whose command byte never completed (CS rises in S_CMD) is no longer judged, so it is not counted as a write abort | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| `spi_slave.865.AIM.5` | A timed-out read also reaches the write commit/abort decision | 9:killed 38:killed 40:killed | a_read_never_resolved, broken_frames_through_model |
| `spi_slave.865.AIM.52` | A read frame that ends while still in the turnaround byte (S_TURN) is judged as a write at cs_rise | 9:killed 38:survived 39:killed 40:killed | a_read_never_resolved, read_cut_inside_turnaround_byte |
| `spi_slave.865.AIM.59` | A read that ends mid-byte is judged as a write at cs_rise, so it is counted as a write abort | 9:killed 38:killed 40:killed | a_read_never_resolved, broken_frames_through_model |
| `spi_slave.865.CND.1` | if (cs_rise && !rw) -> if (!(...)) | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.865.CSK.1` | if (cs_rise && !rw) -> if (1'b0): never taken | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.865.CSK.2` | if (cs_rise && !rw) -> if (1'b1): always taken | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.865.CTD.1` | drop the term 'cs_rise' | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.865.CTD.2` | drop the term '!rw' | 9:lint 38:lint 40:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.865.CTN.1` | negate the term 'cs_rise' | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.865.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.865.SIB.1` | cs_rise -> cs_fall | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, read_identity_register |
| `spi_slave.865.SIB.2` | cs_rise -> cs_n | 9:killed 38:killed 40:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset |
| `spi_slave.865.UOD.1` | drop the '!' before rw | 9:killed 38:killed 40:killed | a_read_never_resolved, read_identity_register |
| `spi_slave.867.AIM.29` | The S_DEAD check at cs_rise looks at the next state instead of the current one | 9:killed 38:killed 40:killed | a_no_commit_unframed, random_walk |
| `spi_slave.867.CND.1` | if ((spi_state != S_DEAD) && (bit_count == 3'd0) && (b) -> if (!(...)) | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.867.CSK.1` | if ((spi_state != S_DEAD) && (bit_count == 3'd0) && (b) -> if (1'b0): never taken | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.867.CSK.2` | if ((spi_state != S_DEAD) && (bit_count == 3'd0) && (b) -> if (1'b1): always taken | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.867.CTD.1` | drop the term '(spi_state != S_DEAD)' | 9:killed 38:killed 40:killed | a_no_commit_unframed, random_walk |
| `spi_slave.867.CTD.2` | drop the term '(bit_count == 3'd0)' | 9:killed 38:survived 39:killed 40:killed | a_no_commit_unframed, write_cut_mid_byte_with_zero_crc |
| `spi_slave.867.CTN.1` | negate the term '(spi_state != S_DEAD)' | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.867.ENM.1` | S_DEAD -> S_IDLE | 9:killed 38:killed 40:killed | a_no_commit_unframed, random_walk |
| `spi_slave.867.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.867.ROR.1` | != -> == | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.868.CST.1` | 3'd0 -> 3'd1 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.868.CTD.1` | drop the term '(byte_count >= 4'd3)' | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model +1 |
| `spi_slave.868.CTN.1` | negate the term '(bit_count == 3'd0)' | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.868.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.868.ROR.1` | == -> != | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.869.CST.1` | 4'd3 -> 4'd2 | 9:killed 38:killed 40:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.869.CST.2` | 4'd3 -> 4'd4 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.869.CTD.1` | drop the term '(crc == 8'h00)' | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.869.CTN.1` | negate the term '(byte_count >= 4'd3)' | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.869.LCR.1` | && -> \|\| | 9:killed 38:killed 40:killed | scratch_through_model |
| `spi_slave.869.ROR.1` | >= -> <= | 9:killed 38:killed 40:killed | threshold_writes_through_model |
| `spi_slave.869.ROR.2` | >= -> > | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.870.AIM.16` | CRC check ignores the top bit of the CRC register | 9:survived 26:killed 38:killed 40:killed | crc_remainder_top_bit |
| `spi_slave.870.CST.1` | 8'h00 -> 8'h1 | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.870.CTN.1` | negate the term '(crc == 8'h00)' | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.870.ROR.1` | == -> != | 9:killed 38:killed 40:killed | write_scratch_read_back |
| `spi_slave.872.CST.1` | 1'b1 -> 1'b0 | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, write_scratch_read_back |
| `spi_slave.872.SDL.1` | delete 'integrity_ok <= 1'b1;' | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, write_scratch_read_back |
| `spi_slave.875.AIM.30` | A write poisoned by an SCK timeout (S_DEAD) no longer produces txn_abort | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, random_walk |
| `spi_slave.875.AIM.39` | txn_abort is only raised for a write that reached three bytes; a byte-aligned write that is too short ends silently | 9:killed 38:killed 40:killed | a_truncated_command_aborts_across_reset, a_truncated_command_aborts, broken_frames_through_model |
| `spi_slave.877.CST.1` | 1'b1 -> 1'b0 | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, scratch_through_model |
| `spi_slave.877.SDL.1` | delete 'txn_abort <= 1'b1;' | 9:killed 38:killed 40:killed | a_write_always_resolved_across_reset, a_write_always_resolved, scratch_through_model |
