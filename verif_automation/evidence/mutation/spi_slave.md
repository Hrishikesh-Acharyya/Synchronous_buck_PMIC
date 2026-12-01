# Mutation record: spi_slave

`rtl-systemverilog/telemetry/spi_slave.sv`. Written by `tools/mutation/record.py` from `spi_slave.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 590 | 454 | 49 | 0 | 0 | 87 | 0 | 0 | 85.3% |
| AI-written | 67 | 59 | 0 | 0 | 0 | 8 | 0 | 0 | 88.1% |
| all | 657 | 513 | 49 | 0 | 0 | 95 | 0 | 0 | 85.5% |

Survivors: 95 - 38 decided equivalent, 0 accepted, 57 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 90.8%.

## Survivors (95)

### `spi_slave.170.BDL.1` - empty the 2-statement body of the if at line 170

- before: `if(!rst_n) begin`
- after: `if(!rst_n) begin end`
- AI judgement (step 10): **plausible**, medium confidence - An empty reset branch (line 170) leaves sck_d/cs_n_d stale through reset instead of 0/1, which can create or hide edges on the first clock after reset.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.170.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n) begin`
- after: `if(1'b0) begin`
- AI judgement (step 10): **plausible**, medium confidence - Line 170 never taking reset means sck_d/cs_n_d keep sampling sck/cs_n during reset instead of holding 0/1. The first post-reset edges can differ, and a one-clock shift in idle_counter (line 697) would move the timeout.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.172.CST.1` - 0 -> 1

- before: `sck_d <= 0;`
- after: `sck_d <= 1;`
- AI judgement (step 10): **plausible**, medium confidence - sck_d resets to 1, so if sck is low or high at reset release a spurious sck_fall or no sck_rise appears. That can change idle_counter timing (line 697) and edge-driven behaviour.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.172.SDL.1` - delete 'sck_d <= 0;'

- before: `sck_d <= 0;`
- after: `;`
- AI judgement (step 10): **plausible**, medium confidence - sck_d is no longer reset, so a stale or X value can fake a sck_rise or sck_fall on the first clock after reset. That can reset idle_counter (line 697) and shift the timeout by a clock.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.173.SDL.1` - delete 'cs_n_d <= 1;'

- before: `cs_n_d <= 1;`
- after: `;`
- AI judgement (step 10): **plausible**, medium confidence - cs_n_d is no longer reset to 1, so after reset mid-transaction the cs_fall that restarts the frame can be missed or faked, changing the FSM state and counters.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.214.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n) begin`
- after: `if(1'b0) begin`
- AI judgement (step 10): **plausible**, high confidence - spi_state never resets, so it follows spi_state_next during reset and can stay out of S_IDLE. That changes sdio_oe (line 564) and the end-of-transaction pulses.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.216.SDL.1` - delete 'spi_state <= S_IDLE;'

- before: `spi_state <= S_IDLE;`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - spi_state is not reset to S_IDLE, so a reset in S_READ or S_WRITE leaves the old state or X. That affects sdio_oe and the commit behaviour.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.259.SIB.2` - cs_rise -> cs_n

- before: `else if (cs_rise) begin`
- after: `else if (cs_n) begin`
- AI judgement (step 10): **equivalent**, medium confidence - Whenever cs_n is high and cs_rise is not, cs_n_d is also high, so the state is already S_IDLE. This holds because cs_rise forces IDLE, cs_fall needs cs_n low, and sck_timeout (line 265) is only set while cs_n is low, so it can only meet cs_n high in the cs_rise cycle. Forcing IDLE there changes nothing, and cs_fall (checked first) is unaffected.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.265.CTD.2` - drop the term '(spi_state != S_IDLE)'

- before: `else if (sck_timeout && (spi_state != S_IDLE)) begin`
- after: `else if (sck_timeout) begin`
- AI judgement (step 10): **equivalent**, medium confidence - sck_timeout needs cs_n low for about 100k clocks, and cs_fall at line 253 moves S_IDLE to S_CMD at once. S_IDLE with a timeout pending is therefore never reached; a timeout meeting cs_n high is the cs_rise cycle, where line 259 wins.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.275.SDL.1` - delete 'spi_state_next = S_IDLE;'

- before: `S_IDLE  : spi_state_next = S_IDLE;        // only cs_fall leaves`
- after: `S_IDLE  : ;        // only cs_fall leaves`
- AI judgement (step 10): **equivalent**, high confidence - spi_state_next is already defaulted to spi_state at line 251, so the S_IDLE arm assigning S_IDLE to itself is redundant.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.280.SDL.1` - delete 'spi_state_next = S_WRITE;'

- before: `S_WRITE : spi_state_next = S_WRITE;`
- after: `S_WRITE : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default at line 251 already holds spi_state, so the S_WRITE self-assignment is redundant.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.286.SDL.1` - delete 'spi_state_next = S_READ;'

- before: `S_READ  : spi_state_next = S_READ;`
- after: `S_READ  : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default at line 251 already holds spi_state, so the S_READ self-assignment is redundant.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.288.CID.1` - delete the case item 'S_DEAD': it takes the default branch

- before: `S_DEAD  : spi_state_next = S_DEAD;`
- after: ``
- AI judgement (step 10): **equivalent**, high confidence - Without the S_DEAD item, S_DEAD falls to default at line 289, which also assigns S_DEAD, so the result is identical.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.288.SDL.1` - delete 'spi_state_next = S_DEAD;'

- before: `S_DEAD  : spi_state_next = S_DEAD;`
- after: `S_DEAD  : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default at line 251 already holds spi_state, so S_DEAD stays S_DEAD without the explicit assignment.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.289.ENM.1` - S_DEAD -> S_IDLE

- before: `default : spi_state_next = S_DEAD;`
- after: `default : spi_state_next = S_IDLE;`
- AI judgement (step 10): **equivalent**, high confidence - The default branch (line 289) is only taken for the unreachable encodings 110 and 111, so changing its target to S_IDLE has no effect.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.289.SDL.1` - delete 'spi_state_next = S_DEAD;'

- before: `default : spi_state_next = S_DEAD;`
- after: `default : ;`
- AI judgement (step 10): **equivalent**, high confidence - The default branch only runs for encodings 110 and 111, which cannot be reached: spi_state resets to IDLE and next-state only produces enum values.
- designer's decision (step 12): **equivalent** - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition

### `spi_slave.337.BDL.1` - empty the 2-statement body of the if at line 337

- before: `if(!rst_n) begin`
- after: `if(!rst_n) begin end`
- AI judgement (step 10): **equivalent**, medium confidence - With an empty reset the counters keep stale values, but cs_fall (line 344) clears them before any use. S_IDLE does not use them, and byte_done there has no effect, so nothing observable depends on the reset value.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.337.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n) begin`
- after: `if(1'b0) begin`
- AI judgement (step 10): **equivalent**, medium confidence - bit_count and byte_count are not ports and are cleared at every cs_fall (line 344). Every use needs a prior cs_fall, since cs_rise needs cs_n_d low and the states that read them come after S_CMD, so their post-reset value cannot be seen.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.339.CST.1` - 0 -> 1

- before: `bit_count <= 0;`
- after: `bit_count <= 1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of bit_count is overwritten by the cs_fall clear (line 346) before any observable use, and S_IDLE ignores it.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.339.SDL.1` - delete 'bit_count <= 0;'

- before: `bit_count <= 0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - bit_count is internal and is cleared at line 346 on cs_fall before any state or check that reads it. cs_rise, S_TURN and S_READ cannot occur without a prior cs_fall after reset.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.340.CST.1` - 0 -> 1

- before: `byte_count <= 0;`
- after: `byte_count <= 1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of byte_count is replaced by the cs_fall clear at line 347 before the only reader, the cs_rise check at line 778.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.340.SDL.1` - delete 'byte_count <= 0;'

- before: `byte_count <= 0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - byte_count is read only in the cs_rise check (line 778), which needs an earlier cs_fall that clears it (line 347).
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.344.SIB.1` - cs_fall -> cs_n

- before: `else if (cs_fall) begin`
- after: `else if (cs_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - Clearing on cs_n high instead of the cs_fall pulse means a sck_rise in the cs_fall cycle is counted instead of cleared. bit_count and byte_count then start off by one.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.344.SIB.2` - cs_fall -> cs_rise

- before: `else if (cs_fall) begin`
- after: `else if (cs_rise) begin`
- AI judgement (step 10): **plausible**, high confidence - Clearing on cs_rise leaves the counters free to count SCK edges while CS is high. They then start the next transaction nonzero, which changes byte_done, FSM transitions and the length and boundary check.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.355.CTD.2` - drop the term '!(&byte_count)'

- before: `if(byte_done && !(&byte_count)) begin`
- after: `if(byte_done) begin`
- AI judgement (step 10): **plausible**, high confidence - Without saturation byte_count wraps after 15 bytes. A long write can then look shorter than three bytes (line 778) and give txn_abort instead of integrity_ok.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.407.CST.1` - 7'h00 -> 7'h1

- before: `rx_shift   <= 7'h00;`
- after: `rx_shift   <= 7'h1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of rx_shift is fully overwritten by the 7 shifts before the first rx_byte use at a byte_done, so a 7'h1 reset cannot show.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.407.SDL.1` - delete 'rx_shift <= 7'h00;'

- before: `rx_shift   <= 7'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - rx_shift is not a port. It is read only in rx_byte on byte_done, which happens at the 8th counted rise after cs_fall, by which time 7 rises have already shifted it (line 427), so the reset value is gone.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.408.CST.1` - 1'b0 -> 1'b1

- before: `rw         <= 1'b0;`
- after: `rw         <= 1'b1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of rw is replaced by the cs_fall clear at line 434 before the only read at cs_rise (line 774).
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.408.SDL.1` - delete 'rw <= 1'b0;'

- before: `rw         <= 1'b0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - rw is internal and is cleared on every cs_fall (line 434). It is read only at cs_rise (line 774), which needs a prior cs_fall since reset, so its reset value is never used.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.410.CST.1` - 8'h00 -> 8'h1

- before: `held_data  <= 8'h00;`
- after: `held_data  <= 8'h1;`
- AI judgement (step 10): **equivalent**, high confidence - The reset value of held_data is never read: line 452 is gated by held_valid, which is only set together with the load at line 457.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.410.SDL.1` - delete 'held_data <= 8'h00;'

- before: `held_data  <= 8'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - held_data is internal. It reaches wdata (line 452) only when held_valid is set, and held_valid is set at line 458 together with the held_data load at line 457.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.411.CST.1` - 1'b0 -> 1'b1

- before: `held_valid <= 1'b0;`
- after: `held_valid <= 1'b1;`
- AI judgement (step 10): **equivalent**, high confidence - A reset value of 1 is cleared at cs_fall (line 433) before S_WRITE can read it. S_WRITE needs S_CMD, which needs cs_fall.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.411.SDL.1` - delete 'held_valid <= 1'b0;'

- before: `held_valid <= 1'b0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - held_valid is read only in S_WRITE (line 450), and every transaction clears it at cs_fall (line 433) before S_WRITE can be entered, so its reset value is never used.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.412.SDL.1` - delete 'wr_en <= 1'b0;'

- before: `wr_en      <= 1'b0;`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - wr_en is an output. Without its reset it can stay 1 or X through reset, and it drives the addr increment at line 423.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.413.CST.1` - 8'h00 -> 8'h1

- before: `wdata      <= 8'h00;`
- after: `wdata      <= 8'h1;`
- AI judgement (step 10): **plausible**, high confidence - wdata is an output and now resets to 8'h01 instead of 0, which is visible at the port until the first write.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.413.SDL.1` - delete 'wdata <= 8'h00;'

- before: `wdata      <= 8'h00;`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - wdata is an output port and is no longer reset to 0, so it keeps its stale or X value after reset.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.431.SIB.1` - cs_fall -> cs_n

- before: `if (cs_fall) begin`
- after: `if (cs_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - Gating on cs_n high changes line 431: the cs_fall cycle is no longer exclusive. A byte_done in the cs_rise cycle (sck_rise coinciding with CS rising, which the header does not rule out) is now skipped, dropping a wr_en release or an address increment.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.431.SIB.2` - cs_fall -> cs_rise

- before: `if (cs_fall) begin`
- after: `if (cs_rise) begin`
- AI judgement (step 10): **plausible**, medium confidence - Clearing held_valid and rw on cs_rise rather than cs_fall changes which cycles run the byte_done branch. A byte_done coinciding with cs_rise or cs_fall is handled differently, which can change wr_en or addr.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.450.AIM.24` - wdata is loaded from the delay line on every data byte completion, including the first, when nothing valid is held

- before: `if (held_valid) begin /  / wdata <= held_data; / wr_en <= 1'b1;          // addr advances on the next clock / `
- after: `wdata <= held_data; / if (held_valid) begin / wr_en <= 1'b1;          // addr advances on the next clock`
- AI judgement (step 10): **plausible**, high confidence - wdata is an output, and the mutant loads it from held_data on the first data byte, when held_valid is 0. wdata then shows stale or reset data without a wr_en.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.477.EDG.1` - posedge clk -> negedge clk

- before: `always_ff @(posedge clk or negedge rst_n) begin`
- after: `always_ff @(negedge clk or negedge rst_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - The CRC block moves to the falling clk edge, so crc is updated half a cycle early. If sck_rise and cs_rise share a cycle, the line 779 check sees the updated crc and the result can differ.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.497.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if (!rst_n) begin`
- after: `if (1'b0) begin`
- AI judgement (step 10): **equivalent**, high confidence - crc is read only in BLOCK 9 at cs_rise (line 779), and cs_n_d resets to 1 (line 173), so every cs_rise follows a cs_fall. Line 502 clears crc on that cs_fall, which beats sck_rise, so the reset value of crc is never observed.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.499.CST.1` - 8'h00 -> 8'h1

- before: `crc <= 8'h00;`
- after: `crc <= 8'h1;`
- AI judgement (step 10): **equivalent**, high confidence - Reset value 1 is overwritten by the cs_fall clear (line 504) before any cs_rise can consume crc at line 779. cs_n_d resets to 1, so cs_rise cannot occur without a prior cs_fall.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.499.SDL.1` - delete 'crc <= 8'h00;'

- before: `crc <= 8'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - Same argument as the line 497 mutant. crc only reaches integrity_ok/txn_abort at cs_rise, always after a cs_fall has cleared it at line 504. Its value after reset is never used.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.502.SIB.1` - cs_fall -> cs_n

- before: `else if (cs_fall) begin`
- after: `else if (cs_n) begin`
- AI judgement (step 10): **plausible**, medium confidence - crc is now cleared whenever cs_n is high instead of on the cs_fall pulse. If sck_rise coincides with cs_fall, the original ignores that bit but the mutant folds it into crc, so CRC and integrity_ok can differ.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.502.SIB.2` - cs_fall -> cs_rise

- before: `else if (cs_fall) begin`
- after: `else if (cs_rise) begin`
- AI judgement (step 10): **plausible**, high confidence - crc is cleared at cs_rise instead of cs_fall. SCK activity while CS is high still updates crc (no cs gating at line 507), and nothing clears it at the start of the next transaction, so the CRC check at line 779 can change.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.544.BDL.1` - empty the 3-statement body of the if at line 544

- before: `if (!rst_n) begin`
- after: `if (!rst_n) begin end`
- AI judgement (step 10): **plausible**, high confidence - Reset does nothing to tx_shift, sdio_out or sdio_oe. A stale sdio_out or sdio_oe is visible at the ports after a reset during a read.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.544.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if (!rst_n) begin`
- after: `if (1'b0) begin`
- AI judgement (step 10): **plausible**, high confidence - Reset no longer clears sdio_out, sdio_oe or tx_shift. A reset in mid-read leaves sdio_out stale on the port, and sdio_oe can follow the else logic during reset.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.546.CST.1` - 8'h00 -> 8'h1

- before: `tx_shift <= 8'h00;`
- after: `tx_shift <= 8'h1;`
- AI judgement (step 10): **equivalent**, high confidence - Reset value of tx_shift is always overwritten by the S_TURN load (line 575) and the S_READ bit_count==0 reload (line 587) before line 596 can read it. It never reaches a port.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.546.SDL.1` - delete 'tx_shift <= 8'h00;'

- before: `tx_shift <= 8'h00;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - tx_shift reaches sdio_out only via line 596, in S_READ with bit_count != 0. S_READ is entered only through S_TURN, whose load at line 575 happens first. Even that load is overwritten by the bit_count==0 reload at line 587 on the first fall in S_READ, so the reset value is never observed.
- designer's decision (step 13): **equivalent** - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read

### `spi_slave.547.SDL.1` - delete 'sdio_out <= 1'b0;'

- before: `sdio_out <= 1'b0;`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - sdio_out is a port and is no longer cleared by reset. A reset after a 1 was driven leaves sdio_out high until the next load.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.547.SIB.1` - assigns to sdio_oe instead of sdio_out

- before: `sdio_out <= 1'b0;`
- after: `sdio_oe <= 1'b0;`
- AI judgement (step 10): **plausible**, high confidence - sdio_out loses its reset clear (sdio_oe is just cleared twice). The stale sdio_out value after reset is visible on the port.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.548.SDL.1` - delete 'sdio_oe <= 1'b0;'

- before: `sdio_oe  <= 1'b0;`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - sdio_oe is held rather than cleared while rst_n is low. A reset during S_READ leaves the output enable high during reset, which is visible at the port.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.548.SIB.1` - assigns to sdio_out instead of sdio_oe

- before: `sdio_oe  <= 1'b0;`
- after: `sdio_out  <= 1'b0;`
- AI judgement (step 10): **plausible**, high confidence - sdio_oe is no longer cleared on reset, and sdio_out is cleared twice. A reset during S_READ leaves sdio_oe high while reset is asserted.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.573.BDL.1` - empty the 2-statement body of the if at line 573

- before: `if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin`
- after: `if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin end`
- AI judgement (step 10): **plausible**, high confidence - The body is emptied, so sdio_out is not loaded at the end of the turnaround. This is the same as never taking the branch, and the port differs in the window before the S_READ reload.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.573.CSK.1` - if ((spi_state == S_TURN) && (bit_count == 3'd7)) -> if (1'b0): never taken

- before: `if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin`
- after: `if (1'b0) begin`
- AI judgement (step 10): **plausible**, high confidence - The turnaround load never runs, so sdio_out (line 576) does not take rdata[7]. The port differs in the window after the turn byte ends and sdio_oe is already high.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.573.CST.1` - 3'd7 -> 3'd6

- before: `if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin`
- after: `if ((spi_state == S_TURN) && (bit_count == 3'd6)) begin`
- AI judgement (step 10): **plausible**, high confidence - The load happens at bit_count==6 instead of 7. sdio_out takes rdata[7] one fall early, and the original's last-fall load is missing.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.573.CTD.2` - drop the term '(bit_count == 3'd7)'

- before: `if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin`
- after: `if ((spi_state == S_TURN)) begin`
- AI judgement (step 10): **plausible**, high confidence - The load now fires on every sck_fall in S_TURN, not just the last one. sdio_out is driven to rdata[7] during the turnaround, where the original holds it low.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.573.CTN.2` - negate the term '(bit_count == 3'd7)'

- before: `if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin`
- after: `if ((spi_state == S_TURN) && !((bit_count == 3'd7))) begin`
- AI judgement (step 10): **plausible**, high confidence - The load fires on falls with bit_count != 7 and not on the last fall. sdio_out changes during the turnaround and misses the intended load.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.573.ROR.2` - == -> !=

- before: `if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin`
- after: `if ((spi_state == S_TURN) && (bit_count != 3'd7)) begin`
- AI judgement (step 10): **plausible**, high confidence - The condition is inverted, so the load happens on the wrong falls in S_TURN. sdio_out is changed early and not at bit_count 7.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.575.AIM.42` - The first read byte, loaded at the end of the turnaround, is loaded pre-shifted

- before: `tx_shift <= rdata;`
- after: `tx_shift <= {rdata[6:0], 1'b0};`
- AI judgement (step 10): **equivalent**, high confidence - The turn-time tx_shift load is overwritten by the bit_count==0 reload at line 587 on the first sck_fall after the turnaround's 8th rise, before any shift at line 595/596 reads it. sdio_out comes from line 576, which is unchanged.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.575.SDL.1` - delete 'tx_shift <= rdata;'

- before: `tx_shift <= rdata;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - tx_shift loaded at the turn is overwritten by the bit_count==0 reload (line 587) on the first fall in S_READ, before line 595/596 reads it. sdio_out is set by line 576, which is unchanged.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.575.STK.1` - tx_shift stuck at all-zeros (was 'rdata')

- before: `tx_shift <= rdata;`
- after: `tx_shift <= '0;`
- AI judgement (step 10): **equivalent**, high confidence - The turn-time tx_shift value is never read. Line 587 reloads tx_shift on the first S_READ fall (bit_count==0) before any shift consumes it, and sdio_out is untouched.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.575.STK.2` - tx_shift stuck at all-ones (was 'rdata')

- before: `tx_shift <= rdata;`
- after: `tx_shift <= '1;`
- AI judgement (step 10): **equivalent**, high confidence - The all-ones tx_shift from the turn load is overwritten at line 587 before line 596 can read it. Nothing else consumes tx_shift, so no port changes.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.575.VNG.1` - tx_shift inverted (was 'rdata')

- before: `tx_shift <= rdata;`
- after: `tx_shift <= ~(rdata);`
- AI judgement (step 10): **equivalent**, high confidence - The inverted tx_shift from the turn load is overwritten by the S_READ bit_count==0 reload at line 587 before any shift uses it. sdio_out comes from line 576, which is unchanged.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.576.AIM.63` - The first read byte's MSB on MISO is taken from the old tx_shift instead of the freshly loaded rdata

- before: `sdio_out <= rdata[7];`
- after: `sdio_out <= tx_shift[7];`
- AI judgement (step 10): **plausible**, high confidence - sdio_out gets the old tx_shift[7] instead of rdata[7] from the turn load. The port shows the wrong bit from that fall until the next reload at line 588.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.576.BSL.1` - rdata[7] -> [6]

- before: `sdio_out <= rdata[7];`
- after: `sdio_out <= rdata[6];`
- AI judgement (step 10): **plausible**, high confidence - sdio_out takes rdata[6] instead of rdata[7] at the turn load. It differs whenever those two bits differ.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.576.SDL.1` - delete 'sdio_out <= rdata[7];'

- before: `sdio_out <= rdata[7];`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - sdio_out keeps its old value at the turn load instead of taking rdata[7]. The port shows the wrong bit until the S_READ reload at line 588.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.576.STK.1` - sdio_out stuck at all-zeros (was 'rdata[7]')

- before: `sdio_out <= rdata[7];`
- after: `sdio_out <= '0;`
- AI judgement (step 10): **plausible**, high confidence - sdio_out is forced to 0 at the turn load. It differs from rdata[7] whenever rdata[7] is 1, and the port is visible until the next reload.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.576.STK.2` - sdio_out stuck at all-ones (was 'rdata[7]')

- before: `sdio_out <= rdata[7];`
- after: `sdio_out <= '1;`
- AI judgement (step 10): **plausible**, high confidence - sdio_out is forced to 1 at the turn load. It differs whenever rdata[7] is 0, and the port is visible until the next reload.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.576.VNG.1` - sdio_out inverted (was 'rdata[7]')

- before: `sdio_out <= rdata[7];`
- after: `sdio_out <= ~(rdata[7]);`
- AI judgement (step 10): **plausible**, high confidence - sdio_out is inverted at the turn load, so it is always wrong in the window between the turn's last fall and the S_READ reload at line 588.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.580.AIM.38` - The MISO load/shift logic also runs during the turnaround byte, not only in S_READ

- before: `else if (spi_state == S_READ) begin`
- after: `else if ((spi_state == S_READ) || (spi_state == S_TURN)) begin`
- AI judgement (step 10): **plausible**, high confidence - The reload/shift branch now also runs on S_TURN falls where bit_count != 7. sdio_out then toggles to rdata[7] and shifted bits during the turnaround, where the original holds it low.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.580.AIM.48` - The MISO load/shift logic keeps running in the poisoned S_DEAD state as well as in S_READ.

- before: `else if (spi_state == S_READ) begin`
- after: `else if ((spi_state == S_READ) || (spi_state == S_DEAD)) begin`
- AI judgement (step 10): **plausible**, high confidence - In S_DEAD the shift logic keeps driving sdio_out on falls, whereas the original freezes it. The sdio_out port changes, although sdio_oe is low.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.580.CSK.2` - if (spi_state == S_READ) -> if (1'b1): always taken

- before: `else if (spi_state == S_READ) begin`
- after: `else if (1'b1) begin`
- AI judgement (step 10): **plausible**, high confidence - The reload/shift branch runs in every state (IDLE, CMD, WRITE, TURN, DEAD) on sck_fall. sdio_out toggles with rdata and shifts when the original holds it.
- designer's decision (step 15): **gap** - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested

### `spi_slave.595.CST.1` - 1'b0 -> 1'b1

- before: `tx_shift <= {tx_shift[6:0], 1'b0};`
- after: `tx_shift <= {tx_shift[6:0], 1'b1};`
- AI judgement (step 10): **equivalent**, high confidence - Falls inside a byte occur at bit_count 1..7, giving 7 shifts after the reload. A bit inserted at position 0 needs 7 shifts to reach position 6, which line 596 would read on an eighth fall. Line 587 reloads tx_shift at bit_count 0 first, so the inserted bit is never output.
- designer's decision (step 16): **equivalent** - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte

### `spi_slave.624.AIM.18` - placeholder

- before: `rd_first = sck_fall && (spi_state == S_TURN) && (bit_count == 3'd7);`
- after: `rd_first = sck_fall && (spi_state == S_TURN) && (bit_count == 3'd7) && !sck_timeout;`
- AI judgement (step 10): **plausible**, medium confidence - sck_timeout is a registered pulse one clock after the silent period. If sck_fall at bit_count 7 in S_TURN lands in that same cycle, the original asserts rd_first and the mutant suppresses it.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.680.BDL.1` - empty the 2-statement body of the if at line 680

- before: `if (!rst_n) begin`
- after: `if (!rst_n) begin end`
- AI judgement (step 10): **plausible**, medium confidence - The reset body is empty, so idle_counter keeps its value through reset. The first timeout in a transaction that starts with CS low at reset release can fire early.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.680.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if (!rst_n) begin`
- after: `if (1'b0) begin`
- AI judgement (step 10): **plausible**, medium confidence - idle_counter and sck_timeout are no longer reset. With CS low during reset the counter keeps counting, so the first timeout after reset can come early. The initial value is also indeterminate.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.682.CST.1` - 0 -> 1

- before: `idle_counter <= 0;`
- after: `idle_counter <= 1;`
- AI judgement (step 10): **plausible**, medium confidence - idle_counter resets to 1. If CS is low and SCK silent at reset release, the timeout at line 703 fires one clock early, moving the FSM to S_DEAD one clock sooner.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.682.SDL.1` - delete 'idle_counter <= 0;'

- before: `idle_counter <= 0;`
- after: `;`
- AI judgement (step 10): **plausible**, medium confidence - idle_counter is not cleared by reset. If CS is low at reset release, the stale count shortens the first SCK-idle timeout, which then poisons the transaction to S_DEAD earlier.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.683.CST.1` - 0 -> 1

- before: `sck_timeout <= 0;`
- after: `sck_timeout <= 1;`
- AI judgement (step 10): **equivalent**, medium confidence - sck_timeout only feeds the FSM at line 265. During reset spi_state is S_IDLE and the line 265 term needs state != S_IDLE. On the first clock after release the cs_fall, cs_rise and S_IDLE paths give the same next state, and line 689 clears it. It is not a port.
- designer's decision (step 17): **equivalent** - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition

### `spi_slave.683.SDL.1` - delete 'sck_timeout <= 0;'

- before: `sck_timeout <= 0;`
- after: `;`
- AI judgement (step 10): **equivalent**, high confidence - sck_timeout is internal and used only at line 265, gated by spi_state != S_IDLE. Async reset forces spi_state to S_IDLE, so a held or unknown sck_timeout during reset is ignored. The next clock after release sets it to 0 at line 689.
- designer's decision (step 17): **equivalent** - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition

### `spi_slave.691.DLY.1` - cs_n -> cs_n_d

- before: `if(cs_n) begin`
- after: `if(cs_n_d) begin`
- AI judgement (step 10): **plausible**, high confidence - Delaying the CS clear by one clock changes the counter on the cs_fall cycle (0 instead of 1). The timeout therefore fires one clock later and keeps counting through the cs_rise cycle, so S_DEAD and sdio_oe timing can shift.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.691.SIB.1` - cs_n -> cs_fall

- before: `if(cs_n) begin`
- after: `if(cs_fall) begin`
- AI judgement (step 10): **plausible**, high confidence - The counter is now cleared only on the one-clock cs_fall pulse instead of being held at zero while CS is high. Counting begins one clock differently, and the counter runs while CS is high, so the timeout timing and poisoning change.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.693.CST.1` - 0 -> 1

- before: `idle_counter <= 0;`
- after: `idle_counter <= 1;`
- AI judgement (step 10): **plausible**, high confidence - The counter starts a transaction at 1 instead of 0, so the line 703 timeout fires one clock earlier. That changes when the FSM goes to S_DEAD, which is visible in sdio_oe and txn_abort.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.697.AIM.51` - The SCK idle timeout is re-armed by SCK being high rather than by an SCK edge

- before: `else if (sck_rise || sck_fall) begin`
- after: `else if (sck || sck_fall) begin`
- AI judgement (step 10): **plausible**, high confidence - While SCK is held high with CS low, the counter is re-armed every clock and the timeout never fires. The original times out and goes to S_DEAD, so this is a visible behaviour change.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.697.SIB.1` - sck_rise -> sck_d

- before: `else if (sck_rise || sck_fall) begin`
- after: `else if (sck_d || sck_fall) begin`
- AI judgement (step 10): **plausible**, high confidence - Re-arming on sck_d (SCK high last clock) instead of sck_rise means a stalled-high SCK never times out. The rise cycle itself also no longer clears the counter.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.697.SIB.3` - sck_fall -> sck_d

- before: `else if (sck_rise || sck_fall) begin`
- after: `else if (sck_rise || sck_d) begin`
- AI judgement (step 10): **plausible**, high confidence - sck_d re-arms the counter whenever SCK was high on the previous clock, so a master that stops with SCK high never trips the timeout. The original does time out in that case.
- designer's decision (step 14): **gap** - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high

### `spi_slave.706.CST.1` - '0 -> '1

- before: `idle_counter <= '0;`
- after: `idle_counter <= '1;`
- AI judgement (step 10): **equivalent**, medium confidence - Only the counter value after the first timeout pulse changes. By then the FSM is in S_DEAD, which only cs_fall or cs_rise (priority over line 265) can leave. A later timeout pulse maps to S_DEAD anyway, and CS high clears the counter (line 693).
- designer's decision (step 17): **equivalent** - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition

### `spi_slave.706.SDL.1` - delete 'idle_counter <= '0;'

- before: `idle_counter <= '0;`
- after: `;`
- AI judgement (step 10): **equivalent**, medium confidence - Without the clear the counter stays at the limit, so sck_timeout repeats every clock. The first pulse is identical and puts the FSM in S_DEAD (line 267), which only cs_fall or cs_rise can leave. Both of those are masked or overridden before the timeout term, so the repeated pulses change nothing.
- designer's decision (step 17): **equivalent** - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition

### `spi_slave.761.BDL.1` - empty the 2-statement body of the if at line 761

- before: `if(!rst_n) begin`
- after: `if(!rst_n) begin end`
- AI judgement (step 10): **plausible**, high confidence - With the reset body emptied, integrity_ok and txn_abort are never cleared by reset. They stay X or stale while rst_n is low, because the else branch (line 768) is only entered when rst_n is high.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.761.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n) begin`
- after: `if(1'b0) begin`
- AI judgement (step 10): **plausible**, low confidence - The reset branch is never taken, so the else branch runs under reset. Outputs normally still read 0, but if reset asserts on a cs_rise cycle (cs_n_d not yet reset) integrity_ok or txn_abort can pulse during reset. Not provably unobservable.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.761.SIB.1` - rst_n -> cs_n

- before: `if(!rst_n) begin`
- after: `if(!cs_n) begin`
- AI judgement (step 10): **plausible**, high confidence - The reset condition becomes CS low instead of reset low, so the pulses are forced to 0 whenever CS is low. Reset itself no longer clears them, and the commit and abort decisions on cs_rise change.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.763.SDL.1` - delete 'integrity_ok <= 0;'

- before: `integrity_ok <= 0;`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - integrity_ok is no longer reset. It stays X at power-up and holds any stale 1 through reset, because the else branch that clears it at line 771 does not run while rst_n is low.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.764.SDL.1` - delete 'txn_abort <= 0;'

- before: `txn_abort <= 0;`
- after: `;`
- AI judgement (step 10): **plausible**, high confidence - txn_abort is no longer reset. It stays X at power-up and holds any stale 1 through reset, because the else branch that clears it at line 772 does not run while rst_n is low.
- designer's decision (step 11): **gap** - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset

### `spi_slave.779.AIM.16` - CRC check ignores the top bit of the CRC register

- before: `(crc == 8'h00)) begin`
- after: `(crc[6:0] == 7'h00)) begin`
- AI judgement (step 10): **plausible**, high confidence - A residual crc of 8'h80 now passes the check on line 779. A write with a bad CRC whose remainder is 0x80 would commit (integrity_ok) instead of aborting.
- designer's decision (step 18): **gap** - no write is sent whose CRC remainder is 0x80, so a check that ignores the top CRC bit is not caught

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-12-01 03:43 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 21, accepted 18, rejected 3; `ai_runs/2026-12-01_write_mutants` |
| 2 | 2026-12-01 03:47 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 11, accepted 9, rejected 2; `ai_runs/2026-12-01_write_mutants_2` |
| 3 | 2026-12-01 03:50 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 9, accepted 9, rejected 0; `ai_runs/2026-12-01_write_mutants_3` |
| 4 | 2026-12-01 03:54 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 6, accepted 6, rejected 0; `ai_runs/2026-12-01_write_mutants_4` |
| 5 | 2026-12-01 03:58 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 9, accepted 9, rejected 0; `ai_runs/2026-12-01_write_mutants_5` |
| 6 | 2026-12-01 04:03 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 6, accepted 5, rejected 1; `ai_runs/2026-12-01_write_mutants_6` |
| 7 | 2026-12-01 04:06 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 7, accepted 6, rejected 1; `ai_runs/2026-12-01_write_mutants_7` |
| 8 | 2026-12-01 04:10 | f47e81d | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 5, accepted 5, rejected 0; `ai_runs/2026-12-01_write_mutants_8` |
| 9 | 2026-12-01 04:47 | f47e81d | mutation run - every mutant of the module | 657 mutants: 513 killed, 49 lint, 95 survived; score 85.5% |
| 10 | 2026-12-01 04:52 | f47e81d | AI judged survivors (claude-sonnet-5-5) | 95 judged, 31 called equivalent with high confidence; `ai_runs/2026-12-01_judge_survivors_2` |
| 11 | 2026-12-01 04:52 | f47e81d | designer's decision: gap | spi_slave.170.CSK.1, spi_slave.170.BDL.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.173.SDL.1, spi_slave.214.CSK.1, spi_slave.216.SDL.1, spi_slave.412.SDL.1, spi_slave.413.SDL.1, spi_slave.413.CST.1, spi_slave.544.CSK.1, spi_slave.544.BDL.1, spi_slave.547.SDL.1, spi_slave.547.SIB.1, spi_slave.548.SDL.1, spi_slave.548.SIB.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1, spi_slave.761.CSK.1, spi_slave.761.SIB.1, spi_slave.761.BDL.1, spi_slave.763.SDL.1, spi_slave.764.SDL.1 - reset values untested: reset is applied only at time zero with the bus idle; needs a reset in the middle of a write and of a read (with MISO driven high), with CS low at release, checking every output during and after reset |
| 12 | 2026-12-01 04:52 | f47e81d | designer's decision: equivalent | spi_slave.259.SIB.2, spi_slave.265.CTD.2, spi_slave.275.SDL.1, spi_slave.280.SDL.1, spi_slave.286.SDL.1, spi_slave.288.CID.1, spi_slave.288.SDL.1, spi_slave.289.SDL.1, spi_slave.289.ENM.1 - the next-state default already holds spi_state, the S_DEAD default only covers unreachable encodings, and a pending SCK timeout cannot coexist with S_IDLE or with CS high outside S_IDLE, so the edit changes no transition |
| 13 | 2026-12-01 04:52 | f47e81d | designer's decision: equivalent | spi_slave.337.CSK.1, spi_slave.337.BDL.1, spi_slave.339.SDL.1, spi_slave.339.CST.1, spi_slave.340.SDL.1, spi_slave.340.CST.1, spi_slave.407.SDL.1, spi_slave.407.CST.1, spi_slave.408.SDL.1, spi_slave.408.CST.1, spi_slave.410.SDL.1, spi_slave.410.CST.1, spi_slave.411.SDL.1, spi_slave.411.CST.1, spi_slave.497.CSK.1, spi_slave.499.SDL.1, spi_slave.499.CST.1, spi_slave.546.SDL.1, spi_slave.546.CST.1 - an internal register whose reset value is overwritten before any use: every transaction starts with a cs_fall that clears it, or its value is reloaded (rx_shift by seven shifts, held_data with held_valid) before it is read |
| 14 | 2026-12-01 04:52 | f47e81d | designer's decision: gap | spi_slave.344.SIB.1, spi_slave.344.SIB.2, spi_slave.355.CTD.2, spi_slave.431.SIB.1, spi_slave.431.SIB.2, spi_slave.477.EDG.1, spi_slave.502.SIB.1, spi_slave.502.SIB.2, spi_slave.624.AIM.18, spi_slave.691.DLY.1, spi_slave.691.SIB.1, spi_slave.693.CST.1, spi_slave.697.AIM.51, spi_slave.697.SIB.1, spi_slave.697.SIB.3 - framing corners untested: an SCK edge on the same clock as a CS edge, SCK activity while CS is high, a transaction longer than 15 bytes, and the SCK-idle timeout checked to the clock and with SCK stalled high |
| 15 | 2026-12-01 04:52 | f47e81d | designer's decision: gap | spi_slave.450.AIM.24, spi_slave.576.AIM.63, spi_slave.573.CSK.1, spi_slave.573.CTD.2, spi_slave.573.CTN.2, spi_slave.573.ROR.2, spi_slave.573.CST.1, spi_slave.573.BDL.1, spi_slave.580.AIM.38, spi_slave.580.AIM.48, spi_slave.576.SDL.1, spi_slave.576.STK.1, spi_slave.576.STK.2, spi_slave.576.VNG.1, spi_slave.576.BSL.1, spi_slave.580.CSK.2 - sdio_out is checked only while sdio_oe is high: its value during the turnaround byte, in S_DEAD, and in the window between the turnaround's last fall and the first S_READ reload, and wdata outside wr_en, are untested |
| 16 | 2026-12-01 04:52 | f47e81d | designer's decision: equivalent | spi_slave.575.AIM.42, spi_slave.575.SDL.1, spi_slave.575.STK.1, spi_slave.575.STK.2, spi_slave.575.VNG.1, spi_slave.595.CST.1 - the turnaround load of tx_shift is overwritten by the bit_count==0 reload on the first S_READ fall before any shift reads it, and a bit shifted in at position 0 never reaches bit 7 within a byte |
| 17 | 2026-12-01 04:52 | f47e81d | designer's decision: equivalent | spi_slave.683.SDL.1, spi_slave.683.CST.1, spi_slave.706.SDL.1, spi_slave.706.CST.1 - sck_timeout only matters outside S_IDLE and once in S_DEAD only a CS edge leaves it, so its reset value and the counter value after the first timeout never change a transition |
| 18 | 2026-12-01 04:52 | f47e81d | designer's decision: gap | spi_slave.779.AIM.16 - no write is sent whose CRC remainder is 0x80, so a check that ignores the top CRC bit is not caught |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (67)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | sequencing | Command direction decoded from the latched rw instead of the arriving rx_byte[7] | killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +6 |
| 2 | 1 | wrong_event | addr auto-increments at the end of the turnaround byte as well as after each read data byte | killed | a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +6 |
| 3 | 1 | missing_case | CRC does not accumulate the command byte's bits | killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| 4 | 1 | missing_case | byte_count counts only bytes completed in S_WRITE, so the command byte is not counted | killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| 5 | 1 | missing_case | A timed-out read also reaches the write commit/abort decision | killed | a_read_never_resolved, random_walk, broken_frames_through_model |
| 6 | 1 | missing_case | SCK idle timeout does not poison a transaction in S_WRITE | killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| 7 | 1 | sequencing | sdio_oe registered from the current state rather than the next state | killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| 8 | 1 | wrong_event | rd_first also pulses on the last falling edge of every read data byte | killed | a_rd_first_once, a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| 9 | 1 | wrong_event | rd_byte_done also pulses on the end of the turnaround byte | killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| 10 | 1 | reset_init | rw is no longer cleared on cs_fall, so it keeps the previous transaction's direction | killed | a_truncated_command_aborts, random_walk, broken_frames_through_model |
| 11 | 1 | reset_init | held_valid survives cs_fall, so the delay line carries a byte into the next transaction | killed | a_strobe_count_excludes_crc, bad_crc_write_rejected, scratch_through_model +6 |
| 12 | 1 | missing_case | SCK idle timeout does not poison a transaction in S_READ | killed | a_silence_forces_dead, broken_frames_through_model |
| 13 | 1 | missing_case | SCK idle timeout does not poison a transaction while the command byte is being received | killed | a_silence_forces_dead, random_walk, broken_frames_through_model |
| 14 | 1 | sequencing | The command byte arms the write delay line, so held_valid is set before any data byte has arrived | killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| 15 | 1 | field | Starting address is taken from the pre-edge rx_shift instead of the completed command byte, so it is the command shifted right by one | killed | a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| 16 | 1 | field | CRC check ignores the top bit of the CRC register | survived |  |
| 17 | 1 | missing_case | MISO output enable also asserted during the turnaround byte | killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| 18 | 1 | other | placeholder | survived |  |
| 19 | 2 | field | CRC-8 feedback uses polynomial 0x1D (SAE J1850) instead of the documented 0x07 | killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| 20 | 2 | sequencing | Write address auto-increment fires on each completed write byte instead of on the clock after the wr_en strobe | killed | a_addr_holds_otherwise, a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| 21 | 2 | sequencing | Turnaround ends on the last falling edge of the turnaround byte instead of its eighth rising edge | killed | a_read_entry, read_identity_register, write_scratch_read_back +6 |
| 22 | 2 | missing_case | SCK idle timeout does not poison a transaction stuck in the read turnaround byte | killed | a_silence_forces_dead, random_walk, broken_frames_through_model |
| 23 | 2 | wrong_event | rw is reloaded from bit 7 of every completed byte, not only the command byte | killed | a_read_never_resolved, a_write_always_resolved, read_identity_register, write_scratch_read_back +6 |
| 24 | 2 | sequencing | wdata is loaded from the delay line on every data byte completion, including the first, when nothing valid is held | survived |  |
| 25 | 2 | missing_case | rd_first also fires on the last falling edge of the command byte, in every frame | killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| 26 | 2 | sequencing | rd_byte_done is raised on the falling edge after a read byte's eighth rising edge instead of on the eighth rising edge itself | killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +7 |
| 27 | 2 | boundary | byte_count saturates at 2 instead of 15, so it can never reach the three-byte minimum | killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| 28 | 3 | missing_case | MISO output enable is also held on in the poisoned S_DEAD state, not only in S_READ | killed | a_miso_enable_tracks_read, random_walk, broken_frames_through_model +1 |
| 29 | 3 | sequencing | The S_DEAD check at cs_rise looks at the next state instead of the current one | killed | a_no_commit_unframed, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| 30 | 3 | missing_case | A write poisoned by an SCK timeout (S_DEAD) no longer produces txn_abort | killed | a_write_always_resolved, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| 31 | 3 | missing_case | The write delay line keeps releasing data bytes in the poisoned S_DEAD state | killed | a_strobe_only_from_write, random_walk, broken_frames_through_model +1 |
| 32 | 3 | wrong_event | The delay line is flushed at cs_rise, releasing the held byte (the CRC) as a data write | killed | a_strobe_not_with_end_pulse, a_strobe_only_from_write, write_scratch_read_back, bad_crc_write_rejected +6 |
| 33 | 3 | sequencing | sdio_oe is held one clock past the end of S_READ (CS rise or SCK timeout) because it also follows the current state | killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| 34 | 3 | boundary | SCK idle timeout fires one clock earlier than the configured SCK_IDLE_TIMEOUT_CLKS | killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| 35 | 3 | missing_case | Write end-of-transaction decision is skipped when no data byte was ever held in the delay line | killed | a_write_always_resolved, a_truncated_command_aborts, random_walk, broken_frames_through_model |
| 36 | 3 | missing_case | Starting address from the command byte is loaded only for read commands, not for writes | killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| 37 | 4 | sequencing | The delay line only captures a new byte into held_data when it is also releasing one, so the first data byte is never stored | killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| 38 | 4 | missing_case | The MISO load/shift logic also runs during the turnaround byte, not only in S_READ | survived |  |
| 39 | 4 | missing_case | txn_abort is only raised for a write that reached three bytes; a byte-aligned write that is too short ends silently | killed | a_write_always_resolved, a_truncated_command_aborts, random_walk, broken_frames_through_model |
| 40 | 4 | missing_case | A transaction whose command byte never completed (CS rises in S_CMD) is no longer judged, so it is not counted as a write abort | killed | a_truncated_command_aborts, random_walk, broken_frames_through_model |
| 41 | 4 | protocol | Read bytes after the first are loaded into tx_shift already shifted left, as if bit 7 had been sent by the load | killed | read_identity_register, write_scratch_read_back +6 |
| 42 | 4 | protocol | The first read byte, loaded at the end of the turnaround, is loaded pre-shifted | survived |  |
| 43 | 5 | boundary | Read auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | killed | a_addr_steps_after_read_byte, random_walk |
| 44 | 5 | boundary | Write auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | killed | a_addr_steps_after_strobe, random_walk |
| 45 | 5 | sequencing | CRC feedback uses the previously received bit (rx_shift[0]) instead of the bit arriving on this rising edge | killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| 46 | 5 | protocol | Receive staging register shifts toward the LSB, so bits are staged in the wrong order for rx_byte. | killed | a_addr_loads_from_command, a_write_entry, read_identity_register, write_scratch_read_back +10 |
| 47 | 5 | protocol | rx_shift also shifts on falling SCK edges, so MOSI is staged on both clock phases instead of only the rising one. | killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +10 |
| 48 | 5 | missing_case | The MISO load/shift logic keeps running in the poisoned S_DEAD state as well as in S_READ. | survived |  |
| 49 | 5 | missing_case | Read auto-increment of addr also happens in the poisoned S_DEAD state. | killed | a_addr_holds_otherwise, random_walk, broken_frames_through_model +1 |
| 50 | 5 | missing_case | The command byte's starting address is loaded only for write commands, so a read command leaves addr at its previous value | killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| 51 | 5 | wrong_event | The SCK idle timeout is re-armed by SCK being high rather than by an SCK edge | survived |  |
| 52 | 6 | missing_case | A read frame that ends while still in the turnaround byte (S_TURN) is judged as a write at cs_rise | killed | a_read_never_resolved, random_walk |
| 53 | 6 | missing_case | rd_byte_done also pulses on completed bytes in the poisoned S_DEAD state | killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, random_walk, broken_frames_through_model +1 |
| 54 | 6 | field | The starting address loaded from the command byte is one too high | killed | a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| 55 | 6 | wrong_event | The SCK idle timeout is re-armed only by completed bytes and falling edges, not by every SCK rising edge | killed | a_dead_entered_at_boundary, random_walk |
| 56 | 6 | boundary | The delay line is marked valid only from the second data byte on, so the first data byte after the command is never released | killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| 57 | 7 | missing_case | The command-capture branch also runs when the turnaround (dummy) byte completes, reloading rw and addr from the dummy byte | killed | a_read_never_resolved, a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +6 |
| 58 | 7 | field | The delay line stores the pre-edge staging register (previous seven bits, zero-extended) rather than the completed byte rx_byte | killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| 59 | 7 | missing_case | A read that ends mid-byte is judged as a write at cs_rise, so it is counted as a write abort | killed | a_read_never_resolved, random_walk, broken_frames_through_model |
| 60 | 7 | sequencing | rd_first is raised on the eighth rising edge of the turnaround byte instead of on the falling edge that loads the first read byte | killed | a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| 61 | 7 | protocol | The MISO load/shift logic runs on both SCK edges instead of only falling edges | killed | a_miso_changes_on_sck_fall, read_identity_register, write_scratch_read_back +6 |
| 62 | 7 | field | CRC-8 polynomial is XORed in before the shift instead of after it | killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| 63 | 8 | sequencing | The first read byte's MSB on MISO is taken from the old tx_shift instead of the freshly loaded rdata | survived |  |
| 64 | 8 | sequencing | On each later read byte boundary, MISO's first bit is taken from the stale tx_shift instead of the newly loaded rdata | killed | read_identity_register, bad_crc_write_rejected +6 |
| 65 | 8 | boundary | Write auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | killed | a_addr_steps_after_strobe, random_walk |
| 66 | 8 | boundary | Read auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | killed | a_addr_steps_after_read_byte, random_walk |
| 67 | 8 | reset_init | The SCK idle counter is held rather than cleared while CS is high, so it carries a stale count into the next transaction | killed | a_dead_entered_at_boundary, random_walk |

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
| `spi_slave.160.EDG.1` | posedge clk -> negedge clk | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.170.BDL.1` | empty the 2-statement body of the if at line 170 | 9:survived |  |
| `spi_slave.170.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.170.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | a_cs_rise_enters_idle, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.170.SIB.1` | rst_n -> cs_n | 9:killed | a_cs_rise_enters_idle, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.170.UOD.1` | drop the '!' before rst_n | 9:killed | a_cs_rise_enters_idle, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.172.CST.1` | 0 -> 1 | 9:survived |  |
| `spi_slave.172.SDL.1` | delete 'sck_d <= 0;' | 9:survived |  |
| `spi_slave.173.CST.1` | 1 -> 0 | 9:killed | scratch_through_model, threshold_writes_through_model +6 |
| `spi_slave.173.CST.2` | 1 -> 2 | 9:lint | make lint: WIDTHTRUNC |
| `spi_slave.173.SDL.1` | delete 'cs_n_d <= 1;' | 9:survived |  |
| `spi_slave.177.EDL.1` | delete the else branch at line 177 | 9:killed | a_cs_rise_enters_idle, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.179.SDL.1` | delete 'sck_d <= sck;' | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.179.STK.1` | sck_d stuck at all-zeros (was 'sck') | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.179.STK.2` | sck_d stuck at all-ones (was 'sck') | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.179.VNG.1` | sck_d inverted (was 'sck') | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.180.SDL.1` | delete 'cs_n_d <= cs_n;' | 9:killed | a_cs_rise_enters_idle, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.180.SIB.1` | cs_n -> cs_fall | 9:killed | a_end_pulses_follow_cs_rise, a_cs_fall_enters_cmd, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.180.SIB.2` | cs_n -> rst_n | 9:killed | a_cs_rise_enters_idle, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.180.STK.1` | cs_n_d stuck at all-zeros (was 'cs_n') | 9:killed | a_end_pulses_follow_cs_rise, a_cs_fall_enters_cmd, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.180.STK.2` | cs_n_d stuck at all-ones (was 'cs_n') | 9:killed | a_cs_rise_enters_idle, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.180.VNG.1` | cs_n_d inverted (was 'cs_n') | 9:killed | a_end_pulses_follow_cs_rise, a_cs_fall_enters_cmd, idle_bus_after_reset, read_identity_register +12 |
| `spi_slave.194.CTD.1` | drop the term 'sck_d' | 9:killed | a_rd_first_once, a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.194.CTD.2` | drop the term '~sck' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.194.CTN.1` | negate the term 'sck_d' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.194.DLY.1` | sck_d -> sck | 9:killed | a_read_phase_after_rd_first, a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.194.DLY.2` | sck -> sck_d | 9:killed | a_read_phase_after_rd_first, a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.194.LCR.1` | & -> \| | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.194.SDL.1` | delete 'sck_fall = sck_d & ~sck;' | 9:lint | make lint: UNDRIVEN |
| `spi_slave.194.SIB.1` | assigns to sck_rise instead of sck_fall | 9:lint | make lint: UNDRIVEN |
| `spi_slave.194.SIB.2` | sck_d -> sck_fall | 9:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `spi_slave.194.SIB.3` | sck_d -> sck_rise | 9:lint | make lint: ALWCOMBORDER |
| `spi_slave.194.STK.1` | sck_fall stuck at all-zeros (was 'sck_d & ~sck') | 9:killed | a_read_phase_after_rd_first, a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.194.STK.2` | sck_fall stuck at all-ones (was 'sck_d & ~sck') | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.194.UOD.1` | drop the '~' before sck | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.194.VNG.1` | sck_fall inverted (was 'sck_d & ~sck') | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.195.CTD.1` | drop the term '~sck_d' | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.195.CTD.2` | drop the term 'sck' | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.195.CTN.1` | negate the term 'sck' | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.195.DLY.1` | sck_d -> sck | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.195.DLY.2` | sck -> sck_d | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.195.LCR.1` | & -> \| | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.195.SDL.1` | delete 'sck_rise = ~sck_d & sck;' | 9:lint | make lint: UNDRIVEN |
| `spi_slave.195.SIB.1` | assigns to sck_fall instead of sck_rise | 9:lint | make lint: UNDRIVEN |
| `spi_slave.195.SIB.2` | sck_d -> sck_fall | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.195.SIB.3` | sck_d -> sck_rise | 9:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `spi_slave.195.STK.1` | sck_rise stuck at all-zeros (was '~sck_d & sck') | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.195.STK.2` | sck_rise stuck at all-ones (was '~sck_d & sck') | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.195.UOD.1` | drop the '~' before sck_d | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.195.VNG.1` | sck_rise inverted (was '~sck_d & sck') | 9:killed | a_addr_holds_otherwise, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.196.CTD.1` | drop the term 'cs_n_d' | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.196.CTD.2` | drop the term '~cs_n' | 9:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.196.CTN.1` | negate the term 'cs_n_d' | 9:killed | a_cs_fall_enters_cmd, a_cmd_entered_only_on_cs_fall, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.196.DLY.1` | cs_n_d -> cs_n | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.196.DLY.2` | cs_n -> cs_n_d | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.196.LCR.1` | & -> \| | 9:killed | a_cmd_entered_only_on_cs_fall, a_read_never_resolved, idle_bus_after_reset, read_identity_register +8 |
| `spi_slave.196.SDL.1` | delete 'cs_fall = cs_n_d & ~cs_n;' | 9:lint | make lint: UNDRIVEN |
| `spi_slave.196.SIB.1` | assigns to cs_rise instead of cs_fall | 9:lint | make lint: UNDRIVEN |
| `spi_slave.196.SIB.2` | cs_n -> cs_fall | 9:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `spi_slave.196.SIB.3` | cs_n -> rst_n | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.196.STK.1` | cs_fall stuck at all-zeros (was 'cs_n_d & ~cs_n') | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.196.STK.2` | cs_fall stuck at all-ones (was 'cs_n_d & ~cs_n') | 9:killed | a_cmd_entered_only_on_cs_fall, a_read_never_resolved, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.196.UOD.1` | drop the '~' before cs_n | 9:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.196.VNG.1` | cs_fall inverted (was 'cs_n_d & ~cs_n') | 9:killed | a_cmd_entered_only_on_cs_fall, a_read_never_resolved, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.197.CTD.1` | drop the term '~cs_n_d' | 9:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.197.CTD.2` | drop the term 'cs_n' | 9:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.197.CTN.1` | negate the term 'cs_n' | 9:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.197.DLY.1` | cs_n_d -> cs_n | 9:killed | a_cs_rise_enters_idle, a_write_always_resolved, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.197.DLY.2` | cs_n -> cs_n_d | 9:killed | a_cs_rise_enters_idle, a_write_always_resolved, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.197.LCR.1` | & -> \| | 9:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.197.SDL.1` | delete 'cs_rise = ~cs_n_d & cs_n;' | 9:lint | make lint: UNDRIVEN |
| `spi_slave.197.SIB.1` | assigns to cs_fall instead of cs_rise | 9:lint | make lint: UNDRIVEN |
| `spi_slave.197.SIB.2` | cs_n -> cs_fall | 9:killed | a_cs_rise_enters_idle, a_write_always_resolved, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.197.SIB.3` | cs_n -> rst_n | 9:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.197.STK.1` | cs_rise stuck at all-zeros (was '~cs_n_d & cs_n') | 9:killed | a_cs_rise_enters_idle, a_write_always_resolved, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.197.STK.2` | cs_rise stuck at all-ones (was '~cs_n_d & cs_n') | 9:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.197.UOD.1` | drop the '~' before cs_n_d | 9:killed | a_end_pulses_follow_cs_rise, a_cs_rise_enters_idle, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.197.VNG.1` | cs_rise inverted (was '~cs_n_d & cs_n') | 9:killed | a_end_pulses_follow_cs_rise, a_idle_entered_only_on_cs_rise, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.205.EDG.1` | posedge clk -> negedge clk | 9:killed | a_cmd_entered_only_on_cs_fall, a_turn_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.214.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.214.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.214.SIB.1` | rst_n -> cs_n | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.214.UOD.1` | drop the '!' before rst_n | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.216.ENM.1` | S_IDLE -> S_CMD | 9:killed | a_outputs_idle_in_reset, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.216.SDL.1` | delete 'spi_state <= S_IDLE;' | 9:survived |  |
| `spi_slave.222.SDL.1` | delete 'spi_state <= spi_state_next;' | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.251.SDL.1` | delete 'spi_state_next = spi_state;' | 9:lint | make lint: LATCH |
| `spi_slave.253.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed | a_cmd_entered_only_on_cs_fall, a_read_never_resolved, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.253.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.253.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed | a_cmd_entered_only_on_cs_fall, a_read_never_resolved, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.253.SIB.1` | cs_fall -> cs_n | 9:killed | a_cmd_entered_only_on_cs_fall, a_cs_rise_enters_idle, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.253.SIB.2` | cs_fall -> cs_rise | 9:killed | a_cs_fall_enters_cmd, a_cs_rise_enters_idle, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.255.ENM.1` | S_CMD -> S_WRITE | 9:killed | a_cs_fall_enters_cmd, a_write_entry, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.255.SDL.1` | delete 'spi_state_next = S_CMD;' | 9:killed | a_cs_fall_enters_cmd, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.259.CND.1` | if (cs_rise) -> if (!(...)) | 9:killed | a_idle_entered_only_on_cs_rise, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.259.CSK.1` | if (cs_rise) -> if (1'b0): never taken | 9:killed | a_cs_rise_enters_idle, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.259.CSK.2` | if (cs_rise) -> if (1'b1): always taken | 9:killed | a_idle_entered_only_on_cs_rise, a_truncated_command_aborts, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.259.EDL.1` | delete the else branch at line 259 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.259.SIB.1` | cs_rise -> cs_fall | 9:killed | a_cs_rise_enters_idle, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.259.SIB.2` | cs_rise -> cs_n | 9:survived |  |
| `spi_slave.261.ENM.1` | S_IDLE -> S_CMD | 9:killed | a_cs_rise_enters_idle, a_cmd_entered_only_on_cs_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.261.SDL.1` | delete 'spi_state_next = S_IDLE;' | 9:killed | a_cs_rise_enters_idle, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.265.AIM.12` | SCK idle timeout does not poison a transaction in S_READ | 9:killed | a_silence_forces_dead, broken_frames_through_model |
| `spi_slave.265.AIM.13` | SCK idle timeout does not poison a transaction while the command byte is being received | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model |
| `spi_slave.265.AIM.22` | SCK idle timeout does not poison a transaction stuck in the read turnaround byte | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model |
| `spi_slave.265.AIM.6` | SCK idle timeout does not poison a transaction in S_WRITE | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.265.CND.1` | if (sck_timeout && (spi_state != S_IDLE)) -> if (!(...)) | 9:killed | a_dead_entered_at_boundary, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.265.CSK.1` | if (sck_timeout && (spi_state != S_IDLE)) -> if (1'b0): never taken | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.265.CSK.2` | if (sck_timeout && (spi_state != S_IDLE)) -> if (1'b1): always taken | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.265.CTD.1` | drop the term 'sck_timeout' | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.265.CTD.2` | drop the term '(spi_state != S_IDLE)' | 9:survived |  |
| `spi_slave.265.CTN.1` | negate the term 'sck_timeout' | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.265.CTN.2` | negate the term '(spi_state != S_IDLE)' | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.265.EDL.1` | delete the else branch at line 265 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.265.ENM.1` | S_IDLE -> S_CMD | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model |
| `spi_slave.265.LCR.1` | && -> \|\| | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.265.ROR.1` | != -> == | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.265.SIB.1` | sck_timeout -> sck_d | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.265.SIB.2` | sck_timeout -> sck_fall | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.267.ENM.1` | S_DEAD -> S_IDLE | 9:killed | a_idle_entered_only_on_cs_rise, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| `spi_slave.267.SDL.1` | delete 'spi_state_next = S_DEAD;' | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.271.EDL.1` | delete the else branch at line 271 | 9:killed | a_read_never_resolved, a_write_always_resolved, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.275.CID.1` | delete the case item 'S_IDLE': it takes the default branch | 9:killed | a_dead_entered_at_boundary, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.275.CIS.1` | case labels S_IDLE and S_CMD swapped | 9:killed | a_idle_entered_only_on_cs_rise, a_turn_entry, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.275.ENM.1` | S_IDLE -> S_CMD | 9:killed | a_cmd_entered_only_on_cs_fall, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.275.SDL.1` | delete 'spi_state_next = S_IDLE;' | 9:survived |  |
| `spi_slave.277.AIM.1` | Command direction decoded from the latched rw instead of the arriving rx_byte[7] | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.277.BSL.1` | rx_byte[7] -> [6] | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.277.BSL.2` | rx_byte[7] -> [8] | 9:lint | make lint: SELRANGE |
| `spi_slave.277.CID.1` | delete the case item 'S_CMD': it takes the default branch | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.277.CIS.1` | case labels S_CMD and S_WRITE swapped | 9:killed | a_write_entry, a_turn_entry, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.277.CND.1` | if (byte_done) -> if (!(...)) | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.277.CSK.1` | if (byte_done) -> if (1'b1): always taken | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.277.ENM.1` | S_TURN -> S_READ | 9:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.277.ENM.2` | S_WRITE -> S_TURN | 9:killed | a_turn_entry, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.277.SDL.1` | delete 'spi_state_next = rx_byte[7] ? S_TURN : S_WRITE;' | 9:killed | a_read_never_resolved, a_write_always_resolved, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.277.TRN.1` | swap the branches of ?: | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.280.CID.1` | delete the case item 'S_WRITE': it takes the default branch | 9:killed | a_dead_entered_at_boundary, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.280.CIS.1` | case labels S_WRITE and S_TURN swapped | 9:killed | a_write_entry, a_read_phase_after_rd_first, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.280.ENM.1` | S_WRITE -> S_TURN | 9:killed | a_turn_entry, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.280.SDL.1` | delete 'spi_state_next = S_WRITE;' | 9:survived |  |
| `spi_slave.285.AIM.21` | Turnaround ends on the last falling edge of the turnaround byte instead of its eighth rising edge | 9:killed | a_read_entry, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.285.CID.1` | delete the case item 'S_TURN': it takes the default branch | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.285.CIS.1` | case labels S_TURN and S_READ swapped | 9:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.285.CND.1` | if (byte_done) -> if (!(...)) | 9:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.285.CSK.1` | if (byte_done) -> if (1'b1): always taken | 9:killed | a_read_phase_after_rd_first, a_read_entry, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.285.ENM.1` | S_READ -> S_DEAD | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.285.SDL.1` | delete 'spi_state_next = S_READ;' | 9:killed | a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.286.CID.1` | delete the case item 'S_READ': it takes the default branch | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.286.CIS.1` | case labels S_READ and S_DEAD swapped | 9:killed | a_dead_entered_at_boundary, a_read_entry, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.286.ENM.1` | S_READ -> S_DEAD | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.286.SDL.1` | delete 'spi_state_next = S_READ;' | 9:survived |  |
| `spi_slave.288.CID.1` | delete the case item 'S_DEAD': it takes the default branch | 9:survived |  |
| `spi_slave.288.ENM.1` | S_DEAD -> S_IDLE | 9:killed | a_idle_entered_only_on_cs_rise, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| `spi_slave.288.SDL.1` | delete 'spi_state_next = S_DEAD;' | 9:survived |  |
| `spi_slave.289.ENM.1` | S_DEAD -> S_IDLE | 9:survived |  |
| `spi_slave.289.SDL.1` | delete 'spi_state_next = S_DEAD;' | 9:survived |  |
| `spi_slave.311.CST.1` | 3'd7 -> 3'd6 | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +11 |
| `spi_slave.311.CTD.1` | drop the term 'sck_rise' | 9:killed | a_turn_entry, a_read_phase_after_rd_first, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.CTD.2` | drop the term '(bit_count == 3'd7)' | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.CTN.1` | negate the term 'sck_rise' | 9:killed | a_turn_entry, a_read_phase_after_rd_first, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.CTN.2` | negate the term '(bit_count == 3'd7)' | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.LCR.1` | & -> \| | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.ROR.1` | == -> != | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.SDL.1` | delete 'byte_done = sck_rise & (bit_count == 3'd7);' | 9:lint | make lint: UNDRIVEN |
| `spi_slave.311.SIB.1` | sck_rise -> sck_d | 9:killed | a_turn_entry, a_read_phase_after_rd_first, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.SIB.2` | sck_rise -> sck_fall | 9:killed | a_turn_entry, a_read_entry, read_identity_register, write_scratch_read_back +11 |
| `spi_slave.311.STK.1` | byte_done stuck at all-zeros (was 'sck_rise & (bit_count == 3'd7)') | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.311.STK.2` | byte_done stuck at all-ones (was 'sck_rise & (bit_count == 3'd7)') | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.311.VNG.1` | byte_done inverted (was 'sck_rise & (bit_count == 3'd7)') | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.315.EDG.1` | posedge clk -> negedge clk | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +11 |
| `spi_slave.337.BDL.1` | empty the 2-statement body of the if at line 337 | 9:survived |  |
| `spi_slave.337.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.337.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.337.SIB.1` | rst_n -> cs_n | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.337.UOD.1` | drop the '!' before rst_n | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.339.CST.1` | 0 -> 1 | 9:survived |  |
| `spi_slave.339.SDL.1` | delete 'bit_count <= 0;' | 9:survived |  |
| `spi_slave.340.CST.1` | 0 -> 1 | 9:survived |  |
| `spi_slave.340.SDL.1` | delete 'byte_count <= 0;' | 9:survived |  |
| `spi_slave.344.BDL.1` | empty the 2-statement body of the if at line 344 | 9:killed | a_addr_holds_otherwise, a_turn_entry, random_walk, broken_frames_through_model +6 |
| `spi_slave.344.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.344.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed | a_addr_holds_otherwise, a_turn_entry, random_walk, broken_frames_through_model +6 |
| `spi_slave.344.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.344.EDL.1` | delete the else branch at line 344 | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.344.SIB.1` | cs_fall -> cs_n | 9:survived |  |
| `spi_slave.344.SIB.2` | cs_fall -> cs_rise | 9:survived |  |
| `spi_slave.346.CST.1` | 0 -> 1 | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.346.SDL.1` | delete 'bit_count <= 0;' | 9:killed | a_addr_holds_otherwise, a_turn_entry, random_walk, broken_frames_through_model +6 |
| `spi_slave.347.CST.1` | 0 -> 1 | 9:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.347.SDL.1` | delete 'byte_count <= 0;' | 9:killed | a_truncated_command_aborts, a_no_commit_unframed, random_walk, broken_frames_through_model |
| `spi_slave.351.BDL.1` | empty the 2-statement body of the if at line 351 | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.351.CND.1` | if (sck_rise) -> if (!(...)) | 9:killed | a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.351.CSK.1` | if (sck_rise) -> if (1'b1): always taken | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.351.EDL.1` | delete the else branch at line 351 | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.351.SIB.1` | sck_rise -> sck_d | 9:killed | a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.351.SIB.2` | sck_rise -> sck_fall | 9:killed | a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.353.AOR.1` | + -> - | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.353.CST.1` | 1 -> 0 | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.353.CST.2` | 1 -> 2 | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.353.SDL.1` | delete 'bit_count <= bit_count + 1;' | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.353.STK.1` | bit_count stuck at all-zeros (was 'bit_count + 1') | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.353.STK.2` | bit_count stuck at all-ones (was 'bit_count + 1') | 9:killed | a_addr_holds_otherwise, a_write_entry, read_identity_register, write_scratch_read_back +12 |
| `spi_slave.353.VNG.1` | bit_count inverted (was 'bit_count + 1') | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.355.AIM.27` | byte_count saturates at 2 instead of 15, so it can never reach the three-byte minimum | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.355.AIM.4` | byte_count counts only bytes completed in S_WRITE, so the command byte is not counted | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.355.CND.1` | if (byte_done && !(&byte_count)) -> if (!(...)) | 9:killed | a_no_commit_unframed, threshold_writes_through_model, random_walk +1 |
| `spi_slave.355.CSK.1` | if (byte_done && !(&byte_count)) -> if (1'b1): always taken | 9:killed | threshold_writes_through_model, bank_writeback_while_running +4 |
| `spi_slave.355.CTD.1` | drop the term 'byte_done' | 9:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.355.CTD.2` | drop the term '!(&byte_count)' | 9:survived |  |
| `spi_slave.355.CTN.1` | negate the term 'byte_done' | 9:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.355.LCR.1` | && -> \|\| | 9:killed | threshold_writes_through_model, bank_writeback_while_running +4 |
| `spi_slave.355.RDX.1` | reduction &byte_count -> \|byte_count | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.355.UOD.1` | drop the '!' before ( | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.357.AOR.1` | + -> - | 9:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.357.CST.1` | 1 -> 0 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.357.CST.2` | 1 -> 2 | 9:killed | a_no_commit_unframed, threshold_writes_through_model, bank_writeback_while_running +2 |
| `spi_slave.357.SDL.1` | delete 'byte_count <= byte_count + 1;' | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.357.STK.1` | byte_count stuck at all-zeros (was 'byte_count + 1') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.357.STK.2` | byte_count stuck at all-ones (was 'byte_count + 1') | 9:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.357.VNG.1` | byte_count inverted (was 'byte_count + 1') | 9:killed | threshold_writes_through_model, bank_writeback_while_running +4 |
| `spi_slave.377.CCS.1` | swap 'rx_shift' and 'sdio_in' | 9:killed | a_addr_loads_from_command, a_write_entry, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.377.SDL.1` | delete 'rx_byte = {rx_shift, sdio_in};' | 9:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `spi_slave.377.SIB.1` | sdio_in -> sdio_oe | 9:killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.377.SIB.2` | sdio_in -> sdio_out | 9:killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.377.STK.1` | rx_byte stuck at all-zeros (was '{rx_shift, sdio_in}') | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.377.STK.2` | rx_byte stuck at all-ones (was '{rx_shift, sdio_in}') | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.377.VNG.1` | rx_byte inverted (was '{rx_shift, sdio_in}') | 9:killed | a_addr_loads_from_command, a_write_entry, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.379.EDG.1` | posedge clk -> negedge clk | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.405.BDL.1` | empty the 7-statement body of the if at line 405 | 9:killed | a_outputs_idle_in_reset, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.405.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:killed | a_outputs_idle_in_reset, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.405.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | a_write_entry, a_read_never_resolved, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.405.SIB.1` | rst_n -> cs_n | 9:killed | a_write_entry, a_read_never_resolved, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.405.UOD.1` | drop the '!' before rst_n | 9:killed | a_write_entry, a_read_never_resolved, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.407.CST.1` | 7'h00 -> 7'h1 | 9:survived |  |
| `spi_slave.407.SDL.1` | delete 'rx_shift <= 7'h00;' | 9:survived |  |
| `spi_slave.408.CST.1` | 1'b0 -> 1'b1 | 9:survived |  |
| `spi_slave.408.SDL.1` | delete 'rw <= 1'b0;' | 9:survived |  |
| `spi_slave.409.CST.1` | 7'h00 -> 7'h1 | 9:killed | a_outputs_idle_in_reset, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.409.SDL.1` | delete 'addr <= 7'h00;' | 9:killed | a_outputs_idle_in_reset, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.410.CST.1` | 8'h00 -> 8'h1 | 9:survived |  |
| `spi_slave.410.SDL.1` | delete 'held_data <= 8'h00;' | 9:survived |  |
| `spi_slave.411.CST.1` | 1'b0 -> 1'b1 | 9:survived |  |
| `spi_slave.411.SDL.1` | delete 'held_valid <= 1'b0;' | 9:survived |  |
| `spi_slave.412.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_outputs_idle_in_reset, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.412.SDL.1` | delete 'wr_en <= 1'b0;' | 9:survived |  |
| `spi_slave.413.CST.1` | 8'h00 -> 8'h1 | 9:survived |  |
| `spi_slave.413.SDL.1` | delete 'wdata <= 8'h00;' | 9:survived |  |
| `spi_slave.416.EDL.1` | delete the else branch at line 416 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.418.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_strobe_only_from_write, a_strobe_one_clock, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.418.SDL.1` | delete 'wr_en <= 1'b0;' | 9:killed | a_strobe_one_clock, a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +9 |
| `spi_slave.423.AIM.20` | Write address auto-increment fires on each completed write byte instead of on the clock after the wr_en strobe | 9:killed | a_addr_holds_otherwise, a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.423.AIM.44` | Write auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | 9:killed | a_addr_steps_after_strobe, random_walk |
| `spi_slave.423.AIM.65` | Write auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | 9:killed | a_addr_steps_after_strobe, random_walk |
| `spi_slave.423.AOR.1` | + -> - | 9:killed | a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.423.CND.1` | if (wr_en) -> if (!(...)) | 9:killed | a_addr_holds_otherwise, a_addr_steps_after_strobe, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.423.CSK.1` | if (wr_en) -> if (1'b1): always taken | 9:killed | a_addr_holds_otherwise, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.423.CST.1` | 7'd1 -> 7'd0 | 9:killed | a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.423.CST.2` | 7'd1 -> 7'd2 | 9:killed | a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.423.SDL.1` | delete 'addr <= addr + 7'd1;' | 9:killed | a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.423.STK.1` | addr stuck at all-zeros (was 'addr + 7'd1') | 9:killed | a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.423.STK.2` | addr stuck at all-ones (was 'addr + 7'd1') | 9:killed | a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.423.VNG.1` | addr inverted (was 'addr + 7'd1') | 9:killed | a_addr_steps_after_strobe, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.425.AIM.47` | rx_shift also shifts on falling SCK edges, so MOSI is staged on both clock phases instead of only the rising one. | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.425.CND.1` | if (sck_rise) -> if (!(...)) | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.425.CSK.1` | if (sck_rise) -> if (1'b1): always taken | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.425.SIB.1` | sck_rise -> sck_d | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.425.SIB.2` | sck_rise -> sck_fall | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.427.AIM.46` | Receive staging register shifts toward the LSB, so bits are staged in the wrong order for rx_byte. | 9:killed | a_addr_loads_from_command, a_write_entry, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.427.BSL.1` | rx_shift[5:0] -> [6:1] | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.427.CCS.1` | swap 'rx_shift[5:0]' and 'sdio_in' | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.427.SDL.1` | delete 'rx_shift <= {rx_shift[5:0], sdio_in};' | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.427.SIB.1` | sdio_in -> sdio_oe | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.427.SIB.2` | sdio_in -> sdio_out | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.427.STK.1` | rx_shift stuck at all-zeros (was '{rx_shift[5:0], sdio_in}') | 9:killed | a_write_entry, a_strobe_count_excludes_crc, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.427.STK.2` | rx_shift stuck at all-ones (was '{rx_shift[5:0], sdio_in}') | 9:killed | a_addr_loads_from_command, a_turn_entry, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.427.VNG.1` | rx_shift inverted (was '{rx_shift[5:0], sdio_in}') | 9:killed | a_addr_loads_from_command, a_write_entry, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.431.BDL.1` | empty the 2-statement body of the if at line 431 | 9:killed | a_strobe_count_excludes_crc, a_truncated_command_aborts, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.431.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed | a_addr_steps_after_read_byte, a_read_never_resolved, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.431.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed | a_strobe_count_excludes_crc, a_truncated_command_aborts, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.431.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed | a_addr_steps_after_read_byte, a_read_never_resolved, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.431.SIB.1` | cs_fall -> cs_n | 9:survived |  |
| `spi_slave.431.SIB.2` | cs_fall -> cs_rise | 9:survived |  |
| `spi_slave.433.AIM.11` | held_valid survives cs_fall, so the delay line carries a byte into the next transaction | 9:killed | a_strobe_count_excludes_crc, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.433.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.433.SDL.1` | delete 'held_valid <= 1'b0;' | 9:killed | a_strobe_count_excludes_crc, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.434.AIM.10` | rw is no longer cleared on cs_fall, so it keeps the previous transaction's direction | 9:killed | a_truncated_command_aborts, random_walk, broken_frames_through_model |
| `spi_slave.434.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_truncated_command_aborts, random_walk, broken_frames_through_model |
| `spi_slave.434.SDL.1` | delete 'rw <= 1'b0;' | 9:killed | a_truncated_command_aborts, random_walk, broken_frames_through_model |
| `spi_slave.437.AIM.23` | rw is reloaded from bit 7 of every completed byte, not only the command byte | 9:killed | a_read_never_resolved, a_write_always_resolved, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.437.AIM.32` | The delay line is flushed at cs_rise, releasing the held byte (the CRC) as a data write | 9:killed | a_strobe_not_with_end_pulse, a_strobe_only_from_write, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.437.CND.1` | if (byte_done) -> if (!(...)) | 9:killed | a_addr_holds_otherwise, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.437.CSK.1` | if (byte_done) -> if (1'b0): never taken | 9:killed | a_addr_steps_after_read_byte, a_read_never_resolved, read_identity_register, write_scratch_read_back +8 |
| `spi_slave.437.CSK.2` | if (byte_done) -> if (1'b1): always taken | 9:killed | a_addr_holds_otherwise, a_strobe_one_clock, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.437.EDL.1` | delete the else branch at line 437 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.440.AIM.57` | The command-capture branch also runs when the turnaround (dummy) byte completes, reloading rw and addr from the dummy byte | 9:killed | a_read_never_resolved, a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.440.BDL.1` | empty the 2-statement body of the if at line 440 | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.440.CSK.1` | if (spi_state == S_CMD) -> if (1'b0): never taken | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.440.CSK.2` | if (spi_state == S_CMD) -> if (1'b1): always taken | 9:killed | a_addr_steps_after_read_byte, a_read_never_resolved, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.440.ENM.1` | S_CMD -> S_WRITE | 9:killed | a_read_never_resolved, a_addr_loads_from_command, read_identity_register, write_scratch_read_back +9 |
| `spi_slave.440.ROR.1` | == -> != | 9:killed | a_addr_steps_after_read_byte, a_read_never_resolved, read_identity_register, write_scratch_read_back +10 |
| `spi_slave.442.BSL.1` | rx_byte[7] -> [6] | 9:killed | a_read_never_resolved, a_write_always_resolved, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.442.BSL.2` | rx_byte[7] -> [8] | 9:lint | make lint: SELRANGE |
| `spi_slave.442.SDL.1` | delete 'rw <= rx_byte[7];' | 9:killed | a_read_never_resolved, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.442.STK.1` | rw stuck at all-zeros (was 'rx_byte[7]') | 9:killed | a_read_never_resolved, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.442.STK.2` | rw stuck at all-ones (was 'rx_byte[7]') | 9:killed | a_write_always_resolved, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.442.VNG.1` | rw inverted (was 'rx_byte[7]') | 9:killed | a_read_never_resolved, a_write_always_resolved, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.443.AIM.14` | The command byte arms the write delay line, so held_valid is set before any data byte has arrived | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.443.AIM.15` | Starting address is taken from the pre-edge rx_shift instead of the completed command byte, so it is the command shifted right by one | 9:killed | a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.443.AIM.36` | Starting address from the command byte is loaded only for read commands, not for writes | 9:killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.443.AIM.50` | The command byte's starting address is loaded only for write commands, so a read command leaves addr at its previous value | 9:killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.443.AIM.54` | The starting address loaded from the command byte is one too high | 9:killed | a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.443.BSL.1` | rx_byte[6:0] -> [7:1] | 9:killed | a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.443.SDL.1` | delete 'addr <= rx_byte[6:0];' | 9:killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.443.STK.1` | addr stuck at all-zeros (was 'rx_byte[6:0]') | 9:killed | a_addr_loads_from_command, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.443.STK.2` | addr stuck at all-ones (was 'rx_byte[6:0]') | 9:killed | a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.443.VNG.1` | addr inverted (was 'rx_byte[6:0]') | 9:killed | a_addr_loads_from_command, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.448.AIM.31` | The write delay line keeps releasing data bytes in the poisoned S_DEAD state | 9:killed | a_strobe_only_from_write, random_walk, broken_frames_through_model +1 |
| `spi_slave.448.BDL.1` | empty the 3-statement body of the if at line 448 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.448.CSK.1` | if (spi_state == S_WRITE) -> if (1'b0): never taken | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.448.CSK.2` | if (spi_state == S_WRITE) -> if (1'b1): always taken | 9:killed | a_addr_steps_after_read_byte, a_strobe_only_from_write, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.448.EDL.1` | delete the else branch at line 448 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.448.ENM.1` | S_WRITE -> S_TURN | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.448.ROR.1` | == -> != | 9:killed | a_addr_steps_after_read_byte, a_strobe_only_from_write, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.450.AIM.24` | wdata is loaded from the delay line on every data byte completion, including the first, when nothing valid is held | 9:survived |  |
| `spi_slave.450.BDL.1` | empty the 2-statement body of the if at line 450 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.450.CND.1` | if (held_valid) -> if (!(...)) | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.450.CSK.1` | if (held_valid) -> if (1'b1): always taken | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.452.SDL.1` | delete 'wdata <= held_data;' | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.452.STK.1` | wdata stuck at all-zeros (was 'held_data') | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.452.STK.2` | wdata stuck at all-ones (was 'held_data') | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.452.VNG.1` | wdata inverted (was 'held_data') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `spi_slave.453.CST.1` | 1'b1 -> 1'b0 | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.453.SDL.1` | delete 'wr_en <= 1'b1;' | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.454.AIM.37` | The delay line only captures a new byte into held_data when it is also releasing one, so the first data byte is never stored | 9:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `spi_slave.457.AIM.58` | The delay line stores the pre-edge staging register (previous seven bits, zero-extended) rather than the completed byte rx_byte | 9:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `spi_slave.457.SDL.1` | delete 'held_data <= rx_byte;' | 9:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `spi_slave.457.STK.1` | held_data stuck at all-zeros (was 'rx_byte') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `spi_slave.457.STK.2` | held_data stuck at all-ones (was 'rx_byte') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `spi_slave.457.VNG.1` | held_data inverted (was 'rx_byte') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `spi_slave.458.AIM.56` | The delay line is marked valid only from the second data byte on, so the first data byte after the command is never released | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.458.CST.1` | 1'b1 -> 1'b0 | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.458.SDL.1` | delete 'held_valid <= 1'b1;' | 9:killed | a_strobe_count_excludes_crc, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.462.AIM.2` | addr auto-increments at the end of the turnaround byte as well as after each read data byte | 9:killed | a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.462.AIM.49` | Read auto-increment of addr also happens in the poisoned S_DEAD state. | 9:killed | a_addr_holds_otherwise, random_walk, broken_frames_through_model +1 |
| `spi_slave.462.CSK.1` | if (spi_state == S_READ) -> if (1'b1): always taken | 9:killed | a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.462.EDL.1` | delete the else branch at line 462 | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.462.ENM.1` | S_READ -> S_DEAD | 9:killed | a_addr_steps_after_read_byte, a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.462.ROR.1` | == -> != | 9:killed | a_addr_holds_otherwise, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.464.AIM.43` | Read auto-increment of addr saturates at 0x7F instead of wrapping to 0x00 | 9:killed | a_addr_steps_after_read_byte, random_walk |
| `spi_slave.464.AIM.66` | Read auto-increment of addr carries only within the low six bits, so it wraps from 0x3F to 0x00 instead of continuing to 0x40 | 9:killed | a_addr_steps_after_read_byte, random_walk |
| `spi_slave.464.AOR.1` | + -> - | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.464.CST.1` | 7'd1 -> 7'd0 | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.464.CST.2` | 7'd1 -> 7'd2 | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.464.SDL.1` | delete 'addr <= addr + 7'd1;' | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.464.STK.1` | addr stuck at all-zeros (was 'addr + 7'd1') | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.464.STK.2` | addr stuck at all-ones (was 'addr + 7'd1') | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.464.VNG.1` | addr inverted (was 'addr + 7'd1') | 9:killed | a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.477.EDG.1` | posedge clk -> negedge clk | 9:survived |  |
| `spi_slave.497.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.497.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.497.SIB.1` | rst_n -> cs_n | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.497.UOD.1` | drop the '!' before rst_n | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.499.CST.1` | 8'h00 -> 8'h1 | 9:survived |  |
| `spi_slave.499.SDL.1` | delete 'crc <= 8'h00;' | 9:survived |  |
| `spi_slave.502.CND.1` | if (cs_fall) -> if (!(...)) | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.502.CSK.1` | if (cs_fall) -> if (1'b0): never taken | 9:killed | bad_crc_write_rejected, threshold_writes_through_model +6 |
| `spi_slave.502.CSK.2` | if (cs_fall) -> if (1'b1): always taken | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.502.EDL.1` | delete the else branch at line 502 | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.502.SIB.1` | cs_fall -> cs_n | 9:survived |  |
| `spi_slave.502.SIB.2` | cs_fall -> cs_rise | 9:survived |  |
| `spi_slave.504.CST.1` | 8'h00 -> 8'h1 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.504.SDL.1` | delete 'crc <= 8'h00;' | 9:killed | bad_crc_write_rejected, threshold_writes_through_model +6 |
| `spi_slave.507.AIM.3` | CRC does not accumulate the command byte's bits | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.507.CND.1` | if (sck_rise) -> if (!(...)) | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.507.CSK.1` | if (sck_rise) -> if (1'b0): never taken | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.507.CSK.2` | if (sck_rise) -> if (1'b1): always taken | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.507.EDL.1` | delete the else branch at line 507 | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.507.SIB.1` | sck_rise -> sck_d | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.507.SIB.2` | sck_rise -> sck_fall | 9:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `spi_slave.509.AIM.19` | CRC-8 feedback uses polynomial 0x1D (SAE J1850) instead of the documented 0x07 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.AIM.45` | CRC feedback uses the previously received bit (rx_shift[0]) instead of the bit arriving on this rising edge | 9:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `spi_slave.509.AIM.62` | CRC-8 polynomial is XORed in before the shift instead of after it | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.BSL.1` | crc[7] -> [6] | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.BSL.2` | crc[7] -> [8] | 9:lint | make lint: SELRANGE |
| `spi_slave.509.CND.1` | if (crc[7] ^ sdio_in) -> if (!(...)) | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.CSK.1` | if (crc[7] ^ sdio_in) -> if (1'b0): never taken | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.509.CSK.2` | if (crc[7] ^ sdio_in) -> if (1'b1): always taken | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.CST.1` | 1 -> 0 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.CST.2` | 1 -> 2 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.CST.3` | 8'h07 -> 8'h6 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.CST.4` | 8'h07 -> 8'h8 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.LCR.1` | ^ -> \| | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.LCR.2` | ^ -> \| | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.SDL.1` | delete 'crc <= (crc << 1) ^ 8'h07;' | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.509.SHF.1` | << -> >> | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.SIB.1` | sdio_in -> sdio_oe | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.509.SIB.2` | sdio_in -> sdio_out | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.509.STK.1` | crc stuck at all-zeros (was '(crc << 1) ^ 8'h07') | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.509.STK.2` | crc stuck at all-ones (was '(crc << 1) ^ 8'h07') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.509.VNG.1` | crc inverted (was '(crc << 1) ^ 8'h07') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.510.CST.1` | 1 -> 0 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.510.CST.2` | 1 -> 2 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.510.SDL.1` | delete 'crc <= (crc << 1);' | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.510.SHF.1` | << -> >> | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.510.STK.1` | crc stuck at all-zeros (was '(crc << 1)') | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.510.STK.2` | crc stuck at all-ones (was '(crc << 1)') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.510.VNG.1` | crc inverted (was '(crc << 1)') | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.520.EDG.1` | posedge clk -> negedge clk | 9:killed | a_miso_changes_on_sck_fall, a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.544.BDL.1` | empty the 3-statement body of the if at line 544 | 9:survived |  |
| `spi_slave.544.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.544.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.544.SIB.1` | rst_n -> cs_n | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.544.UOD.1` | drop the '!' before rst_n | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.546.CST.1` | 8'h00 -> 8'h1 | 9:survived |  |
| `spi_slave.546.SDL.1` | delete 'tx_shift <= 8'h00;' | 9:survived |  |
| `spi_slave.547.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_outputs_idle_in_reset, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.547.SDL.1` | delete 'sdio_out <= 1'b0;' | 9:survived |  |
| `spi_slave.547.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:survived |  |
| `spi_slave.548.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_outputs_idle_in_reset, a_miso_enable_tracks_read, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.548.SDL.1` | delete 'sdio_oe <= 1'b0;' | 9:survived |  |
| `spi_slave.548.SIB.1` | assigns to sdio_out instead of sdio_oe | 9:survived |  |
| `spi_slave.551.EDL.1` | delete the else branch at line 551 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.564.AIM.17` | MISO output enable also asserted during the turnaround byte | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.564.AIM.28` | MISO output enable is also held on in the poisoned S_DEAD state, not only in S_READ | 9:killed | a_miso_enable_tracks_read, random_walk, broken_frames_through_model +1 |
| `spi_slave.564.AIM.33` | sdio_oe is held one clock past the end of S_READ (CS rise or SCK timeout) because it also follows the current state | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.564.AIM.7` | sdio_oe registered from the current state rather than the next state | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.564.ENM.1` | S_READ -> S_DEAD | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.564.ROR.1` | == -> != | 9:killed | a_miso_enable_tracks_read, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.564.SDL.1` | delete 'sdio_oe <= (spi_state_next == S_READ);' | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.564.SIB.1` | assigns to sdio_out instead of sdio_oe | 9:killed | a_miso_changes_on_sck_fall, a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.564.STK.1` | sdio_oe stuck at all-zeros (was '(spi_state_next == S_READ)') | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.564.STK.2` | sdio_oe stuck at all-ones (was '(spi_state_next == S_READ)') | 9:killed | a_miso_enable_tracks_read, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.564.VNG.1` | sdio_oe inverted (was '(spi_state_next == S_READ)') | 9:killed | a_miso_enable_tracks_read, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.566.AIM.61` | The MISO load/shift logic runs on both SCK edges instead of only falling edges | 9:killed | a_miso_changes_on_sck_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.566.CND.1` | if (sck_fall) -> if (!(...)) | 9:killed | a_miso_changes_on_sck_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.566.CSK.1` | if (sck_fall) -> if (1'b0): never taken | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.566.CSK.2` | if (sck_fall) -> if (1'b1): always taken | 9:killed | a_miso_changes_on_sck_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.566.SIB.1` | sck_fall -> sck_d | 9:killed | a_miso_changes_on_sck_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.566.SIB.2` | sck_fall -> sck_rise | 9:killed | a_miso_changes_on_sck_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.573.BDL.1` | empty the 2-statement body of the if at line 573 | 9:survived |  |
| `spi_slave.573.CND.1` | if ((spi_state == S_TURN) && (bit_count == 3'd7)) -> if (!(...)) | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.573.CSK.1` | if ((spi_state == S_TURN) && (bit_count == 3'd7)) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.573.CSK.2` | if ((spi_state == S_TURN) && (bit_count == 3'd7)) -> if (1'b1): always taken | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.573.CST.1` | 3'd7 -> 3'd6 | 9:survived |  |
| `spi_slave.573.CTD.1` | drop the term '(spi_state == S_TURN)' | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.573.CTD.2` | drop the term '(bit_count == 3'd7)' | 9:survived |  |
| `spi_slave.573.CTN.1` | negate the term '(spi_state == S_TURN)' | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.573.CTN.2` | negate the term '(bit_count == 3'd7)' | 9:survived |  |
| `spi_slave.573.ENM.1` | S_TURN -> S_READ | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.573.LCR.1` | && -> \|\| | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.573.ROR.1` | == -> != | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.573.ROR.2` | == -> != | 9:survived |  |
| `spi_slave.575.AIM.42` | The first read byte, loaded at the end of the turnaround, is loaded pre-shifted | 9:survived |  |
| `spi_slave.575.SDL.1` | delete 'tx_shift <= rdata;' | 9:survived |  |
| `spi_slave.575.STK.1` | tx_shift stuck at all-zeros (was 'rdata') | 9:survived |  |
| `spi_slave.575.STK.2` | tx_shift stuck at all-ones (was 'rdata') | 9:survived |  |
| `spi_slave.575.VNG.1` | tx_shift inverted (was 'rdata') | 9:survived |  |
| `spi_slave.576.AIM.63` | The first read byte's MSB on MISO is taken from the old tx_shift instead of the freshly loaded rdata | 9:survived |  |
| `spi_slave.576.BSL.1` | rdata[7] -> [6] | 9:survived |  |
| `spi_slave.576.BSL.2` | rdata[7] -> [8] | 9:lint | make lint: SELRANGE |
| `spi_slave.576.SDL.1` | delete 'sdio_out <= rdata[7];' | 9:survived |  |
| `spi_slave.576.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:killed | a_miso_enable_tracks_read, read_identity_register, threshold_writes_through_model +4 |
| `spi_slave.576.STK.1` | sdio_out stuck at all-zeros (was 'rdata[7]') | 9:survived |  |
| `spi_slave.576.STK.2` | sdio_out stuck at all-ones (was 'rdata[7]') | 9:survived |  |
| `spi_slave.576.VNG.1` | sdio_out inverted (was 'rdata[7]') | 9:survived |  |
| `spi_slave.580.AIM.38` | The MISO load/shift logic also runs during the turnaround byte, not only in S_READ | 9:survived |  |
| `spi_slave.580.AIM.48` | The MISO load/shift logic keeps running in the poisoned S_DEAD state as well as in S_READ. | 9:survived |  |
| `spi_slave.580.CSK.1` | if (spi_state == S_READ) -> if (1'b0): never taken | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.580.CSK.2` | if (spi_state == S_READ) -> if (1'b1): always taken | 9:survived |  |
| `spi_slave.580.EDL.1` | delete the else branch at line 580 | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.580.ENM.1` | S_READ -> S_DEAD | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.580.ROR.1` | == -> != | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.585.BDL.1` | empty the 2-statement body of the if at line 585 | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.585.CSK.1` | if (bit_count == 3'd0) -> if (1'b0): never taken | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.585.CSK.2` | if (bit_count == 3'd0) -> if (1'b1): always taken | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.585.CST.1` | 3'd0 -> 3'd1 | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.585.ROR.1` | == -> != | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.587.AIM.41` | Read bytes after the first are loaded into tx_shift already shifted left, as if bit 7 had been sent by the load | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.587.SDL.1` | delete 'tx_shift <= rdata;' | 9:killed | read_identity_register, thresholds_reset_defaults +6 |
| `spi_slave.587.STK.1` | tx_shift stuck at all-zeros (was 'rdata') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.587.STK.2` | tx_shift stuck at all-ones (was 'rdata') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.587.VNG.1` | tx_shift inverted (was 'rdata') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.588.AIM.64` | On each later read byte boundary, MISO's first bit is taken from the stale tx_shift instead of the newly loaded rdata | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.588.BSL.1` | rdata[7] -> [6] | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.588.BSL.2` | rdata[7] -> [8] | 9:lint | make lint: SELRANGE |
| `spi_slave.588.SDL.1` | delete 'sdio_out <= rdata[7];' | 9:killed | read_identity_register, bad_crc_write_rejected +6 |
| `spi_slave.588.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.588.STK.1` | sdio_out stuck at all-zeros (was 'rdata[7]') | 9:killed | read_identity_register, thresholds_reset_defaults +6 |
| `spi_slave.588.STK.2` | sdio_out stuck at all-ones (was 'rdata[7]') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.588.VNG.1` | sdio_out inverted (was 'rdata[7]') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.593.EDL.1` | delete the else branch at line 593 | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.595.BSL.1` | tx_shift[6:0] -> [7:1] | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.595.CCS.1` | swap 'tx_shift[6:0]' and '1'b0' | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.595.CST.1` | 1'b0 -> 1'b1 | 9:survived |  |
| `spi_slave.595.SDL.1` | delete 'tx_shift <= {tx_shift[6:0], 1'b0};' | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.595.STK.1` | tx_shift stuck at all-zeros (was '{tx_shift[6:0], 1'b0}') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.595.STK.2` | tx_shift stuck at all-ones (was '{tx_shift[6:0], 1'b0}') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.595.VNG.1` | tx_shift inverted (was '{tx_shift[6:0], 1'b0}') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.596.BSL.1` | tx_shift[6] -> [5] | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.596.BSL.2` | tx_shift[6] -> [7] | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.596.SDL.1` | delete 'sdio_out <= tx_shift[6];' | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.596.SIB.1` | assigns to sdio_oe instead of sdio_out | 9:killed | a_miso_enable_tracks_read, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.596.STK.1` | sdio_out stuck at all-zeros (was 'tx_shift[6]') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.596.STK.2` | sdio_out stuck at all-ones (was 'tx_shift[6]') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.596.VNG.1` | sdio_out inverted (was 'tx_shift[6]') | 9:killed | read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.AIM.18` | placeholder | 9:survived |  |
| `spi_slave.624.AIM.25` | rd_first also fires on the last falling edge of the command byte, in every frame | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.AIM.60` | rd_first is raised on the eighth rising edge of the turnaround byte instead of on the falling edge that loads the first read byte | 9:killed | a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.AIM.8` | rd_first also pulses on the last falling edge of every read data byte | 9:killed | a_rd_first_once, a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.CST.1` | 3'd7 -> 3'd6 | 9:killed | a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.CTD.1` | drop the term 'sck_fall' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.CTD.2` | drop the term '(spi_state == S_TURN)' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.CTD.3` | drop the term '(bit_count == 3'd7)' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.CTN.1` | negate the term 'sck_fall' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.CTN.2` | negate the term '(spi_state == S_TURN)' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.CTN.3` | negate the term '(bit_count == 3'd7)' | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.ENM.1` | S_TURN -> S_READ | 9:killed | a_read_phase_after_rd_first, a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.624.LCR.1` | && -> \|\| | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.LCR.2` | && -> \|\| | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.ROR.1` | == -> != | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.ROR.2` | == -> != | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.SDL.1` | delete 'rd_first = sck_fall && (spi_state == S_TURN) && (bit_count =' | 9:lint | make lint: UNDRIVEN |
| `spi_slave.624.SIB.1` | sck_fall -> sck_d | 9:killed | a_rd_first_on_last_turn_fall, a_rd_first_once, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.SIB.2` | sck_fall -> sck_rise | 9:killed | a_rd_first_on_last_turn_fall, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.STK.1` | rd_first stuck at all-zeros (was 'sck_fall && (spi_state == S_TURN) && (bi') | 9:killed | a_read_phase_after_rd_first, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.624.STK.2` | rd_first stuck at all-ones (was 'sck_fall && (spi_state == S_TURN) && (bi') | 9:killed | a_outputs_idle_in_reset, a_rd_first_on_last_turn_fall, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.624.VNG.1` | rd_first inverted (was 'sck_fall && (spi_state == S_TURN) && (bi') | 9:killed | a_outputs_idle_in_reset, a_rd_first_on_last_turn_fall, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.643.AIM.26` | rd_byte_done is raised on the falling edge after a read byte's eighth rising edge instead of on the eighth rising edge itself | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.643.AIM.53` | rd_byte_done also pulses on completed bytes in the poisoned S_DEAD state | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, random_walk, broken_frames_through_model +1 |
| `spi_slave.643.AIM.9` | rd_byte_done also pulses on the end of the turnaround byte | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.643.CTD.1` | drop the term 'byte_done' | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.643.CTD.2` | drop the term '(spi_state == S_READ)' | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.643.CTN.1` | negate the term 'byte_done' | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.643.CTN.2` | negate the term '(spi_state == S_READ)' | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.643.ENM.1` | S_READ -> S_DEAD | 9:killed | a_rd_byte_done_exact, a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.643.LCR.1` | && -> \|\| | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.643.ROR.1` | == -> != | 9:killed | a_rd_byte_done_exact, a_addr_steps_after_read_byte, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.643.SDL.1` | delete 'rd_byte_done = byte_done && (spi_state == S_READ);' | 9:lint | make lint: UNDRIVEN |
| `spi_slave.643.STK.1` | rd_byte_done stuck at all-zeros (was 'byte_done && (spi_state == S_READ)') | 9:killed | a_rd_byte_done_exact, a_addr_holds_otherwise, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.643.STK.2` | rd_byte_done stuck at all-ones (was 'byte_done && (spi_state == S_READ)') | 9:killed | a_outputs_idle_in_reset, a_rd_byte_done_exact, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.643.VNG.1` | rd_byte_done inverted (was 'byte_done && (spi_state == S_READ)') | 9:killed | a_outputs_idle_in_reset, a_rd_byte_done_exact, idle_bus_after_reset, read_identity_register +8 |
| `spi_slave.655.EDG.1` | posedge clk -> negedge clk | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.680.BDL.1` | empty the 2-statement body of the if at line 680 | 9:survived |  |
| `spi_slave.680.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.680.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.680.SIB.1` | rst_n -> cs_n | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.680.UOD.1` | drop the '!' before rst_n | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.682.CST.1` | 0 -> 1 | 9:survived |  |
| `spi_slave.682.SDL.1` | delete 'idle_counter <= 0;' | 9:survived |  |
| `spi_slave.683.CST.1` | 0 -> 1 | 9:survived |  |
| `spi_slave.683.SDL.1` | delete 'sck_timeout <= 0;' | 9:survived |  |
| `spi_slave.687.EDL.1` | delete the else branch at line 687 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.689.CST.1` | 0 -> 1 | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.689.SDL.1` | delete 'sck_timeout <= 0;' | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.691.CND.1` | if (cs_n) -> if (!(...)) | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.691.CSK.1` | if (cs_n) -> if (1'b0): never taken | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model |
| `spi_slave.691.CSK.2` | if (cs_n) -> if (1'b1): always taken | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.691.DLY.1` | cs_n -> cs_n_d | 9:survived |  |
| `spi_slave.691.SIB.1` | cs_n -> cs_fall | 9:survived |  |
| `spi_slave.691.SIB.2` | cs_n -> rst_n | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.693.AIM.67` | The SCK idle counter is held rather than cleared while CS is high, so it carries a stale count into the next transaction | 9:killed | a_dead_entered_at_boundary, random_walk |
| `spi_slave.693.CST.1` | 0 -> 1 | 9:survived |  |
| `spi_slave.693.SDL.1` | delete 'idle_counter <= 0;' | 9:killed | a_dead_entered_at_boundary, random_walk |
| `spi_slave.697.AIM.51` | The SCK idle timeout is re-armed by SCK being high rather than by an SCK edge | 9:survived |  |
| `spi_slave.697.AIM.55` | The SCK idle timeout is re-armed only by completed bytes and falling edges, not by every SCK rising edge | 9:killed | a_dead_entered_at_boundary, random_walk |
| `spi_slave.697.CND.1` | if (sck_rise \|\| sck_fall) -> if (!(...)) | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.697.CSK.1` | if (sck_rise \|\| sck_fall) -> if (1'b0): never taken | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.697.CSK.2` | if (sck_rise \|\| sck_fall) -> if (1'b1): always taken | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.697.CTD.1` | drop the term 'sck_rise' | 9:killed | a_dead_entered_at_boundary, random_walk |
| `spi_slave.697.CTD.2` | drop the term 'sck_fall' | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.697.CTN.1` | negate the term 'sck_rise' | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.697.CTN.2` | negate the term 'sck_fall' | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.697.EDL.1` | delete the else branch at line 697 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.697.LCR.1` | \|\| -> && | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.697.SIB.1` | sck_rise -> sck_d | 9:survived |  |
| `spi_slave.697.SIB.2` | sck_rise -> sck_fall | 9:killed | a_dead_entered_at_boundary, random_walk |
| `spi_slave.697.SIB.3` | sck_fall -> sck_d | 9:survived |  |
| `spi_slave.697.SIB.4` | sck_fall -> sck_rise | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.699.CST.1` | 0 -> 1 | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.699.SDL.1` | delete 'idle_counter <= 0;' | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.703.AIM.34` | SCK idle timeout fires one clock earlier than the configured SCK_IDLE_TIMEOUT_CLKS | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.703.BDL.1` | empty the 2-statement body of the if at line 703 | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.703.CSK.1` | if (idle_counter == SCK_IDLE_TIMEOUT_CLKS[$bits(idle_c) -> if (1'b0): never taken | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.703.CSK.2` | if (idle_counter == SCK_IDLE_TIMEOUT_CLKS[$bits(idle_c) -> if (1'b1): always taken | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.703.EDL.1` | delete the else branch at line 703 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.703.ROR.1` | == -> != | 9:killed | a_dead_entered_at_boundary, read_identity_register, write_scratch_read_back +6 |
| `spi_slave.705.CST.1` | 1'b1 -> 1'b0 | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.705.SDL.1` | delete 'sck_timeout <= 1'b1;' | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.706.CST.1` | '0 -> '1 | 9:survived |  |
| `spi_slave.706.SDL.1` | delete 'idle_counter <= '0;' | 9:survived |  |
| `spi_slave.712.AOR.1` | + -> - | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.712.CST.1` | 1 -> 0 | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.712.CST.2` | 1 -> 2 | 9:killed | a_dead_entered_at_boundary, random_walk, broken_frames_through_model +1 |
| `spi_slave.712.SDL.1` | delete 'idle_counter <= idle_counter + 1;' | 9:killed | a_silence_forces_dead, random_walk, broken_frames_through_model +1 |
| `spi_slave.724.EDG.1` | posedge clk -> negedge clk | 9:killed | a_end_pulses_follow_cs_rise, a_write_always_resolved, write_scratch_read_back, bad_crc_write_rejected +7 |
| `spi_slave.761.BDL.1` | empty the 2-statement body of the if at line 761 | 9:survived |  |
| `spi_slave.761.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived |  |
| `spi_slave.761.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed | a_write_always_resolved, a_truncated_command_aborts, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.761.SIB.1` | rst_n -> cs_n | 9:survived |  |
| `spi_slave.761.UOD.1` | drop the '!' before rst_n | 9:killed | a_write_always_resolved, a_truncated_command_aborts, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.763.CST.1` | 0 -> 1 | 9:killed | a_outputs_idle_in_reset, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.763.SDL.1` | delete 'integrity_ok <= 0;' | 9:survived |  |
| `spi_slave.764.CST.1` | 0 -> 1 | 9:killed | a_outputs_idle_in_reset, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.764.SDL.1` | delete 'txn_abort <= 0;' | 9:survived |  |
| `spi_slave.768.EDL.1` | delete the else branch at line 768 | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.771.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.771.SDL.1` | delete 'integrity_ok <= 1'b0;' | 9:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, write_scratch_read_back, bad_crc_write_rejected +9 |
| `spi_slave.772.CST.1` | 1'b0 -> 1'b1 | 9:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, idle_bus_after_reset, read_identity_register +8 |
| `spi_slave.772.SDL.1` | delete 'txn_abort <= 1'b0;' | 9:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, bad_crc_write_rejected, scratch_through_model +7 |
| `spi_slave.774.AIM.35` | Write end-of-transaction decision is skipped when no data byte was ever held in the delay line | 9:killed | a_write_always_resolved, a_truncated_command_aborts, random_walk, broken_frames_through_model |
| `spi_slave.774.AIM.40` | A transaction whose command byte never completed (CS rises in S_CMD) is no longer judged, so it is not counted as a write abort | 9:killed | a_truncated_command_aborts, random_walk, broken_frames_through_model |
| `spi_slave.774.AIM.5` | A timed-out read also reaches the write commit/abort decision | 9:killed | a_read_never_resolved, random_walk, broken_frames_through_model |
| `spi_slave.774.AIM.52` | A read frame that ends while still in the turnaround byte (S_TURN) is judged as a write at cs_rise | 9:killed | a_read_never_resolved, random_walk |
| `spi_slave.774.AIM.59` | A read that ends mid-byte is judged as a write at cs_rise, so it is counted as a write abort | 9:killed | a_read_never_resolved, random_walk, broken_frames_through_model |
| `spi_slave.774.CND.1` | if (cs_rise && !rw) -> if (!(...)) | 9:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, idle_bus_after_reset, read_identity_register +9 |
| `spi_slave.774.CSK.1` | if (cs_rise && !rw) -> if (1'b0): never taken | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.774.CSK.2` | if (cs_rise && !rw) -> if (1'b1): always taken | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.774.CTD.1` | drop the term 'cs_rise' | 9:killed | a_end_pulses_follow_cs_rise, a_strobe_not_with_end_pulse, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.774.CTD.2` | drop the term '!rw' | 9:lint | make lint: UNUSEDSIGNAL |
| `spi_slave.774.CTN.1` | negate the term 'cs_rise' | 9:killed | a_end_pulses_follow_cs_rise, a_strobe_not_with_end_pulse, idle_bus_after_reset, read_identity_register +8 |
| `spi_slave.774.LCR.1` | && -> \|\| | 9:killed | a_end_pulses_follow_cs_rise, a_read_never_resolved, idle_bus_after_reset, read_identity_register +7 |
| `spi_slave.774.SIB.1` | cs_rise -> cs_fall | 9:killed | a_end_pulses_follow_cs_rise, a_write_always_resolved, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.774.SIB.2` | cs_rise -> cs_n | 9:killed | a_end_pulses_follow_cs_rise, idle_bus_after_reset, read_identity_register +6 |
| `spi_slave.774.UOD.1` | drop the '!' before rw | 9:killed | a_read_never_resolved, a_write_always_resolved, read_identity_register, write_scratch_read_back +7 |
| `spi_slave.776.AIM.29` | The S_DEAD check at cs_rise looks at the next state instead of the current one | 9:killed | a_no_commit_unframed, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| `spi_slave.776.CND.1` | if ((spi_state != S_DEAD) && (bit_count == 3'd0) && (b) -> if (!(...)) | 9:killed | a_truncated_command_aborts, a_no_commit_unframed, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.776.CSK.1` | if ((spi_state != S_DEAD) && (bit_count == 3'd0) && (b) -> if (1'b0): never taken | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.776.CSK.2` | if ((spi_state != S_DEAD) && (bit_count == 3'd0) && (b) -> if (1'b1): always taken | 9:killed | a_no_commit_unframed, a_truncated_command_aborts, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.776.CTD.1` | drop the term '(spi_state != S_DEAD)' | 9:killed | a_no_commit_unframed, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| `spi_slave.776.CTD.2` | drop the term '(bit_count == 3'd0)' | 9:killed | a_no_commit_unframed, random_walk |
| `spi_slave.776.CTN.1` | negate the term '(spi_state != S_DEAD)' | 9:killed | a_no_commit_unframed, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.776.ENM.1` | S_DEAD -> S_IDLE | 9:killed | a_no_commit_unframed, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| `spi_slave.776.LCR.1` | && -> \|\| | 9:killed | a_no_commit_unframed, a_truncated_command_aborts, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.776.ROR.1` | != -> == | 9:killed | a_no_commit_unframed, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.777.CST.1` | 3'd0 -> 3'd1 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.777.CTD.1` | drop the term '(byte_count >= 4'd3)' | 9:killed | a_truncated_command_aborts, a_no_commit_unframed, random_walk, broken_frames_through_model |
| `spi_slave.777.CTN.1` | negate the term '(bit_count == 3'd0)' | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.777.LCR.1` | && -> \|\| | 9:killed | a_truncated_command_aborts, a_no_commit_unframed, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.777.ROR.1` | == -> != | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.778.CST.1` | 4'd3 -> 4'd2 | 9:killed | a_no_commit_unframed, broken_frames_through_model |
| `spi_slave.778.CST.2` | 4'd3 -> 4'd4 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.778.CTD.1` | drop the term '(crc == 8'h00)' | 9:killed | bad_crc_write_rejected, scratch_through_model +5 |
| `spi_slave.778.CTN.1` | negate the term '(byte_count >= 4'd3)' | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.778.LCR.1` | && -> \|\| | 9:killed | a_truncated_command_aborts, a_no_commit_unframed, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.778.ROR.1` | >= -> <= | 9:killed | a_truncated_command_aborts, a_no_commit_unframed, threshold_writes_through_model, bank_writeback_while_running +5 |
| `spi_slave.778.ROR.2` | >= -> > | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.779.AIM.16` | CRC check ignores the top bit of the CRC register | 9:survived |  |
| `spi_slave.779.CST.1` | 8'h00 -> 8'h1 | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.779.CTN.1` | negate the term '(crc == 8'h00)' | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.779.ROR.1` | == -> != | 9:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.781.CST.1` | 1'b1 -> 1'b0 | 9:killed | a_write_always_resolved, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.781.SDL.1` | delete 'integrity_ok <= 1'b1;' | 9:killed | a_write_always_resolved, write_scratch_read_back, bad_crc_write_rejected +6 |
| `spi_slave.784.AIM.30` | A write poisoned by an SCK timeout (S_DEAD) no longer produces txn_abort | 9:killed | a_write_always_resolved, a_truncated_command_aborts, random_walk, broken_frames_through_model +1 |
| `spi_slave.784.AIM.39` | txn_abort is only raised for a write that reached three bytes; a byte-aligned write that is too short ends silently | 9:killed | a_write_always_resolved, a_truncated_command_aborts, random_walk, broken_frames_through_model |
| `spi_slave.786.CST.1` | 1'b1 -> 1'b0 | 9:killed | a_write_always_resolved, a_truncated_command_aborts, bad_crc_write_rejected, scratch_through_model +6 |
| `spi_slave.786.SDL.1` | delete 'txn_abort <= 1'b1;' | 9:killed | a_write_always_resolved, a_truncated_command_aborts, bad_crc_write_rejected, scratch_through_model +6 |
