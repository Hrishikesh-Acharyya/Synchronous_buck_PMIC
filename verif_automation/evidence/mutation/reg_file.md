# Mutation record: reg_file

`rtl-systemverilog/telemetry/reg_file.sv`. Written by `tools/mutation/record.py` from `reg_file.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 1174 | 854 | 229 | 11 | 0 | 80 | 0 | 0 | 93.2% |
| AI-written | 531 | 513 | 0 | 0 | 0 | 18 | 0 | 0 | 96.6% |
| all | 1705 | 1367 | 229 | 11 | 0 | 98 | 0 | 0 | 94.3% |

Survivors: 98 - 92 decided equivalent, 5 accepted, 1 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 99.9%.

## Survivors (98)

### `reg_file.260.AIM.316` - The fault record is not cleared when 0x20 is the first byte of its read transaction, so a one-byte read of 0x20 alone no longer clears it

- before: `fault_reg_read_done = rd_byte_done && (addr == ADDR_FTIME_2);`
- after: `fault_reg_read_done = rd_byte_done && (addr == ADDR_FTIME_2) && !rd_first;`
- AI judgement (step 36): **plausible**, high confidence - Line 260: rd_first can coincide with rd_byte_done on a one-byte read of 0x20, and the mutant would then not pulse fault_reg_read_done, which is a port output.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20
- designer's decision (step 163): **equivalent** - rd_first is decoded in spi_slave state S_TURN and rd_byte_done in S_READ, so the two never pulse on the same clock and the added '&& !rd_first' never changes fault_reg_read_done. A one-byte read of 0x20 still clears the record; four directed tests including a new one at two SCK speeds confirm the clear.

### `reg_file.322.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n)             wd_mark <= '0;`
- after: `if(1'b0)             wd_mark <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - wd_mark is read only in wd_expired (342), which is gated by !spi_enable. spi_enable resets to 1 (906) and wd_mark loads timestamp_ms at every edge while spi_enable is 1 (323). It cannot become 0 except at an edge that also loads wd_mark, so the reset value is always overwritten before use.
- designer's decision (step 39): **equivalent** - wd_mark is read only while spi_enable is low, which is entered only on an integrity_OK edge that reloads wd_mark, so its reset value and the refresh while enabled are never observed

### `reg_file.322.CST.1` - '0 -> '1

- before: `if(!rst_n)             wd_mark <= '0;`
- after: `if(!rst_n)             wd_mark <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - The reset value of wd_mark is dead: it is overwritten from timestamp_ms (323) while spi_enable=1, and spi_enable=0 is reached only on an integrity_OK edge that refreshes wd_mark, before wd_expired (342) can be true.
- designer's decision (step 39): **equivalent** - wd_mark is read only while spi_enable is low, which is entered only on an integrity_OK edge that reloads wd_mark, so its reset value and the refresh while enabled are never observed

### `reg_file.322.SDL.1` - delete 'wd_mark <= '0;'

- before: `if(!rst_n)             wd_mark <= '0;`
- after: `if(!rst_n)             ;`
- AI judgement (step 36): **equivalent**, high confidence - Same argument as the CSK mutant: wd_mark only matters when spi_enable=0 (342). spi_enable resets to 1 and only falls via line 984 on an integrity_OK edge, where wd_mark is loaded (323 or 324), so the reset value is never used.
- designer's decision (step 39): **equivalent** - wd_mark is read only while spi_enable is low, which is entered only on an integrity_OK edge that reloads wd_mark, so its reset value and the refresh while enabled are never observed

### `reg_file.323.AIM.274` - The watchdog mark is not refreshed while spi_enable is high if wd_restored is still set, so it goes stale after a watchdog release

- before: `else if (spi_enable)   wd_mark <= timestamp_ms;`
- after: `else if (spi_enable && !wd_restored) wd_mark <= timestamp_ms;`
- AI judgement (step 36): **equivalent**, high confidence - wd_mark matters only while spi_enable=0, which is entered only at line 984 on an integrity_OK edge. At that edge wd_mark is loaded either by 323 or, in the mutant, by 324, so a stale mark while wd_restored is set is never used.
- designer's decision (step 39): **equivalent** - wd_mark is read only while spi_enable is low, which is entered only on an integrity_OK edge that reloads wd_mark, so its reset value and the refresh while enabled are never observed

### `reg_file.323.CSK.1` - if (spi_enable) -> if (1'b0): never taken

- before: `else if (spi_enable)   wd_mark <= timestamp_ms;`
- after: `else if (1'b0)   wd_mark <= timestamp_ms;`
- AI judgement (step 36): **equivalent**, high confidence - Refreshing wd_mark while spi_enable=1 is redundant. wd_mark is observed only when spi_enable=0, and spi_enable falls only at line 984 on an integrity_OK edge, where line 324 loads wd_mark at the same edge.
- designer's decision (step 39): **equivalent** - wd_mark is read only while spi_enable is low, which is entered only on an integrity_OK edge that reloads wd_mark, so its reset value and the refresh while enabled are never observed

### `reg_file.397.CST.2` - 8'd1 -> 8'd2

- before: `if(input_trip_run<8'd1)                 clamp_trip_run = TRIP_W'(1);`
- after: `if(input_trip_run<8'd2)                 clamp_trip_run = TRIP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 397: <2 matches only 0 and 1, and both give 1, the same as before, since input 1 falls through to the value 1.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.397.ROR.1` - < -> <=

- before: `if(input_trip_run<8'd1)                 clamp_trip_run = TRIP_W'(1);`
- after: `if(input_trip_run<=8'd1)                 clamp_trip_run = TRIP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 397: input 1 gives 1 either way, because the else branch passes input[5:0]=1 through. Every other input is unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.398.ROR.2` - > -> >=

- before: `else if (input_trip_run>8'(WINDOW_RUN)) clamp_trip_run = TRIP_W'(WINDOW_RUN);`
- after: `else if (input_trip_run>=8'(WINDOW_RUN)) clamp_trip_run = TRIP_W'(WINDOW_RUN);`
- AI judgement (step 36): **equivalent**, high confidence - Line 398: input 16 gives 16 either way (WINDOW_RUN=16, which fits in TRIP_W=6 bits). Other inputs are unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.412.CST.2` - 8'd1 -> 8'd2

- before: `if      (input_trip_ss<8'd1)           clamp_trip_ss = TRIP_W'(1);`
- after: `if      (input_trip_ss<8'd2)           clamp_trip_ss = TRIP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 412: <2 matches 0 and 1, and both clamp to 1, the same as the original result.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.412.ROR.1` - < -> <=

- before: `if      (input_trip_ss<8'd1)           clamp_trip_ss = TRIP_W'(1);`
- after: `if      (input_trip_ss<=8'd1)           clamp_trip_ss = TRIP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 412: input 1 gives 1 either way, because the else branch passes it through unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.413.ROR.2` - > -> >=

- before: `else if (input_trip_ss>8'(WINDOW_SS)) clamp_trip_ss = TRIP_W'(WINDOW_SS);`
- after: `else if (input_trip_ss>=8'(WINDOW_SS)) clamp_trip_ss = TRIP_W'(WINDOW_SS);`
- AI judgement (step 36): **equivalent**, high confidence - Line 413: input 32 gives 32 either way (WINDOW_SS=32, TRIP_W=6). Other inputs are unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.429.CST.2` - 8'd1 -> 8'd2

- before: `if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(1);`
- after: `if      (input_max_strikes < 8'd2)                    clamp_max_strikes = STRIKE_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 429: <2 matches 0 and 1, and both give 1, the same as the original.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.429.ROR.1` - < -> <=

- before: `if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(1);`
- after: `if      (input_max_strikes <= 8'd1)                    clamp_max_strikes = STRIKE_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 429: input 1 gives 1 either way, because the else branch passes input[1:0]=1 through.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.430.ROR.2` - > -> >=

- before: `else if (input_max_strikes > 8'(MAX_STRIKES_DEFAULT)) clamp_max_strikes = STRIKE_W'(MAX_STRIKES_DEFAULT);`
- after: `else if (input_max_strikes >= 8'(MAX_STRIKES_DEFAULT)) clamp_max_strikes = STRIKE_W'(MAX_STRIKES_DEFAULT);`
- AI judgement (step 36): **equivalent**, high confidence - Line 430: input 3 gives 3 either way (MAX_STRIKES_DEFAULT=3), so the only changed input produces the same result.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.457.ROR.2` - > -> >=

- before: `if     (input_max_on > 8'(MAX_ON_COUNTS_DEFAULT)) clamp_max_on = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);`
- after: `if     (input_max_on >= 8'(MAX_ON_COUNTS_DEFAULT)) clamp_max_on = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);`
- AI judgement (step 36): **equivalent**, high confidence - Line 457: input equal to MAX_ON_COUNTS_DEFAULT gives the default either way. The else-if at 458 cannot change the result for that input.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.458.ROR.1` - < -> <=

- before: `else if(input_max_on< 8'(MIN_ON_COUNTS))          clamp_max_on = ON_TIME_W'(MIN_ON_COUNTS);`
- after: `else if(input_max_on<= 8'(MIN_ON_COUNTS))          clamp_max_on = ON_TIME_W'(MIN_ON_COUNTS);`
- AI judgement (step 36): **equivalent**, high confidence - Line 458: input equal to MIN_ON_COUNTS gives MIN_ON_COUNTS either way, because the else branch passes it through. The first branch at 457 is evaluated first and is unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.472.CST.2` - 8'd1 -> 8'd2

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step < 8'd2)                       clamp_cyc_step = CYC_STEP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 472: <2 matches 0 and 1, and both give 1, the same as the original.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.472.ROR.1` - < -> <=

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step <= 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 472: input 1 gives 1 either way, because the else branch passes input[6:0]=1 through.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.473.ROR.2` - > -> >=

- before: `else if (input_cyc_step > 8'(CYCLES_PER_STEP_MAX))    clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_MAX);`
- after: `else if (input_cyc_step >= 8'(CYCLES_PER_STEP_MAX))    clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_MAX);`
- AI judgement (step 36): **equivalent**, high confidence - Line 473: input 64 gives 64 either way (CYCLES_PER_STEP_MAX=64, which fits in CYC_STEP_W=7). Other inputs are unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.489.ROR.1` - < -> <=

- before: `if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- after: `if      (input_hiccup <= 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- AI judgement (step 36): **equivalent**, high confidence - The only new case is input_hiccup == MIN, where line 489 yields MIN, identical to the passthrough at 491 (MIN fits in HICCUP_BASE_W).
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.490.ROR.2` - > -> >=

- before: `else if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);`
- after: `else if (input_hiccup >= 24'(HICCUP_BASE_MAX_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);`
- AI judgement (step 36): **equivalent**, high confidence - Only the case input_hiccup == MAX changes, and line 490 then yields MAX, which equals the passthrough value at 491.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.505.ROR.1` - < -> <=

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (raw <= 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- AI judgement (step 36): **equivalent**, high confidence - The only new case is raw == MIN, where line 505 gives MIN, identical to the passthrough at 507.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.506.CST.4` - 1 -> 2

- before: `else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- after: `else if (raw > 24'((2**CLEAN_RUN_W)-2))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **equivalent**, high confidence - Condition raw > 2^W-2 adds only raw == 2^W-1, which maps to 2^W-1 either way (line 506 vs 507); other values are unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.506.ROR.2` - > -> >=

- before: `else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- after: `else if (raw >= 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **equivalent**, high confidence - Only raw == 2^W-1 changes, and line 506 then outputs 2^W-1, the same as the passthrough at 507.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.525.CST.1` - 8'h00 -> 8'h1

- before: `rdata = 8'h00;`
- after: `rdata = 8'h1;`
- AI judgement (step 36): **equivalent**, high confidence - Line 525 value is overwritten by every case item and by default (590, which assigns 8'h00), so 8'h1 is never observable.
- designer's decision (step 44): **equivalent** - every case item and the default assign rdata, so the initial and default 8'h00 assignments are never the final value

### `reg_file.525.SDL.1` - delete 'rdata = 8'h00;'

- before: `rdata = 8'h00;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - The case at 527 has a default (line 590) that assigns rdata, so every path overwrites the line 525 default and no latch arises; the deleted initialiser is never the final value.
- designer's decision (step 44): **equivalent** - every case item and the default assign rdata, so the initial and default 8'h00 assignments are never the final value

### `reg_file.560.AIM.417` - The fault-record timestamp low byte gets the live-timestamp first-byte bypass copied from TIME_0, so a read starting at 0x1E returns the live millisecond counter

- before: `ADDR_FTIME_0      :  rdata   = fault_time[7:0];`
- after: `ADDR_FTIME_0      :  rdata   = rd_first ? timestamp_ms[7:0] : fault_time[7:0];`
- AI judgement (step 187): **plausible**, high confidence - rdata is a port. At line 560, when rd_first is high with addr 0x1E, the mutant returns the live timestamp_ms[7:0] instead of the frozen fault_time[7:0]. The two differ whenever the counter has moved on since the fault, and rd_first can start a read at any address (lines 282-286).
- designer's decision (step 188): **gap** - Real behavioural difference judged plausible, high confidence: a read starting at the fault-record timestamp low byte would return the live millisecond counter instead of the frozen episode time. A test and checker are still to be written.

### `reg_file.570.AIM.269` - WRITE_KEY readback also reports set when only the host disable is armed

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed || disable_armed};`
- AI judgement (step 36): **plausible**, high confidence - WRITE_KEY readback at line 570 would be 1 when only disable_armed is set, which is reachable via line 951.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20
- designer's decision (step 164): **equivalent** - The DISABLE_KEY (0x40) and WRITE_KEY (0x4F) readbacks differ only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, spi_slave has already stepped the address to 0x41 on that strobe, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 or 0x4F while disable_armed is high in the integrated design. Only a reg_file-level bench driving its host port could see the difference.

### `reg_file.571.AIM.413` - The DISABLE_KEY readback echoes the magic key byte when armed instead of reporting the armed flag in bit 0

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = disable_armed ? DISABLE_KEY_ID : 8'h00;`
- AI judgement (step 183): **plausible**, high confidence - When disable_armed is set (line 951 arms it on a write of 8'hD1), a read of ADDR_DISABLE_KEY returns 8'hD1 instead of 8'h01 (line 571). That changes the read data seen at the port, so the mutant is observable.
- designer's decision (step 184): **equivalent** - The DISABLE_KEY (0x40) readback differs only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, by which time spi_slave has already stepped the address to 0x41, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 while disable_armed is high in the integrated design; with disable_armed low the readback is 0x00 either way. Same reasoning as the earlier reg_file.571 decisions.

### `reg_file.571.AIM.506` - The DISABLE_KEY readback puts the armed flag in bit 6, its STATUS position, instead of in bit 0 as WRITE_KEY does

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = {1'b0, disable_armed, 6'b0};`
- AI judgement (step 239): **plausible**, high confidence - Line 571 drives rdata for a read of ADDR_DISABLE_KEY. After a valid key write sets disable_armed (line 951), the read returns 0x01 originally and 0x40 in the mutant, so the read data differs at the port.
- designer's decision (step 240): **equivalent** - The DISABLE_KEY (0x40) readback differs from the original only while disable_armed is set, and disable_armed is never high while the address is 0x40 in the integrated design (it rises a clock after the 0x40 write strobe, when spi_slave has already stepped the address to 0x41; the key is spent by the CONTROL write at 0x41 or cleared at the end of the frame). With disable_armed low both read 0x00. Same reasoning as the other reg_file.571 decisions.

### `reg_file.571.CCS.1` - swap '7'b0' and 'disable_armed'

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = {disable_armed, 7'b0};`
- AI judgement (step 36): **plausible**, high confidence - The flag moves to bit 7, so the armed readback is 0x80 instead of 0x01.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20
- designer's decision (step 164): **equivalent** - The DISABLE_KEY (0x40) and WRITE_KEY (0x4F) readbacks differ only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, spi_slave has already stepped the address to 0x41 on that strobe, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 or 0x4F while disable_armed is high in the integrated design. Only a reg_file-level bench driving its host port could see the difference.

### `reg_file.571.CID.1` - delete the case item 'ADDR_DISABLE_KEY': it takes the default branch

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: ``
- AI judgement (step 36): **plausible**, high confidence - 0x40 would fall to default 0 (line 590) even when disable_armed=1.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20
- designer's decision (step 164): **equivalent** - The DISABLE_KEY (0x40) and WRITE_KEY (0x4F) readbacks differ only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, spi_slave has already stepped the address to 0x41 on that strobe, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 or 0x4F while disable_armed is high in the integrated design. Only a reg_file-level bench driving its host port could see the difference.

### `reg_file.571.SDL.1` - delete 'rdata = {7'b0, disable_armed};'

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  ;`
- AI judgement (step 36): **plausible**, high confidence - rdata remains 0x00, so a read of 0x40 with disable_armed=1 returns 0 instead of 1.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20
- designer's decision (step 164): **equivalent** - The DISABLE_KEY (0x40) and WRITE_KEY (0x4F) readbacks differ only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, spi_slave has already stepped the address to 0x41 on that strobe, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 or 0x4F while disable_armed is high in the integrated design. Only a reg_file-level bench driving its host port could see the difference.

### `reg_file.571.STK.1` - rdata stuck at all-zeros (was '{7'b0, disable_armed}')

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = '0;`
- AI judgement (step 36): **plausible**, high confidence - 0x40 always reads 0 though disable_armed can be 1 (line 951).
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20
- designer's decision (step 164): **equivalent** - The DISABLE_KEY (0x40) and WRITE_KEY (0x4F) readbacks differ only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, spi_slave has already stepped the address to 0x41 on that strobe, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 or 0x4F while disable_armed is high in the integrated design. Only a reg_file-level bench driving its host port could see the difference.

### `reg_file.590.SDL.1` - delete 'rdata = 8'h00;'

- before: `default: rdata = 8'h00;`
- after: `default: ;`
- AI judgement (step 36): **equivalent**, high confidence - rdata is already assigned 8'h00 at line 525 before the case, so an empty default (line 590) leaves the same value and creates no latch.
- designer's decision (step 44): **equivalent** - every case item and the default assign rdata, so the initial and default 8'h00 assignments are never the final value

### `reg_file.622.CST.1` - '0 -> '1

- before: `temp_trip_run <= '0;`
- after: `temp_trip_run <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - Reset value of temp_trip_run is irrelevant: it is consumed only when temp_dirty[0] is set, and that bit is only set by a write that overwrites temp_trip_run (lines 648-649).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.622.SDL.1` - delete 'temp_trip_run <= '0;'

- before: `temp_trip_run <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_trip_run is read only under temp_dirty[0] (line 868), which is set only together with a write to it (lines 648-649) and is reset to 0 by line 621, so the reset value is never read.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.622.SIB.1` - assigns to temp_trip_ss instead of temp_trip_run

- before: `temp_trip_run <= '0;`
- after: `temp_trip_ss <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - Only changes which temp is reset to 0 (temp_trip_ss twice, temp_trip_run unreset); temp_trip_run is read only after a write sets dirty[0] (lines 648, 868), so its reset value is unobservable.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.623.CST.1` - '0 -> '1

- before: `temp_trip_ss  <= '0;`
- after: `temp_trip_ss  <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - Reset value of temp_trip_ss is never read; it is used only when temp_dirty[1] is set by a write that overwrites it (lines 655-656, 869).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.623.SDL.1` - delete 'temp_trip_ss <= '0;'

- before: `temp_trip_ss  <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_trip_ss is read only under temp_dirty[1] (line 869), set only by a write that overwrites it (lines 655-656), so its reset value is never observed.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.623.SIB.1` - assigns to temp_trip_run instead of temp_trip_ss

- before: `temp_trip_ss  <= '0;`
- after: `temp_trip_run  <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_trip_ss is left unreset and temp_trip_run is reset twice; temp_trip_ss is read only after being written with dirty[1] (lines 655, 869), so no port-visible change.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.624.CST.1` - '0 -> '1

- before: `temp_max_strk <= '0;`
- after: `temp_max_strk <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - temp_max_strk reset value is overwritten before any read, since dirty[2] is set only by a write to it (lines 662-663, 870).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.624.SDL.1` - delete 'temp_max_strk <= '0;'

- before: `temp_max_strk <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_max_strk is read only under temp_dirty[2] (line 870), set only together with a write to it (lines 662-663), so the reset value is dead.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.624.SIB.1` - assigns to temp_max_on instead of temp_max_strk

- before: `temp_max_strk <= '0;`
- after: `temp_max_on <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - Resets temp_max_on twice and leaves temp_max_strk unreset; temp_max_strk is only read after a write sets dirty[2] (lines 662, 870).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.625.CST.1` - '0 -> '1

- before: `temp_max_on   <= '0;`
- after: `temp_max_on   <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - temp_max_on reset value is never read; dirty[3] is set only with a write to it (lines 669-670, 871).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.625.SDL.1` - delete 'temp_max_on <= '0;'

- before: `temp_max_on   <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_max_on is read only under temp_dirty[3] (line 871), set only by a write that overwrites it (lines 669-670).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.625.SIB.1` - assigns to temp_max_strk instead of temp_max_on

- before: `temp_max_on   <= '0;`
- after: `temp_max_strk   <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_max_on is left unreset and temp_max_strk reset twice; temp_max_on is only read after a write sets dirty[3] (lines 669, 871).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.626.CST.1` - '0 -> '1

- before: `temp_hiccup_0 <= '0;`
- after: `temp_hiccup_0 <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - Reset value of temp_hiccup_0 is only visible via temp_hiccup_full in off_change/commit; a full write overwrites it and a partial write is rejected by line 804, so no port effect.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.626.SDL.1` - delete 'temp_hiccup_0 <= '0;'

- before: `temp_hiccup_0 <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_0 reaches the commit only if hiccup_all (all of dirty[6:4], so it was written, lines 676-677); a partial write makes threshold_reject true at line 804 regardless of the stale value.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.626.SIB.1` - assigns to temp_clean_0 instead of temp_hiccup_0

- before: `temp_hiccup_0 <= '0;`
- after: `temp_clean_0 <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_0 is reset twice and temp_hiccup_0 left unreset; unreset temp_hiccup_0 is only observable in a partial hiccup write, which line 804 rejects whatever the value.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.626.SIB.2` - assigns to temp_hiccup_1 instead of temp_hiccup_0

- before: `temp_hiccup_0 <= '0;`
- after: `temp_hiccup_1 <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_1 reset twice, temp_hiccup_0 unreset; temp_hiccup_0 only matters when hiccup_all (so it was written) or in a partial write already rejected at line 804.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.627.CST.1` - '0 -> '1

- before: `temp_hiccup_1 <= '0;`
- after: `temp_hiccup_1 <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - Reset value of temp_hiccup_1 is overwritten by any write before it can matter: it only affects commit/off_change when hiccup_any, and a commit needs hiccup_all (line 804), i.e. byte 1 freshly written. Never reaches a port.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.627.SDL.1` - delete 'temp_hiccup_1 <= '0;'

- before: `temp_hiccup_1 <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_1 only matters when hiccup_all (written, lines 683-684); partial writes are rejected by line 804 whatever the stale byte.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.627.SIB.1` - assigns to temp_hiccup_0 instead of temp_hiccup_1

- before: `temp_hiccup_1 <= '0;`
- after: `temp_hiccup_0 <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - Line 627 only resets a staged data byte; temp_hiccup_1 is consumed only after a write that sets dirty[5] (lines 681-686), and any partial hiccup write is rejected at 804, so its reset value (or lack of one) is never observable. Writing temp_hiccup_0 twice at reset is harmless.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.627.SIB.2` - assigns to temp_hiccup_2 instead of temp_hiccup_1

- before: `temp_hiccup_1 <= '0;`
- after: `temp_hiccup_2 <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_2 is reset to 0 anyway on line 628, and temp_hiccup_1's reset value is never observable because it is read only after being written with dirty[5] set (partial writes rejected at 804).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.628.CST.1` - '0 -> '1

- before: `temp_hiccup_2 <= '0;`
- after: `temp_hiccup_2 <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - Reset value of temp_hiccup_2 is irrelevant: it only matters when hiccup_any, and commit needs all three bytes written in the transaction (804), so byte 2 is always freshly written before use.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.628.SDL.1` - delete 'temp_hiccup_2 <= '0;'

- before: `temp_hiccup_2 <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - Removing temp_hiccup_2's reset only changes a staged byte whose value is irrelevant unless dirty[6] is set by a write (lines 688-693); partial hiccup writes are rejected (804), so the unreset value never influences hiccup_base.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.628.SIB.1` - assigns to temp_hiccup_0 instead of temp_hiccup_2

- before: `temp_hiccup_2 <= '0;`
- after: `temp_hiccup_0 <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_0 is already reset on line 626; temp_hiccup_2's reset value is unobservable as it is used only after being written with dirty[6] set (hiccup_all required at 804).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.628.SIB.2` - assigns to temp_hiccup_1 instead of temp_hiccup_2

- before: `temp_hiccup_2 <= '0;`
- after: `temp_hiccup_1 <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_1 is already reset on 627; temp_hiccup_2's reset value is unobservable (consumed only after a write that sets dirty[6], partial writes rejected at 804).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.629.CST.1` - '0 -> '1

- before: `temp_cyc_step <= '0;`
- after: `temp_cyc_step <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - temp_cyc_step reset value is only used when dirty[7] is set, which requires a prior write overwriting it (lines 695-700); not observable.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.629.SDL.1` - delete 'temp_cyc_step <= '0;'

- before: `temp_cyc_step <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_cyc_step is read only under temp_dirty[7] (lines 780, 872), which is set in the same cycle it is written (697-698) and cleared at reset, so its reset value is never observed.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.630.CST.1` - '0 -> '1

- before: `temp_clean_0  <= '0;`
- after: `temp_clean_0  <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - Reset value of temp_clean_0 is irrelevant: any accepted commit needs clean_all so byte 0 is overwritten first; partial writes are rejected at 805.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.630.SDL.1` - delete 'temp_clean_0 <= '0;'

- before: `temp_clean_0  <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_0 unreset: used only when clean_any, and a commit requires clean_all (805) so byte 0 must be freshly written; partial writes are rejected, so the reset value never reaches clean_run_target.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.630.SIB.1` - assigns to temp_clean_1 instead of temp_clean_0

- before: `temp_clean_0  <= '0;`
- after: `temp_clean_1  <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_1 is reset to 0 anyway on 631; temp_clean_0's reset value is unobservable (clean_all needed to commit, 805).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.630.SIB.2` - assigns to temp_hiccup_0 instead of temp_clean_0

- before: `temp_clean_0  <= '0;`
- after: `temp_hiccup_0  <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_0 is already reset on 626; temp_clean_0 reset value is unobservable since a clean commit requires all three bytes written (805).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.631.CST.1` - '0 -> '1

- before: `temp_clean_1  <= '0;`
- after: `temp_clean_1  <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_1 reset value is overwritten by any write that sets dirty[9]; a commit needs clean_all (805), so the reset value is never used.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.631.SDL.1` - delete 'temp_clean_1 <= '0;'

- before: `temp_clean_1  <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_1 reset value is never observable: used only when clean_any, and commit requires clean_all (805), so byte 1 is freshly written.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.631.SIB.1` - assigns to temp_clean_0 instead of temp_clean_1

- before: `temp_clean_1  <= '0;`
- after: `temp_clean_0  <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_0 is already reset on 630; temp_clean_1's reset value is unobservable (clean_all required, 805).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.631.SIB.2` - assigns to temp_hiccup_1 instead of temp_clean_1

- before: `temp_clean_1  <= '0;`
- after: `temp_hiccup_1  <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_1 is reset on 627 already; temp_clean_1's reset value is unobservable (clean_all required to commit, 805).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.632.CST.1` - '0 -> '1

- before: `temp_clean_2  <= '0;`
- after: `temp_clean_2  <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_2 reset value only matters under a partial clean write, which is rejected (805) with no data effect; a full write overwrites it.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.632.SDL.1` - delete 'temp_clean_2 <= '0;'

- before: `temp_clean_2  <= '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_2 reset value is never observable: commit/compare uses it only with clean_any, and acceptance requires clean_all (805).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.632.SIB.1` - assigns to temp_clean_1 instead of temp_clean_2

- before: `temp_clean_2  <= '0;`
- after: `temp_clean_1  <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_clean_1 is already reset on 631; temp_clean_2's reset value is unobservable (clean_all required, 805).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.632.SIB.2` - assigns to temp_hiccup_2 instead of temp_clean_2

- before: `temp_clean_2  <= '0;`
- after: `temp_hiccup_2  <= '0;`
- AI judgement (step 36): **equivalent**, high confidence - temp_hiccup_2 is already reset on 628; temp_clean_2's reset value is unobservable (clean_all required, 805).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.636.AIM.226` - The end-of-transaction dirty-bit clear loses to a write strobe on the same clock, so the staging path wins over the clear

- before: `else if (txn_abort || integrity_OK) begin`
- after: `else if ((txn_abort || integrity_OK) && !wr_en) begin`
- AI judgement (step 36): **plausible**, medium confidence - If wr_en coincides with txn_abort/integrity_OK, the dirty clear at 638 is skipped and the write at 642 proceeds, so stale dirty bits survive into the next transaction.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock
- designer's decision (step 166): **accepted** - Each needs a write strobe (wr_en) on the same clock as integrity_OK or txn_abort. spi_slave ends a frame at least one filtered SCK half-period after its last strobe, so the only coincidence is an SCK edge landing on the SCK-timeout clock (stall of 70-80 clocks). There spi_slave's own a_dead_entered_at_boundary already disagrees with the RTL, so a test would fail on the unmodified design. Left for the designer to settle the spi_slave boundary behaviour or for a reg_file-level bench; the existing assertions (a_dirty_is_what_was_written, a_no_state_survives_transaction) would catch all five if the clock were driven.

### `reg_file.743.AIM.503` - hiccup_any leaves out the middle byte (HICCUP_1), so a transaction that writes only HICCUP_1 is not seen as touching hiccup_base

- before: `always_comb hiccup_any = |temp_dirty[6:4];`
- after: `always_comb hiccup_any = temp_dirty[6] | temp_dirty[4];`
- AI judgement (step 233): **plausible**, high confidence - A transaction dirtying only temp_dirty[5] is rejected by line 804 (any && !all) and sets write_rejected; with the mutant hiccup_any is 0, so it is accepted silently and write_rejected is cleared (lines 858-866). This is visible in STATUS bit 7.
- designer's decision (step 234): **gap** - Real behavioural differences judged plausible, high confidence: a keyed transaction writing only the middle byte of hiccup_base or clean_run_target would not be seen as touching it. A directed test writing each middle byte alone, and a checker, are still to be written.
- designer's decision (step 259): **equivalent** - hiccup_any = |temp_dirty[6:4] and clean_any = |temp_dirty[10:8]; the mutants drop the middle-byte bit (HICCUP_1, CLEAN_RUN_1). A keyed transaction can never write only that middle byte: spi_slave writes consecutive addresses with a 7-bit wrap and the write key (0x4F) is valid only inside its own transaction, so reaching 0x55 (or 0x59) always writes 0x54 or 0x56 (0x58 or 0x5A) as well, and the other bit keeps hiccup_any (clean_any) true. A lone middle byte without the key is refused whatever hiccup_any says. Opus also found no way to reach it; the existing keyless_refusal_raises_flag test already writes each lone middle byte.

### `reg_file.745.AIM.504` - clean_any leaves out the middle byte (CLEAN_RUN_1), so a transaction that writes only CLEAN_RUN_1 is not seen as touching clean_run_target

- before: `always_comb clean_any  = |temp_dirty[10:8];`
- after: `always_comb clean_any  = temp_dirty[10] | temp_dirty[8];`
- AI judgement (step 233): **plausible**, high confidence - A transaction dirtying only temp_dirty[9] is rejected by line 805 and sets write_rejected; with the mutant clean_any is 0, so the partial write is accepted and write_rejected is cleared instead. This is visible in STATUS bit 7.
- designer's decision (step 234): **gap** - Real behavioural differences judged plausible, high confidence: a keyed transaction writing only the middle byte of hiccup_base or clean_run_target would not be seen as touching it. A directed test writing each middle byte alone, and a checker, are still to be written.
- designer's decision (step 259): **equivalent** - hiccup_any = |temp_dirty[6:4] and clean_any = |temp_dirty[10:8]; the mutants drop the middle-byte bit (HICCUP_1, CLEAN_RUN_1). A keyed transaction can never write only that middle byte: spi_slave writes consecutive addresses with a 7-bit wrap and the write key (0x4F) is valid only inside its own transaction, so reaching 0x55 (or 0x59) always writes 0x54 or 0x56 (0x58 or 0x5A) as well, and the other bit keeps hiccup_any (clean_any) true. A lone middle byte without the key is refused whatever hiccup_any says. Opus also found no way to reach it; the existing keyless_refusal_raises_flag test already writes each lone middle byte.

### `reg_file.781.SIB.2` - hiccup_any -> hiccup_all

- before: `|| (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)))`
- after: `|| (hiccup_all    && (temp_hiccup_full != 24'(hiccup_base)))`
- AI judgement (step 36): **equivalent**, high confidence - off_change is used only at line 803. When hiccup_all is true it equals hiccup_any. When hiccup_any && !hiccup_all, line 804 already forces threshold_reject to 1, so off_change cannot matter.
- designer's decision (step 47): **equivalent** - a write that stages only part of hiccup_base or clean_run_target is rejected at 804/805, so where the term is read the any and all conditions are equal

### `reg_file.782.SIB.1` - clean_any -> clean_all

- before: `|| (clean_any     && (temp_clean_full  != 24'(clean_run_target)));`
- after: `|| (clean_all     && (temp_clean_full  != 24'(clean_run_target)));`
- AI judgement (step 36): **equivalent**, high confidence - off_change is used only at line 803. When clean_all is true it equals clean_any. When clean_any && !clean_all, line 805 already forces threshold_reject to 1, so the difference is masked.
- designer's decision (step 47): **equivalent** - a write that stages only part of hiccup_base or clean_run_target is rejected at 804/805, so where the term is read the any and all conditions are equal

### `reg_file.842.STK.2` - max_strikes stuck at all-ones (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)')

- before: `max_strikes      <= STRIKE_W'(MAX_STRIKES_DEFAULT);`
- after: `max_strikes      <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - STRIKE_W = clog2(MAX_STRIKES_DEFAULT+1) = clog2(4) = 2 (pkg line 171) and MAX_STRIKES_DEFAULT = 3 (line 168), so '1 is 2'b11 = 3, the same reset value.
- designer's decision (step 48): **equivalent** - STRIKE_W is 2 and MAX_STRIKES_DEFAULT is 3, so all-ones is the same reset value

### `reg_file.873.SIB.2` - hiccup_any -> hiccup_all

- before: `if (hiccup_any)    hiccup_base      <= clamp_hiccup     (temp_hiccup_full);`
- after: `if (hiccup_all)    hiccup_base      <= clamp_hiccup     (temp_hiccup_full);`
- AI judgement (step 36): **equivalent**, high confidence - This commit branch runs only when threshold_reject is 0. Line 804 rejects hiccup_any && !hiccup_all, so on this path hiccup_any implies hiccup_all and the two conditions are identical.
- designer's decision (step 47): **equivalent** - a write that stages only part of hiccup_base or clean_run_target is rejected at 804/805, so where the term is read the any and all conditions are equal

### `reg_file.874.SIB.1` - clean_any -> clean_all

- before: `if (clean_any)     clean_run_target <= clamp_clean_run  (temp_clean_full);`
- after: `if (clean_all)     clean_run_target <= clamp_clean_run  (temp_clean_full);`
- AI judgement (step 36): **equivalent**, high confidence - This commit branch runs only when threshold_reject is 0. Line 805 rejects clean_any && !clean_all, so on this path clean_any implies clean_all and the two conditions are identical.
- designer's decision (step 47): **equivalent** - a write that stages only part of hiccup_base or clean_run_target is rejected at 804/805, so where the term is read the any and all conditions are equal

### `reg_file.905.CST.1` - '0 -> '1

- before: `arm_timer      <=  '0;`
- after: `arm_timer      <=  '1;`
- AI judgement (step 36): **equivalent**, high confidence - The reset value of arm_timer is overwritten with 0 at line 935 on the first edge after reset release, when no key is armed. A key armed at that same edge sees 0 afterwards, so an all-ones reset value is never used.
- designer's decision (step 49): **equivalent** - arm_timer is cleared on the first clock after reset release because no key is armed then, so its reset value is never used

### `reg_file.905.SDL.1` - delete 'arm_timer <= '0;'

- before: `arm_timer      <=  '0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - arm_timer is cleared at line 935 on the first clock edge after reset release, because the armed flags are 0 (reset). A key armed at that same edge sees arm_timer = 0 afterwards, so the reset value is never observed.
- designer's decision (step 49): **equivalent** - arm_timer is cleared on the first clock after reset release because no key is armed then, so its reset value is never used

### `reg_file.908.CST.1` - 8'h00 -> 8'h1

- before: `scratch_temp    <= 8'h00;`
- after: `scratch_temp    <= 8'h1;`
- AI judgement (step 36): **equivalent**, high confidence - scratch_temp is consumed only after a SCRATCH write has loaded it (947-948, 985), so its reset value 0 versus 1 is never observed.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.908.SDL.1` - delete 'scratch_temp <= 8'h00;'

- before: `scratch_temp    <= 8'h00;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - scratch_temp is read only at line 985 when scratch_pending is set, and scratch_pending is set only together with a write to scratch_temp (947-948). Its reset value is never consumed.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.908.SIB.1` - assigns to scratch_r instead of scratch_temp

- before: `scratch_temp    <= 8'h00;`
- after: `scratch_r    <= 8'h00;`
- AI judgement (step 36): **equivalent**, high confidence - scratch_r is already reset to 0 at line 907, so the extra assignment is redundant. scratch_temp's reset value is never read, as argued for the SDL mutant (947-948, 985).
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.913.CST.1` - 1'b0 -> 1'b1

- before: `en_pending_val <= 1'b0;`
- after: `en_pending_val <= 1'b1;`
- AI judgement (step 36): **equivalent**, high confidence - en_pending_val is consumed only when en_pending is set (984, 1012), and en_pending is always set together with a fresh en_pending_val (958-959, 966-967). A reset value of 1 is never read.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.913.SDL.1` - delete 'en_pending_val <= 1'b0;'

- before: `en_pending_val <= 1'b0;`
- after: `;`
- AI judgement (step 36): **equivalent**, high confidence - en_pending_val is read only when en_pending is set (984, 1012). Both places that set en_pending (958-959, 966-967) assign en_pending_val in the same cycle, so its reset value is never observed.
- designer's decision (step 45): **equivalent** - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte

### `reg_file.948.AIM.285` - A SCRATCH write also drops an armed host disable, so the key is consumed by an unrelated write

- before: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort`
- after: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort / disable_armed   <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - A SCRATCH write would clear disable_armed, so a following CONTROL disable would be ignored at line 964.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 165): **equivalent** - Each needs a second write to SCRATCH (0x03), WRITE_KEY (0x4F) or DISABLE_KEY (0x40) while disable_armed is set, before any CONTROL write. spi_slave writes one byte per address, rising by one, so the write after the 0x40 key is always CONTROL at 0x41, and a CONTROL write spends the disable key (a_control_write_spends_disable_key). A frame that stops at 0x40 clears the key at its end. No frame can therefore reach the write the mutant changes in the integrated design.

### `reg_file.951.AIM.17` - A wrong key written to DISABLE_KEY no longer disarms an already armed disable

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : if (wdata == DISABLE_KEY_ID) disable_armed <= 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - A wrong key no longer clears an armed disable, so a later CONTROL disable is wrongly honoured.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 165): **equivalent** - Each needs a second write to SCRATCH (0x03), WRITE_KEY (0x4F) or DISABLE_KEY (0x40) while disable_armed is set, before any CONTROL write. spi_slave writes one byte per address, rising by one, so the write after the 0x40 key is always CONTROL at 0x41, and a CONTROL write spends the disable key (a_control_write_spends_disable_key). A frame that stops at 0x40 clears the key at its end. No frame can therefore reach the write the mutant changes in the integrated design.

### `reg_file.951.AIM.428` - Writing the correct disable key while a disable is already armed toggles the arming off, as if DISABLE_KEY were a toggle rather than a level arm

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID) && !disable_armed;`
- AI judgement (step 195): **plausible**, high confidence - Line 951 sets disable_armed from the key compare, and the mutant forces 0 when it is already armed. A second correct-key write to ADDR_DISABLE_KEY before txn end (arm cleared at 988-990) or the 920-929 timeout would disarm, so a later CONTROL write at 964 would not issue the disable. This shows at the ports through STATUS, CONTROL and DISABLE_KEY readback and spi_enable.
- designer's decision (step 196): **equivalent** - Writing DISABLE_KEY (0x40) again while disable_armed is already set cannot happen in the integrated design: spi_slave writes one byte per address, rising by one, so the byte after the key at 0x40 is CONTROL at 0x41, which spends the key (a_control_write_spends_disable_key), and a frame ending at 0x40 clears it at integrity_OK or txn_abort. A second write to 0x40 needs address wrap within one frame, which the 7-bit address cannot reach before the CRC byte. Same reasoning as reg_file.951.AIM.17.

### `reg_file.952.AIM.294` - The threshold unlock key cannot be armed while the host-disable key is already armed in the same transaction

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID) && !disable_armed;`
- AI judgement (step 36): **plausible**, high confidence - Unlock arming is blocked when disable_armed is set, which changes the combined key sequences.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 165): **equivalent** - Each needs a second write to SCRATCH (0x03), WRITE_KEY (0x4F) or DISABLE_KEY (0x40) while disable_armed is set, before any CONTROL write. spi_slave writes one byte per address, rising by one, so the write after the 0x40 key is always CONTROL at 0x41, and a CONTROL write spends the disable key (a_control_write_spends_disable_key). A frame that stops at 0x40 clears the key at its end. No frame can therefore reach the write the mutant changes in the integrated design.

### `reg_file.952.AIM.83` - Writing WRITE_KEY also drops an armed host disable

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : begin / unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID); / disable_armed <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A WRITE_KEY write would clear disable_armed, so a later CONTROL disable is ignored.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 165): **equivalent** - Each needs a second write to SCRATCH (0x03), WRITE_KEY (0x4F) or DISABLE_KEY (0x40) while disable_armed is set, before any CONTROL write. spi_slave writes one byte per address, rising by one, so the write after the 0x40 key is always CONTROL at 0x41, and a CONTROL write spends the disable key (a_control_write_spends_disable_key). A frame that stops at 0x40 clears the key at its end. No frame can therefore reach the write the mutant changes in the integrated design.

### `reg_file.990.AIM.303` - A DISABLE_KEY write on the same clock as the end-of-transaction clear wins over the clear, so the disable arming survives the transaction that should consume it

- before: `disable_armed  <= 1'b0;`
- after: `if (!(wr_en && addr == ADDR_DISABLE_KEY)) begin / disable_armed <= 1'b0; / end`
- AI judgement (step 36): **plausible**, medium confidence - If a DISABLE_KEY write lands on the clock of integrity_OK or txn_abort, the arm survives past the transaction. A later CONTROL disable then succeeds without a new key.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 166): **accepted** - Each needs a write strobe (wr_en) on the same clock as integrity_OK or txn_abort. spi_slave ends a frame at least one filtered SCK half-period after its last strobe, so the only coincidence is an SCK edge landing on the SCK-timeout clock (stall of 70-80 clocks). There spi_slave's own a_dead_entered_at_boundary already disagrees with the RTL, so a test would fail on the unmodified design. Left for the designer to settle the spi_slave boundary behaviour or for a reg_file-level bench; the existing assertions (a_dirty_is_what_was_written, a_no_state_survives_transaction) would catch all five if the clock were driven.

### `reg_file.991.AIM.292` - A WRITE_KEY write landing on the same clock as the end-of-transaction clear wins over the clear, so the unlock survives the transaction that should consume it

- before: `unlock_armed   <= 1'b0;`
- after: `if (!(wr_en && addr == ADDR_WRITE_KEY)) begin / unlock_armed   <= 1'b0; / end`
- AI judgement (step 36): **plausible**, medium confidence - A WRITE_KEY write on the clock of the end-of-transaction clear keeps unlock_armed set. If those can coincide, the unlock carries into the next transaction and thresholds are accepted.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 166): **accepted** - Each needs a write strobe (wr_en) on the same clock as integrity_OK or txn_abort. spi_slave ends a frame at least one filtered SCK half-period after its last strobe, so the only coincidence is an SCK edge landing on the SCK-timeout clock (stall of 70-80 clocks). There spi_slave's own a_dead_entered_at_boundary already disagrees with the RTL, so a test would fail on the unmodified design. Left for the designer to settle the spi_slave boundary behaviour or for a reg_file-level bench; the existing assertions (a_dirty_is_what_was_written, a_no_state_survives_transaction) would catch all five if the clock were driven.

### `reg_file.992.AIM.324` - A CONTROL write landing on the same clock as the end-of-transaction clear no longer loses to the clear, so a stale pending enable/disable intent survives

- before: `en_pending     <= 1'b0; / en_pending_val <= 1'b0;`
- after: `if (!(wr_en && (addr == ADDR_CONTROL))) begin / en_pending     <= 1'b0; / en_pending_val <= 1'b0; / end`
- AI judgement (step 36): **plausible**, medium confidence - A CONTROL write on the end-of-transaction clock keeps en_pending. If this can happen, the stale intent commits in a later transaction and changes spi_enable.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 166): **accepted** - Each needs a write strobe (wr_en) on the same clock as integrity_OK or txn_abort. spi_slave ends a frame at least one filtered SCK half-period after its last strobe, so the only coincidence is an SCK edge landing on the SCK-timeout clock (stall of 70-80 clocks). There spi_slave's own a_dead_entered_at_boundary already disagrees with the RTL, so a test would fail on the unmodified design. Left for the designer to settle the spi_slave boundary behaviour or for a reg_file-level bench; the existing assertions (a_dirty_is_what_was_written, a_no_state_survives_transaction) would catch all five if the clock were driven.

### `reg_file.994.AIM.323` - A SCRATCH write landing on the same clock as the end-of-transaction clear keeps scratch_pending set instead of losing to the clear

- before: `scratch_pending <= 1'b0;`
- after: `if (!(wr_en && (addr == ADDR_SCRATCH))) scratch_pending <= 1'b0;`
- AI judgement (step 36): **plausible**, medium confidence - A SCRATCH write on the end-of-transaction clock keeps scratch_pending set. If these can coincide, a later integrity_OK commits a stale scratch_temp.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction
- designer's decision (step 166): **accepted** - Each needs a write strobe (wr_en) on the same clock as integrity_OK or txn_abort. spi_slave ends a frame at least one filtered SCK half-period after its last strobe, so the only coincidence is an SCK edge landing on the SCK-timeout clock (stall of 70-80 clocks). There spi_slave's own a_dead_entered_at_boundary already disagrees with the RTL, so a test would fail on the unmodified design. Left for the designer to settle the spi_slave boundary behaviour or for a reg_file-level bench; the existing assertions (a_dirty_is_what_was_written, a_no_state_survives_transaction) would catch all five if the clock were driven.

## Caught only by a lost cover (11)

Counted as caught, but no check failed: the behaviour is observed, not checked.

- `reg_file.920.CND.1` - if (disable_armed || unlock_armed) -> if (!(...)): `if(disable_armed || unlock_armed) begin` -> `if(!(disable_armed || unlock_armed)) begin`
- `reg_file.920.CSK.1` - if (disable_armed || unlock_armed) -> if (1'b0): never taken: `if(disable_armed || unlock_armed) begin` -> `if(1'b0) begin`
- `reg_file.920.CTD.2` - drop the term 'unlock_armed': `if(disable_armed || unlock_armed) begin` -> `if(disable_armed) begin`
- `reg_file.920.CTN.2` - negate the term 'unlock_armed': `if(disable_armed || unlock_armed) begin` -> `if(disable_armed || !(unlock_armed)) begin`
- `reg_file.920.LCR.1` - || -> &&: `if(disable_armed || unlock_armed) begin` -> `if(disable_armed && unlock_armed) begin`
- `reg_file.920.SIB.2` - unlock_armed -> disable_armed: `if(disable_armed || unlock_armed) begin` -> `if(disable_armed || disable_armed) begin`
- `reg_file.922.CST.1` - 1 -> 0: `arm_timer <= arm_timer + 1;` -> `arm_timer <= arm_timer + 0;`
- `reg_file.922.CST.2` - 1 -> 2: `arm_timer <= arm_timer + 1;` -> `arm_timer <= arm_timer + 2;`
- `reg_file.922.SDL.1` - delete 'arm_timer <= arm_timer + 1;': `arm_timer <= arm_timer + 1;` -> `;`
- `reg_file.922.STK.1` - arm_timer stuck at all-zeros (was 'arm_timer + 1'): `arm_timer <= arm_timer + 1;` -> `arm_timer <= '0;`
- `reg_file.922.VNG.1` - arm_timer inverted (was 'arm_timer + 1'): `arm_timer <= arm_timer + 1;` -> `arm_timer <= ~(arm_timer + 1);`

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-11-30 18:49 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 30, accepted 27, rejected 3; `ai_runs/2026-11-30_write_mutants_13` |
| 2 | 2026-11-30 18:52 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 24, accepted 23, rejected 1; `ai_runs/2026-11-30_write_mutants_14` |
| 3 | 2026-11-30 18:56 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 26, accepted 23, rejected 3; `ai_runs/2026-11-30_write_mutants_15` |
| 4 | 2026-11-30 18:59 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 18, accepted 15, rejected 3; `ai_runs/2026-11-30_write_mutants_16` |
| 5 | 2026-11-30 19:03 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 19, accepted 17, rejected 2; `ai_runs/2026-11-30_write_mutants_17` |
| 6 | 2026-11-30 19:06 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 14, accepted 14, rejected 0; `ai_runs/2026-11-30_write_mutants_18` |
| 7 | 2026-11-30 19:10 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 18, accepted 18, rejected 0; `ai_runs/2026-11-30_write_mutants_19` |
| 8 | 2026-11-30 19:13 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 40, proposed 14, accepted 13, rejected 1; `ai_runs/2026-11-30_write_mutants_20` |
| 9 | 2026-11-30 21:13 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 8, accepted 5, rejected 3; `ai_runs/2026-11-30_write_mutants_22` |
| 10 | 2026-11-30 21:17 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 7, rejected 3; `ai_runs/2026-11-30_write_mutants_23` |
| 11 | 2026-11-30 21:21 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 9, accepted 7, rejected 2; `ai_runs/2026-11-30_write_mutants_24` |
| 12 | 2026-11-30 21:26 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 12, accepted 12, rejected 0; `ai_runs/2026-11-30_write_mutants_25` |
| 13 | 2026-11-30 21:30 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 9, accepted 9, rejected 0; `ai_runs/2026-11-30_write_mutants_26` |
| 14 | 2026-11-30 21:33 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 7, accepted 7, rejected 0; `ai_runs/2026-11-30_write_mutants_27` |
| 15 | 2026-11-30 21:37 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 8, rejected 2; `ai_runs/2026-11-30_write_mutants_28` |
| 16 | 2026-11-30 21:41 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 14, accepted 14, rejected 0; `ai_runs/2026-11-30_write_mutants_29` |
| 17 | 2026-11-30 21:46 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 7, accepted 4, rejected 3; `ai_runs/2026-11-30_write_mutants_30` |
| 18 | 2026-11-30 21:51 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 14, accepted 14, rejected 0; `ai_runs/2026-11-30_write_mutants_31` |
| 19 | 2026-11-30 21:54 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 11, accepted 10, rejected 1; `ai_runs/2026-11-30_write_mutants_32` |
| 20 | 2026-11-30 21:58 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 17, accepted 14, rejected 3; `ai_runs/2026-11-30_write_mutants_33` |
| 21 | 2026-11-30 22:01 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 40, proposed 2, accepted 2, rejected 0; `ai_runs/2026-11-30_write_mutants_34` |
| 22 | 2026-11-30 22:05 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 10, rejected 0; `ai_runs/2026-11-30_write_mutants_35` |
| 23 | 2026-11-30 22:09 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 8, accepted 8, rejected 0; `ai_runs/2026-11-30_write_mutants_36` |
| 24 | 2026-11-30 22:12 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 8, accepted 8, rejected 0; `ai_runs/2026-11-30_write_mutants_37` |
| 25 | 2026-11-30 22:16 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 9, accepted 9, rejected 0; `ai_runs/2026-11-30_write_mutants_38` |
| 26 | 2026-11-30 22:21 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 11, accepted 9, rejected 2; `ai_runs/2026-11-30_write_mutants_39` |
| 27 | 2026-11-30 22:25 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 12, accepted 11, rejected 1; `ai_runs/2026-11-30_write_mutants_40` |
| 28 | 2026-11-30 22:29 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 6, accepted 6, rejected 0; `ai_runs/2026-11-30_write_mutants_41` |
| 29 | 2026-11-30 22:33 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 6, accepted 6, rejected 0; `ai_runs/2026-11-30_write_mutants_42` |
| 30 | 2026-11-30 22:37 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 10, rejected 0; `ai_runs/2026-11-30_write_mutants_43` |
| 31 | 2026-11-30 22:39 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 40, proposed 2, accepted 2, rejected 0; `ai_runs/2026-11-30_write_mutants_44` |
| 32 | 2026-11-30 22:44 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 10, rejected 0; `ai_runs/2026-11-30_write_mutants_45` |
| 33 | 2026-11-30 22:48 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 4, accepted 4, rejected 0; `ai_runs/2026-11-30_write_mutants_46` |
| 34 | 2026-11-30 22:52 | 8845535 | AI wrote mutants (claude-sonnet-5-5) | asked 40, proposed 12, accepted 12, rejected 0; `ai_runs/2026-11-30_write_mutants_47` |
| 35 | 2026-12-01 03:34 | 8845535 | mutation run - every mutant of the module | 1542 mutants: 1022 killed, 229 lint, 11 covers, 280 survived; score 81.8% |
| 36 | 2026-12-01 03:39 | 8845535 | AI judged survivors (claude-sonnet-5-5) | 280 judged, 77 called equivalent with high confidence; `ai_runs/2026-12-01_judge_survivors` |
| 37 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.260.AIM.316, reg_file.541.AIM.310, reg_file.541.SIB.1, reg_file.542.AIM.312, reg_file.554.AIM.11, reg_file.554.AIM.243, reg_file.554.SIB.1, reg_file.554.TRN.1, reg_file.554.BSL.1, reg_file.555.AIM.12, reg_file.555.AIM.251, reg_file.555.SIB.1, reg_file.555.BSL.1, reg_file.555.BSL.2, reg_file.556.AIM.25, reg_file.556.AIM.257, reg_file.556.SIB.1, reg_file.558.BSL.1, reg_file.569.AIM.100, reg_file.569.AIM.270, reg_file.569.AIM.38, reg_file.569.AIM.93, reg_file.569.SIB.3, reg_file.569.SIB.4, reg_file.570.AIM.24, reg_file.570.AIM.269, reg_file.570.CID.1, reg_file.570.CIS.1, reg_file.570.SDL.1, reg_file.570.STK.1, reg_file.570.CCS.1, reg_file.570.SIB.1, reg_file.571.AIM.311, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1, reg_file.571.SIB.1 - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20 |
| 38 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.292.CSK.1, reg_file.292.SDL.1, reg_file.292.CST.1, reg_file.619.CSK.1, reg_file.619.BDL.1, reg_file.621.SDL.1, reg_file.909.SDL.1, reg_file.909.SIB.1, reg_file.910.SDL.1, reg_file.910.SIB.1, reg_file.911.SDL.1, reg_file.911.SIB.1, reg_file.912.SDL.1, reg_file.912.SIB.1 - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset |
| 39 | 2026-12-01 03:40 | 8845535 | designer's decision: equivalent | reg_file.322.CSK.1, reg_file.322.SDL.1, reg_file.322.CST.1, reg_file.323.AIM.274, reg_file.323.CSK.1 - wd_mark is read only while spi_enable is low, which is entered only on an integrity_OK edge that reloads wd_mark, so its reset value and the refresh while enabled are never observed |
| 40 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.324.AIM.124, reg_file.324.AIM.170, reg_file.324.AIM.58, reg_file.342.AIM.161, reg_file.342.AIM.198, reg_file.342.AIM.227, reg_file.342.AIM.242, reg_file.1003.AIM.136, reg_file.1003.AIM.307, reg_file.1003.AIM.33, reg_file.1006.AIM.137, reg_file.1006.AIM.158, reg_file.1006.AIM.159, reg_file.1006.AIM.241, reg_file.1006.AIM.247, reg_file.1006.AIM.263, reg_file.1006.AIM.355, reg_file.1012.AIM.123 - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested |
| 41 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.369.AIM.218, reg_file.369.AIM.3 - BUS_ERR is never driven past 255 aborts, so its saturation at 0xFFFF is untested |
| 42 | 2026-12-01 03:40 | 8845535 | designer's decision: equivalent | reg_file.397.ROR.1, reg_file.397.CST.2, reg_file.398.ROR.2, reg_file.412.ROR.1, reg_file.412.CST.2, reg_file.413.ROR.2, reg_file.429.ROR.1, reg_file.429.CST.2, reg_file.430.ROR.2, reg_file.457.ROR.2, reg_file.458.ROR.1, reg_file.472.ROR.1, reg_file.472.CST.2, reg_file.473.ROR.2, reg_file.489.ROR.1, reg_file.490.ROR.2, reg_file.505.ROR.1, reg_file.506.ROR.2, reg_file.506.CST.4 - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through |
| 43 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.429.AIM.48, reg_file.429.CST.4, reg_file.472.AIM.212, reg_file.472.AIM.78, reg_file.472.CSK.1, reg_file.472.SDL.1, reg_file.472.CST.3, reg_file.472.CST.4, reg_file.489.AIM.216, reg_file.489.AIM.249, reg_file.489.AIM.54, reg_file.490.AIM.279, reg_file.505.AIM.149, reg_file.505.AIM.217, reg_file.505.AIM.248, reg_file.505.AIM.55, reg_file.505.CSK.1, reg_file.505.SDL.1, reg_file.506.AIM.280, reg_file.506.CSK.1, reg_file.506.CST.2, reg_file.506.AOR.1, reg_file.506.CST.3 - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back |
| 44 | 2026-12-01 03:40 | 8845535 | designer's decision: equivalent | reg_file.525.SDL.1, reg_file.525.CST.1, reg_file.590.SDL.1 - every case item and the default assign rdata, so the initial and default 8'h00 assignments are never the final value |
| 45 | 2026-12-01 03:40 | 8845535 | designer's decision: equivalent | reg_file.622.SDL.1, reg_file.622.SIB.1, reg_file.622.CST.1, reg_file.623.SDL.1, reg_file.623.SIB.1, reg_file.623.CST.1, reg_file.624.SDL.1, reg_file.624.SIB.1, reg_file.624.CST.1, reg_file.625.SDL.1, reg_file.625.SIB.1, reg_file.625.CST.1, reg_file.626.SDL.1, reg_file.626.SIB.1, reg_file.626.SIB.2, reg_file.626.CST.1, reg_file.627.SDL.1, reg_file.627.SIB.1, reg_file.627.SIB.2, reg_file.627.CST.1, reg_file.628.SDL.1, reg_file.628.SIB.1, reg_file.628.SIB.2, reg_file.628.CST.1, reg_file.629.SDL.1, reg_file.629.CST.1, reg_file.630.SDL.1, reg_file.630.SIB.1, reg_file.630.SIB.2, reg_file.630.CST.1, reg_file.631.SDL.1, reg_file.631.SIB.1, reg_file.631.SIB.2, reg_file.631.CST.1, reg_file.632.SDL.1, reg_file.632.SIB.1, reg_file.632.SIB.2, reg_file.632.CST.1, reg_file.908.SDL.1, reg_file.908.SIB.1, reg_file.908.CST.1, reg_file.913.SDL.1, reg_file.913.CST.1 - the staged value's reset is never read: it is used only after the write that sets its dirty or pending bit has loaded it, and a partial multi-byte write is rejected whatever the stale byte |
| 46 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.636.AIM.226, reg_file.656.AIM.295, reg_file.670.AIM.296, reg_file.684.AIM.298, reg_file.698.AIM.297, reg_file.742.AIM.76, reg_file.743.AIM.112, reg_file.744.AIM.46, reg_file.745.AIM.113, reg_file.781.AIM.29, reg_file.781.AIM.90, reg_file.781.SIB.1, reg_file.781.CTD.3, reg_file.782.AIM.57, reg_file.782.AIM.91, reg_file.782.SIB.2, reg_file.802.AIM.104, reg_file.802.AIM.144, reg_file.802.AIM.157, reg_file.802.AIM.325, reg_file.802.AIM.354, reg_file.802.AIM.358, reg_file.802.AIM.359, reg_file.804.AIM.172, reg_file.805.AIM.173, reg_file.854.AIM.117, reg_file.854.AIM.118, reg_file.854.AIM.119, reg_file.854.AIM.145, reg_file.854.AIM.88, reg_file.866.AIM.200, reg_file.868.AIM.364, reg_file.868.CSK.1, reg_file.870.AIM.363, reg_file.873.AIM.361 - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock |
| 47 | 2026-12-01 03:40 | 8845535 | designer's decision: equivalent | reg_file.781.SIB.2, reg_file.782.SIB.1, reg_file.873.SIB.2, reg_file.874.SIB.1 - a write that stages only part of hiccup_base or clean_run_target is rejected at 804/805, so where the term is read the any and all conditions are equal |
| 48 | 2026-12-01 03:40 | 8845535 | designer's decision: equivalent | reg_file.842.STK.2 - STRIKE_W is 2 and MAX_STRIKES_DEFAULT is 3, so all-ones is the same reset value |
| 49 | 2026-12-01 03:40 | 8845535 | designer's decision: equivalent | reg_file.905.SDL.1, reg_file.905.CST.1 - arm_timer is cleared on the first clock after reset release because no key is armed then, so its reset value is never used |
| 50 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.920.AIM.346, reg_file.920.AIM.50, reg_file.920.CTD.1, reg_file.920.SIB.1, reg_file.922.AIM.165, reg_file.926.AIM.135, reg_file.927.AIM.179, reg_file.927.AIM.199, reg_file.926.SDL.1, reg_file.926.SIB.1, reg_file.947.AIM.338, reg_file.948.AIM.285, reg_file.948.AIM.286, reg_file.948.AIM.252, reg_file.951.AIM.107, reg_file.951.AIM.110, reg_file.951.AIM.120, reg_file.951.AIM.140, reg_file.951.AIM.17, reg_file.951.AIM.196, reg_file.951.AIM.238, reg_file.951.AIM.258, reg_file.951.AIM.278, reg_file.951.AIM.290, reg_file.951.AIM.293, reg_file.952.AIM.111, reg_file.952.AIM.115, reg_file.952.AIM.18, reg_file.952.AIM.288, reg_file.952.AIM.291, reg_file.952.AIM.294, reg_file.952.AIM.302, reg_file.952.AIM.308, reg_file.952.AIM.83, reg_file.954.AIM.309, reg_file.956.AIM.202, reg_file.956.AIM.82, reg_file.958.AIM.142, reg_file.960.AIM.184, reg_file.960.SDL.1, reg_file.960.SIB.1, reg_file.964.AIM.126, reg_file.964.AIM.167, reg_file.964.AIM.190, reg_file.964.AIM.260, reg_file.964.AIM.289, reg_file.968.AIM.237, reg_file.968.AIM.141, reg_file.968.AIM.253, reg_file.967.SDL.1, reg_file.968.SDL.1, reg_file.968.SIB.1, reg_file.968.CST.1, reg_file.971.AIM.164, reg_file.971.AIM.287, reg_file.985.AIM.160, reg_file.985.AIM.178, reg_file.985.AIM.201, reg_file.990.AIM.303, reg_file.990.AIM.71, reg_file.991.AIM.139, reg_file.991.AIM.292, reg_file.992.AIM.324, reg_file.990.SDL.1, reg_file.990.SIB.1, reg_file.994.AIM.323 - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction |
| 51 | 2026-12-01 03:40 | 8845535 | designer's decision: gap | reg_file.1013.AIM.182, reg_file.1013.AIM.183, reg_file.1013.AIM.20, reg_file.1013.AIM.32, reg_file.1013.AIM.327, reg_file.1013.AIM.342, reg_file.1013.AIM.73 - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock |
| 52 | 2026-12-03 22:18 | 84ad5fd | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_221337_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_26` |
| 53 | 2026-12-03 22:21 | 04d7815 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_221337_close_gaps: killed reg_file.541.AIM.310, reg_file.541.SIB.1, reg_file.542.AIM.312, reg_file.554.AIM.11, reg_file.554.AIM.243, reg_file.554.SIB.1, reg_file.554.TRN.1, reg_file.554.BSL.1, reg_file.555.AIM.12; still alive reg_file.260.AIM.316 |
| 54 | 2026-12-03 22:21 | 04d7815 + | designer promoted the new checkers | scratch run 2026-12-03_221337_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 55 | 2026-12-03 22:24 | 04d7815 + | mutation run - ids reg_file.541.AIM.310,reg_file.541.SIB.1,reg_file.542.AIM.312,reg_file.554.AIM.11,reg_file.554.AIM.243,reg_file.554.SIB.1,reg_file.554.TRN.1,reg_file.554.BSL.1,reg_file.555.AIM.12 | 9 mutants: 9 killed; score 100.0% |
| 56 | 2026-12-03 22:28 | f10e9ef | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_222417_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_27` |
| 57 | 2026-12-03 22:30 | f10e9ef | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_222417_close_gaps: killed reg_file.555.AIM.251, reg_file.555.SIB.1, reg_file.555.BSL.1, reg_file.555.BSL.2, reg_file.556.AIM.25, reg_file.556.AIM.257, reg_file.556.SIB.1, reg_file.558.BSL.1, reg_file.569.AIM.100; still alive reg_file.260.AIM.316 |
| 58 | 2026-12-03 22:30 | f10e9ef + | designer promoted the new checkers | scratch run 2026-12-03_222417_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 59 | 2026-12-03 22:34 | f10e9ef + | mutation run - ids reg_file.555.AIM.251,reg_file.555.SIB.1,reg_file.555.BSL.1,reg_file.555.BSL.2,reg_file.556.AIM.25,reg_file.556.AIM.257,reg_file.556.SIB.1,reg_file.558.BSL.1,reg_file.569.AIM.100 | 9 mutants: 9 killed; score 100.0% |
| 60 | 2026-12-03 22:37 | 6ef3806 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_223431_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_28` |
| 61 | 2026-12-03 22:40 | 6ef3806 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_223431_close_gaps: killed reg_file.569.AIM.270, reg_file.569.AIM.38, reg_file.569.AIM.93, reg_file.569.SIB.3, reg_file.569.SIB.4, reg_file.570.AIM.24, reg_file.570.CID.1, reg_file.570.CIS.1; still alive reg_file.260.AIM.316, reg_file.570.AIM.269 |
| 62 | 2026-12-03 22:40 | 6ef3806 + | designer promoted the new checkers | scratch run 2026-12-03_223431_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 63 | 2026-12-03 22:43 | 6ef3806 + | mutation run - ids reg_file.569.AIM.270,reg_file.569.AIM.38,reg_file.569.AIM.93,reg_file.569.SIB.3,reg_file.569.SIB.4,reg_file.570.AIM.24,reg_file.570.CID.1,reg_file.570.CIS.1 | 8 mutants: 8 killed; score 100.0% |
| 64 | 2026-12-03 22:48 | 7c661ed | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_224340_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate FAILED; `ai_runs/2026-12-03_close_gaps_29` |
| 65 | 2026-12-03 23:15 | 721ab60 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_231415_close_gaps: 1 gap groups, 0 with a checker, 0 needing stimulus; gate FAILED; `ai_runs/2026-12-03_close_gaps_30` |
| 66 | 2026-12-04 01:10 | 721ab60 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_010440_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps` |
| 67 | 2026-12-04 01:12 | 721ab60 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_010440_close_gaps: killed reg_file.570.SDL.1, reg_file.570.STK.1, reg_file.570.CCS.1, reg_file.570.SIB.1, reg_file.571.AIM.311; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 |
| 68 | 2026-12-04 01:12 | 721ab60 + | designer promoted the new checkers | scratch run 2026-12-04_010440_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 69 | 2026-12-04 01:14 | 721ab60 + | mutation run - ids reg_file.570.SDL.1,reg_file.570.STK.1,reg_file.570.CCS.1,reg_file.570.SIB.1,reg_file.571.AIM.311 | 5 mutants: 5 killed; score 100.0% |
| 70 | 2026-12-04 01:21 | 44a7f2f | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_011447_close_gaps: 2 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_2` |
| 71 | 2026-12-04 01:24 | 44a7f2f | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_011447_close_gaps: killed reg_file.571.SIB.1, reg_file.292.CSK.1, reg_file.292.SDL.1, reg_file.292.CST.1, reg_file.619.CSK.1; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 |
| 72 | 2026-12-04 01:24 | 44a7f2f + | designer promoted the new checkers | scratch run 2026-12-04_011447_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 73 | 2026-12-04 01:26 | 44a7f2f + | mutation run - ids reg_file.571.SIB.1,reg_file.292.CSK.1,reg_file.292.SDL.1,reg_file.292.CST.1,reg_file.619.CSK.1 | 5 mutants: 5 killed; score 100.0% |
| 74 | 2026-12-04 01:28 | e083ad1 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_012634_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_3` |
| 75 | 2026-12-04 01:31 | e083ad1 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_012634_close_gaps: killed reg_file.619.BDL.1, reg_file.621.SDL.1, reg_file.909.SDL.1, reg_file.909.SIB.1, reg_file.910.SDL.1; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 |
| 76 | 2026-12-04 01:31 | e083ad1 + | designer promoted the new checkers | scratch run 2026-12-04_012634_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 77 | 2026-12-04 01:33 | e083ad1 + | mutation run - ids reg_file.619.BDL.1,reg_file.621.SDL.1,reg_file.909.SDL.1,reg_file.909.SIB.1,reg_file.910.SDL.1 | 5 mutants: 5 killed; score 100.0% |
| 78 | 2026-12-04 01:38 | 1ff00e8 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_013334_close_gaps: 2 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_4` |
| 79 | 2026-12-04 01:40 | 1ff00e8 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_013334_close_gaps: killed reg_file.910.SIB.1, reg_file.911.SDL.1, reg_file.911.SIB.1, reg_file.912.SDL.1, reg_file.912.SIB.1; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 |
| 80 | 2026-12-04 01:40 | 1ff00e8 + | designer promoted the new checkers | scratch run 2026-12-04_013334_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 81 | 2026-12-04 01:42 | 1ff00e8 + | mutation run - ids reg_file.910.SIB.1,reg_file.911.SDL.1,reg_file.911.SIB.1,reg_file.912.SDL.1,reg_file.912.SIB.1 | 5 mutants: 5 killed; score 100.0% |
| 82 | 2026-12-04 01:49 | 0918553 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_014256_close_gaps: 2 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_5` |
| 83 | 2026-12-04 01:52 | 0918553 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_014256_close_gaps: killed reg_file.324.AIM.124, reg_file.324.AIM.170, reg_file.324.AIM.58, reg_file.342.AIM.161, reg_file.342.AIM.198; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 |
| 84 | 2026-12-04 01:52 | 0918553 + | designer promoted the new checkers | scratch run 2026-12-04_014256_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 85 | 2026-12-04 01:55 | 0918553 + | mutation run - ids reg_file.324.AIM.124,reg_file.324.AIM.170,reg_file.324.AIM.58,reg_file.342.AIM.161,reg_file.342.AIM.198 | 5 mutants: 5 killed; score 100.0% |
| 86 | 2026-12-04 01:59 | 3219400 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_015517_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_6` |
| 87 | 2026-12-04 02:02 | 3219400 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_015517_close_gaps: killed reg_file.342.AIM.227, reg_file.342.AIM.242, reg_file.1003.AIM.136, reg_file.1003.AIM.307, reg_file.1003.AIM.33; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 |
| 88 | 2026-12-04 02:02 | 3219400 + | designer promoted the new checkers | scratch run 2026-12-04_015517_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 89 | 2026-12-04 02:05 | 3219400 + | mutation run - ids reg_file.342.AIM.227,reg_file.342.AIM.242,reg_file.1003.AIM.136,reg_file.1003.AIM.307,reg_file.1003.AIM.33 | 5 mutants: 5 killed; score 100.0% |
| 90 | 2026-12-04 02:09 | 790746b | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_020529_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_7` |
| 91 | 2026-12-04 07:45 | 790746b | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_020529_close_gaps: killed reg_file.1006.AIM.137, reg_file.1006.AIM.158, reg_file.1006.AIM.159; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1, reg_file.1006.AIM.241, reg_file.1006.AIM.247 |
| 92 | 2026-12-04 07:45 | 790746b + | designer promoted the new checkers | scratch run 2026-12-04_020529_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 93 | 2026-12-04 07:54 | 790746b + | mutation run - ids reg_file.1006.AIM.137,reg_file.1006.AIM.158,reg_file.1006.AIM.159 | 3 mutants: 3 killed; score 100.0% |
| 94 | 2026-12-04 07:57 | 914bc52 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_075428_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_8` |
| 95 | 2026-12-04 08:00 | 914bc52 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_075428_close_gaps: killed reg_file.1006.AIM.241, reg_file.1006.AIM.247, reg_file.1006.AIM.263, reg_file.1006.AIM.355, reg_file.1012.AIM.123; still alive reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1 |
| 96 | 2026-12-04 08:00 | 914bc52 + | designer promoted the new checkers | scratch run 2026-12-04_075428_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 97 | 2026-12-04 08:03 | 914bc52 + | mutation run - ids reg_file.1006.AIM.241,reg_file.1006.AIM.247,reg_file.1006.AIM.263,reg_file.1006.AIM.355,reg_file.1012.AIM.123 | 5 mutants: 5 killed; score 100.0% |
| 98 | 2026-12-04 08:06 | cef5206 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_080312_close_gaps: 2 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_9` |
| 99 | 2026-12-04 08:12 | cef5206 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_080312_close_gaps: killed reg_file.369.AIM.218, reg_file.369.AIM.3, reg_file.429.AIM.48, reg_file.429.CST.4, reg_file.472.AIM.212, reg_file.472.AIM.78, reg_file.472.CSK.1, reg_file.472.SDL.1, reg_file.472.CST.3, reg_file.472.CST.4; still alive none |
| 100 | 2026-12-04 08:12 | cef5206 + | designer promoted the new checkers | scratch run 2026-12-04_080312_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 101 | 2026-12-04 08:19 | cef5206 + | mutation run - ids reg_file.369.AIM.218,reg_file.369.AIM.3,reg_file.429.AIM.48,reg_file.429.CST.4,reg_file.472.AIM.212,reg_file.472.AIM.78,reg_file.472.CSK.1,reg_file.472.SDL.1,reg_file.472.CST.3,reg_file.472.CST.4 | 10 mutants: 10 killed; score 100.0% |
| 102 | 2026-12-04 08:22 | eb9a0f1 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_082001_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_10` |
| 103 | 2026-12-04 08:29 | eb9a0f1 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_082001_close_gaps: killed reg_file.489.AIM.216, reg_file.489.AIM.249, reg_file.489.AIM.54, reg_file.490.AIM.279, reg_file.505.AIM.149, reg_file.505.AIM.217, reg_file.505.AIM.248, reg_file.505.AIM.55, reg_file.505.CSK.1, reg_file.505.SDL.1; still alive none |
| 104 | 2026-12-04 08:29 | eb9a0f1 + | designer promoted the new checkers | scratch run 2026-12-04_082001_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 105 | 2026-12-04 08:36 | eb9a0f1 + | mutation run - ids reg_file.489.AIM.216,reg_file.489.AIM.249,reg_file.489.AIM.54,reg_file.490.AIM.279,reg_file.505.AIM.149,reg_file.505.AIM.217,reg_file.505.AIM.248,reg_file.505.AIM.55,reg_file.505.CSK.1,reg_file.505.SDL.1 | 10 mutants: 10 killed; score 100.0% |
| 106 | 2026-12-04 08:44 | 1ebf172 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_083704_close_gaps: 2 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_11` |
| 107 | 2026-12-04 08:52 | 1ebf172 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_083704_close_gaps: killed reg_file.506.AIM.280, reg_file.506.CSK.1, reg_file.506.CST.2, reg_file.506.AOR.1, reg_file.506.CST.3, reg_file.656.AIM.295, reg_file.670.AIM.296, reg_file.684.AIM.298, reg_file.698.AIM.297; still alive reg_file.636.AIM.226 |
| 108 | 2026-12-04 08:52 | 1ebf172 + | designer promoted the new checkers | scratch run 2026-12-04_083704_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 109 | 2026-12-04 09:01 | 1ebf172 + | mutation run - ids reg_file.506.AIM.280,reg_file.506.CSK.1,reg_file.506.CST.2,reg_file.506.AOR.1,reg_file.506.CST.3,reg_file.656.AIM.295,reg_file.670.AIM.296,reg_file.684.AIM.298,reg_file.698.AIM.297 | 9 mutants: 9 killed; score 100.0% |
| 110 | 2026-12-04 09:05 | 05b43ae | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_090131_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_12` |
| 111 | 2026-12-04 09:12 | 05b43ae | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_090131_close_gaps: killed reg_file.781.AIM.29, reg_file.781.AIM.90, reg_file.781.SIB.1, reg_file.781.CTD.3, reg_file.782.AIM.57, reg_file.782.AIM.91; still alive reg_file.742.AIM.76, reg_file.743.AIM.112, reg_file.744.AIM.46, reg_file.745.AIM.113 |
| 112 | 2026-12-04 09:12 | 05b43ae + | designer promoted the new checkers | scratch run 2026-12-04_090131_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 113 | 2026-12-04 09:19 | 05b43ae + | mutation run - ids reg_file.781.AIM.29,reg_file.781.AIM.90,reg_file.781.SIB.1,reg_file.781.CTD.3,reg_file.782.AIM.57,reg_file.782.AIM.91 | 6 mutants: 6 killed; score 100.0% |
| 114 | 2026-12-04 09:27 | 5f1305b | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-04_091949_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-04_close_gaps_13` |
| 115 | 2026-12-04 09:35 | 5f1305b | gap mutants run against the new checkers (scratch) | scratch run 2026-12-04_091949_close_gaps: killed reg_file.782.SIB.2, reg_file.802.AIM.104, reg_file.802.AIM.144, reg_file.802.AIM.157, reg_file.802.AIM.325, reg_file.802.AIM.354, reg_file.802.AIM.358, reg_file.802.AIM.359, reg_file.804.AIM.172, reg_file.805.AIM.173; still alive none |
| 116 | 2026-12-04 09:35 | 5f1305b + | designer promoted the new checkers | scratch run 2026-12-04_091949_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 117 | 2026-12-07 10:53 | 5f1305b + | mutation run - ids reg_file.782.SIB.2,reg_file.802.AIM.104,reg_file.802.AIM.144,reg_file.802.AIM.157,reg_file.802.AIM.325,reg_file.802.AIM.354,reg_file.802.AIM.358,reg_file.802.AIM.359,reg_file.804.AIM.172,reg_file.805.AIM.173 | 10 mutants: 10 killed; score 100.0% |
| 118 | 2026-12-07 10:57 | f9a8a0c | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_105315_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps` |
| 119 | 2026-12-07 11:03 | f9a8a0c | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_105315_close_gaps: killed reg_file.854.AIM.117, reg_file.854.AIM.118, reg_file.854.AIM.119, reg_file.854.AIM.145, reg_file.854.AIM.88, reg_file.870.AIM.363, reg_file.873.AIM.361; still alive reg_file.866.AIM.200, reg_file.868.AIM.364, reg_file.868.CSK.1 |
| 120 | 2026-12-07 11:03 | f9a8a0c + | designer promoted the new checkers | scratch run 2026-12-07_105315_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 121 | 2026-12-07 11:08 | f9a8a0c + | mutation run - ids reg_file.854.AIM.117,reg_file.854.AIM.118,reg_file.854.AIM.119,reg_file.854.AIM.145,reg_file.854.AIM.88,reg_file.870.AIM.363,reg_file.873.AIM.361 | 7 mutants: 7 killed; score 100.0% |
| 122 | 2026-12-07 11:16 | 6744839 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_110845_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_2` |
| 123 | 2026-12-07 11:21 | 6744839 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_110845_close_gaps: killed reg_file.920.AIM.346, reg_file.920.AIM.50, reg_file.920.CTD.1, reg_file.920.SIB.1, reg_file.922.AIM.165, reg_file.926.AIM.135, reg_file.927.AIM.179, reg_file.927.AIM.199, reg_file.926.SDL.1, reg_file.926.SIB.1; still alive none |
| 124 | 2026-12-07 11:21 | 6744839 + | designer promoted the new checkers | scratch run 2026-12-07_110845_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 125 | 2026-12-07 11:28 | 6744839 + | mutation run - ids reg_file.920.AIM.346,reg_file.920.AIM.50,reg_file.920.CTD.1,reg_file.920.SIB.1,reg_file.922.AIM.165,reg_file.926.AIM.135,reg_file.927.AIM.179,reg_file.927.AIM.199,reg_file.926.SDL.1,reg_file.926.SIB.1 | 10 mutants: 10 killed; score 100.0% |
| 126 | 2026-12-07 11:39 | e81b52b | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_112906_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_3` |
| 127 | 2026-12-07 11:44 | e81b52b | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_112906_close_gaps: killed reg_file.947.AIM.338, reg_file.948.AIM.286, reg_file.948.AIM.252, reg_file.951.AIM.107, reg_file.951.AIM.110, reg_file.951.AIM.120, reg_file.951.AIM.140, reg_file.951.AIM.196; still alive reg_file.948.AIM.285, reg_file.951.AIM.17 |
| 128 | 2026-12-07 11:44 | e81b52b + | designer promoted the new checkers | scratch run 2026-12-07_112906_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 129 | 2026-12-07 11:50 | e81b52b + | mutation run - ids reg_file.947.AIM.338,reg_file.948.AIM.286,reg_file.948.AIM.252,reg_file.951.AIM.107,reg_file.951.AIM.110,reg_file.951.AIM.120,reg_file.951.AIM.140,reg_file.951.AIM.196 | 8 mutants: 8 killed; score 100.0% |
| 130 | 2026-12-07 11:59 | 6020efb | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_115049_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_4` |
| 131 | 2026-12-07 12:05 | 6020efb | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_115049_close_gaps: killed reg_file.951.AIM.238, reg_file.951.AIM.258, reg_file.951.AIM.278, reg_file.951.AIM.290, reg_file.951.AIM.293, reg_file.952.AIM.111, reg_file.952.AIM.115, reg_file.952.AIM.18, reg_file.952.AIM.288, reg_file.952.AIM.291; still alive none |
| 132 | 2026-12-07 12:05 | 6020efb + | designer promoted the new checkers | scratch run 2026-12-07_115049_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 133 | 2026-12-07 12:13 | 6020efb + | mutation run - ids reg_file.951.AIM.238,reg_file.951.AIM.258,reg_file.951.AIM.278,reg_file.951.AIM.290,reg_file.951.AIM.293,reg_file.952.AIM.111,reg_file.952.AIM.115,reg_file.952.AIM.18,reg_file.952.AIM.288,reg_file.952.AIM.291 | 10 mutants: 10 killed; score 100.0% |
| 134 | 2026-12-07 12:19 | 753fa2a | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_121352_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_5` |
| 135 | 2026-12-07 12:26 | 753fa2a | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_121352_close_gaps: killed reg_file.952.AIM.302, reg_file.952.AIM.308, reg_file.954.AIM.309, reg_file.956.AIM.202, reg_file.956.AIM.82, reg_file.958.AIM.142, reg_file.960.AIM.184, reg_file.960.SDL.1; still alive reg_file.952.AIM.294, reg_file.952.AIM.83 |
| 136 | 2026-12-07 12:26 | 753fa2a + | designer promoted the new checkers | scratch run 2026-12-07_121352_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 137 | 2026-12-07 12:33 | 753fa2a + | mutation run - ids reg_file.952.AIM.302,reg_file.952.AIM.308,reg_file.954.AIM.309,reg_file.956.AIM.202,reg_file.956.AIM.82,reg_file.958.AIM.142,reg_file.960.AIM.184,reg_file.960.SDL.1 | 8 mutants: 8 killed; score 100.0% |
| 138 | 2026-12-07 12:40 | 30c4a7b | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_123319_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_6` |
| 139 | 2026-12-07 12:47 | 30c4a7b | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_123319_close_gaps: killed reg_file.960.SIB.1, reg_file.964.AIM.126, reg_file.964.AIM.167, reg_file.964.AIM.190, reg_file.964.AIM.260, reg_file.964.AIM.289, reg_file.968.AIM.237, reg_file.968.AIM.141, reg_file.968.AIM.253, reg_file.967.SDL.1; still alive none |
| 140 | 2026-12-07 12:47 | 30c4a7b + | designer promoted the new checkers | scratch run 2026-12-07_123319_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 141 | 2026-12-07 12:57 | 30c4a7b + | mutation run - ids reg_file.960.SIB.1,reg_file.964.AIM.126,reg_file.964.AIM.167,reg_file.964.AIM.190,reg_file.964.AIM.260,reg_file.964.AIM.289,reg_file.968.AIM.237,reg_file.968.AIM.141,reg_file.968.AIM.253,reg_file.967.SDL.1 | 10 mutants: 10 killed; score 100.0% |
| 142 | 2026-12-07 13:03 | caaab81 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_125749_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_7` |
| 143 | 2026-12-07 13:11 | caaab81 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_125749_close_gaps: killed reg_file.968.SDL.1, reg_file.968.SIB.1, reg_file.968.CST.1, reg_file.971.AIM.164, reg_file.971.AIM.287, reg_file.985.AIM.160, reg_file.985.AIM.178, reg_file.985.AIM.201, reg_file.990.AIM.71; still alive reg_file.990.AIM.303 |
| 144 | 2026-12-07 13:11 | caaab81 + | designer promoted the new checkers | scratch run 2026-12-07_125749_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 145 | 2026-12-07 13:21 | caaab81 + | mutation run - ids reg_file.968.SDL.1,reg_file.968.SIB.1,reg_file.968.CST.1,reg_file.971.AIM.164,reg_file.971.AIM.287,reg_file.985.AIM.160,reg_file.985.AIM.178,reg_file.985.AIM.201,reg_file.990.AIM.71 | 9 mutants: 9 killed; score 100.0% |
| 146 | 2026-12-07 13:34 | caaab81 + | mutation run - ids reg_file.968.SDL.1,reg_file.968.SIB.1,reg_file.968.CST.1,reg_file.971.AIM.164,reg_file.971.AIM.287,reg_file.985.AIM.160,reg_file.985.AIM.178,reg_file.985.AIM.201,reg_file.990.AIM.71 | 9 mutants: 9 killed; score 100.0% |
| 147 | 2026-12-07 13:42 | 1ad1958 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_133434_close_gaps: 2 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_8` |
| 148 | 2026-12-07 13:50 | 1ad1958 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_133434_close_gaps: killed reg_file.991.AIM.139, reg_file.990.SDL.1, reg_file.990.SIB.1, reg_file.1013.AIM.182, reg_file.1013.AIM.183, reg_file.1013.AIM.20, reg_file.1013.AIM.32; still alive reg_file.991.AIM.292, reg_file.992.AIM.324, reg_file.994.AIM.323 |
| 149 | 2026-12-07 13:50 | 1ad1958 + | designer promoted the new checkers | scratch run 2026-12-07_133434_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 150 | 2026-12-07 13:58 | 1ad1958 + | mutation run - ids reg_file.991.AIM.139,reg_file.990.SDL.1,reg_file.990.SIB.1,reg_file.1013.AIM.182,reg_file.1013.AIM.183,reg_file.1013.AIM.20,reg_file.1013.AIM.32 | 7 mutants: 7 killed; score 100.0% |
| 151 | 2026-12-07 14:03 | 622b489 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_135858_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_9` |
| 152 | 2026-12-07 14:06 | 622b489 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_135858_close_gaps: killed reg_file.1013.AIM.327, reg_file.1013.AIM.342, reg_file.1013.AIM.73; still alive none |
| 153 | 2026-12-07 14:06 | 622b489 + | designer promoted the new checkers | scratch run 2026-12-07_135858_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 154 | 2026-12-07 14:11 | 622b489 + | mutation run - ids reg_file.1013.AIM.327,reg_file.1013.AIM.342,reg_file.1013.AIM.73 | 3 mutants: 3 killed; score 100.0% |
| 155 | 2026-12-07 16:13 | 7628810 | AI wrote checkers for the gaps (claude-opus-5-5) | scratch run 2026-12-07_160410_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_10` |
| 156 | 2026-12-07 16:30 | 7628810 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_160410_close_gaps: killed reg_file.742.AIM.76, reg_file.743.AIM.112, reg_file.744.AIM.46, reg_file.745.AIM.113; still alive reg_file.260.AIM.316, reg_file.570.AIM.269, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1, reg_file.571.CCS.1, reg_file.636.AIM.226 |
| 157 | 2026-12-07 16:30 | 7628810 + | designer promoted the new checkers | scratch run 2026-12-07_160410_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 158 | 2026-12-07 16:38 | 7628810 + | mutation run - ids reg_file.742.AIM.76,reg_file.743.AIM.112,reg_file.744.AIM.46,reg_file.745.AIM.113 | 4 mutants: 4 killed; score 100.0% |
| 159 | 2026-12-07 16:47 | 19305c2 | AI wrote checkers for the gaps (claude-opus-5-5) | scratch run 2026-12-07_163900_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_11` |
| 160 | 2026-12-07 17:14 | 19305c2 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_163900_close_gaps: killed reg_file.866.AIM.200, reg_file.868.AIM.364, reg_file.868.CSK.1; still alive reg_file.948.AIM.285, reg_file.951.AIM.17, reg_file.952.AIM.294, reg_file.952.AIM.83, reg_file.990.AIM.303, reg_file.991.AIM.292, reg_file.992.AIM.324, reg_file.994.AIM.323 |
| 161 | 2026-12-07 17:14 | 19305c2 + | designer promoted the new checkers | scratch run 2026-12-07_163900_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 162 | 2026-12-07 17:26 | 19305c2 + | mutation run - ids reg_file.866.AIM.200,reg_file.868.AIM.364,reg_file.868.CSK.1 | 3 mutants: 3 killed; score 100.0% |
| 163 | 2026-12-07 18:55 | 9dc5716 | designer's decision: equivalent | reg_file.260.AIM.316 - rd_first is decoded in spi_slave state S_TURN and rd_byte_done in S_READ, so the two never pulse on the same clock and the added '&& !rd_first' never changes fault_reg_read_done. A one-byte read of 0x20 still clears the record; four directed tests including a new one at two SCK speeds confirm the clear. |
| 164 | 2026-12-07 18:55 | 9dc5716 | designer's decision: equivalent | reg_file.570.AIM.269, reg_file.571.CCS.1, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1 - The DISABLE_KEY (0x40) and WRITE_KEY (0x4F) readbacks differ only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, spi_slave has already stepped the address to 0x41 on that strobe, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 or 0x4F while disable_armed is high in the integrated design. Only a reg_file-level bench driving its host port could see the difference. |
| 165 | 2026-12-07 18:55 | 9dc5716 | designer's decision: equivalent | reg_file.948.AIM.285, reg_file.951.AIM.17, reg_file.952.AIM.294, reg_file.952.AIM.83 - Each needs a second write to SCRATCH (0x03), WRITE_KEY (0x4F) or DISABLE_KEY (0x40) while disable_armed is set, before any CONTROL write. spi_slave writes one byte per address, rising by one, so the write after the 0x40 key is always CONTROL at 0x41, and a CONTROL write spends the disable key (a_control_write_spends_disable_key). A frame that stops at 0x40 clears the key at its end. No frame can therefore reach the write the mutant changes in the integrated design. |
| 166 | 2026-12-07 18:56 | 9dc5716 | designer's decision: accepted | reg_file.636.AIM.226, reg_file.990.AIM.303, reg_file.991.AIM.292, reg_file.992.AIM.324, reg_file.994.AIM.323 - Each needs a write strobe (wr_en) on the same clock as integrity_OK or txn_abort. spi_slave ends a frame at least one filtered SCK half-period after its last strobe, so the only coincidence is an SCK edge landing on the SCK-timeout clock (stall of 70-80 clocks). There spi_slave's own a_dead_entered_at_boundary already disagrees with the RTL, so a test would fail on the unmodified design. Left for the designer to settle the spi_slave boundary behaviour or for a reg_file-level bench; the existing assertions (a_dirty_is_what_was_written, a_no_state_survives_transaction) would catch all five if the clock were driven. |
| 167 | 2026-12-07 19:58 | 8bd4917 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 7, accepted 7, rejected 0; `ai_runs/2026-12-07_write_mutants_2` |
| 168 | 2026-12-07 20:20 | fd8d545 | mutation run - ids reg_file.951.AIM.369,reg_file.1013.AIM.370,reg_file.260.AIM.371,reg_file.860.AIM.372,reg_file.860.AIM.373,reg_file.751.AIM.374,reg_file.956.AIM.375 | 7 mutants: 7 killed; score 100.0% |
| 169 | 2026-12-07 20:25 | ef83b81 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 12, accepted 9, rejected 3; `ai_runs/2026-12-07_write_mutants_3` |
| 170 | 2026-12-07 20:53 | 96f6a7d | mutation run - ids reg_file.490.AIM.376,reg_file.457.AIM.377,reg_file.473.AIM.378,reg_file.781.AIM.379,reg_file.780.AIM.380,reg_file.872.AIM.381,reg_file.873.AIM.382,reg_file.874.AIM.383,reg_file.952.AIM.384 | 9 mutants: 7 killed, 2 survived; score 77.8% |
| 171 | 2026-12-07 20:53 | 96f6a7d | AI judged survivors (claude-sonnet-5-5) | 2 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-07_judge_survivors` |
| 172 | 2026-12-07 20:53 | 96f6a7d | designer's decision: gap | reg_file.780.AIM.380, reg_file.781.AIM.379 - Real behavioural differences judged plausible, high confidence: a staged write-back value that differs from the live one only in the bits the mutant ignores is wrongly treated as a write-back. A test and checker are still to be written. |
| 173 | 2026-12-07 20:58 | 7fdd22e | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_205356_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_12` |
| 174 | 2026-12-07 21:02 | 7fdd22e | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_205356_close_gaps: killed reg_file.780.AIM.380, reg_file.781.AIM.379; still alive none |
| 175 | 2026-12-07 21:02 | 7fdd22e + | designer promoted the new checkers | scratch run 2026-12-07_205356_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 176 | 2026-12-07 21:10 | 7fdd22e + | mutation run - ids reg_file.780.AIM.380,reg_file.781.AIM.379 | 2 mutants: 2 killed; score 100.0% |
| 177 | 2026-12-07 21:15 | 0df8b09 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 4, accepted 4, rejected 0; `ai_runs/2026-12-07_write_mutants_4` |
| 178 | 2026-12-07 21:31 | 91efc7c | mutation run - ids reg_file.369.AIM.385,reg_file.369.AIM.386,reg_file.804.AIM.387,reg_file.542.AIM.388 | 4 mutants: 4 killed; score 100.0% |
| 179 | 2026-12-07 21:36 | 29b0164 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 16, accepted 16, rejected 0; `ai_runs/2026-12-07_write_mutants_5` |
| 180 | 2026-12-07 22:16 | 8f287ba | mutation run - ids reg_file.473.AIM.389,reg_file.457.AIM.390,reg_file.458.AIM.391,reg_file.429.AIM.392,reg_file.472.AIM.393,reg_file.397.AIM.394,reg_file.412.AIM.395,reg_file.555.AIM.396,reg_file.559.AIM.397,reg_file.578.AIM.398,reg_file.551.AIM.399,reg_file.735.AIM.400,reg_file.854.AIM.401,reg_file.743.AIM.402,reg_file.745.AIM.403,reg_file.556.AIM.404 | 16 mutants: 16 killed; score 100.0% |
| 181 | 2026-12-07 22:21 | daace29 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 9, accepted 9, rejected 0; `ai_runs/2026-12-07_write_mutants_6` |
| 182 | 2026-12-07 22:48 | 7389784 | mutation run - ids reg_file.489.AIM.405,reg_file.505.AIM.406,reg_file.343.AIM.407,reg_file.924.AIM.408,reg_file.742.AIM.409,reg_file.745.AIM.410,reg_file.984.AIM.411,reg_file.984.AIM.412,reg_file.571.AIM.413 | 9 mutants: 8 killed, 1 survived; score 88.9% |
| 183 | 2026-12-07 23:02 | 71123fb | AI judged survivors (claude-sonnet-5-5) | 1 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-07_judge_survivors_2` |
| 184 | 2026-12-07 23:02 | 71123fb | designer's decision: equivalent | reg_file.571.AIM.413 - The DISABLE_KEY (0x40) readback differs only while disable_armed is set. disable_armed rises one clock after the 0x40 write strobe, by which time spi_slave has already stepped the address to 0x41, and the key is spent by the CONTROL write at 0x41 or cleared when the frame ends (integrity_OK, txn_abort), arm-expiry or reset. A read starts a new frame, so addr is never 0x40 while disable_armed is high in the integrated design; with disable_armed low the readback is 0x00 either way. Same reasoning as the earlier reg_file.571 decisions. |
| 185 | 2026-12-07 23:07 | 902c062 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 6, accepted 6, rejected 0; `ai_runs/2026-12-07_write_mutants_7` |
| 186 | 2026-12-07 23:29 | d0bb6d9 | mutation run - ids reg_file.922.AIM.414,reg_file.541.AIM.415,reg_file.804.AIM.416,reg_file.560.AIM.417,reg_file.369.AIM.418,reg_file.642.AIM.419 | 6 mutants: 5 killed, 1 survived; score 83.3% |
| 187 | 2026-12-07 23:33 | c31e881 | AI judged survivors (claude-sonnet-5-5) | 1 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-07_judge_survivors_3` |
| 188 | 2026-12-07 23:33 | c31e881 | designer's decision: gap | reg_file.560.AIM.417 - Real behavioural difference judged plausible, high confidence: a read starting at the fault-record timestamp low byte would return the live millisecond counter instead of the frozen episode time. A test and checker are still to be written. |
| 189 | 2026-12-07 23:37 | b86843a | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-07_233326_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-07_close_gaps_13` |
| 190 | 2026-12-07 23:41 | b86843a | gap mutants run against the new checkers (scratch) | scratch run 2026-12-07_233326_close_gaps: killed none; still alive reg_file.560.AIM.417 |
| 191 | 2026-12-07 23:58 | b86843a | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 7, accepted 7, rejected 0; `ai_runs/2026-12-07_write_mutants_8` |
| 192 | 2026-12-08 00:20 | 46d7d52 | mutation run - ids reg_file.324.AIM.420,reg_file.869.AIM.421,reg_file.868.AIM.422,reg_file.870.AIM.423,reg_file.548.AIM.424,reg_file.569.AIM.425,reg_file.293.AIM.426 | 7 mutants: 7 killed; score 100.0% |
| 193 | 2026-12-08 00:25 | 91954fe | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 10, accepted 10, rejected 0; `ai_runs/2026-12-08_write_mutants` |
| 194 | 2026-12-08 00:50 | 5829068 | mutation run - ids reg_file.990.AIM.427,reg_file.951.AIM.428,reg_file.554.AIM.429,reg_file.398.AIM.430,reg_file.413.AIM.431,reg_file.457.AIM.432,reg_file.473.AIM.433,reg_file.490.AIM.434,reg_file.871.AIM.435,reg_file.872.AIM.436 | 10 mutants: 9 killed, 1 survived; score 90.0% |
| 195 | 2026-12-08 00:53 | 22a99be | AI judged survivors (claude-sonnet-5-5) | 1 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-08_judge_survivors` |
| 196 | 2026-12-08 00:53 | 22a99be | designer's decision: equivalent | reg_file.951.AIM.428 - Writing DISABLE_KEY (0x40) again while disable_armed is already set cannot happen in the integrated design: spi_slave writes one byte per address, rising by one, so the byte after the key at 0x40 is CONTROL at 0x41, which spends the key (a_control_write_spends_disable_key), and a frame ending at 0x40 clears it at integrity_OK or txn_abort. A second write to 0x40 needs address wrap within one frame, which the 7-bit address cannot reach before the CRC byte. Same reasoning as reg_file.951.AIM.17. |
| 197 | 2026-12-08 00:58 | b597e51 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 8, accepted 8, rejected 0; `ai_runs/2026-12-08_write_mutants_2` |
| 198 | 2026-12-08 01:21 | 286d12e | mutation run - ids reg_file.165.AIM.437,reg_file.570.AIM.438,reg_file.952.AIM.439,reg_file.260.AIM.440,reg_file.782.AIM.441,reg_file.165.AIM.442,reg_file.578.AIM.443,reg_file.802.AIM.444 | 8 mutants: 7 killed, 1 survived; score 87.5% |
| 199 | 2026-12-08 01:23 | ac3c03f | AI judged survivors (claude-sonnet-5-5) | 1 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-08_judge_survivors_2` |
| 200 | 2026-12-08 01:23 | ac3c03f | designer's decision: gap | reg_file.802.AIM.444 - Real behavioural difference judged plausible (medium confidence): a threshold commit on the clock the arm-expiry timer saturates would be rejected although the unlock was still armed. A test timing the commit to that clock, and a checker, are still to be written. |
| 201 | 2026-12-08 01:32 | cbcb69c | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-08_012357_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-08_close_gaps` |
| 202 | 2026-12-08 01:37 | cbcb69c | gap mutants run against the new checkers (scratch) | scratch run 2026-12-08_012357_close_gaps: killed reg_file.802.AIM.444; still alive none |
| 203 | 2026-12-08 01:37 | cbcb69c + | designer promoted the new checkers | scratch run 2026-12-08_012357_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 204 | 2026-12-08 01:46 | cbcb69c + | mutation run - ids reg_file.802.AIM.444 | 1 mutants: 1 killed; score 100.0% |
| 205 | 2026-12-08 01:52 | ce105a7 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 7, accepted 7, rejected 0; `ai_runs/2026-12-08_write_mutants_3` |
| 206 | 2026-12-08 02:22 | 8c3af68 | mutation run - ids reg_file.548.AIM.445,reg_file.956.AIM.446,reg_file.165.AIM.447,reg_file.165.AIM.448,reg_file.780.AIM.449,reg_file.780.AIM.450,reg_file.293.AIM.451 | 7 mutants: 7 killed; score 100.0% |
| 207 | 2026-12-08 02:27 | adbb192 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 12, accepted 12, rejected 0; `ai_runs/2026-12-08_write_mutants_4` |
| 208 | 2026-12-08 02:59 | 9073526 | mutation run - ids reg_file.579.AIM.452,reg_file.580.AIM.453,reg_file.583.AIM.454,reg_file.586.AIM.455,reg_file.368.AIM.456,reg_file.878.AIM.457,reg_file.955.AIM.458,reg_file.165.AIM.459,reg_file.545.AIM.460,reg_file.548.AIM.461,reg_file.751.AIM.462,reg_file.293.AIM.463 | 12 mutants: 12 killed; score 100.0% |
| 209 | 2026-12-08 03:04 | b4a23c2 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 11, accepted 9, rejected 2; `ai_runs/2026-12-08_write_mutants_5` |
| 210 | 2026-12-08 03:30 | c1c2587 | mutation run - ids reg_file.655.AIM.464,reg_file.669.AIM.465,reg_file.690.AIM.466,reg_file.579.AIM.467,reg_file.583.AIM.468,reg_file.554.AIM.469,reg_file.559.AIM.470,reg_file.870.AIM.471,reg_file.369.AIM.472 | 9 mutants: 9 killed; score 100.0% |
| 211 | 2026-12-08 03:37 | 32a6bcd | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 6, accepted 6, rejected 0; `ai_runs/2026-12-08_write_mutants_6` |
| 212 | 2026-12-08 03:54 | 04bcd8e | mutation run - ids reg_file.861.AIM.473,reg_file.1006.AIM.474,reg_file.642.AIM.475,reg_file.964.AIM.476,reg_file.878.AIM.477,reg_file.584.AIM.478 | 6 mutants: 6 killed; score 100.0% |
| 213 | 2026-12-08 03:58 | 66bc53e | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 7, accepted 7, rejected 0; `ai_runs/2026-12-08_write_mutants_7` |
| 214 | 2026-12-08 04:14 | 2d695b8 | mutation run - ids reg_file.293.AIM.479,reg_file.951.AIM.480,reg_file.952.AIM.481,reg_file.871.AIM.482,reg_file.870.AIM.483,reg_file.985.AIM.484,reg_file.854.AIM.485 | 7 mutants: 5 killed, 2 survived; score 71.4% |
| 215 | 2026-12-08 04:15 | 3cfdea2 | AI judged survivors (claude-sonnet-5-5) | 2 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-08_judge_survivors_3` |
| 216 | 2026-12-08 04:15 | 3cfdea2 | designer's decision: gap | reg_file.951.AIM.480, reg_file.952.AIM.481 - Real behavioural differences judged plausible, high confidence: each key register would accept the other register's magic byte. A directed test writing the wrong key value to each register, and a checker, are still to be written. |
| 217 | 2026-12-08 04:19 | 58ca04f | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-08_041534_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-08_close_gaps_2` |
| 218 | 2026-12-08 04:22 | 58ca04f | gap mutants run against the new checkers (scratch) | scratch run 2026-12-08_041534_close_gaps: killed reg_file.951.AIM.480, reg_file.952.AIM.481; still alive none |
| 219 | 2026-12-08 04:22 | 58ca04f + | designer promoted the new checkers | scratch run 2026-12-08_041534_close_gaps: tb/telemetry/host_if/test_host_if.py |
| 220 | 2026-12-08 04:28 | 58ca04f + | mutation run - ids reg_file.951.AIM.480,reg_file.952.AIM.481 | 2 mutants: 2 killed; score 100.0% |
| 221 | 2026-12-08 04:33 | d5d75e5 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 5, accepted 5, rejected 0; `ai_runs/2026-12-08_write_mutants_8` |
| 222 | 2026-12-08 04:44 | 9921b9d | mutation run - ids reg_file.548.AIM.486,reg_file.544.AIM.487,reg_file.540.AIM.488,reg_file.971.AIM.489,reg_file.588.AIM.490 | 5 mutants: 5 killed; score 100.0% |
| 223 | 2026-12-08 04:49 | 8ade7df | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 9, accepted 9, rejected 0; `ai_runs/2026-12-08_write_mutants_9` |
| 224 | 2026-12-08 05:06 | b12d37a | mutation run - ids reg_file.543.AIM.491,reg_file.548.AIM.492,reg_file.569.AIM.493,reg_file.397.AIM.494,reg_file.412.AIM.495,reg_file.429.AIM.496,reg_file.472.AIM.497,reg_file.489.AIM.498,reg_file.505.AIM.499 | 9 mutants: 5 killed, 4 survived; score 55.6% |
| 225 | 2026-12-08 05:29 | 5fb0d64 | AI judged survivors (claude-sonnet-5-5) | 4 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-08_judge_survivors_4` |
| 226 | 2026-12-08 05:29 | 5fb0d64 | designer's decision: gap | reg_file.397.AIM.494, reg_file.412.AIM.495, reg_file.472.AIM.497, reg_file.489.AIM.498 - Real behavioural differences judged plausible, high confidence: each clamp's zero or lower-bound test looks at truncated bits, so an over-range write whose low bits are small or zero is clamped to the wrong end. A test writing such over-range values, and a checker, are still to be written. |
| 227 | 2026-12-08 05:35 | 9f8e10f | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-08_052953_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-08_close_gaps_3` |
| 228 | 2026-12-08 05:42 | 9f8e10f | gap mutants run against the new checkers (scratch) | scratch run 2026-12-08_052953_close_gaps: killed reg_file.397.AIM.494, reg_file.412.AIM.495, reg_file.472.AIM.497, reg_file.489.AIM.498; still alive none |
| 229 | 2026-12-08 05:42 | 9f8e10f + | designer promoted the new checkers | scratch run 2026-12-08_052953_close_gaps: sva/telemetry/reg_file_sva.sv, tb/telemetry/host_if/test_host_if.py |
| 230 | 2026-12-08 05:53 | 9f8e10f + | mutation run - ids reg_file.397.AIM.494,reg_file.412.AIM.495,reg_file.472.AIM.497,reg_file.489.AIM.498 | 4 mutants: 4 killed; score 100.0% |
| 231 | 2026-12-08 05:58 | e46246d | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 5, accepted 5, rejected 0; `ai_runs/2026-12-08_write_mutants_10` |
| 232 | 2026-12-08 06:13 | ead8bb8 | mutation run - ids reg_file.988.AIM.500,reg_file.369.AIM.501,reg_file.878.AIM.502,reg_file.743.AIM.503,reg_file.745.AIM.504 | 5 mutants: 3 killed, 2 survived; score 60.0% |
| 233 | 2026-12-08 06:24 | 8ac3cd8 | AI judged survivors (claude-sonnet-5-5) | 2 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-08_judge_survivors_5` |
| 234 | 2026-12-08 06:24 | 8ac3cd8 | designer's decision: gap | reg_file.743.AIM.503, reg_file.745.AIM.504 - Real behavioural differences judged plausible, high confidence: a keyed transaction writing only the middle byte of hiccup_base or clean_run_target would not be seen as touching it. A directed test writing each middle byte alone, and a checker, are still to be written. |
| 235 | 2026-12-08 06:29 | 413a233 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-08_062432_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-08_close_gaps_4` |
| 236 | 2026-12-08 06:33 | 413a233 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-08_062432_close_gaps: killed none; still alive reg_file.743.AIM.503, reg_file.745.AIM.504 |
| 237 | 2026-12-08 06:39 | ba46eb6 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 5, accepted 5, rejected 0; `ai_runs/2026-12-08_write_mutants_11` |
| 238 | 2026-12-08 06:54 | 3494351 | mutation run - ids reg_file.956.AIM.505,reg_file.571.AIM.506,reg_file.662.AIM.507,reg_file.260.AIM.508,reg_file.369.AIM.509 | 5 mutants: 4 killed, 1 survived; score 80.0% |
| 239 | 2026-12-08 07:03 | 8ad04a7 | AI judged survivors (claude-sonnet-5-5) | 1 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-08_judge_survivors_6` |
| 240 | 2026-12-08 07:03 | 8ad04a7 | designer's decision: equivalent | reg_file.571.AIM.506 - The DISABLE_KEY (0x40) readback differs from the original only while disable_armed is set, and disable_armed is never high while the address is 0x40 in the integrated design (it rises a clock after the 0x40 write strobe, when spi_slave has already stepped the address to 0x41; the key is spent by the CONTROL write at 0x41 or cleared at the end of the frame). With disable_armed low both read 0x00. Same reasoning as the other reg_file.571 decisions. |
| 241 | 2026-12-08 07:09 | 68fd95e | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 3, accepted 3, rejected 0; `ai_runs/2026-12-08_write_mutants_12` |
| 242 | 2026-12-08 07:21 | ac603d2 | mutation run - ids reg_file.780.AIM.510,reg_file.260.AIM.511,reg_file.850.AIM.512 | 3 mutants: 3 killed; score 100.0% |
| 243 | 2026-12-08 07:27 | 0686afc | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 5, accepted 5, rejected 0; `ai_runs/2026-12-08_write_mutants_13` |
| 244 | 2026-12-08 07:39 | 474a8d1 | mutation run - ids reg_file.293.AIM.513,reg_file.542.AIM.514,reg_file.540.AIM.515,reg_file.878.AIM.516,reg_file.649.AIM.517 | 5 mutants: 5 killed; score 100.0% |
| 245 | 2026-12-08 07:43 | ecf188b | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 3, accepted 3, rejected 0; `ai_runs/2026-12-08_write_mutants_14` |
| 246 | 2026-12-08 07:54 | a818623 | mutation run - ids reg_file.569.AIM.518,reg_file.644.AIM.519,reg_file.922.AIM.520 | 3 mutants: 2 killed, 1 survived; score 66.7% |
| 247 | 2026-12-08 08:04 | fbb2fca | AI judged survivors (claude-sonnet-5-5) | 1 judged, 0 called equivalent with high confidence; `ai_runs/2026-12-08_judge_survivors_7` |
| 248 | 2026-12-08 08:04 | fbb2fca | designer's decision: gap | reg_file.922.AIM.520 - Real behavioural difference judged plausible, high confidence: with the arm-expiry timer saturating instead of wrapping, a key re-armed on the expiry clock would find the timer already expired. A test re-arming on that clock, and a checker, are still to be written. |
| 249 | 2026-12-08 08:09 | 9117a71 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-08_080447_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-08_close_gaps_6` |
| 250 | 2026-12-08 08:13 | 9117a71 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-08_080447_close_gaps: killed reg_file.922.AIM.520; still alive none |
| 251 | 2026-12-08 08:13 | 9117a71 + | designer promoted the new checkers | scratch run 2026-12-08_080447_close_gaps: sva/telemetry/reg_file_sva.sv |
| 252 | 2026-12-08 08:21 | 9117a71 + | mutation run - ids reg_file.922.AIM.520 | 1 mutants: 1 killed; score 100.0% |
| 253 | 2026-12-08 08:32 | b642437 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 7, accepted 7, rejected 0; `ai_runs/2026-12-08_write_mutants_15` |
| 254 | 2026-12-08 08:55 | b2aedfa | mutation run - ids reg_file.742.AIM.521,reg_file.744.AIM.522,reg_file.549.AIM.523,reg_file.552.AIM.524,reg_file.951.AIM.525,reg_file.553.AIM.526,reg_file.578.AIM.527 | 7 mutants: 7 killed; score 100.0% |
| 255 | 2026-12-08 08:59 | c633b97 | AI wrote mutants (claude-opus-5-5) | asked 40, proposed 4, accepted 4, rejected 0; `ai_runs/2026-12-08_write_mutants_16` |
| 256 | 2026-12-08 09:14 | f9b2ba0 | mutation run - ids reg_file.967.AIM.528,reg_file.1005.AIM.529,reg_file.648.AIM.530,reg_file.655.AIM.531 | 4 mutants: 4 killed; score 100.0% |
| 257 | 2026-12-08 10:29 | 02d1cba | AI wrote checkers for the gaps (claude-opus-5-5) | scratch run 2026-12-08_102145_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-08_close_gaps_7` |
| 258 | 2026-12-08 10:37 | 02d1cba | gap mutants run against the new checkers (scratch) | scratch run 2026-12-08_102145_close_gaps: killed none; still alive reg_file.560.AIM.417, reg_file.743.AIM.503, reg_file.745.AIM.504 |
| 259 | 2026-12-08 10:54 | de4f5c6 | designer's decision: equivalent | reg_file.743.AIM.503, reg_file.745.AIM.504 - hiccup_any = \|temp_dirty[6:4] and clean_any = \|temp_dirty[10:8]; the mutants drop the middle-byte bit (HICCUP_1, CLEAN_RUN_1). A keyed transaction can never write only that middle byte: spi_slave writes consecutive addresses with a 7-bit wrap and the write key (0x4F) is valid only inside its own transaction, so reaching 0x55 (or 0x59) always writes 0x54 or 0x56 (0x58 or 0x5A) as well, and the other bit keeps hiccup_any (clean_any) true. A lone middle byte without the key is refused whatever hiccup_any says. Opus also found no way to reach it; the existing keyless_refusal_raises_flag test already writes each lone middle byte. |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (531)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | wrong_event | timestamp_snap is refreshed at the end of every read byte instead of once at the start of the read transaction | killed | a_snapshot_takes_live_time, a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +2 |
| 2 | 1 | wrong_event | Watchdog proof-of-life is taken from any write strobe instead of a CRC-validated write (integrity_OK) | killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| 3 | 1 | boundary | bus_err_count saturation tested on the low byte only, so it freezes at 0x00FF | killed | a_bus_err_counts_one, bus_err_high_byte, bus_error_counter_full_range |
| 4 | 1 | field | STATUS bits 3 and 2 carry pgood and latch_state in swapped positions | killed | telemetry_through_model, random_walk |
| 5 | 1 | field | CONTROL readback bits 3 and 2 swapped: wd_restored and en_pending | killed | watchdog_through_model, random_walk |
| 6 | 1 | field | hiccup_base assembled big-endian from the three temp bytes instead of little-endian | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 7 | 1 | field | clean_run_target middle and low bytes swapped when reassembled | killed | bank_writeback_while_running, random_walk |
| 8 | 1 | other | WRITE_ACCESS_KEY is checked against the disable key magic byte | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 9 | 1 | boundary | cycles_per_step upper clamp uses the default instead of the maximum | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 10 | 1 | wrong_event | Fault record clear also fires on a write strobe at 0x20, not only on a read byte leaving 0x20 | killed | a_fault_clear_exact, fault_record_clear_pulse, random_walk |
| 11 | 1 | missing_case | TIME_0 read has no first-byte bypass of the snapshot | killed | a_time0_first_byte_live, timestamp_coherent_across_carry, time_first_byte_live_counter |
| 12 | 1 | missing_case | TIME_1 read has no first-byte bypass of the snapshot | killed | a_time1_first_byte_live, time_first_byte_live_counter |
| 13 | 1 | field | FAULT_FLAGS bits 1 and 0 carry uvlo_state and otp_state in swapped positions | killed | telemetry_through_model, random_walk |
| 14 | 1 | field | STATUS bits 5 and 4 carry en_switch and spi_enable in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 15 | 1 | field | Fault record timestamp low and middle bytes returned from each other's addresses | killed | telemetry_through_model, random_walk |
| 16 | 1 | field | Bus error counter low and high bytes swapped at their addresses | killed | bad_crc_write_rejected, scratch_through_model +6 |
| 17 | 1 | wrong_event | A wrong key written to DISABLE_KEY no longer disarms an already armed disable | survived |  |
| 18 | 1 | wrong_event | A wrong value written to WRITE_KEY no longer relocks the threshold bank | killed | a_wrong_write_key_relocks, wrong_write_key_relocks |
| 19 | 1 | reset_init | unlock_armed is cleared only on txn_abort, so it survives a successful commit | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 20 | 1 | priority | Physical enable-switch rise is ignored while a CONTROL write is pending | killed | a_switch_wins, a_switch_beats_pending_control, switch_press_beside_pending_control, switch_press_on_disable_commit_clock +1 |
| 21 | 1 | missing_case | trip_ss is committed through the run-window clamp (WINDOW_RUN) instead of the soft-start clamp (WINDOW_SS) | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 22 | 1 | reset_init | A pending CONTROL enable/disable intent is cleared only on integrity_OK, so it survives a txn_abort | killed | a_no_state_survives_transaction, control_writes_through_model, random_walk |
| 23 | 1 | reset_init | scratch_pending is cleared only on integrity_OK, not on txn_abort | killed | a_no_state_survives_transaction, bad_crc_write_rejected, scratch_through_model +4 |
| 24 | 1 | field | WRITE_KEY and DISABLE_KEY readbacks return each other's armed flag | killed | a_key_readbacks, key_and_control_flags_third_pass |
| 25 | 1 | sequencing | TIME_2 read has no first-byte bypass of the snapshot | killed | a_time2_first_byte_live, time_2_first_byte_live_counter |
| 26 | 1 | missing_case | Commit and write_rejected update ignore the CLEAN_RUN dirty bits | killed | a_write_rejected_matches_decision, random_walk |
| 27 | 1 | priority | A CONTROL write clearing bit 0 without an armed disable is treated as an enable request | killed | random_walk |
| 28 | 2 | field | MAX_ON readback returns the staged temp register instead of the committed, clamped max_on_limit | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 29 | 2 | missing_case | off_change compares only the low two bytes of hiccup_base, ignoring the top byte | killed | a_off_only_registers, a_write_rejected_matches_decision, off_only_change_per_register +1 |
| 30 | 2 | missing_case | S_OFF-only registers are also treated as changeable in S_HICCUP | killed | a_off_only_registers, a_write_rejected_matches_decision, random_walk +1 |
| 31 | 2 | missing_case | The write-access key is only enforced outside S_OFF | killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| 32 | 2 | priority | A host disable committing on the same clock beats the physical enable-switch rise | killed | a_switch_wins, a_switch_beats_disable_commit, switch_press_on_disable_commit_clock |
| 33 | 2 | priority | A committing CONTROL write takes priority over the watchdog release on the same clock | killed | a_watchdog_restores_on_enable_commit, watchdog_expires_on_enable_commit_clock |
| 34 | 2 | wrong_event | wd_restored is also cleared by the physical enable-switch rise | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 35 | 2 | wrong_event | A SCRATCH write is committed on txn_abort as well as on integrity_OK | killed | a_live_regs_move_only_on_commit, bad_crc_write_rejected, scratch_through_model +3 |
| 36 | 2 | field | trip_run is committed through the soft-start clamp (WINDOW_SS) instead of the run-window clamp | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| 37 | 2 | boundary | hiccup_base completeness check ignores the top byte (HICCUP_2), so only two of the three bytes need to be written | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| 38 | 2 | field | CONTROL bit 0 reports the pending enable intent instead of the live spi_enable when a change is pending | killed | a_control_flag_bits, a_control_bits_by_source, key_and_control_flags_third_pass |
| 39 | 2 | sequencing | A SCRATCH write also lands directly in scratch_r, bypassing the integrity_OK staging | killed | a_live_regs_move_only_on_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| 40 | 2 | sequencing | A CONTROL enable write takes effect immediately on spi_enable instead of waiting for integrity_OK | killed | a_enable_moves_known_ways, control_writes_through_model, random_walk |
| 41 | 2 | missing_case | The partial multi-byte hiccup_base rule is only enforced outside S_OFF | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| 42 | 2 | priority | A rejected transaction still commits TRIP_RUN when the key is armed, breaking all-or-nothing | killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| 43 | 2 | field | DUTY_COUNT and PREV_PERIOD telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 44 | 2 | field | CYC_PER_STEP readback returns the staged temp register instead of the committed, clamped cycles_per_step | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 45 | 2 | missing_case | The 'a threshold was written' test ignores the TRIP_RUN dirty bit, so a TRIP_RUN-only transaction is neither committed nor flagged | killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| 46 | 2 | missing_case | CLEAN_RUN completeness check ignores byte 0, so only the upper two bytes need to be written | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| 47 | 2 | boundary | An over-range hiccup base saturates to the minimum cool-down instead of the maximum | killed | threshold_writes_through_model, random_walk |
| 48 | 2 | boundary | A MAX_STRIKES write of zero saturates to the default strike limit instead of 1 | killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| 49 | 2 | reset_init | cycles_per_step resets to the maximum ramp step length instead of the default | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 50 | 2 | wrong_event | The arm-expiry timer also runs while a CONTROL change is pending, though nothing is armed | killed | a_arm_timer_idle_without_key, control_writes_through_model, watchdog_through_model +6 |
| 51 | 3 | wrong_event | bus_err_count counts validated writes (integrity_OK) instead of failed transactions (txn_abort) | killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, write_scratch_read_back, bad_crc_write_rejected +6 |
| 52 | 3 | field | HICCUP_0 and HICCUP_1 readbacks return each other's byte of hiccup_base | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 53 | 3 | field | CLEAN_RUN_1 and CLEAN_RUN_2 readbacks return each other's byte of clean_run_target | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 54 | 3 | boundary | An under-range hiccup base saturates to the default cool-down instead of the minimum | killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| 55 | 3 | boundary | An under-range clean-run target saturates to the default instead of the minimum | killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| 56 | 3 | boundary | A too-small MAX_ON write saturates to the maximum duty ceiling instead of the minimum | killed | threshold_writes_through_model, random_walk |
| 57 | 3 | field | off_change compares only the low two bytes of clean_run_target | killed | a_off_only_registers, a_write_rejected_matches_decision, off_only_change_per_register +1 |
| 58 | 3 | wrong_event | Watchdog proof-of-life also accepted from an aborted (bad-CRC) write | killed | a_veto_mark_moves_only_on_write, watchdog_aborts_are_not_proof_of_life |
| 59 | 3 | field | FCOUNT_RUN and FCOUNT_SS read each other's fault counter | killed | telemetry_through_model, random_walk |
| 60 | 3 | field | Fault record timestamp middle and high bytes returned from each other's addresses | killed | telemetry_through_model, random_walk |
| 61 | 3 | field | HICCUP_1 and HICCUP_2 readbacks return each other's byte of hiccup_base | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 62 | 3 | field | CLEAN_RUN_0 and CLEAN_RUN_1 readbacks return each other's byte of clean_run_target | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 63 | 3 | field | TRIP_RUN and TRIP_SS readbacks return each other's committed threshold | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 64 | 3 | field | FAULT_FLAGS bits 2 and 1 carry otp_state and cp_state in swapped positions | killed | telemetry_through_model, random_walk |
| 65 | 3 | field | cycles_per_step write-back test compares against the default instead of the live register | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 66 | 3 | reset_init | clean_run_target resets to the minimum clean-run length instead of the default | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 67 | 3 | reset_init | hiccup_base resets to the maximum cool-down instead of the default | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 68 | 3 | reset_init | max_on_limit resets to the minimum on-time instead of the default ceiling | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 69 | 3 | field | CONTROL bits 1 and 0 carry disable_armed and spi_enable in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 70 | 3 | reset_init | The threshold unlock key is consumed only by a validated transaction; an aborted (bad-CRC) transaction leaves it armed | killed | a_no_state_survives_transaction, threshold_writes_through_model, random_walk |
| 71 | 3 | reset_init | The disable arming is consumed only by a validated transaction; an aborted transaction leaves the disable key armed | killed | a_no_state_survives_transaction, keys_armed_then_aborted |
| 72 | 3 | field | MAX_STRIKES readback returns the live strike counter instead of the committed, clamped strike limit | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 73 | 3 | priority | A physical enable-switch rise also cancels a pending host CONTROL change instead of leaving it to commit | killed | a_switch_keeps_pending_control, switch_press_beside_pending_control, switch_press_with_veto_beside_pending_state |
| 74 | 4 | boundary | An over-range TRIP_SS saturates to the run-window depth (WINDOW_RUN) instead of the soft-start depth (WINDOW_SS) | killed | threshold_writes_through_model, random_walk |
| 75 | 4 | boundary | The TRIP_RUN clamp uses the deeper soft-start window as its limit instead of the run window | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| 76 | 4 | missing_case | The hiccup_base completeness check ignores byte 0 (HICCUP_0), so only the upper two bytes need to be written | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| 77 | 4 | missing_case | The clean_run_target completeness check ignores the top byte (CLEAN_RUN_2), so only two of three bytes need to be written | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, random_walk +1 |
| 78 | 4 | boundary | A zero CYC_PER_STEP write saturates to the default ramp step length instead of the minimum of 1 | killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| 79 | 4 | boundary | An over-range clean-run target saturates to the default length instead of the counter maximum | killed | threshold_writes_through_model |
| 80 | 4 | boundary | A zero TRIP_SS write saturates to the default soft-start threshold instead of 1 | killed | random_walk |
| 81 | 4 | wrong_event | The fault record is cleared when its first byte (cause) leaves, not when the top timestamp byte leaves | killed | a_fault_clear_exact, scratch_through_model, threshold_writes_through_model +6 |
| 82 | 4 | field | A CONTROL write is treated as an enable request for any non-zero value, not only when bit 0 is set | killed | a_control_clear_bit_ignored_without_key, a_control_disable_write_keyed, random_walk, control_value_bits |
| 83 | 4 | other | Writing WRITE_KEY also drops an armed host disable | survived |  |
| 84 | 4 | missing_case | A rejection caused by a missing unlock key is not reported in write_rejected | killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| 85 | 4 | wrong_event | The timestamp snapshot is taken only when a read transaction starts at TIME_0, not at the start of any read | killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| 86 | 4 | boundary | An over-range MAX_STRIKES write saturates to a single strike instead of the default limit | killed | threshold_writes_through_model, random_walk |
| 87 | 4 | boundary | An over-range TRIP_RUN write saturates to the default run threshold instead of the window depth | killed | threshold_writes_through_model, random_walk |
| 88 | 4 | missing_case | The 'a threshold was written' test ignores the MAX_ON dirty bit, so a MAX_ON-only transaction is neither committed nor flagged | killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| 89 | 5 | boundary | off_change compares the clamped CYC_PER_STEP value with the live register instead of the raw staged value | killed | a_write_rejected_matches_decision, bank_writeback_while_running |
| 90 | 5 | boundary | off_change compares the clamped hiccup_base with the live value instead of the raw staged bytes | killed | a_write_rejected_matches_decision, off_only_change_per_register |
| 91 | 5 | boundary | off_change compares the clamped clean_run_target with the live value instead of the raw staged bytes | killed | a_write_rejected_matches_decision, off_only_change_per_register |
| 92 | 5 | wrong_event | write_rejected is cleared by any validated transaction, including one that wrote no threshold | killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, control_writes_through_model +1 |
| 93 | 5 | field | CONTROL bit 2 reports the pending enable value instead of the en_pending flag | killed | a_control_flag_bits, a_control_bits_by_source, key_and_control_flags_third_pass |
| 94 | 5 | boundary | A zero TRIP_RUN write saturates to the default run threshold instead of 1 | killed | random_walk |
| 95 | 5 | boundary | An over-range MAX_ON write saturates to the minimum on-time instead of the safe maximum | killed | random_walk |
| 96 | 5 | boundary | Watchdog expiry compares the absolute time against mark plus timeout instead of using wrap-safe elapsed subtraction | killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model |
| 97 | 5 | reset_init | max_strikes resets to a single strike instead of the default strike limit | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 98 | 5 | field | Fault record timestamp low and high bytes returned from each other's addresses | killed | telemetry_through_model, random_walk |
| 99 | 5 | field | FAULT_FLAGS bits 2 and 0 carry uvlo_state and cp_state in swapped positions | killed | random_walk |
| 100 | 5 | field | CONTROL readback bits 2 and 1 carry disable_armed and en_pending in swapped positions | killed | a_control_flag_bits, control_writes_through_model, watchdog_through_model +3 |
| 101 | 5 | field | MAX_STRIKES and MAX_ON readbacks return each other's committed value | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 102 | 5 | wrong_event | Threshold commit/reject also runs on an aborted (bad-CRC) transaction | killed | a_live_regs_move_only_on_commit, a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, random_walk |
| 103 | 5 | wrong_event | wd_restored is cleared by any validated write, not only by a host-commanded disable | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 104 | 5 | missing_case | The write-access key is not required when MAX_STRIKES is the only threshold written in the transaction | killed | a_write_rejected_matches_decision, a_no_key_no_change, single_register_writes, keyless_threshold_writes +1 |
| 105 | 5 | wrong_event | The cycles_per_step change test also runs whenever a hiccup_base byte is written, comparing a stale cyc_step temp | killed | a_write_rejected_matches_decision, random_walk |
| 106 | 6 | wrong_event | write_rejected is also cleared by an aborted (bad-CRC) transaction, not only by an accepted threshold commit | killed | a_write_rejected_only_at_threshold_commit, random_walk |
| 107 | 6 | missing_case | Writing DISABLE_KEY also drops an armed threshold unlock | killed | a_unlock_key_falls_known_ways, a_unlock_survives_other_writes, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +3 |
| 108 | 6 | reset_init | trip_ss resets to the run-window default threshold instead of the soft-start default | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 109 | 6 | missing_case | S_OFF-only registers (hiccup_base, cycles_per_step, clean_run_target) are also changeable during soft start | killed | a_off_only_registers, a_write_rejected_matches_decision, random_walk +1 |
| 110 | 6 | boundary | The disable key is matched on its upper nibble only | killed | a_disable_key_rises_only_on_key, disable_key_value_nibbles |
| 111 | 6 | boundary | The threshold unlock key is matched on its upper nibble only | killed | a_unlock_key_rises_only_on_key, a_wrong_write_key_relocks, near_miss_write_keys, wrong_write_key_relocks |
| 112 | 6 | missing_case | hiccup_any does not see a write to HICCUP_2 on its own | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, multibyte_partial_without_byte_0 |
| 113 | 6 | missing_case | clean_any does not see a write to CLEAN_RUN_2 on its own | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, multibyte_partial_without_byte_0 |
| 114 | 6 | wrong_event | A pending CONTROL enable/disable is applied on txn_abort as well as on integrity_OK | killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model |
| 115 | 6 | sequencing | Writing WRITE_KEY restarts the shared arm-expiry timer | killed | a_write_key_keeps_arm_timer, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +2 |
| 116 | 6 | wrong_event | Watchdog proof-of-life is also taken from the start of a read transaction, not only from a CRC-validated write | killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| 117 | 6 | missing_case | The 'a threshold was written' test ignores the HICCUP dirty bits, so a hiccup_base-only transaction is neither committed nor flagged | killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| 118 | 6 | missing_case | The 'a threshold was written' test ignores the CYC_PER_STEP dirty bit, so a CYC_PER_STEP-only transaction is neither committed nor flagged | killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| 119 | 6 | missing_case | The 'a threshold was written' test ignores the MAX_STRIKES dirty bit, so a MAX_STRIKES-only transaction is neither committed nor flagged | killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| 120 | 7 | sequencing | Writing DISABLE_KEY restarts the shared arm-expiry timer | killed | disable_key_write_keeps_write_key_and_timer |
| 121 | 7 | reset_init | The arm-expiry timer is held, not cleared, when nothing is armed | killed | random_walk |
| 122 | 7 | boundary | MAX_ON lower clamp only catches a zero write, so values between 1 and MIN_ON_COUNTS-1 pass through unclamped | killed | a_thresholds_in_safe_range, random_walk |
| 123 | 7 | priority | On the clock the watchdog releases the veto, a committing host disable no longer clears wd_restored | killed | a_wd_restored_cleared_by_disable_on_expiry_clock, watchdog_expires_on_disable_commit_clock |
| 124 | 7 | sequencing | Watchdog proof-of-life is withheld from a CRC-valid write while the previous threshold rejection is still flagged in write_rejected | killed | a_veto_write_remarks, random_walk, watchdog_proof_of_life_rejected_writes |
| 125 | 7 | missing_case | Threshold writes are staged only while the unlock key is armed, though the header says they are accepted regardless and checked at commit | killed | threshold_writes_through_model, control_writes_through_model +1 |
| 126 | 7 | field | An armed disable is honoured only when the CONTROL write value is exactly zero, not whenever bit 0 is clear | killed | a_control_write_spends_disable_key, a_control_disable_write_keyed, control_value_bits, control_disable_apart_from_commit |
| 127 | 7 | field | STATUS bits 6 and 5 carry spi_enable and disable_armed in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 128 | 7 | field | STATUS bits 4 and 3 carry latch_state and en_switch in swapped positions | killed | telemetry_through_model, random_walk |
| 129 | 7 | field | Millisecond timestamp low and middle bytes returned from each other's addresses | killed | watchdog_through_model, telemetry_through_model +1 |
| 130 | 7 | field | HICCUP_0 and HICCUP_2 readbacks return each other's byte of hiccup_base | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 131 | 7 | field | CLEAN_RUN_0 and CLEAN_RUN_2 readbacks return each other's byte of clean_run_target | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 132 | 7 | field | TRIP_SS and MAX_STRIKES readbacks return each other's committed value | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 133 | 7 | field | CONTROL bits 3 and 1 carry disable_armed and wd_restored in swapped positions | killed | watchdog_through_model, random_walk |
| 134 | 7 | missing_case | Arm-expiry timeout disarms only the host disable, leaving the threshold unlock armed | killed | a_arm_timer_lapses_keys, arm_key_lapses |
| 135 | 7 | missing_case | Arm-expiry timeout drops only the threshold unlock, leaving the host disable armed | killed | a_arm_timer_lapses_keys, a_arm_lapse_takes_only_keys, arm_lapse_with_disable_key_armed |
| 136 | 7 | sequencing | Watchdog release of the veto is deferred while a CONTROL change is pending | killed | a_watchdog_restores, a_watchdog_restores_on_enable_commit, watchdog_expires_with_enable_pending, watchdog_expires_with_disable_pending +1 |
| 137 | 7 | other | A watchdog release also discards a pending CONTROL enable/disable intent | killed | a_wd_release_keeps_pending_state, watchdog_expires_with_enable_pending, watchdog_expires_with_disable_pending |
| 138 | 8 | missing_case | S_OFF-only registers (hiccup_base, cycles_per_step, clean_run_target) are also changeable in S_RUN | killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| 139 | 8 | reset_init | The threshold unlock key is consumed only by a transaction that staged a threshold, so a key-only transaction leaves it armed | killed | a_no_state_survives_transaction, key_registers_read_in_short_key_frames, key_only_commits_release_keys |
| 140 | 8 | missing_case | The disable key can only be armed while the converter is enabled | killed | a_disable_key_arms, control_writes_through_model, random_walk +6 |
| 141 | 8 | other | A CONTROL disable that consumes the disable arming also drops the threshold unlock | killed | a_unlock_key_falls_known_ways, a_control_write_keeps_write_key, disable_key_with_write_key_armed, control_disable_on_saturating_clock +3 |
| 142 | 8 | missing_case | An enable write only becomes pending when the converter is currently disabled | killed | a_control_enable_write_pends, control_writes_through_model, random_walk +6 |
| 143 | 8 | field | STATUS reports the two sup_state bits in reversed order | killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| 144 | 8 | missing_case | The threshold unlock key is not required when the transaction only writes back the present values of S_OFF-only registers | killed | a_write_rejected_matches_decision, keyless_threshold_writes |
| 145 | 8 | missing_case | The 'a threshold was written' test ignores the TRIP_SS dirty bit, so a TRIP_SS-only transaction is neither committed nor flagged | killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| 146 | 8 | boundary | A zero TRIP_RUN write saturates to the window depth instead of 1 | killed | random_walk |
| 147 | 8 | boundary | A zero TRIP_SS write saturates to the soft-start window depth instead of 1 | killed | random_walk |
| 148 | 8 | boundary | An over-range CYC_PER_STEP write saturates to 1 (fastest ramp) instead of the maximum step length | killed | threshold_writes_through_model, random_walk |
| 149 | 8 | boundary | The clean-run lower clamp only catches a zero write, so values between 1 and the minimum pass through | killed | a_thresholds_in_safe_range, threshold_clamp_regions, threshold_clamp_mid_regions |
| 150 | 8 | missing_case | The partial multi-byte clean_run_target rule is only enforced outside S_OFF | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| 151 | 9 | priority | With a disable armed, a CONTROL write that has bit 0 set is treated as the armed disable instead of as an enable request | killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| 152 | 9 | reset_init | trip_run resets to the soft-start default threshold instead of the run default | killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| 153 | 9 | boundary | An over-range hiccup base saturates to the default cool-down instead of the maximum | killed | threshold_writes_through_model, random_walk |
| 154 | 9 | boundary | The hiccup lower clamp only catches a zero write, so values between 1 and the minimum pass through unclamped | killed | a_thresholds_in_safe_range, random_walk |
| 155 | 9 | wrong_event | A physical enable-switch rise is recorded in wd_restored as if the watchdog had released the veto | killed | a_wd_restored_rises_only_on_expiry, control_writes_through_model, random_walk |
| 156 | 10 | missing_case | The write-access key is required only for the S_OFF-only registers, so the four live thresholds (TRIP_RUN, TRIP_SS, MAX_STRIKES, MAX_ON) commit without it | killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| 157 | 10 | wrong_event | An armed host-disable key is accepted as the threshold write-access key | killed | a_no_key_no_change, a_write_rejected_matches_decision, control_flags_in_long_writes, threshold_commit_with_disable_key_armed +1 |
| 158 | 10 | reset_init | A watchdog release of the veto also drops an armed host disable | killed | a_disable_key_falls_known_ways, a_wd_release_keeps_pending_state, watchdog_expires_with_key_armed |
| 159 | 10 | reset_init | A watchdog release of the veto also drops an armed threshold unlock | killed | a_unlock_key_falls_known_ways, a_wd_release_keeps_pending_state, watchdog_expires_with_key_armed |
| 160 | 10 | wrong_event | A validated CONTROL change also commits scratch_temp into SCRATCH even when no SCRATCH write is pending | killed | a_scratch_holds_without_write, watchdog_through_model, random_walk +1 |
| 161 | 10 | sequencing | The watchdog expiry is suppressed on the clock a CRC-valid write completes | killed | a_watchdog_restores_on_write_clock, watchdog_expires_on_write_clock |
| 162 | 10 | wrong_event | The threshold unlock key survives a transaction whose threshold writes were rejected, and is consumed only by accepted or non-threshold transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 163 | 11 | wrong_event | bus_err_count also counts a CRC-valid transaction whose threshold writes were rejected, not only aborted transactions | killed | a_bus_err_moves_only_on_abort, threshold_writes_through_model, bank_writeback_while_running +2 |
| 164 | 11 | missing_case | A CONTROL write with bit 0 clear and no disable armed cancels a pending enable instead of being silently ignored | killed | a_control_clear_bit_ignored_without_key, key_and_control_flags_third_pass, control_writes_order_in_one_transaction +1 |
| 165 | 11 | wrong_event | The arm-expiry timer restarts on any write strobe, so bus activity keeps an armed key alive | killed | a_arm_timer_counts_while_armed, threshold_writes_through_model, bank_writeback_while_running +6 |
| 166 | 11 | field | STATUS bit 2 carries sup_state[1] and bit 1 carries pgood, swapped | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 167 | 11 | priority | An armed CONTROL disable is ignored when an enable is already pending in the same transaction, so the earlier enable wins | killed | a_control_write_spends_disable_key, a_control_disable_write_keyed, keyed_disable_after_pending_control, control_disable_apart_from_commit +1 |
| 168 | 11 | sequencing | An armed CONTROL disable drops spi_enable at the write itself instead of waiting for integrity_OK | killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| 169 | 11 | wrong_event | wd_restored is cleared when the armed disable is written to CONTROL, not when the disable commits on integrity_OK | killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| 170 | 12 | missing_case | Watchdog proof-of-life is withheld from a CRC-valid transaction whose threshold writes are being rejected (threshold_reject) | killed | a_veto_write_remarks, random_walk, watchdog_proof_of_life_rejected_writes |
| 171 | 12 | missing_case | The validated commit applies only a pending enable; a pending armed disable is never committed to spi_enable | killed | control_writes_through_model, watchdog_through_model +1 |
| 172 | 12 | missing_case | The partial hiccup_base rule fires only when byte 0 was written, so a transaction writing only HICCUP_1 or HICCUP_2 is not seen as partial | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| 173 | 12 | missing_case | The partial clean_run_target rule fires only when byte 0 was written, so a transaction writing only CLEAN_RUN_1 or CLEAN_RUN_2 is not seen as partial | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| 174 | 12 | field | TRIP_RUN and TRIP_SS writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 175 | 12 | field | MAX_STRIKES and MAX_ON writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 176 | 12 | field | HICCUP_0 and HICCUP_1 writes are staged into each other's byte of the hiccup temp, so the committed hiccup_base has its low two bytes swapped | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 177 | 12 | field | CLEAN_RUN_1 and CLEAN_RUN_2 writes are staged into each other's byte of the clean-run temp, so the committed clean_run_target has its upper two bytes swapped | killed | bank_writeback_while_running, random_walk |
| 178 | 12 | priority | A validated SCRATCH write is not committed when a CONTROL enable/disable change is pending in the same transaction | killed | a_scratch_commits_latest, key_and_control_flags_third_pass, arm_lapse_keeps_pending_writes +3 |
| 179 | 12 | wrong_event | Arm-expiry timeout also discards a pending CONTROL enable/disable intent, which the expiry should not touch | killed | a_arm_lapse_takes_only_keys, arm_lapse_keeps_pending_writes |
| 180 | 12 | field | PMIC_ID address returns the capability value; the capability address returns the PMIC ID | killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| 181 | 12 | field | CAPABILITY address returns the PMIC ID byte instead of the capability value | killed | a_identity_bytes, read_identity_register, random_walk |
| 182 | 13 | wrong_event | A physical enable-switch rise also drops an armed host disable | killed | a_switch_rise_keeps_keys, a_disable_key_falls_known_ways, switch_press_beside_armed_keys |
| 183 | 13 | wrong_event | A physical enable-switch rise also drops an armed threshold unlock | killed | a_switch_rise_keeps_keys, a_unlock_key_falls_known_ways, switch_press_beside_armed_keys |
| 184 | 13 | wrong_event | A CONTROL enable write also drops the threshold unlock, not just the disable arming | killed | a_unlock_key_falls_known_ways, a_control_write_keeps_write_key, disable_key_write_keeps_write_key_and_timer, write_key_survives_control_write |
| 185 | 13 | boundary | The hiccup_base change test compares the staged value with the reset default instead of the live register | killed | a_write_rejected_matches_decision, random_walk |
| 186 | 13 | boundary | The clean_run_target change test compares the staged value with the reset default instead of the live register | killed | a_write_rejected_matches_decision, random_walk |
| 187 | 13 | field | MAX_STRIKES and MAX_ON writes set each other's dirty bit while their values go to the right temp registers | killed | random_walk |
| 188 | 13 | field | TRIP_RUN and TRIP_SS writes set each other's dirty bit while their values go to the right temp registers | killed | threshold_writes_through_model, random_walk |
| 189 | 13 | other | A pending CONTROL enable/disable is not committed when threshold writes in the same transaction are rejected, as if the rejection covered CONTROL too | killed | control_writes_through_model |
| 190 | 13 | missing_case | An armed CONTROL disable is honoured only while spi_enable is already high | killed | a_control_write_spends_disable_key, a_control_disable_write_keyed, random_walk, watchdog_expires_with_disable_pending +7 |
| 191 | 14 | missing_case | The threshold unlock key can only be armed while the supervisor is in S_OFF | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 192 | 14 | boundary | The clean-run upper clamp saturates at half the counter range (one bit narrower) instead of the full counter maximum | killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| 193 | 14 | wrong_event | wd_restored is also cleared by an aborted (bad-CRC) write, not only by a committed host disable | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 194 | 14 | field | HICCUP_1 and HICCUP_2 writes are staged into each other's byte of the hiccup temp, so the committed hiccup_base has its upper two bytes swapped | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 195 | 14 | field | CLEAN_RUN_0 and CLEAN_RUN_1 writes are staged into each other's byte of the clean-run temp, so the committed clean_run_target has its low two bytes swapped | killed | bank_writeback_while_running, random_walk |
| 196 | 14 | missing_case | The disable key cannot be armed while a CONTROL enable/disable change is already pending in the same transaction | killed | a_disable_key_arms, control_flags_in_long_writes, keyed_disable_after_pending_control |
| 197 | 14 | field | cycles_per_step is committed on the MAX_ON dirty bit instead of its own CYC_PER_STEP dirty bit | killed | a_off_only_registers, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| 198 | 15 | missing_case | Watchdog expiry is suppressed while a host enable is pending, though the veto is still held | killed | a_watchdog_restores, watchdog_expires_with_enable_pending |
| 199 | 15 | wrong_event | Arm-expiry timeout also discards a pending SCRATCH write, which the expiry should not touch | killed | a_arm_lapse_takes_only_keys, arm_lapse_keeps_pending_writes, arm_lapse_with_disable_key_armed |
| 200 | 15 | missing_case | write_rejected is cleared only by an accepted transaction that wrote a live threshold (TRIP/MAX), not by an accepted S_OFF-only write | killed | a_write_rejected_matches_decision, keyed_commit_without_trip_run, off_only_acceptance_clears_refusal |
| 201 | 15 | other | A validated SCRATCH write is dropped when threshold writes in the same transaction are rejected, as if the rejection covered SCRATCH | killed | a_scratch_commits_latest, key_and_control_flags_third_pass, arm_lapse_keeps_pending_writes +2 |
| 202 | 15 | priority | A CONTROL enable write is ignored as an enable request when a CONTROL change is already pending in the same transaction, so the first intent stands | killed | a_control_enable_write_pends, control_writes_order_in_one_transaction |
| 203 | 15 | field | STRIKE_LEVEL and FCOUNT_RUN telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 204 | 15 | reset_init | The CLEAN_RUN dirty bits are not cleared at a transaction boundary, so a staged clean-run byte survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 205 | 15 | boundary | The arm-expiry timeout fires when the timer's top bit sets (half the full count) instead of when it is all ones | killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| 206 | 16 | missing_case | A rejection caused by changing an S_OFF-only register outside S_OFF is not reported in write_rejected | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 207 | 16 | missing_case | A rejection caused by a partial multi-byte hiccup_base/clean_run_target write is not reported in write_rejected | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 208 | 16 | boundary | An over-range TRIP_SS write saturates to the default soft-start threshold instead of the window depth | killed | threshold_writes_through_model, random_walk |
| 209 | 16 | wrong_event | The fault record is also cleared at the start of a read transaction that begins at 0x20, not only after the 0x20 byte is delivered | killed | a_fault_clear_exact, fault_record_clear_pulse |
| 210 | 16 | field | STRIKE_LEVEL and FCOUNT_SS telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 211 | 16 | wrong_event | The two key addresses arm each other's protection: DISABLE_KEY arms the threshold unlock and WRITE_KEY arms the host disable | killed | a_disable_key_rises_only_on_key, a_unlock_key_rises_only_on_key, threshold_writes_through_model, bank_writeback_while_running +4 |
| 212 | 16 | boundary | A zero CYC_PER_STEP write saturates to the maximum step length instead of 1 | killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| 213 | 16 | boundary | An over-range TRIP_RUN write saturates to 1 instead of the window depth | killed | threshold_writes_through_model, random_walk |
| 214 | 16 | boundary | An over-range TRIP_SS write saturates to 1 instead of the soft-start window depth | killed | threshold_writes_through_model, random_walk |
| 215 | 16 | boundary | An over-range clean-run target saturates to the minimum length instead of the counter maximum | killed | threshold_writes_through_model |
| 216 | 16 | boundary | An under-range hiccup base saturates to the maximum cool-down instead of the minimum | killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| 217 | 16 | boundary | An under-range clean-run target saturates to the counter maximum instead of the minimum | killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| 218 | 16 | boundary | bus_err_count saturation tested on the low 15 bits, so it freezes at 0x7FFF | killed | a_bus_err_counts_one, bus_error_counter_full_range |
| 219 | 16 | reset_init | The CYC_PER_STEP dirty bit is not cleared at a transaction boundary, so a staged ramp step survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 220 | 17 | field | hiccup_base completeness check looks at the CLEAN_RUN dirty bits instead of the HICCUP dirty bits | killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| 221 | 17 | field | clean_run_target completeness check looks at the HICCUP dirty bits instead of the CLEAN_RUN dirty bits | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| 222 | 17 | field | off_change compares staged hiccup_base against the live clean_run_target instead of the live hiccup_base | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 223 | 17 | field | off_change compares staged clean_run_target against the live hiccup_base instead of the live clean_run_target | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 224 | 18 | reset_init | The HICCUP dirty bits are not cleared at a transaction boundary, so a staged hiccup_base byte survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 225 | 18 | reset_init | The live-threshold dirty bits (TRIP_RUN, TRIP_SS, MAX_STRIKES, MAX_ON) are not cleared at a transaction boundary, so a staged threshold survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| 226 | 18 | priority | The end-of-transaction dirty-bit clear loses to a write strobe on the same clock, so the staging path wins over the clear | survived |  |
| 227 | 18 | missing_case | The bus-silence watchdog cannot expire while a host disable key is armed | killed | a_watchdog_restores, a_watchdog_restores_key_armed, watchdog_expires_with_key_armed |
| 228 | 18 | field | Watchdog elapsed time is computed as mark minus now instead of now minus mark | killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk |
| 229 | 18 | field | TRIP_RUN and MAX_STRIKES readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 230 | 18 | field | MAX_ON and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 231 | 18 | field | The top bytes of hiccup_base and clean_run_target are read back from each other's addresses | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 232 | 18 | missing_case | The cycles_per_step change test is qualified by the MAX_ON dirty bit instead of the CYC_PER_STEP dirty bit | killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| 233 | 18 | field | STATUS bits 7 and 4 carry en_switch and write_rejected in swapped positions (non-adjacent pair) | killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| 234 | 18 | field | CONTROL readback bits 2 and 0 carry en_pending and spi_enable in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 235 | 18 | field | TRIP_SS and MAX_ON readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 236 | 18 | field | The low bytes of hiccup_base and clean_run_target are read back from each other's addresses | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 237 | 18 | sequencing | A CONTROL write that honours the armed disable does not consume the arming at the write, so it stays armed until the transaction ends | killed | a_control_write_spends_disable_key, a_honoured_disable_keeps_write_key_and_timer, control_writes_through_model, watchdog_through_model +7 |
| 238 | 19 | other | A write to DISABLE_KEY also cancels a pending CONTROL enable/disable intent | killed | a_disable_key_write_keeps_control_pending, control_flags_in_long_writes, key_and_control_flags_third_pass +1 |
| 239 | 19 | other | A write to WRITE_KEY also cancels a pending CONTROL enable/disable intent | killed | control_writes_through_model |
| 240 | 19 | missing_case | A host disable through CONTROL is honoured only if the threshold unlock is also armed, not just the disable key | killed | control_writes_through_model, watchdog_through_model +1 |
| 241 | 19 | other | A watchdog release of the veto also discards a pending SCRATCH write | killed | a_wd_release_keeps_pending_state, watchdog_expires_with_scratch_pending |
| 242 | 19 | other | The bus-silence watchdog cannot expire while the threshold unlock key is armed | killed | a_watchdog_restores, a_watchdog_restores_key_armed, watchdog_expires_with_key_armed |
| 243 | 19 | field | TIME_0 first-byte bypass returns the live middle byte of the millisecond counter instead of the low byte | killed | a_time0_first_byte_live, time_first_byte_live_counter |
| 244 | 19 | field | DUTY_COUNT and FCOUNT_RUN telemetry sources swapped at their addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 245 | 19 | field | PREV_PERIOD and FCOUNT_SS telemetry sources swapped at their addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 246 | 19 | field | STRIKE_LEVEL and DUTY_COUNT telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 247 | 19 | reset_init | A watchdog release of the veto also restarts the shared arm-expiry timer | killed | a_wd_release_keeps_arm_timer, watchdog_expires_with_key_armed |
| 248 | 20 | boundary | The clean-run lower clamp tests against the default length instead of the minimum, so any target below the default is forced to the minimum | killed | threshold_clamp_regions, threshold_clamp_mid_regions |
| 249 | 20 | boundary | The hiccup lower clamp tests against the default cool-down instead of the minimum, so every base below the default collapses to the minimum | killed | threshold_clamp_regions, threshold_clamp_mid_regions |
| 250 | 20 | boundary | The ramp step upper clamp tests against the default step length instead of the maximum, jumping to the maximum for anything above the default | killed | threshold_writes_through_model |
| 251 | 20 | field | The TIME_1 first-byte bypass returns the live low byte of the millisecond counter instead of its middle byte | killed | a_time1_first_byte_live, time_first_byte_live_counter, time_2_first_byte_live_counter |
| 252 | 20 | other | A SCRATCH write also cancels a pending CONTROL enable/disable intent staged earlier in the same transaction | killed | a_scratch_keeps_control_pending, status_flags_in_long_writes, control_flags_in_long_writes +4 |
| 253 | 20 | wrong_event | Honouring an armed CONTROL disable also restarts the arm-expiry timer shared with the threshold unlock | killed | a_honoured_disable_keeps_write_key_and_timer, disable_key_with_write_key_armed, control_disable_on_saturating_clock +2 |
| 254 | 20 | field | CONTROL readback bits 3 and 0 carry wd_restored and spi_enable in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 255 | 20 | field | STATUS bits 6 and 4 carry disable_armed and en_switch in swapped positions (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 256 | 20 | field | STATUS bits 5 and 3 carry spi_enable and latch_state in swapped positions (non-adjacent pair) | killed | scratch_through_model, threshold_writes_through_model +6 |
| 257 | 20 | field | TIME_2 first-byte bypass returns the live middle byte of the millisecond counter instead of its top byte | killed | a_time2_first_byte_live, time_2_first_byte_live_counter |
| 258 | 20 | boundary | The disable key is matched on its lower nibble only | killed | a_disable_key_rises_only_on_key, a_wrong_disable_key_disarms, disable_key_value_nibbles, near_miss_disable_keys |
| 259 | 20 | boundary | The threshold unlock key is matched on its lower nibble only | killed | a_unlock_key_rises_only_on_key, random_walk |
| 260 | 20 | missing_case | A CONTROL disable is honoured when either the disable key or the threshold unlock key is armed | killed | a_pending_disable_needs_key, a_control_clear_bit_ignored_without_key, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +4 |
| 261 | 20 | field | A CYC_PER_STEP write marks the MAX_ON dirty bit instead of its own, so the staged ramp step is never committed | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 262 | 21 | wrong_event | Staged threshold dirty bits are consumed only by an accepted commit, so a CRC-valid transaction whose threshold writes were rejected leaves them staged | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| 263 | 21 | sequencing | The watchdog release records wd_restored only when no CONTROL change is pending, and clears it otherwise | killed | a_watchdog_restores, a_watchdog_restores_on_enable_commit, watchdog_expires_with_enable_pending, watchdog_expires_with_disable_pending +1 |
| 264 | 22 | missing_case | A rejected threshold transaction still commits MAX_ON, so the all-or-nothing rule has a hole for the duty ceiling | killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| 265 | 22 | missing_case | A rejected threshold transaction still commits MAX_STRIKES, breaking all-or-nothing for the strike limit | killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| 266 | 22 | missing_case | A rejected threshold transaction still commits CYC_PER_STEP, even outside S_OFF or without the unlock key | killed | a_off_only_registers, a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| 267 | 22 | missing_case | Write-back of an S_OFF-only register's present value is treated as a change, so any write to CYC_PER_STEP, HICCUP or CLEAN_RUN is refused outside S_OFF | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 268 | 22 | missing_case | Watchdog proof-of-life counts only validated writes that staged a threshold or a CONTROL change, not a key-only or SCRATCH-only write | killed | watchdog_through_model |
| 269 | 22 | field | WRITE_KEY readback also reports set when only the host disable is armed | survived |  |
| 270 | 22 | field | CONTROL bit 1 (disable armed) is also set when only the threshold unlock is armed | killed | a_control_flag_bits, a_control_bits_by_source, key_and_control_flags_third_pass |
| 271 | 22 | wrong_event | bus_err_count is cleared when its high byte is read, though only rst_n may clear it | killed | a_bus_err_moves_only_on_abort, bad_crc_write_rejected, scratch_through_model +6 |
| 272 | 22 | wrong_event | write_rejected is cleared by reading STATUS instead of staying until an accepted threshold commit | killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +2 |
| 273 | 22 | wrong_event | wd_restored is cleared by reading CONTROL instead of only by a host-commanded disable | killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| 274 | 23 | wrong_event | The watchdog mark is not refreshed while spi_enable is high if wd_restored is still set, so it goes stale after a watchdog release | survived |  |
| 275 | 23 | missing_case | TRIP_RUN is committed only in S_OFF, as if it were an S_OFF-only register, though it is safe to change live | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 276 | 23 | missing_case | MAX_STRIKES is committed only in S_OFF, though the live thresholds may change in any state | killed | threshold_writes_through_model, random_walk |
| 277 | 23 | other | S_OFF-only registers are treated as changeable when the host has disabled the converter (spi_enable low) instead of when the supervisor is in S_OFF | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 278 | 23 | priority | A disable key written on the same clock the arm-expiry timer saturates loses to the expiry instead of winning | killed | a_disable_key_wins_at_saturation, disable_key_on_saturating_clock |
| 279 | 23 | boundary | The hiccup upper clamp tests against the default cool-down instead of the maximum, so any base above the default is forced up to the maximum | killed | threshold_clamp_regions, threshold_clamp_mid_regions |
| 280 | 23 | boundary | The clean-run upper clamp tests against the default length instead of the counter maximum, so every target above the default jumps to the counter maximum | killed | a_clean_run_clamped, threshold_clamp_regions, threshold_clamp_mid_regions |
| 281 | 23 | boundary | The TRIP_SS over-range test uses the run-window depth as the limit while still saturating to the soft-start depth | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 282 | 24 | field | STRIKE_LEVEL and PREV_PERIOD telemetry sources are read from each other's addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 283 | 24 | field | DUTY_COUNT and FCOUNT_SS telemetry sources swapped at their addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 284 | 24 | field | TRIP_RUN and MAX_ON readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 285 | 24 | wrong_event | A SCRATCH write also drops an armed host disable, so the key is consumed by an unrelated write | survived |  |
| 286 | 24 | wrong_event | A SCRATCH write also drops the armed threshold unlock, so the write-access key is consumed by an unrelated write | killed | a_unlock_key_falls_known_ways, a_unlock_survives_other_writes, status_flags_in_long_writes, key_and_control_flags_third_pass +6 |
| 287 | 24 | missing_case | A CONTROL write that is ignored (bit 0 clear, no disable armed) also drops the threshold unlock | killed | a_unlock_key_falls_known_ways, a_control_write_keeps_write_key, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +4 |
| 288 | 24 | priority | A WRITE_KEY write on the same clock the arm-expiry timer saturates is dropped instead of winning over the expiry | killed | a_write_key_wins_at_saturation, write_key_on_saturating_clock |
| 289 | 24 | boundary | A CONTROL disable written on the very clock the arm-expiry timer saturates is not honoured, though the arming was still valid when the write was seen | killed | a_control_disable_write_keyed, a_disable_honoured_at_saturation, control_disable_on_saturating_clock |
| 290 | 25 | missing_case | The disable key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both arm the host disable | killed | a_disable_key_rises_only_on_key, a_wrong_disable_key_disarms, near_miss_disable_keys |
| 291 | 25 | missing_case | The threshold unlock key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both unlock the bank | killed | a_unlock_key_rises_only_on_key, a_wrong_write_key_relocks, near_miss_write_keys |
| 292 | 25 | priority | A WRITE_KEY write landing on the same clock as the end-of-transaction clear wins over the clear, so the unlock survives the transaction that should consume it | survived |  |
| 293 | 25 | priority | The host-disable key cannot be armed while the threshold unlock is already armed in the same transaction | killed | a_disable_key_arms, a_disable_key_wins_at_saturation, threshold_commit_with_disable_key_armed, arm_lapse_with_disable_key_armed +3 |
| 294 | 25 | priority | The threshold unlock key cannot be armed while the host-disable key is already armed in the same transaction | survived |  |
| 295 | 25 | field | A TRIP_SS write also marks the TRIP_RUN dirty bit, so TRIP_RUN commits from a stale temp | killed | a_dirty_is_what_was_written, single_register_writes |
| 296 | 25 | field | A MAX_ON write also marks the MAX_STRIKES dirty bit, so MAX_STRIKES commits from a stale temp | killed | a_dirty_is_what_was_written, single_register_writes |
| 297 | 25 | field | A CYC_PER_STEP write also marks the HICCUP_2 dirty bit, making hiccup_base look partially written | killed | a_dirty_is_what_was_written, single_register_writes |
| 298 | 25 | field | A HICCUP_1 write also marks the HICCUP_0 dirty bit, so a transaction missing byte 0 looks complete | killed | a_dirty_is_what_was_written, single_register_writes |
| 299 | 26 | field | CYC_PER_STEP and CLEAN_RUN_0 writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 300 | 26 | wrong_event | TRIP_SS write sets the MAX_STRIKES dirty bit and a MAX_STRIKES write sets the TRIP_SS dirty bit, while values go to the right temp registers | killed | random_walk |
| 301 | 26 | field | HICCUP_2 and CYC_PER_STEP writes set each other's dirty bit, so hiccup_base never looks fully written | killed | random_walk |
| 302 | 26 | priority | The threshold unlock key cannot be armed once a CONTROL enable/disable change is already pending in the same transaction | killed | a_write_key_arms, reset_with_enable_pending_and_write_key, arm_lapse_keeps_pending_writes +1 |
| 303 | 26 | priority | A DISABLE_KEY write on the same clock as the end-of-transaction clear wins over the clear, so the disable arming survives the transaction that should consume it | survived |  |
| 304 | 26 | field | A HICCUP_0 write marks the CLEAN_RUN byte-0 dirty bit instead of the HICCUP byte-0 dirty bit | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 305 | 26 | field | A CLEAN_RUN_1 write marks the HICCUP byte-1 dirty bit instead of the CLEAN_RUN byte-1 dirty bit | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 306 | 26 | wrong_event | Writing DISABLE_KEY clears wd_restored, as if arming a disable were the host re-commanding the veto | killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| 307 | 26 | sequencing | The watchdog release of the veto is skipped on the clock a bad-CRC write aborts | killed | a_watchdog_restores_on_abort_clock, a_watchdog_restores, watchdog_expires_on_abort_clock |
| 308 | 27 | missing_case | A write to WRITE_KEY also cancels a pending SCRATCH write staged earlier in the transaction | killed | a_scratch_survives_key_and_control_writes, a_scratch_commits_latest, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +6 |
| 309 | 27 | other | Any CONTROL write cancels a pending SCRATCH write staged earlier in the same transaction | killed | a_scratch_survives_key_and_control_writes, a_scratch_commits_latest, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +6 |
| 310 | 27 | field | STATUS bit 6 (disable armed) is also set when only the threshold unlock is armed | killed | a_status_flag_bits, status_flags_in_long_writes |
| 311 | 27 | field | DISABLE_KEY readback also reports set when only the threshold unlock is armed | killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed |
| 312 | 27 | field | STATUS bit 5 reports a pending enable intent as if it were the live enable state | killed | a_status_flag_bits, status_flags_in_long_writes |
| 313 | 27 | sequencing | The watchdog mark is also refreshed while a CONTROL change is merely pending, before the transaction is validated | killed | a_veto_mark_moves_only_on_write, random_walk |
| 314 | 27 | missing_case | The bus-silence watchdog can only expire while the physical enable switch is high | killed | a_watchdog_restores, watchdog_through_model, random_walk |
| 315 | 27 | missing_case | The threshold unlock key can only be armed while the host has the converter enabled (spi_enable high) | killed | random_walk |
| 316 | 27 | wrong_event | The fault record is not cleared when 0x20 is the first byte of its read transaction, so a one-byte read of 0x20 alone no longer clears it | survived |  |
| 317 | 27 | other | Staged threshold writes commit (or get flagged as rejected) only while the host has the converter enabled; with spi_enable low a validated threshold transaction is silently dropped | killed | a_write_rejected_matches_decision, random_walk |
| 318 | 27 | missing_case | The bus-silence watchdog cannot release the veto while the physical enable switch is high, though that is the situation it exists for | killed | a_watchdog_restores, random_walk |
| 319 | 28 | field | FAULT_FLAGS and FAULT_CAUSE addresses return each other's source: the packed uvlo/otp/cp state byte and the logged fault cause | killed | telemetry_through_model, random_walk |
| 320 | 28 | missing_case | A MAX_ON write is committed to max_on_limit only outside S_RUN, as if the duty ceiling could not be changed while running | killed | threshold_writes_through_model, random_walk |
| 321 | 28 | missing_case | TRIP_SS is committed only in S_OFF, treated like an S_OFF-only register though it is safe to change live | killed | threshold_writes_through_model, random_walk |
| 322 | 28 | boundary | A too-small MAX_ON write saturates to a single count instead of the minimum safe on-time MIN_ON_COUNTS | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| 323 | 28 | priority | A SCRATCH write landing on the same clock as the end-of-transaction clear keeps scratch_pending set instead of losing to the clear | survived |  |
| 324 | 28 | priority | A CONTROL write landing on the same clock as the end-of-transaction clear no longer loses to the clear, so a stale pending enable/disable intent survives | survived |  |
| 325 | 29 | missing_case | The write-access key is not required when MAX_ON is the only threshold written in the transaction | killed | a_no_key_no_change, a_write_rejected_matches_decision, single_register_writes, keyless_threshold_writes +1 |
| 326 | 29 | missing_case | The write-access key is not required when TRIP_RUN is the only threshold written in the transaction | killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| 327 | 29 | priority | A physical enable-switch rise is ignored while a host disable is armed | killed | a_switch_wins, a_switch_beats_armed_disable_key, switch_press_with_veto_beside_pending_state |
| 328 | 29 | missing_case | Failed transactions are counted only while the host has the converter enabled | killed | a_bus_err_counts_one, watchdog_through_model, random_walk |
| 329 | 29 | missing_case | The partial hiccup_base rule is applied only when the transaction also changes an S_OFF-only value | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| 330 | 29 | wrong_event | wd_restored is cleared by a commit that still sees disable_armed, instead of by a committing host disable (en_pending with en_pending_val low) | killed | watchdog_through_model, random_walk |
| 331 | 30 | boundary | An over-range TRIP_RUN write saturates one cycle short of the run-window depth | killed | threshold_writes_through_model, random_walk |
| 332 | 30 | boundary | An over-range TRIP_SS write saturates one cycle short of the soft-start window depth | killed | threshold_writes_through_model, random_walk |
| 333 | 30 | boundary | An over-range MAX_STRIKES write saturates one below the default strike limit | killed | threshold_writes_through_model, random_walk |
| 334 | 30 | boundary | An over-range MAX_ON write saturates one count below the safe maximum duty ceiling | killed | random_walk |
| 335 | 30 | boundary | An over-range CYC_PER_STEP write saturates one below the maximum ramp step length | killed | threshold_writes_through_model, random_walk |
| 336 | 30 | boundary | An over-range hiccup base saturates one clock below the maximum cool-down | killed | threshold_writes_through_model, random_walk |
| 337 | 30 | boundary | A too-small MAX_ON write saturates one count above the minimum safe on-time | killed | threshold_writes_through_model, random_walk |
| 338 | 30 | priority | A second SCRATCH write in the same transaction is ignored, so the first staged value is committed instead of the last | killed | a_scratch_commits_latest, scratch_control_sequencing |
| 339 | 30 | missing_case | The partial multi-byte hiccup_base/clean_run_target rule is enforced only in S_OFF, though the header says it holds in every state | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 340 | 30 | missing_case | The write-access key is required only in S_OFF; outside S_OFF threshold writes commit without it | killed | a_write_rejected_matches_decision, a_no_key_no_change, random_walk +1 |
| 341 | 31 | wrong_event | The watchdog mark is re-stamped continuously while the physical enable switch is high, instead of while spi_enable (no veto) is high | killed | a_veto_mark_moves_only_on_write, random_walk |
| 342 | 31 | missing_case | A physical enable-switch rise also discards a pending SCRATCH write, which it should not touch | killed | a_switch_keeps_pending_scratch, a_scratch_commits_latest, switch_press_beside_pending_control, switch_press_with_veto_beside_pending_state |
| 343 | 32 | sequencing | A host-commanded CONTROL change is not committed while wd_restored is still set, so the first disable after a watchdog release is dropped | killed | watchdog_through_model, random_walk |
| 344 | 32 | sequencing | A validated CONTROL enable/disable is not committed while write_rejected is still flagged from an earlier transaction | killed | control_writes_through_model, random_walk |
| 345 | 32 | sequencing | A validated SCRATCH write is not committed while write_rejected is still flagged from an earlier transaction | killed | random_walk |
| 346 | 32 | missing_case | The arm-expiry timer counts only while the converter is enabled, so a key armed while spi_enable is low never times out | killed | a_arm_timer_counts_while_armed, control_writes_through_model, random_walk +6 |
| 347 | 32 | sequencing | A previously flagged rejection (write_rejected) makes every later threshold transaction be rejected too, so the flag can never clear | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 348 | 32 | other | Threshold writes are refused while the watchdog-restored flag is set, as if a watchdog release froze the threshold bank | killed | a_write_rejected_matches_decision, random_walk |
| 349 | 32 | missing_case | Threshold commit/reject is skipped when a CONTROL enable/disable change is pending in the same transaction | killed | a_write_rejected_matches_decision, control_writes_through_model |
| 350 | 32 | field | CONTROL bit 0 reports the enable state ANDed with the physical enable switch instead of the register's own spi_enable | killed | scratch_through_model, threshold_writes_through_model +6 |
| 351 | 32 | missing_case | A committed host enable is applied only while the physical enable switch is high | killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model |
| 352 | 32 | wrong_event | The bus-silence watchdog is gated on the physical enable switch being low instead of on the host veto (spi_enable low) | killed | a_wd_restored_rises_only_on_expiry, a_watchdog_restores, telemetry_through_model, timestamp_coherent_across_carry +1 |
| 353 | 33 | boundary | Arm-expiry timeout fires one clock early, when the timer is 0xFFFE rather than all ones | killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| 354 | 33 | other | A threshold transaction is rejected whenever a host-disable arming is still outstanding, even with the unlock key armed | killed | a_clean_run_clamped, a_write_rejected_matches_decision, threshold_commit_with_disable_key_armed |
| 355 | 33 | missing_case | A watchdog release is not recorded in wd_restored when a host enable is already pending, as if the host had re-enabled it | killed | a_watchdog_restores, a_watchdog_restores_on_enable_commit, watchdog_expires_with_enable_pending, watchdog_expires_on_enable_commit_clock |
| 356 | 33 | wrong_event | wd_restored is cleared by a CONTROL enable write itself, before validation, instead of only by a committed host disable | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 357 | 34 | missing_case | The partial clean_run_target rule fires only when the staged value differs from the live one, so a partial write that happens to match is accepted | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk |
| 358 | 34 | missing_case | The write-access key is not required when CYC_PER_STEP is the only register written in the transaction | killed | a_no_key_no_change, a_write_rejected_matches_decision, single_register_writes, keyless_threshold_writes +1 |
| 359 | 34 | missing_case | The write-access key is not required when TRIP_SS is the only register written in the transaction | killed | a_no_key_no_change, a_write_rejected_matches_decision, single_register_writes, keyless_threshold_writes +1 |
| 360 | 34 | wrong_event | cycles_per_step is also committed whenever a hiccup_base write is accepted, from a stale CYC_PER_STEP temp | killed | a_only_written_thresholds_change, random_walk |
| 361 | 34 | wrong_event | hiccup_base is also committed whenever a clean_run_target write is accepted, from stale hiccup temps | killed | a_off_only_registers, a_multibyte_whole_or_nothing, clean_run_alone_and_cut_frames, stale_temps_not_committed +1 |
| 362 | 34 | wrong_event | clean_run_target is also committed whenever a hiccup_base write is accepted, from stale clean-run temps | killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| 363 | 34 | wrong_event | max_strikes is also committed when only MAX_ON was written, from a stale MAX_STRIKES temp | killed | a_only_written_thresholds_change, stale_temps_not_committed |
| 364 | 34 | wrong_event | trip_run is also committed when only TRIP_SS was written, from a stale TRIP_RUN temp | killed | a_only_written_thresholds_change, keyed_commit_without_trip_run |
| 365 | 34 | field | Millisecond timestamp low and top bytes are returned from each other's addresses (non-adjacent pair) | killed | watchdog_through_model, telemetry_through_model +2 |
| 366 | 34 | field | STATUS bits 7 and 5 carry write_rejected and spi_enable in swapped positions (non-adjacent pair) | killed | scratch_through_model, threshold_writes_through_model +6 |
| 367 | 34 | field | STATUS bits 5 and 2 carry spi_enable and pgood in swapped positions (non-adjacent pair) | killed | scratch_through_model, threshold_writes_through_model +6 |
| 368 | 34 | field | MAX_STRIKES and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 369 | 167 | field | The DISABLE_KEY address is matched against the threshold write-access magic byte (0xA7) instead of the disable key (0xD1) | killed | a_disable_key_arms, a_disable_key_wins_at_saturation, control_writes_through_model, watchdog_through_model +6 |
| 370 | 167 | wrong_event | The physical enable switch forces spi_enable high on its level for as long as it is held, not only on its rising edge | killed | a_enable_moves_known_ways, random_walk |
| 371 | 167 | missing_case | The fault-record clear fires on a read byte at any address from 0x20 upward, not only on the top byte of the record | killed | a_fault_clear_exact, thresholds_reset_defaults, scratch_through_model +6 |
| 372 | 167 | missing_case | A rejected threshold transaction still commits TRIP_SS, so all-or-nothing has a hole for the soft-start trip threshold | killed | a_rejected_commit_changes_nothing, a_no_key_no_change, threshold_writes_through_model, random_walk +6 |
| 373 | 167 | missing_case | A rejected transaction still commits a fully written hiccup_base, bypassing both the key and the S_OFF-only rule | killed | a_off_only_registers, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk +7 |
| 374 | 167 | missing_case | S_OFF-only registers are changeable only in S_OFF while the host veto is held, not in S_OFF whatever spi_enable is | killed | a_write_rejected_matches_decision, a_clean_run_clamped, threshold_writes_through_model, bank_writeback_while_running +6 |
| 375 | 167 | missing_case | A CONTROL write counts as an enable only when the byte is exactly 0x01, not whenever bit 0 is set | killed | a_control_enable_write_pends, random_walk, control_value_bits +1 |
| 376 | 169 | boundary | The hiccup upper clamp tests only the bits that fit in hiccup_base, so a staged value with bits above HICCUP_BASE_W set wraps instead of saturating to the maximum cool-down | killed | random_walk |
| 377 | 169 | boundary | The MAX_ON upper clamp tests the byte truncated to the ON_TIME_W register width, so a write with bit 7 set wraps instead of saturating to the safe duty ceiling | killed | random_walk |
| 378 | 169 | boundary | The CYC_PER_STEP upper clamp tests the byte truncated to the register width, so a write with bit 7 set wraps instead of saturating to the maximum step length | killed | random_walk |
| 379 | 169 | field | The hiccup_base write-back test compares only the staged bits that fit in the register, so a staged value that differs from the live one only above bit HICCUP_BASE_W-1 counts as a write-back | killed | a_off_only_registers, a_write_rejected_matches_decision, writeback_differs_in_unheld_bits +1 |
| 380 | 169 | field | The cycles_per_step write-back test ignores bit 7 of the staged byte, so a value that differs from the live one only in bit 7 counts as a write-back | killed | a_off_only_registers, a_write_rejected_matches_decision, writeback_differs_in_unheld_bits +1 |
| 381 | 169 | other | CYC_PER_STEP is committed straight from the staged byte, without the ramp-step clamp | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +5 |
| 382 | 169 | other | hiccup_base is committed straight from the three staged bytes, without the cool-down clamp | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +6 |
| 383 | 169 | other | clean_run_target is committed straight from the three staged bytes, without the clean-run clamp | killed | a_clean_run_clamped, a_thresholds_in_safe_range, random_walk, status_flags_in_long_writes +6 |
| 384 | 169 | wrong_event | The threshold unlock is treated as a one-shot key consumed by the TRIP_RUN write, instead of lasting until the transaction's commit | killed | a_unlock_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +6 |
| 385 | 177 | reset_init | bus_err_count is treated as a consecutive-failure count and cleared by every CRC-valid write, though only rst_n may clear it | killed | a_bus_err_moves_only_on_abort, control_writes_through_model, watchdog_through_model +6 |
| 386 | 177 | missing_case | bus_err_count counts only aborted transactions that had staged a register change, so a failed frame that wrote only a key, or nothing, is not counted | killed | a_bus_err_counts_one, random_walk, broken_frames_through_model +6 |
| 387 | 177 | missing_case | The strict multi-byte rule treats hiccup_base and clean_run_target as one six-byte group, so touching either register requires all bytes of both to be written | killed | a_write_rejected_matches_decision, a_clean_run_clamped, threshold_writes_through_model, random_walk +4 |
| 388 | 177 | field | STATUS bit 5 reports the host enable ANDed with the physical enable switch instead of the register's own spi_enable state | killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| 389 | 179 | boundary | An over-range CYC_PER_STEP write saturates to the default ramp step length (16) instead of the maximum (64) | killed | threshold_writes_through_model, random_walk +1 |
| 390 | 179 | boundary | The MAX_ON upper clamp is tested against the minimum on-time instead of the safe maximum, so every legal in-range ceiling is forced up to the default | killed | threshold_writes_through_model, threshold_clamp_regions +6 |
| 391 | 179 | boundary | The MAX_ON lower clamp is tested against the default duty ceiling instead of the minimum on-time, so every ceiling below the default collapses to the minimum | killed | threshold_writes_through_model, threshold_clamp_regions +6 |
| 392 | 179 | boundary | The MAX_STRIKES lower clamp is tested against the default strike limit instead of 1, so a limit of 2 is forced to a single strike | killed | threshold_writes_through_model, threshold_clamp_regions +3 |
| 393 | 179 | boundary | The CYC_PER_STEP lower clamp is tested against the default step length instead of 1, so every step length below the default collapses to 1 | killed | threshold_clamp_regions |
| 394 | 179 | boundary | The TRIP_RUN lower clamp is tested against the default run threshold instead of 1, so any tighter threshold collapses to 1 | killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| 395 | 179 | boundary | The TRIP_SS lower clamp is tested against the default soft-start threshold instead of 1, so any tighter threshold collapses to 1 | killed | threshold_writes_through_model, random_walk +6 |
| 396 | 179 | field | Millisecond timestamp middle and top bytes are returned from each other's addresses | killed | a_time2_first_byte_live, watchdog_through_model, telemetry_through_model +6 |
| 397 | 179 | field | The fault record's cause byte and its timestamp low byte are returned from each other's addresses | killed | telemetry_through_model, random_walk +1 |
| 398 | 179 | field | TRIP_RUN and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 399 | 179 | field | PREV_PERIOD and FCOUNT_RUN telemetry sources are returned from each other's addresses | killed | telemetry_through_model, random_walk |
| 400 | 179 | field | clean_run_target is reassembled big-endian from the three CLEAN_RUN temp bytes instead of little-endian | killed | bank_writeback_while_running, random_walk +6 |
| 401 | 179 | missing_case | A validated transaction that only writes WRITE_KEY is treated as a threshold commit, so it clears write_rejected | killed | a_write_rejected_only_at_threshold_commit, key_only_commits_release_keys |
| 402 | 179 | missing_case | hiccup_any does not see a write to HICCUP_0 on its own, so a HICCUP_0-only transaction is not treated as a partial hiccup_base write | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| 403 | 179 | missing_case | clean_any does not see a write to CLEAN_RUN_0 on its own, so a CLEAN_RUN_0-only transaction is not treated as a partial clean_run_target write | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk |
| 404 | 179 | field | The top bytes of the live millisecond timestamp and of the fault record timestamp are returned from each other's addresses (0x1A and 0x20) | killed | a_time2_first_byte_live, watchdog_through_model, telemetry_through_model +6 |
| 405 | 181 | boundary | The hiccup lower clamp compares only the low two bytes of the staged base with the minimum cool-down, ignoring HICCUP_2 | killed | a_off_only_registers, random_walk, threshold_clamp_regions +6 |
| 406 | 181 | boundary | The clean-run lower clamp compares only the low two bytes of the staged target with the minimum, ignoring CLEAN_RUN_2 | killed | a_clean_run_clamped, random_walk, threshold_clamp_regions +6 |
| 407 | 181 | boundary | The bus-silence timeout is converted as if timestamp_ms counted seconds, so the watchdog limit becomes 5 ticks instead of 5000 ms | killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk +6 |
| 408 | 181 | boundary | The arm-expiry timer is compared against the watchdog's millisecond timeout constant (5000 clocks) instead of its own full count | killed | a_unlock_key_falls_known_ways, random_walk, arm_key_lapses +6 |
| 409 | 181 | missing_case | The hiccup_base completeness check also requires the neighbouring CYC_PER_STEP byte (0x57), as if it were a fourth hiccup byte | killed | a_write_rejected_matches_decision, random_walk, clean_run_alone_and_cut_frames |
| 410 | 181 | missing_case | clean_any also counts the CYC_PER_STEP dirty bit, as if 0x57 belonged to the clean-run group | killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| 411 | 181 | field | A validated CONTROL change commits bit 0 of the live wdata bus at integrity_OK instead of the staged intent en_pending_val | killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model, status_flags_in_long_writes +6 |
| 412 | 181 | priority | The physical enable switch is taken to beat a host disable by its level, so a keyed disable is dropped while en_switch is held high | killed | random_walk |
| 413 | 181 | field | The DISABLE_KEY readback echoes the magic key byte when armed instead of reporting the armed flag in bit 0 | survived |  |
| 414 | 185 | wrong_event | The arm-expiry timer advances on write strobes instead of on every clock, so an armed key lapses only after 65536 bus writes rather than 65536 clocks | killed | a_arm_timer_counts_while_armed, threshold_writes_through_model, bank_writeback_while_running +6 |
| 415 | 185 | field | STATUS bit 6 reports the watchdog-restored flag instead of the armed host-disable flag | killed | a_status_flag_bits, watchdog_through_model, random_walk +6 |
| 416 | 185 | missing_case | The partial hiccup_base rule only fires when the stale-plus-new staged bytes differ from the live value, so a partial write that happens to reassemble to the live value is accepted | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| 417 | 185 | field | The fault-record timestamp low byte gets the live-timestamp first-byte bypass copied from TIME_0, so a read starting at 0x1E returns the live millisecond counter | survived |  |
| 418 | 185 | boundary | bus_err_count saturates one count early, freezing at 0xFFFE instead of 0xFFFF | killed | a_bus_err_counts_one, bus_error_counter_saturates, bus_error_counter_full_range |
| 419 | 185 | missing_case | Threshold writes are staged only while the supervisor is in S_OFF, applying the S_OFF-only rule to the whole bank at staging time | killed | a_dirty_is_what_was_written, threshold_writes_through_model, bank_writeback_while_running +6 |
| 420 | 191 | missing_case | While the veto is held, only a CRC-validated SCRATCH heartbeat counts as watchdog proof of life; any other validated write (threshold, key, CONTROL) is ignored | killed | a_veto_write_remarks, random_walk, watchdog_proof_of_life_rejected_writes |
| 421 | 191 | missing_case | An accepted TRIP_SS write is silently dropped while the supervisor is in soft start, as if the soft-start threshold could not change during the ramp | killed | random_walk |
| 422 | 191 | missing_case | An accepted TRIP_RUN write is silently dropped while the converter is in S_RUN, as if the run threshold could not change under regulation | killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| 423 | 191 | missing_case | An accepted MAX_STRIKES write is silently dropped during a hiccup cool-down, as if the strike limit were frozen while strikes are being counted | killed | random_walk |
| 424 | 191 | field | FAULT_FLAGS packs cp/otp/uvlo into bits [7:5] instead of bits [2:0], with the zero padding at the bottom | killed | telemetry_through_model, random_walk |
| 425 | 191 | field | CONTROL readback places its four status bits in the upper nibble instead of bits [3:0] | killed | a_control_flag_bits, a_control_bits_by_source, scratch_through_model, threshold_writes_through_model +6 |
| 426 | 191 | wrong_event | The millisecond snapshot is taken when a write transaction validates instead of when a read transaction starts | killed | a_snapshot_takes_live_time, a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +6 |
| 427 | 193 | reset_init | The host-disable arming is consumed at the end of a transaction only if that transaction also staged a CONTROL change, so a transaction that writes only DISABLE_KEY leaves the disable armed | killed | a_no_state_survives_transaction, key_registers_read_in_short_key_frames, threshold_commit_with_disable_key_armed +3 |
| 428 | 193 | other | Writing the correct disable key while a disable is already armed toggles the arming off, as if DISABLE_KEY were a toggle rather than a level arm | survived |  |
| 429 | 193 | wrong_event | The live-counter bypass of the timestamp snapshot is keyed on the end of a read byte (rd_byte_done) instead of the first byte of the read (rd_first) | killed | a_time0_first_byte_live, a_time1_first_byte_live, timestamp_coherent_across_carry, time_first_byte_live_counter +6 |
| 430 | 193 | boundary | The TRIP_RUN upper clamp saturates at the register width (63) instead of the run-window depth WINDOW_RUN | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +1 |
| 431 | 193 | boundary | The TRIP_SS upper clamp saturates at the register width (63) instead of the soft-start window depth WINDOW_SS | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +1 |
| 432 | 193 | boundary | The MAX_ON clamp saturates at the on-time bus width (127) instead of the bootstrap-safe default ceiling, so it no longer clamps downward only | killed | a_thresholds_in_safe_range, random_walk, threshold_clamp_regions |
| 433 | 193 | boundary | The CYC_PER_STEP upper clamp saturates at the register width (127) instead of CYCLES_PER_STEP_MAX (64) | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +1 |
| 434 | 193 | boundary | The hiccup_base upper clamp saturates at the register width (2^20-1) instead of the 20 ms HICCUP_BASE_MAX_CLKS that the cool-down timer was sized for | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +3 |
| 435 | 193 | other | MAX_ON is committed through the ramp-step clamp (1..64) instead of the duty-ceiling clamp (MIN_ON_COUNTS..default), a copy-paste of the neighbouring line | killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +6 |
| 436 | 193 | other | CYC_PER_STEP is committed through the duty-ceiling clamp (MIN_ON_COUNTS..default) instead of the ramp-step clamp (1..64) | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +5 |
| 437 | 197 | missing_case | CAPABILITY leaves out bit 3 (Fault Record exists), though the fault record at 0x1D-0x20 is compiled in | killed | a_identity_bytes, read_identity_register, random_walk +6 |
| 438 | 197 | field | When the bank is unlocked, the WRITE_KEY readback echoes the magic key byte instead of reporting the armed flag in bit 0 | killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +3 |
| 439 | 197 | other | Writing the correct unlock key while the bank is already unlocked toggles the unlock off, as if WRITE_KEY were a toggle and not a level arm | killed | a_write_key_arms, a_write_key_wins_at_saturation, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +2 |
| 440 | 197 | missing_case | The fault-record clear fires only when a fault cause is logged, though the header says any read covering 0x20 clears the record | killed | a_fault_clear_exact, a_fault_clear_on_first_byte, scratch_through_model, threshold_writes_through_model +6 |
| 441 | 197 | boundary | The clean_run_target write-back test compares only the staged bits that fit in the register, so a staged value that differs from the live one only above bit CLEAN_RUN_W-1 counts as a write-back | killed | a_write_rejected_matches_decision, off_only_change_per_register |
| 442 | 197 | missing_case | CAPABILITY leaves out bit 5 (bus error counter present), though the bus error counter at 0x1B-0x1C is compiled in | killed | a_identity_bytes, read_identity_register, random_walk +6 |
| 443 | 197 | field | TRIP_RUN readback returns the staged temp_trip_run instead of the committed, clamped trip_run | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 444 | 197 | boundary | The threshold unlock is treated as already lapsed on the clock the arm-expiry timer saturates, so a commit landing on that clock is rejected although the key is still armed | killed | a_commit_at_saturation_accepted, a_write_rejected_matches_decision, threshold_commit_on_saturating_clock |
| 445 | 205 | missing_case | FAULT_FLAGS also reports the SCR latch_state in bit 3, as if the latch were one of the fault flag sources, though latch_state belongs in STATUS only | killed | telemetry_through_model, random_walk |
| 446 | 205 | missing_case | A CONTROL enable write is honoured only when the disable key is armed, so enabling is keyed like disabling instead of taking one write | killed | a_control_enable_write_pends, control_writes_through_model, random_walk +6 |
| 447 | 205 | field | CAPABILITY leaves out bit 4 (timestamp counter present), though the millisecond timestamp at 0x18-0x1A is compiled in | killed | a_identity_bytes, read_identity_register, random_walk +6 |
| 448 | 205 | field | CAPABILITY leaves out bit 2 (thresholds writable), though the keyed threshold bank at 0x50-0x5A accepts commits | killed | a_identity_bytes, read_identity_register, random_walk +6 |
| 449 | 205 | missing_case | MAX_ON is counted as an S_OFF-only register in the change test, so changing the duty ceiling outside S_OFF rejects the whole threshold transaction | killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| 450 | 205 | missing_case | MAX_STRIKES is counted as an S_OFF-only register in the change test, so changing the strike limit outside S_OFF rejects the whole threshold transaction | killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| 451 | 205 | wrong_event | The millisecond snapshot is taken only when a read transaction starts inside the timestamp range 0x18-0x1A, not at the start of any read | killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +6 |
| 452 | 207 | field | TRIP_SS readback returns the staged temp_trip_ss instead of the committed, clamped trip_ss | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 453 | 207 | field | MAX_STRIKES readback returns the staged temp_max_strk instead of the committed, clamped strike limit | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 454 | 207 | field | HICCUP_1 readback returns the staged hiccup temp byte instead of the middle byte of the committed hiccup_base | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 455 | 207 | field | CLEAN_RUN_0 readback returns the staged clean-run temp byte instead of the low byte of the committed clean_run_target | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 456 | 207 | field | The read-only bus error counter is cleared by a host write to BUS_ERR_L, though only rst_n may clear it | killed | a_bus_err_moves_only_on_abort, random_walk, keys_armed_then_aborted +1 |
| 457 | 207 | field | STATUS bit 7 (write_rejected) is treated as write-1-to-clear: any write strobe to STATUS clears it, though only an accepted threshold commit may | killed | a_write_rejected_only_at_threshold_commit, random_walk, status_flags_in_long_writes +6 |
| 458 | 207 | field | CONTROL bit 3 (wd_restored) is made host-clearable: a CONTROL write with bit 3 set clears it, before validation and without a host disable | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 459 | 207 | field | CAPABILITY also sets bit 1, which the map marks RESERVED, as if every feature bit [5:0] were present | killed | a_identity_bytes, read_identity_register, random_walk +6 |
| 460 | 207 | field | STATUS bit 2 reports power-good inverted, as if pgood were an active-low PGOOD pin | killed | scratch_through_model, threshold_writes_through_model +6 |
| 461 | 207 | field | FAULT_FLAGS bit 0 reports uvlo_state inverted, as if the input meant 'supply above UVLO' rather than 'undervoltage' | killed | scratch_through_model, threshold_writes_through_model +6 |
| 462 | 207 | wrong_event | S_OFF-only registers are treated as changeable while the physical enable switch is off, instead of while the supervisor is in S_OFF | killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +6 |
| 463 | 207 | wrong_event | The millisecond snapshot is skipped when a read starts at TIME_0, on the belief that TIME_0's live-counter bypass covers that case | killed | a_snapshot_takes_live_time, timestamp_coherent_across_carry, time_first_byte_live_counter +4 |
| 464 | 209 | field | TRIP_SS and MAX_STRIKES writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| 465 | 209 | field | MAX_ON and HICCUP_0 writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| 466 | 209 | field | HICCUP_2 and CYC_PER_STEP writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| 467 | 209 | field | TRIP_SS and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 468 | 209 | field | The middle bytes of hiccup_base and clean_run_target are read back from each other's addresses | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 469 | 209 | field | The low bytes of the live millisecond timestamp snapshot and the fault-record timestamp are read back from each other's addresses | killed | watchdog_through_model, telemetry_through_model +6 |
| 470 | 209 | field | The 5-bit fault cause is returned left-justified in FAULT_CAUSE bits [7:3] instead of right-justified in bits [4:0] | killed | telemetry_through_model, random_walk |
| 471 | 209 | missing_case | An accepted MAX_STRIKES write below the present strike level is silently dropped, as if lowering the limit under a live strike count were unsafe | killed | random_walk |
| 472 | 209 | wrong_event | bus_err_count counts every write transaction that ends (validated or aborted), not only failed ones | killed | a_bus_err_moves_only_on_abort, write_scratch_read_back, bad_crc_write_rejected +6 |
| 473 | 211 | missing_case | A rejected threshold transaction still commits a fully written clean_run_target, so all-or-nothing has a hole for the clean-run length that bypasses both the key and the S_OFF-only rule | killed | a_off_only_registers, a_rejected_commit_changes_nothing, random_walk, control_flags_in_long_writes +7 |
| 474 | 211 | missing_case | A watchdog release of the veto is recorded in wd_restored only while the physical enable switch is off, as if a held switch rather than the watchdog had restored the converter | killed | a_watchdog_restores, random_walk |
| 475 | 211 | missing_case | The S_OFF-only rule is applied at staging time: outside S_OFF, writes to HICCUP, CYC_PER_STEP and CLEAN_RUN are dropped without being staged, instead of being checked at commit | killed | a_dirty_is_what_was_written, threshold_writes_through_model, bank_writeback_while_running +6 |
| 476 | 211 | field | CONTROL bit 1 (disable armed, read-only status) is treated as writable, so writing it arms the host disable without DISABLE_KEY | killed | a_pending_disable_needs_key, a_control_clear_bit_ignored_without_key, random_walk, control_value_bits |
| 477 | 211 | reset_init | write_rejected is also cleared by a rise of the physical enable switch, though only an accepted threshold commit may clear it | killed | a_write_rejected_only_at_threshold_commit, random_walk |
| 478 | 211 | field | The HICCUP_2 readback returns the top bits of hiccup_base left-justified in the byte instead of right-justified, so it no longer matches the little-endian write layout | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 479 | 213 | missing_case | The read-start snapshot refreshes only the low two bytes of the millisecond counter, so the snapshot's top byte (TIME_2) is never updated after reset | killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +6 |
| 480 | 213 | missing_case | DISABLE_KEY accepts either magic byte, so writing the threshold unlock value 0xA7 there also arms the host disable | killed | a_disable_key_rises_only_on_key, a_wrong_disable_key_disarms, disable_key_register_refuses_write_key |
| 481 | 213 | missing_case | WRITE_KEY accepts either magic byte, so writing the disable key value 0xD1 there also unlocks the threshold bank | killed | a_unlock_key_rises_only_on_key, a_wrong_write_key_relocks, write_key_register_refuses_disable_key |
| 482 | 213 | other | The 'DOWNWARD ONLY' rule for MAX_ON is misread as 'may only lower the present limit': an accepted MAX_ON write that would raise max_on_limit is silently dropped | killed | random_walk, threshold_clamp_regions +1 |
| 483 | 213 | other | The 'DOWNWARD ONLY' clamp rule for MAX_STRIKES is misread as 'the strike limit may only be lowered': an accepted write raising max_strikes is dropped | killed | threshold_writes_through_model, random_walk +2 |
| 484 | 213 | missing_case | SCRATCH is treated as part of the locked bank: a validated SCRATCH write commits only if the threshold unlock key is armed | killed | a_scratch_commits_latest, write_scratch_read_back, bad_crc_write_rejected +6 |
| 485 | 213 | missing_case | A SCRATCH-only validated transaction is evaluated as a threshold transaction, so it sets or clears write_rejected | killed | a_write_rejected_only_at_threshold_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| 486 | 221 | field | FAULT_FLAGS bit 1 reports otp_state inverted, as if the over-temperature input were an active-low OT_N pin | killed | scratch_through_model, threshold_writes_through_model +6 |
| 487 | 221 | field | STATUS bit 3 reports the SCR latch state inverted, as if latch_state were an active-low latch-ok signal | killed | scratch_through_model, threshold_writes_through_model +6 |
| 488 | 221 | field | STATUS bit 7 ORs in the live threshold_reject verdict instead of reporting only the flag latched at the last threshold commit | killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| 489 | 221 | missing_case | An unarmed CONTROL write with bit 0 clear is not fully ignored: it overwrites the pending intent value with 'disable', so an enable already pending in the transaction becomes an unkeyed disable | killed | a_pending_disable_needs_key, a_control_clear_bit_ignored_without_key, key_and_control_flags_third_pass, control_writes_order_in_one_transaction +1 |
| 490 | 221 | field | The CLEAN_RUN_2 readback returns the top bits of clean_run_target left-justified in the byte instead of right-justified, so it no longer matches the little-endian write layout | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 491 | 223 | field | STATUS bit 4 reports the physical enable switch inverted, as if en_switch were an active-low EN_N pin | killed | scratch_through_model, threshold_writes_through_model +6 |
| 492 | 223 | field | FAULT_FLAGS bit 2 reports cp_state inverted, as if the charge-pump input were an active-low 'charge pump OK' signal | killed | scratch_through_model, threshold_writes_through_model +6 |
| 493 | 223 | field | CONTROL bit 0 reports the host veto (disabled) instead of the live enable state | killed | a_control_flag_bits, a_control_bits_by_source, scratch_through_model, threshold_writes_through_model +6 |
| 494 | 223 | boundary | The TRIP_RUN zero test looks only at the bits that fit in the register, so an over-range byte whose low TRIP_W bits are zero is treated as a zero write | killed | a_trip_run_clamped_full_width, clamp_over_range_low_bits_small |
| 495 | 223 | boundary | The TRIP_SS zero test looks only at the bits that fit in the register, so an over-range byte with zero low bits collapses to 1 instead of saturating to the soft-start window depth | killed | a_trip_ss_clamped_full_width, clamp_over_range_low_bits_small |
| 496 | 223 | boundary | The MAX_STRIKES zero test looks at the 2-bit strike width only, so an over-range write that is a multiple of 4 is treated as zero and becomes a single strike | killed | random_walk, threshold_clamp_regions |
| 497 | 223 | boundary | The CYC_PER_STEP zero test looks only at the register-width bits, so a write of 0x80 is taken as zero and gives the fastest ramp instead of the maximum step length | killed | a_cyc_step_clamped_full_width, clamp_over_range_low_bits_small |
| 498 | 223 | boundary | The hiccup lower clamp tests only the bits that fit in hiccup_base, so an over-range base whose low bits are small collapses to the minimum cool-down instead of saturating to the maximum | killed | a_hiccup_clamped_full_width, clamp_over_range_low_bits_small |
| 499 | 223 | boundary | The clean-run lower clamp tests only the bits that fit in clean_run_target, so an over-range target whose low bits are small collapses to the minimum instead of saturating to the counter maximum | killed | a_clean_run_clamped, threshold_clamp_regions, threshold_clamp_mid_regions |
| 500 | 231 | protocol | An aborted (bad-CRC) transaction clears the committed SCRATCH byte instead of only discarding the staged scratch_temp | killed | a_live_regs_move_only_on_commit, bad_crc_write_rejected, scratch_through_model +6 |
| 501 | 231 | reset_init | The bus error counter is cleared when the bus-silence watchdog releases the veto, as if the release were a recovery reset, though only rst_n may clear it | killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, watchdog_through_model, random_walk +2 |
| 502 | 231 | reset_init | write_rejected is cleared when the bus-silence watchdog releases the veto, though only an accepted threshold commit may clear it | killed | a_write_rejected_only_at_threshold_commit, random_walk, reset_mid_transaction_reg_file +2 |
| 503 | 231 | missing_case | hiccup_any leaves out the middle byte (HICCUP_1), so a transaction that writes only HICCUP_1 is not seen as touching hiccup_base | survived |  |
| 504 | 231 | missing_case | clean_any leaves out the middle byte (CLEAN_RUN_1), so a transaction that writes only CLEAN_RUN_1 is not seen as touching clean_run_target | survived |  |
| 505 | 237 | field | The CONTROL write decodes the enable request from bit 5, where STATUS reports spi_enable, instead of from CONTROL bit 0 | killed | a_control_enable_write_pends, a_pending_disable_needs_key, control_writes_through_model, random_walk +7 |
| 506 | 237 | field | The DISABLE_KEY readback puts the armed flag in bit 6, its STATUS position, instead of in bit 0 as WRITE_KEY does | survived |  |
| 507 | 237 | boundary | A MAX_STRIKES write is staged with only its low STRIKE_W bits, so an over-range limit wraps before the downward-only clamp sees it | killed | random_walk, threshold_clamp_regions |
| 508 | 237 | wrong_event | A rise of the physical enable switch also pulses fault_reg_read_done, as if a physical re-enable began a new fault episode, so the fault record is cleared without the host reading it | killed | a_fault_clear_exact, control_writes_through_model, random_walk +4 |
| 509 | 237 | reset_init | The bus error counter is cleared by a rise of the physical enable switch, as if a physical re-enable were a recovery reset, though only rst_n may clear it | killed | a_bus_err_moves_only_on_abort, control_writes_through_model, random_walk |
| 510 | 241 | other | The CYC_PER_STEP write-back test compares the staged ramp step with the neighbouring live duty ceiling (max_on_limit) instead of the live cycles_per_step | killed | a_trip_run_clamped_full_width, a_write_rejected_matches_decision, bank_writeback_while_running, random_walk +4 |
| 511 | 241 | protocol | The fault-record clear is keyed on the address after the record's top byte (0x21), as if addr had already advanced past the byte when rd_byte_done fires | killed | a_fault_clear_exact, a_fault_clear_on_first_byte, scratch_through_model, threshold_writes_through_model +6 |
| 512 | 241 | wrong_event | write_rejected is cleared by the WRITE_KEY write strobe, as if arming the unlock key started a fresh attempt, instead of only by an accepted threshold commit | killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +6 |
| 513 | 243 | field | The read-start snapshot freezes the fault-record timestamp (fault_time) instead of the free-running millisecond counter | killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +6 |
| 514 | 243 | field | STATUS bit 5 reports the host veto (spi_enable low) instead of the live host enable state | killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| 515 | 243 | field | STATUS bit 7 is reported as 'last threshold commit accepted' (inverted write_rejected) instead of the rejection flag | killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| 516 | 243 | wrong_event | write_rejected is also set by an aborted (bad-CRC) transaction that had staged threshold writes, mixing up a failed frame with a refused threshold write | killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, random_walk |
| 517 | 243 | missing_case | A TRIP_RUN write is marked dirty only when it differs from the committed trip_run, so writing back the present value is not counted as a threshold write | killed | a_dirty_is_what_was_written, threshold_writes_through_model, bank_writeback_while_running +6 |
| 518 | 245 | field | CONTROL bit 0 reports the physical enable switch level instead of the register's own live host enable state (spi_enable) | killed | a_control_flag_bits, a_control_bits_by_source, scratch_through_model, threshold_writes_through_model +6 |
| 519 | 245 | missing_case | The threshold staging decoder looks only at the offset within a bank (addr[3:0]), so writes to SCRATCH, STATUS, DISABLE_KEY, CONTROL and other low addresses alias onto the threshold temp registers | killed | a_dirty_is_what_was_written, a_trip_ss_clamped_full_width, write_scratch_read_back, bad_crc_write_rejected +7 |
| 520 | 245 | boundary | The arm-expiry timer saturates at all ones like bus_err_count instead of wrapping, so a key re-armed on the expiry clock finds the timer already expired | killed | a_rearm_at_saturation_fresh_timer, write_key_on_saturating_clock, disable_key_on_saturating_clock |
| 521 | 253 | missing_case | hiccup_base counts as complete once its first byte (HICCUP_0) is written, as if a write to byte 0 meant the auto-increment would cover bytes 1 and 2 | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +3 |
| 522 | 253 | missing_case | clean_run_target counts as complete once its first byte (CLEAN_RUN_0) is written, as if byte 0 meant the whole register would follow | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| 523 | 253 | field | The 2-bit strike level is returned left-justified in STRIKE_LEVEL bits [7:6] instead of right-justified in bits [1:0] | killed | telemetry_through_model, random_walk |
| 524 | 253 | field | The 5-bit run-fault count is returned left-justified in FCOUNT_RUN bits [7:3] instead of right-justified in bits [4:0] | killed | telemetry_through_model, random_walk |
| 525 | 253 | wrong_event | Writing the correct DISABLE_KEY queues a host disable itself, as if the key were the disable command, instead of only arming the next CONTROL write | killed | a_pending_disable_needs_key, control_writes_through_model, watchdog_through_model +6 |
| 526 | 253 | field | The 6-bit soft-start fault count is returned left-justified in FCOUNT_SS bits [7:2] instead of right-justified in bits [5:0] | killed | telemetry_through_model, random_walk |
| 527 | 253 | field | The 6-bit committed TRIP_RUN threshold is read back left-justified in bits [7:2] instead of right-justified | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 528 | 255 | other | An armed CONTROL disable is treated as a toggle of the live enable state, so a keyed disable sent while the veto is already held re-enables the converter | killed | a_control_disable_write_keyed, a_honoured_disable_replaces_enable, random_walk, watchdog_expires_with_disable_pending +6 |
| 529 | 255 | sequencing | The bus-silence watchdog release goes through the deferred CONTROL path (en_pending) like a host enable, so it takes effect only at the next CRC-validated write | killed | a_watchdog_restores, a_wd_release_keeps_pending_state, watchdog_through_model, random_walk +10 |
| 530 | 255 | boundary | A TRIP_RUN write is staged with only its low TRIP_W bits, so an over-range threshold wraps before the run-window clamp sees it | killed | a_trip_run_clamped_full_width, random_walk, clamp_over_range_low_bits_small |
| 531 | 255 | boundary | A TRIP_SS write is staged with only its low TRIP_W bits, so an over-range soft-start threshold wraps before the soft-start clamp sees it | killed | a_trip_ss_clamped_full_width, random_walk, clamp_over_range_low_bits_small |

Rejected by the gate in step 1 (3):

- TIME_1 is read from the live millisecond counter instead of the read-transaction snapshot - **make lint already catches it: make lint: UNUSEDSIGNAL**
- STATUS bits 7 and 6 carry disable_armed and write_rejected in swapped positions - **the same edit as reg_file.540.CCS.1**
- Watchdog elapsed time is measured from the read snapshot instead of the live millisecond counter - **the same edit as reg_file.343.SIB.1**

Rejected by the gate in step 2 (1):

- A physical enable-switch rise clears wd_restored as if the host had re-commanded the state - **the same edit as reg_file.1013.AIM.34**

Rejected by the gate in step 3 (3):

- A disable via CONTROL is honoured when the threshold unlock is armed rather than when the disable key is armed - **the same edit as reg_file.964.SIB.1**
- Partial-write rule for clean_run_target tests the hiccup completeness flag instead of the clean-run one - **the same edit as reg_file.805.SIB.4**
- SCRATCH readback returns the staged scratch_temp rather than the committed scratch_r - **the same edit as reg_file.533.SIB.1**

Rejected by the gate in step 4 (3):

- A CONTROL enable write drops the threshold unlock instead of the disable arming - **the same edit as reg_file.960.SIB.1**
- MAX_STRIKES commit takes its value from the MAX_ON staging register - **the same edit as reg_file.870.SIB.1**
- STRIKE_LEVEL telemetry returns the committed strike limit instead of the live strike level - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 5 (2):

- STATUS bit 6 reports the threshold unlock armed flag instead of the disable armed flag - **the same edit as reg_file.541.SIB.1**
- Fault record timestamp byte 0 is read from the millisecond snapshot instead of the frozen fault_time - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 8 (1):

- An over-range hiccup base saturates to the minimum cool-down clocks instead of the maximum - **the same edit as reg_file.490.AIM.47**

Rejected by the gate in step 9 (3):

- TRIP_RUN clamp tests the value truncated to the register width instead of the full written byte - **make lint already catches it: make lint: UNUSEDSIGNAL**
- MAX_STRIKES clamp tests the value truncated to the 2-bit strike width instead of the full written byte - **make lint already catches it: make lint: CMPCONST, UNUSEDSIGNAL**
- TRIP_SS clamp tests the value truncated to the register width instead of the full written byte - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 10 (3):

- Staged-threshold dirty bits are consumed only on integrity_OK and survive a txn_abort - **the same edit as reg_file.636.CTD.1**
- Staged-threshold dirty bits are discarded only on txn_abort and are not consumed by a successful commit - **the same edit as reg_file.636.CTD.2**
- The arm-expiry timer runs only for an armed host disable, so an armed threshold unlock never times out - **the same edit as reg_file.920.CTD.2**

Rejected by the gate in step 11 (2):

- The VERSION register returns the PMIC identity byte instead of the version byte - **the same edit as reg_file.531.SIB.1**
- wd_restored is cleared by any committing CONTROL change, including an enable, not only a host-commanded disable - **the same edit as reg_file.1012.CTD.3**

Rejected by the gate in step 15 (2):

- Watchdog proof-of-life mark is taken from the read-transaction snapshot instead of the live millisecond counter - **the same edit as reg_file.324.SIB.1**
- The 'a threshold was written' test ignores the CLEAN_RUN dirty bits, so a CLEAN_RUN-only transaction is neither committed nor flagged - **the same edit as reg_file.854.AIM.26**

Rejected by the gate in step 17 (3):

- trip_ss is committed on the TRIP_RUN dirty bit instead of its own TRIP_SS dirty bit - **the same edit as reg_file.869.BSL.1**
- max_strikes is committed on the MAX_ON dirty bit instead of the MAX_STRIKES dirty bit - **the same edit as reg_file.870.BSL.2**
- clean_run_target is committed when hiccup_base bytes were written rather than when clean-run bytes were written - **the same edit as reg_file.874.SIB.2**

Rejected by the gate in step 19 (1):

- FCOUNT_RUN and FCOUNT_SS return each other's counter via a different pair edit shape - **the same edit as reg_file.552.AIM.59**

Rejected by the gate in step 20 (3):

- A HICCUP_0 write sets the HICCUP_1 dirty bit, so byte 0 is never recorded as written - **the same edit as reg_file.677.BSL.2**
- A CLEAN_RUN_2 write sets the CLEAN_RUN_1 dirty bit, so the top byte is never recorded as written - **the same edit as reg_file.719.BSL.2**
- A CLEAN_RUN_0 write sets the CYC_PER_STEP dirty bit instead of the CLEAN_RUN byte-0 bit - **the same edit as reg_file.705.BSL.1**

Rejected by the gate in step 26 (2):

- TRIP_SS and MAX_STRIKES writes are staged into each other's temp register (non-adjacent pair) while their dirty bits stay put - **the lines it replaces are not in the file**
- The fault record is cleared when the live timestamp's top byte (0x1A) is read, instead of when the fault record's top byte (0x20) is read - **the same edit as reg_file.260.SIB.2**

Rejected by the gate in step 27 (1):

- A write to DISABLE_KEY also cancels a pending SCRATCH write staged earlier in the transaction - **the lines it replaces are not in the file**

Rejected by the gate in step 169 (3):

- TRIP_RUN is committed straight from the staged byte, without going through the run-window clamp - **make lint already catches it: make lint: UNUSEDSIGNAL**
- TRIP_SS is committed straight from the staged byte, without going through the soft-start clamp - **make lint already catches it: make lint: UNUSEDSIGNAL**
- MAX_ON is committed straight from the staged byte, so the bootstrap-safe duty ceiling clamp is never applied - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 209 (2):

- STATUS bit 4 reports the one-clock enable-switch rising-edge pulse instead of the debounced switch level - **make lint already catches it: make lint: UNUSEDSIGNAL**
- The fault-record clear is taken on the first byte of a read transaction at 0x20 instead of when the 0x20 byte has been clocked out - **make lint already catches it: make lint: UNUSEDSIGNAL**

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `reg_file.111.CST.1` | localparam ADDR_PMIC_ID: 7'h00 -> 7'h1 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.112.CST.1` | localparam ADDR_VERSION: 7'h01 -> 7'h0 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.112.CST.2` | localparam ADDR_VERSION: 7'h01 -> 7'h2 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.113.CST.1` | localparam ADDR_CAPABILITY: 7'h02 -> 7'h1 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.113.CST.2` | localparam ADDR_CAPABILITY: 7'h02 -> 7'h3 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.114.CST.1` | localparam ADDR_SCRATCH: 7'h03 -> 7'h2 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.114.CST.2` | localparam ADDR_SCRATCH: 7'h03 -> 7'h4 | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.117.CST.1` | localparam ADDR_STATUS: 7'h10 -> 7'h11 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.117.CST.2` | localparam ADDR_STATUS: 7'h10 -> 7'hF | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.118.CST.1` | localparam ADDR_FAULT_FLAGS: 7'h11 -> 7'h10 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.118.CST.2` | localparam ADDR_FAULT_FLAGS: 7'h11 -> 7'h12 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.119.CST.1` | localparam ADDR_STRIKE_LEVEL: 7'h12 -> 7'h11 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.119.CST.2` | localparam ADDR_STRIKE_LEVEL: 7'h12 -> 7'h13 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.120.CST.1` | localparam ADDR_DUTY_COUNT: 7'h13 -> 7'h12 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.120.CST.2` | localparam ADDR_DUTY_COUNT: 7'h13 -> 7'h14 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.121.CST.1` | localparam ADDR_PREV_PERIOD: 7'h14 -> 7'h13 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.121.CST.2` | localparam ADDR_PREV_PERIOD: 7'h14 -> 7'h15 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.122.CST.1` | localparam ADDR_FCOUNT_RUN: 7'h15 -> 7'h14 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.122.CST.2` | localparam ADDR_FCOUNT_RUN: 7'h15 -> 7'h16 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.123.CST.1` | localparam ADDR_FCOUNT_SS: 7'h16 -> 7'h15 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.123.CST.2` | localparam ADDR_FCOUNT_SS: 7'h16 -> 7'h17 | 35:killed | a_unmapped_reads_zero, telemetry_through_model, random_walk |
| `reg_file.124.CST.1` | localparam ADDR_TIME_0: 7'h18 -> 7'h17 | 35:killed | a_unmapped_reads_zero, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.124.CST.2` | localparam ADDR_TIME_0: 7'h18 -> 7'h19 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.125.CST.1` | localparam ADDR_TIME_1: 7'h19 -> 7'h18 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.125.CST.2` | localparam ADDR_TIME_1: 7'h19 -> 7'h1A | 35:lint | make lint: CASEOVERLAP |
| `reg_file.126.CST.1` | localparam ADDR_TIME_2: 7'h1A -> 7'h19 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.126.CST.2` | localparam ADDR_TIME_2: 7'h1A -> 7'h1B | 35:lint | make lint: CASEOVERLAP |
| `reg_file.127.CST.1` | localparam ADDR_BUS_ERR_L: 7'h1B -> 7'h1A | 35:lint | make lint: CASEOVERLAP |
| `reg_file.127.CST.2` | localparam ADDR_BUS_ERR_L: 7'h1B -> 7'h1C | 35:lint | make lint: CASEOVERLAP |
| `reg_file.128.CST.1` | localparam ADDR_BUS_ERR_H: 7'h1C -> 7'h1B | 35:lint | make lint: CASEOVERLAP |
| `reg_file.128.CST.2` | localparam ADDR_BUS_ERR_H: 7'h1C -> 7'h1D | 35:lint | make lint: CASEOVERLAP |
| `reg_file.132.CST.1` | localparam ADDR_FAULT_CAUSE: 7'h1D -> 7'h1C | 35:lint | make lint: CASEOVERLAP |
| `reg_file.132.CST.2` | localparam ADDR_FAULT_CAUSE: 7'h1D -> 7'h1E | 35:lint | make lint: CASEOVERLAP |
| `reg_file.133.CST.1` | localparam ADDR_FTIME_0: 7'h1E -> 7'h1D | 35:lint | make lint: CASEOVERLAP |
| `reg_file.133.CST.2` | localparam ADDR_FTIME_0: 7'h1E -> 7'h1F | 35:lint | make lint: CASEOVERLAP |
| `reg_file.134.CST.1` | localparam ADDR_FTIME_1: 7'h1F -> 7'h1E | 35:lint | make lint: CASEOVERLAP |
| `reg_file.134.CST.2` | localparam ADDR_FTIME_1: 7'h1F -> 7'h20 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.135.CST.1` | localparam ADDR_FTIME_2: 7'h20 -> 7'h1F | 35:lint | make lint: CASEOVERLAP |
| `reg_file.135.CST.2` | localparam ADDR_FTIME_2: 7'h20 -> 7'h21 | 35:killed | a_fault_clear_exact, a_unmapped_reads_zero, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.140.CST.1` | localparam ADDR_DISABLE_KEY: 7'h40 -> 7'h3F | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.140.CST.2` | localparam ADDR_DISABLE_KEY: 7'h40 -> 7'h41 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.141.CST.1` | localparam ADDR_CONTROL: 7'h41 -> 7'h40 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.141.CST.2` | localparam ADDR_CONTROL: 7'h41 -> 7'h42 | 35:killed | a_unmapped_reads_zero, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.144.CST.1` | localparam ADDR_WRITE_KEY: 7'h4F -> 7'h4E | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.144.CST.2` | localparam ADDR_WRITE_KEY: 7'h4F -> 7'h50 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.147.CST.1` | localparam ADDR_TRIP_RUN: 7'h50 -> 7'h4F | 35:lint | make lint: CASEOVERLAP |
| `reg_file.147.CST.2` | localparam ADDR_TRIP_RUN: 7'h50 -> 7'h51 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.148.CST.1` | localparam ADDR_TRIP_SS: 7'h51 -> 7'h50 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.148.CST.2` | localparam ADDR_TRIP_SS: 7'h51 -> 7'h52 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.149.CST.1` | localparam ADDR_MAX_STRIKES: 7'h52 -> 7'h51 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.149.CST.2` | localparam ADDR_MAX_STRIKES: 7'h52 -> 7'h53 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.150.CST.1` | localparam ADDR_MAX_ON: 7'h53 -> 7'h52 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.150.CST.2` | localparam ADDR_MAX_ON: 7'h53 -> 7'h54 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.151.CST.1` | localparam ADDR_HICCUP_0: 7'h54 -> 7'h53 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.151.CST.2` | localparam ADDR_HICCUP_0: 7'h54 -> 7'h55 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.152.CST.1` | localparam ADDR_HICCUP_1: 7'h55 -> 7'h54 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.152.CST.2` | localparam ADDR_HICCUP_1: 7'h55 -> 7'h56 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.153.CST.1` | localparam ADDR_HICCUP_2: 7'h56 -> 7'h55 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.153.CST.2` | localparam ADDR_HICCUP_2: 7'h56 -> 7'h57 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.154.CST.1` | localparam ADDR_CYC_PER_STEP: 7'h57 -> 7'h56 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.154.CST.2` | localparam ADDR_CYC_PER_STEP: 7'h57 -> 7'h58 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.155.CST.1` | localparam ADDR_CLEAN_RUN_0: 7'h58 -> 7'h57 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.155.CST.2` | localparam ADDR_CLEAN_RUN_0: 7'h58 -> 7'h59 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.156.CST.1` | localparam ADDR_CLEAN_RUN_1: 7'h59 -> 7'h58 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.156.CST.2` | localparam ADDR_CLEAN_RUN_1: 7'h59 -> 7'h5A | 35:lint | make lint: CASEOVERLAP |
| `reg_file.157.CST.1` | localparam ADDR_CLEAN_RUN_2: 7'h5A -> 7'h59 | 35:lint | make lint: CASEOVERLAP |
| `reg_file.157.CST.2` | localparam ADDR_CLEAN_RUN_2: 7'h5A -> 7'h5B | 35:killed | a_unmapped_reads_zero, thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.165.AIM.437` | CAPABILITY leaves out bit 3 (Fault Record exists), though the fault record at 0x1D-0x20 is compiled in | 198:killed | a_identity_bytes, read_identity_register, random_walk +6 |
| `reg_file.165.AIM.442` | CAPABILITY leaves out bit 5 (bus error counter present), though the bus error counter at 0x1B-0x1C is compiled in | 198:killed | a_identity_bytes, read_identity_register, random_walk +6 |
| `reg_file.165.AIM.447` | CAPABILITY leaves out bit 4 (timestamp counter present), though the millisecond timestamp at 0x18-0x1A is compiled in | 206:killed | a_identity_bytes, read_identity_register, random_walk +6 |
| `reg_file.165.AIM.448` | CAPABILITY leaves out bit 2 (thresholds writable), though the keyed threshold bank at 0x50-0x5A accepts commits | 206:killed | a_identity_bytes, read_identity_register, random_walk +6 |
| `reg_file.165.AIM.459` | CAPABILITY also sets bit 1, which the map marks RESERVED, as if every feature bit [5:0] were present | 208:killed | a_identity_bytes, read_identity_register, random_walk +6 |
| `reg_file.165.CST.1` | localparam CAPABILITY_VAL: 8'b0011_1101 -> 8'b111100 | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.165.CST.2` | localparam CAPABILITY_VAL: 8'b0011_1101 -> 8'b111110 | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.174.CST.1` | localparam WD_TIMEOUT_MS: 5000 -> 4999 | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk |
| `reg_file.174.CST.2` | localparam WD_TIMEOUT_MS: 5000 -> 5001 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.260.AIM.10` | Fault record clear also fires on a write strobe at 0x20, not only on a read byte leaving 0x20 | 35:killed | a_fault_clear_exact, fault_record_clear_pulse, random_walk |
| `reg_file.260.AIM.209` | The fault record is also cleared at the start of a read transaction that begins at 0x20, not only after the 0x20 byte is delivered | 35:killed | a_fault_clear_exact, fault_record_clear_pulse |
| `reg_file.260.AIM.316` | The fault record is not cleared when 0x20 is the first byte of its read transaction, so a one-byte read of 0x20 alone no longer clears it | 35:survived |  |
| `reg_file.260.AIM.371` | The fault-record clear fires on a read byte at any address from 0x20 upward, not only on the top byte of the record | 168:killed | a_fault_clear_exact, thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.260.AIM.440` | The fault-record clear fires only when a fault cause is logged, though the header says any read covering 0x20 clears the record | 198:killed | a_fault_clear_exact, a_fault_clear_on_first_byte, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.260.AIM.508` | A rise of the physical enable switch also pulses fault_reg_read_done, as if a physical re-enable began a new fault episode, so the fault record is cleared without the host reading it | 238:killed | a_fault_clear_exact, control_writes_through_model, random_walk +4 |
| `reg_file.260.AIM.511` | The fault-record clear is keyed on the address after the record's top byte (0x21), as if addr had already advanced past the byte when rd_byte_done fires | 242:killed | a_fault_clear_exact, a_fault_clear_on_first_byte, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.260.AIM.81` | The fault record is cleared when its first byte (cause) leaves, not when the top timestamp byte leaves | 35:killed | a_fault_clear_exact, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.260.CTD.1` | drop the term 'rd_byte_done' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.260.CTD.2` | drop the term '(addr == ADDR_FTIME_2)' | 35:killed | a_fault_clear_exact, read_identity_register, write_scratch_read_back +6 |
| `reg_file.260.CTN.1` | negate the term 'rd_byte_done' | 35:killed | a_fault_clear_exact, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.260.CTN.2` | negate the term '(addr == ADDR_FTIME_2)' | 35:killed | a_fault_clear_exact, read_identity_register, write_scratch_read_back +6 |
| `reg_file.260.LCR.1` | && -> \|\| | 35:killed | a_fault_clear_exact, read_identity_register, write_scratch_read_back +6 |
| `reg_file.260.ROR.1` | == -> != | 35:killed | a_fault_clear_exact, read_identity_register, write_scratch_read_back +6 |
| `reg_file.260.SDL.1` | delete 'fault_reg_read_done = rd_byte_done && (addr == ADDR_FTIME_2)' | 35:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `reg_file.260.SIB.1` | ADDR_FTIME_2 -> ADDR_HICCUP_2 | 35:killed | a_fault_clear_exact, thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.260.SIB.2` | ADDR_FTIME_2 -> ADDR_TIME_2 | 35:killed | a_fault_clear_exact, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.260.STK.1` | fault_reg_read_done stuck at all-zeros (was 'rd_byte_done && (addr == ADDR_FTIME_2)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.260.STK.2` | fault_reg_read_done stuck at all-ones (was 'rd_byte_done && (addr == ADDR_FTIME_2)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.260.VNG.1` | fault_reg_read_done inverted (was 'rd_byte_done && (addr == ADDR_FTIME_2)') | 35:killed | a_fault_clear_exact, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.267.EDG.1` | posedge clk -> negedge clk | 35:killed | a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.292.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:survived 73:killed | a_snapshot_reset, telemetry_through_model, timestamp_coherent_across_carry +6 |
| `reg_file.292.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.292.CST.1` | '0 -> '1 | 35:survived 73:killed | a_snapshot_reset, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.292.SDL.1` | delete 'timestamp_snap <= '0;' | 35:survived 73:killed | a_snapshot_reset, telemetry_through_model, timestamp_coherent_across_carry +6 |
| `reg_file.292.UOD.1` | drop the '!' before rst_n | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.AIM.1` | timestamp_snap is refreshed at the end of every read byte instead of once at the start of the read transaction | 35:killed | a_snapshot_takes_live_time, a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.AIM.426` | The millisecond snapshot is taken when a write transaction validates instead of when a read transaction starts | 192:killed | a_snapshot_takes_live_time, a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +6 |
| `reg_file.293.AIM.451` | The millisecond snapshot is taken only when a read transaction starts inside the timestamp range 0x18-0x1A, not at the start of any read | 206:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +6 |
| `reg_file.293.AIM.463` | The millisecond snapshot is skipped when a read starts at TIME_0, on the belief that TIME_0's live-counter bypass covers that case | 208:killed | a_snapshot_takes_live_time, timestamp_coherent_across_carry, time_first_byte_live_counter +4 |
| `reg_file.293.AIM.479` | The read-start snapshot refreshes only the low two bytes of the millisecond counter, so the snapshot's top byte (TIME_2) is never updated after reset | 214:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +6 |
| `reg_file.293.AIM.513` | The read-start snapshot freezes the fault-record timestamp (fault_time) instead of the free-running millisecond counter | 244:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +6 |
| `reg_file.293.AIM.85` | The timestamp snapshot is taken only when a read transaction starts at TIME_0, not at the start of any read | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.CND.1` | if (rd_first) -> if (!(...)) | 35:killed | a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.CSK.1` | if (rd_first) -> if (1'b1): always taken | 35:killed | a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.EDL.1` | delete the else branch at line 293 | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.SDL.1` | delete 'timestamp_snap <= timestamp_ms;' | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.STK.1` | timestamp_snap stuck at all-zeros (was 'timestamp_ms') | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.STK.2` | timestamp_snap stuck at all-ones (was 'timestamp_ms') | 35:killed | a_snapshot_takes_live_time, read_identity_register, write_scratch_read_back +6 |
| `reg_file.293.VNG.1` | timestamp_snap inverted (was 'timestamp_ms') | 35:killed | a_snapshot_takes_live_time, read_identity_register, write_scratch_read_back +6 |
| `reg_file.306.EDG.1` | posedge clk -> negedge clk | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.322.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:survived |  |
| `reg_file.322.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | watchdog_through_model, random_walk |
| `reg_file.322.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.322.SDL.1` | delete 'wd_mark <= '0;' | 35:survived |  |
| `reg_file.322.UOD.1` | drop the '!' before rst_n | 35:killed | watchdog_through_model, random_walk |
| `reg_file.323.AIM.274` | The watchdog mark is not refreshed while spi_enable is high if wd_restored is still set, so it goes stale after a watchdog release | 35:survived |  |
| `reg_file.323.AIM.313` | The watchdog mark is also refreshed while a CONTROL change is merely pending, before the transaction is validated | 35:killed | a_veto_mark_moves_only_on_write, random_walk |
| `reg_file.323.AIM.341` | The watchdog mark is re-stamped continuously while the physical enable switch is high, instead of while spi_enable (no veto) is high | 35:killed | a_veto_mark_moves_only_on_write, random_walk |
| `reg_file.323.CND.1` | if (spi_enable) -> if (!(...)) | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.323.CSK.1` | if (spi_enable) -> if (1'b0): never taken | 35:survived |  |
| `reg_file.323.CSK.2` | if (spi_enable) -> if (1'b1): always taken | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.323.EDL.1` | delete the else branch at line 323 | 35:killed | watchdog_through_model, random_walk |
| `reg_file.323.SDL.1` | delete 'wd_mark <= timestamp_ms;' | 35:killed | watchdog_through_model, random_walk |
| `reg_file.323.SIB.1` | timestamp_ms -> timestamp_snap | 35:killed | random_walk |
| `reg_file.323.STK.1` | wd_mark stuck at all-zeros (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.323.STK.2` | wd_mark stuck at all-ones (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.323.VNG.1` | wd_mark inverted (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.AIM.116` | Watchdog proof-of-life is also taken from the start of a read transaction, not only from a CRC-validated write | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.324.AIM.124` | Watchdog proof-of-life is withheld from a CRC-valid write while the previous threshold rejection is still flagged in write_rejected | 35:survived 85:killed | a_veto_write_remarks, random_walk, watchdog_proof_of_life_rejected_writes |
| `reg_file.324.AIM.170` | Watchdog proof-of-life is withheld from a CRC-valid transaction whose threshold writes are being rejected (threshold_reject) | 35:survived 85:killed | a_veto_write_remarks, random_walk, watchdog_proof_of_life_rejected_writes |
| `reg_file.324.AIM.2` | Watchdog proof-of-life is taken from any write strobe instead of a CRC-validated write (integrity_OK) | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.324.AIM.268` | Watchdog proof-of-life counts only validated writes that staged a threshold or a CONTROL change, not a key-only or SCRATCH-only write | 35:killed | watchdog_through_model |
| `reg_file.324.AIM.420` | While the veto is held, only a CRC-validated SCRATCH heartbeat counts as watchdog proof of life; any other validated write (threshold, key, CONTROL) is ignored | 192:killed | a_veto_write_remarks, random_walk, watchdog_proof_of_life_rejected_writes |
| `reg_file.324.AIM.58` | Watchdog proof-of-life also accepted from an aborted (bad-CRC) write | 35:survived 85:killed | a_veto_mark_moves_only_on_write, watchdog_aborts_are_not_proof_of_life |
| `reg_file.324.CND.1` | if (integrity_OK) -> if (!(...)) | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.324.CSK.1` | if (integrity_OK) -> if (1'b1): always taken | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.324.EDL.1` | delete the else branch at line 324 | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.SDL.1` | delete 'wd_mark <= timestamp_ms;' | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.SIB.1` | timestamp_ms -> timestamp_snap | 35:killed | random_walk |
| `reg_file.324.STK.1` | wd_mark stuck at all-zeros (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.STK.2` | wd_mark stuck at all-ones (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.VNG.1` | wd_mark inverted (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.342.AIM.161` | The watchdog expiry is suppressed on the clock a CRC-valid write completes | 35:survived 85:killed | a_watchdog_restores_on_write_clock, watchdog_expires_on_write_clock |
| `reg_file.342.AIM.198` | Watchdog expiry is suppressed while a host enable is pending, though the veto is still held | 35:survived 85:killed | a_watchdog_restores, watchdog_expires_with_enable_pending |
| `reg_file.342.AIM.227` | The bus-silence watchdog cannot expire while a host disable key is armed | 35:survived 89:killed | a_watchdog_restores, a_watchdog_restores_key_armed, watchdog_expires_with_key_armed |
| `reg_file.342.AIM.242` | The bus-silence watchdog cannot expire while the threshold unlock key is armed | 35:survived 89:killed | a_watchdog_restores, a_watchdog_restores_key_armed, watchdog_expires_with_key_armed |
| `reg_file.342.AIM.314` | The bus-silence watchdog can only expire while the physical enable switch is high | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.342.AIM.318` | The bus-silence watchdog cannot release the veto while the physical enable switch is high, though that is the situation it exists for | 35:killed | a_watchdog_restores, random_walk |
| `reg_file.342.AIM.352` | The bus-silence watchdog is gated on the physical enable switch being low instead of on the host veto (spi_enable low) | 35:killed | a_wd_restored_rises_only_on_expiry, a_watchdog_restores, telemetry_through_model, timestamp_coherent_across_carry +1 |
| `reg_file.342.CTD.1` | drop the term '!spi_enable' | 35:killed | a_wd_restored_rises_only_on_expiry, telemetry_through_model, timestamp_coherent_across_carry +1 |
| `reg_file.342.CTD.2` | drop the term '((timestamp_ms - wd_mark) >= TIMESTAMP_W' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.342.SDL.1` | delete 'wd_expired = !spi_enable && ((timestamp_ms - wd_mark) >= TIM' | 35:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `reg_file.342.STK.1` | wd_expired stuck at all-zeros (was '!spi_enable && ((timestamp_ms - wd_mark)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.342.STK.2` | wd_expired stuck at all-ones (was '!spi_enable && ((timestamp_ms - wd_mark)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.342.UOD.1` | drop the '!' before spi_enable | 35:killed | a_watchdog_restores, a_wd_restored_rises_only_on_expiry, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.342.VNG.1` | wd_expired inverted (was '!spi_enable && ((timestamp_ms - wd_mark)') | 35:killed | a_wd_restored_rises_only_on_expiry, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.343.AIM.228` | Watchdog elapsed time is computed as mark minus now instead of now minus mark | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk |
| `reg_file.343.AIM.407` | The bus-silence timeout is converted as if timestamp_ms counted seconds, so the watchdog limit becomes 5 ticks instead of 5000 ms | 182:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk +6 |
| `reg_file.343.AIM.96` | Watchdog expiry compares the absolute time against mark plus timeout instead of using wrap-safe elapsed subtraction | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model |
| `reg_file.343.AOR.1` | - -> + | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk |
| `reg_file.343.CTN.1` | negate the term '((timestamp_ms - wd_mark) >= TIMESTAMP_W' | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.343.LCR.1` | && -> \|\| | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +3 |
| `reg_file.343.ROR.1` | >= -> <= | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.343.ROR.2` | >= -> > | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.343.SIB.1` | timestamp_ms -> timestamp_snap | 35:killed | a_watchdog_restores, a_wd_restored_rises_only_on_expiry, watchdog_through_model, random_walk +1 |
| `reg_file.347.EDG.1` | posedge clk -> negedge clk | 35:killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.368.AIM.456` | The read-only bus error counter is cleared by a host write to BUS_ERR_L, though only rst_n may clear it | 208:killed | a_bus_err_moves_only_on_abort, random_walk, keys_armed_then_aborted +1 |
| `reg_file.368.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:killed | a_reset_values, thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.368.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.368.CST.1` | '0 -> '1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.368.SDL.1` | delete 'bus_err_count <= '0;' | 35:killed | a_reset_values, thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.368.UOD.1` | drop the '!' before rst_n | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.AIM.163` | bus_err_count also counts a CRC-valid transaction whose threshold writes were rejected, not only aborted transactions | 35:killed | a_bus_err_moves_only_on_abort, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.369.AIM.218` | bus_err_count saturation tested on the low 15 bits, so it freezes at 0x7FFF | 35:survived 101:killed | a_bus_err_counts_one, bus_error_counter_full_range |
| `reg_file.369.AIM.271` | bus_err_count is cleared when its high byte is read, though only rst_n may clear it | 35:killed | a_bus_err_moves_only_on_abort, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.AIM.3` | bus_err_count saturation tested on the low byte only, so it freezes at 0x00FF | 35:survived 101:killed | a_bus_err_counts_one, bus_err_high_byte, bus_error_counter_full_range |
| `reg_file.369.AIM.328` | Failed transactions are counted only while the host has the converter enabled | 35:killed | a_bus_err_counts_one, watchdog_through_model, random_walk |
| `reg_file.369.AIM.385` | bus_err_count is treated as a consecutive-failure count and cleared by every CRC-valid write, though only rst_n may clear it | 178:killed | a_bus_err_moves_only_on_abort, control_writes_through_model, watchdog_through_model +6 |
| `reg_file.369.AIM.386` | bus_err_count counts only aborted transactions that had staged a register change, so a failed frame that wrote only a key, or nothing, is not counted | 178:killed | a_bus_err_counts_one, random_walk, broken_frames_through_model +6 |
| `reg_file.369.AIM.418` | bus_err_count saturates one count early, freezing at 0xFFFE instead of 0xFFFF | 186:killed | a_bus_err_counts_one, bus_error_counter_saturates, bus_error_counter_full_range |
| `reg_file.369.AIM.472` | bus_err_count counts every write transaction that ends (validated or aborted), not only failed ones | 210:killed | a_bus_err_moves_only_on_abort, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.369.AIM.501` | The bus error counter is cleared when the bus-silence watchdog releases the veto, as if the release were a recovery reset, though only rst_n may clear it | 232:killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, watchdog_through_model, random_walk +2 |
| `reg_file.369.AIM.509` | The bus error counter is cleared by a rise of the physical enable switch, as if a physical re-enable were a recovery reset, though only rst_n may clear it | 238:killed | a_bus_err_moves_only_on_abort, control_writes_through_model, random_walk |
| `reg_file.369.AIM.51` | bus_err_count counts validated writes (integrity_OK) instead of failed transactions (txn_abort) | 35:killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.369.AOR.1` | + -> - | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.CND.1` | if (txn_abort && !(&bus_err_count)) -> if (!(...)) | 35:killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.369.CSK.1` | if (txn_abort && !(&bus_err_count)) -> if (1'b1): always taken | 35:killed | a_bus_err_moves_only_on_abort, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.369.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.CTD.1` | drop the term 'txn_abort' | 35:killed | a_bus_err_moves_only_on_abort, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.369.CTD.2` | drop the term '!(&bus_err_count)' | 35:killed | a_bus_err_saturates, bus_error_counter_saturates |
| `reg_file.369.CTN.1` | negate the term 'txn_abort' | 35:killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.369.EDL.1` | delete the else branch at line 369 | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.LCR.1` | && -> \|\| | 35:killed | a_bus_err_moves_only_on_abort, a_bus_err_saturates, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.369.RDX.1` | reduction &bus_err_count -> \|bus_err_count | 35:killed | a_bus_err_counts_one, random_walk, broken_frames_through_model +1 |
| `reg_file.369.SDL.1` | delete 'bus_err_count <= bus_err_count + 1'b1;' | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.STK.1` | bus_err_count stuck at all-zeros (was 'bus_err_count + 1'b1') | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.STK.2` | bus_err_count stuck at all-ones (was 'bus_err_count + 1'b1') | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.UOD.1` | drop the '!' before ( | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.VNG.1` | bus_err_count inverted (was 'bus_err_count + 1'b1') | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.397.AIM.146` | A zero TRIP_RUN write saturates to the window depth instead of 1 | 35:killed | random_walk |
| `reg_file.397.AIM.394` | The TRIP_RUN lower clamp is tested against the default run threshold instead of 1, so any tighter threshold collapses to 1 | 180:killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.397.AIM.494` | The TRIP_RUN zero test looks only at the bits that fit in the register, so an over-range byte whose low TRIP_W bits are zero is treated as a zero write | 224:survived 230:killed | a_trip_run_clamped_full_width, clamp_over_range_low_bits_small |
| `reg_file.397.AIM.94` | A zero TRIP_RUN write saturates to the default run threshold instead of 1 | 35:killed | random_walk |
| `reg_file.397.CND.1` | if (input_trip_run<8'd1) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.397.CSK.1` | if (input_trip_run<8'd1) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.397.CSK.2` | if (input_trip_run<8'd1) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.397.CST.1` | 8'd1 -> 8'd0 | 35:lint | make lint: UNSIGNED |
| `reg_file.397.CST.2` | 8'd1 -> 8'd2 | 35:survived |  |
| `reg_file.397.CST.3` | 1 -> 0 | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.397.CST.4` | 1 -> 2 | 35:killed | random_walk |
| `reg_file.397.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.397.ROR.2` | < -> > | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.397.SDL.1` | delete 'clamp_trip_run = TRIP_W'(1);' | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.398.AIM.213` | An over-range TRIP_RUN write saturates to 1 instead of the window depth | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.398.AIM.331` | An over-range TRIP_RUN write saturates one cycle short of the run-window depth | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.398.AIM.430` | The TRIP_RUN upper clamp saturates at the register width (63) instead of the run-window depth WINDOW_RUN | 194:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +1 |
| `reg_file.398.AIM.75` | The TRIP_RUN clamp uses the deeper soft-start window as its limit instead of the run window | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.398.AIM.87` | An over-range TRIP_RUN write saturates to the default run threshold instead of the window depth | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.398.CND.1` | if (input_trip_run>8'(WINDOW_RUN)) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.398.CSK.1` | if (input_trip_run>8'(WINDOW_RUN)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.398.CSK.2` | if (input_trip_run>8'(WINDOW_RUN)) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.398.EDL.1` | delete the else branch at line 398 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.398.ROR.1` | > -> < | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.398.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.398.SDL.1` | delete 'clamp_trip_run = TRIP_W'(WINDOW_RUN);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.399.SDL.1` | delete 'clamp_trip_run = input_trip_run[TRIP_W-1:0];' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.412.AIM.147` | A zero TRIP_SS write saturates to the soft-start window depth instead of 1 | 35:killed | random_walk |
| `reg_file.412.AIM.395` | The TRIP_SS lower clamp is tested against the default soft-start threshold instead of 1, so any tighter threshold collapses to 1 | 180:killed | threshold_writes_through_model, random_walk +6 |
| `reg_file.412.AIM.495` | The TRIP_SS zero test looks only at the bits that fit in the register, so an over-range byte with zero low bits collapses to 1 instead of saturating to the soft-start window depth | 224:survived 230:killed | a_trip_ss_clamped_full_width, clamp_over_range_low_bits_small |
| `reg_file.412.AIM.80` | A zero TRIP_SS write saturates to the default soft-start threshold instead of 1 | 35:killed | random_walk |
| `reg_file.412.CND.1` | if (input_trip_ss<8'd1) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.412.CSK.1` | if (input_trip_ss<8'd1) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.412.CSK.2` | if (input_trip_ss<8'd1) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.412.CST.1` | 8'd1 -> 8'd0 | 35:lint | make lint: UNSIGNED |
| `reg_file.412.CST.2` | 8'd1 -> 8'd2 | 35:survived |  |
| `reg_file.412.CST.3` | 1 -> 0 | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.412.CST.4` | 1 -> 2 | 35:killed | random_walk |
| `reg_file.412.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.412.ROR.2` | < -> > | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.412.SDL.1` | delete 'clamp_trip_ss = TRIP_W'(1);' | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.413.AIM.208` | An over-range TRIP_SS write saturates to the default soft-start threshold instead of the window depth | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.413.AIM.214` | An over-range TRIP_SS write saturates to 1 instead of the soft-start window depth | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.413.AIM.281` | The TRIP_SS over-range test uses the run-window depth as the limit while still saturating to the soft-start depth | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.AIM.332` | An over-range TRIP_SS write saturates one cycle short of the soft-start window depth | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.413.AIM.431` | The TRIP_SS upper clamp saturates at the register width (63) instead of the soft-start window depth WINDOW_SS | 194:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +1 |
| `reg_file.413.AIM.74` | An over-range TRIP_SS saturates to the run-window depth (WINDOW_RUN) instead of the soft-start depth (WINDOW_SS) | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.413.CND.1` | if (input_trip_ss>8'(WINDOW_SS)) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.CSK.1` | if (input_trip_ss>8'(WINDOW_SS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.413.CSK.2` | if (input_trip_ss>8'(WINDOW_SS)) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.EDL.1` | delete the else branch at line 413 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.ROR.1` | > -> < | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.413.SDL.1` | delete 'clamp_trip_ss = TRIP_W'(WINDOW_SS);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.414.SDL.1` | delete 'clamp_trip_ss = input_trip_ss[TRIP_W-1:0];' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.429.AIM.392` | The MAX_STRIKES lower clamp is tested against the default strike limit instead of 1, so a limit of 2 is forced to a single strike | 180:killed | threshold_writes_through_model, threshold_clamp_regions +3 |
| `reg_file.429.AIM.48` | A MAX_STRIKES write of zero saturates to the default strike limit instead of 1 | 35:survived 101:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.429.AIM.496` | The MAX_STRIKES zero test looks at the 2-bit strike width only, so an over-range write that is a multiple of 4 is treated as zero and becomes a single strike | 224:killed | random_walk, threshold_clamp_regions |
| `reg_file.429.CND.1` | if (input_max_strikes < 8'd1) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.429.CSK.1` | if (input_max_strikes < 8'd1) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.429.CSK.2` | if (input_max_strikes < 8'd1) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.429.CST.1` | 8'd1 -> 8'd0 | 35:lint | make lint: UNSIGNED |
| `reg_file.429.CST.2` | 8'd1 -> 8'd2 | 35:survived |  |
| `reg_file.429.CST.3` | 1 -> 0 | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.429.CST.4` | 1 -> 2 | 35:survived 101:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.429.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.429.ROR.2` | < -> > | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.429.SDL.1` | delete 'clamp_max_strikes = STRIKE_W'(1);' | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.430.AIM.333` | An over-range MAX_STRIKES write saturates one below the default strike limit | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.430.AIM.86` | An over-range MAX_STRIKES write saturates to a single strike instead of the default limit | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.430.CND.1` | if (input_max_strikes > 8'(MAX_STRIKES_DEFAULT)) -> if (!(...)) | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.430.CSK.1` | if (input_max_strikes > 8'(MAX_STRIKES_DEFAULT)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.430.CSK.2` | if (input_max_strikes > 8'(MAX_STRIKES_DEFAULT)) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.430.EDL.1` | delete the else branch at line 430 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.430.ROR.1` | > -> < | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.430.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.430.SDL.1` | delete 'clamp_max_strikes = STRIKE_W'(MAX_STRIKES_DEFAULT);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.431.SDL.1` | delete 'clamp_max_strikes = input_max_strikes[STRIKE_W-1:0];' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.457.AIM.334` | An over-range MAX_ON write saturates one count below the safe maximum duty ceiling | 35:killed | random_walk |
| `reg_file.457.AIM.377` | The MAX_ON upper clamp tests the byte truncated to the ON_TIME_W register width, so a write with bit 7 set wraps instead of saturating to the safe duty ceiling | 170:killed | random_walk |
| `reg_file.457.AIM.390` | The MAX_ON upper clamp is tested against the minimum on-time instead of the safe maximum, so every legal in-range ceiling is forced up to the default | 180:killed | threshold_writes_through_model, threshold_clamp_regions +6 |
| `reg_file.457.AIM.432` | The MAX_ON clamp saturates at the on-time bus width (127) instead of the bootstrap-safe default ceiling, so it no longer clamps downward only | 194:killed | a_thresholds_in_safe_range, random_walk, threshold_clamp_regions |
| `reg_file.457.AIM.95` | An over-range MAX_ON write saturates to the minimum on-time instead of the safe maximum | 35:killed | random_walk |
| `reg_file.457.CND.1` | if (input_max_on > 8'(MAX_ON_COUNTS_DEFAULT)) -> if (!(...)) | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.457.CSK.1` | if (input_max_on > 8'(MAX_ON_COUNTS_DEFAULT)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.457.CSK.2` | if (input_max_on > 8'(MAX_ON_COUNTS_DEFAULT)) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.457.ROR.1` | > -> < | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.457.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.457.SDL.1` | delete 'clamp_max_on = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);' | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.458.AIM.122` | MAX_ON lower clamp only catches a zero write, so values between 1 and MIN_ON_COUNTS-1 pass through unclamped | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.458.AIM.322` | A too-small MAX_ON write saturates to a single count instead of the minimum safe on-time MIN_ON_COUNTS | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.458.AIM.337` | A too-small MAX_ON write saturates one count above the minimum safe on-time | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.458.AIM.391` | The MAX_ON lower clamp is tested against the default duty ceiling instead of the minimum on-time, so every ceiling below the default collapses to the minimum | 180:killed | threshold_writes_through_model, threshold_clamp_regions +6 |
| `reg_file.458.AIM.56` | A too-small MAX_ON write saturates to the maximum duty ceiling instead of the minimum | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.458.CND.1` | if (input_max_on< 8'(MIN_ON_COUNTS)) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.CSK.1` | if (input_max_on< 8'(MIN_ON_COUNTS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.458.CSK.2` | if (input_max_on< 8'(MIN_ON_COUNTS)) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.EDL.1` | delete the else branch at line 458 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.458.ROR.2` | < -> > | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.SDL.1` | delete 'clamp_max_on = ON_TIME_W'(MIN_ON_COUNTS);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.459.SDL.1` | delete 'clamp_max_on = input_max_on[ON_TIME_W-1:0];' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.AIM.212` | A zero CYC_PER_STEP write saturates to the maximum step length instead of 1 | 35:survived 101:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.472.AIM.393` | The CYC_PER_STEP lower clamp is tested against the default step length instead of 1, so every step length below the default collapses to 1 | 180:killed | threshold_clamp_regions |
| `reg_file.472.AIM.497` | The CYC_PER_STEP zero test looks only at the register-width bits, so a write of 0x80 is taken as zero and gives the fastest ramp instead of the maximum step length | 224:survived 230:killed | a_cyc_step_clamped_full_width, clamp_over_range_low_bits_small |
| `reg_file.472.AIM.78` | A zero CYC_PER_STEP write saturates to the default ramp step length instead of the minimum of 1 | 35:survived 101:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.472.CND.1` | if (input_cyc_step < 8'd1) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.CSK.1` | if (input_cyc_step < 8'd1) -> if (1'b0): never taken | 35:survived 101:killed | a_thresholds_in_safe_range, status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.472.CSK.2` | if (input_cyc_step < 8'd1) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.CST.1` | 8'd1 -> 8'd0 | 35:lint | make lint: UNSIGNED |
| `reg_file.472.CST.2` | 8'd1 -> 8'd2 | 35:survived |  |
| `reg_file.472.CST.3` | 1 -> 0 | 35:survived 101:killed | a_thresholds_in_safe_range, status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.472.CST.4` | 1 -> 2 | 35:survived 101:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.472.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.472.ROR.2` | < -> > | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.SDL.1` | delete 'clamp_cyc_step = CYC_STEP_W'(1);' | 35:survived 101:killed | a_thresholds_in_safe_range, status_flags_in_long_writes, key_and_control_flags_third_pass +2 |
| `reg_file.473.AIM.148` | An over-range CYC_PER_STEP write saturates to 1 (fastest ramp) instead of the maximum step length | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.473.AIM.250` | The ramp step upper clamp tests against the default step length instead of the maximum, jumping to the maximum for anything above the default | 35:killed | threshold_writes_through_model |
| `reg_file.473.AIM.335` | An over-range CYC_PER_STEP write saturates one below the maximum ramp step length | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.473.AIM.378` | The CYC_PER_STEP upper clamp tests the byte truncated to the register width, so a write with bit 7 set wraps instead of saturating to the maximum step length | 170:killed | random_walk |
| `reg_file.473.AIM.389` | An over-range CYC_PER_STEP write saturates to the default ramp step length (16) instead of the maximum (64) | 180:killed | threshold_writes_through_model, random_walk +1 |
| `reg_file.473.AIM.433` | The CYC_PER_STEP upper clamp saturates at the register width (127) instead of CYCLES_PER_STEP_MAX (64) | 194:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +1 |
| `reg_file.473.AIM.9` | cycles_per_step upper clamp uses the default instead of the maximum | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.473.CND.1` | if (input_cyc_step > 8'(CYCLES_PER_STEP_MAX)) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.473.CSK.1` | if (input_cyc_step > 8'(CYCLES_PER_STEP_MAX)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.473.CSK.2` | if (input_cyc_step > 8'(CYCLES_PER_STEP_MAX)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.473.EDL.1` | delete the else branch at line 473 | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.473.ROR.1` | > -> < | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.473.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.473.SDL.1` | delete 'clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_MAX);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.474.SDL.1` | delete 'clamp_cyc_step = input_cyc_step[CYC_STEP_W-1:0];' | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.489.AIM.154` | The hiccup lower clamp only catches a zero write, so values between 1 and the minimum pass through unclamped | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.489.AIM.216` | An under-range hiccup base saturates to the maximum cool-down instead of the minimum | 35:survived 105:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| `reg_file.489.AIM.249` | The hiccup lower clamp tests against the default cool-down instead of the minimum, so every base below the default collapses to the minimum | 35:survived 105:killed | threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.489.AIM.405` | The hiccup lower clamp compares only the low two bytes of the staged base with the minimum cool-down, ignoring HICCUP_2 | 182:killed | a_off_only_registers, random_walk, threshold_clamp_regions +6 |
| `reg_file.489.AIM.498` | The hiccup lower clamp tests only the bits that fit in hiccup_base, so an over-range base whose low bits are small collapses to the minimum cool-down instead of saturating to the maximum | 224:survived 230:killed | a_hiccup_clamped_full_width, clamp_over_range_low_bits_small |
| `reg_file.489.AIM.54` | An under-range hiccup base saturates to the default cool-down instead of the minimum | 35:survived 105:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| `reg_file.489.CND.1` | if (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.489.CSK.1` | if (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.489.CSK.2` | if (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.489.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.489.ROR.2` | < -> > | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.489.SDL.1` | delete 'clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);' | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.490.AIM.153` | An over-range hiccup base saturates to the default cool-down instead of the maximum | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.490.AIM.279` | The hiccup upper clamp tests against the default cool-down instead of the maximum, so any base above the default is forced up to the maximum | 35:survived 105:killed | threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.490.AIM.336` | An over-range hiccup base saturates one clock below the maximum cool-down | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.490.AIM.376` | The hiccup upper clamp tests only the bits that fit in hiccup_base, so a staged value with bits above HICCUP_BASE_W set wraps instead of saturating to the maximum cool-down | 170:killed | random_walk |
| `reg_file.490.AIM.434` | The hiccup_base upper clamp saturates at the register width (2^20-1) instead of the 20 ms HICCUP_BASE_MAX_CLKS that the cool-down timer was sized for | 194:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +3 |
| `reg_file.490.AIM.47` | An over-range hiccup base saturates to the minimum cool-down instead of the maximum | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.490.CND.1` | if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.CSK.1` | if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.490.CSK.2` | if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.EDL.1` | delete the else branch at line 490 | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.ROR.1` | > -> < | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.490.SDL.1` | delete 'clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.491.SDL.1` | delete 'clamp_hiccup = input_hiccup[HICCUP_BASE_W-1:0];' | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.AIM.149` | The clean-run lower clamp only catches a zero write, so values between 1 and the minimum pass through | 35:survived 105:killed | a_thresholds_in_safe_range, threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.505.AIM.217` | An under-range clean-run target saturates to the counter maximum instead of the minimum | 35:survived 105:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| `reg_file.505.AIM.248` | The clean-run lower clamp tests against the default length instead of the minimum, so any target below the default is forced to the minimum | 35:survived 105:killed | threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.505.AIM.406` | The clean-run lower clamp compares only the low two bytes of the staged target with the minimum, ignoring CLEAN_RUN_2 | 182:killed | a_clean_run_clamped, random_walk, threshold_clamp_regions +6 |
| `reg_file.505.AIM.499` | The clean-run lower clamp tests only the bits that fit in clean_run_target, so an over-range target whose low bits are small collapses to the minimum instead of saturating to the counter maximum | 224:killed | a_clean_run_clamped, threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.505.AIM.55` | An under-range clean-run target saturates to the default instead of the minimum | 35:survived 105:killed | status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| `reg_file.505.CND.1` | if (raw < 24'(CLEAN_RUN_MIN_CYCLES)) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.CSK.1` | if (raw < 24'(CLEAN_RUN_MIN_CYCLES)) -> if (1'b0): never taken | 35:survived 105:killed | a_thresholds_in_safe_range, status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| `reg_file.505.CSK.2` | if (raw < 24'(CLEAN_RUN_MIN_CYCLES)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.505.ROR.2` | < -> > | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.SDL.1` | delete 'clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);' | 35:survived 105:killed | a_thresholds_in_safe_range, status_flags_in_long_writes, key_and_control_flags_third_pass +3 |
| `reg_file.506.AIM.192` | The clean-run upper clamp saturates at half the counter range (one bit narrower) instead of the full counter maximum | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.506.AIM.215` | An over-range clean-run target saturates to the minimum length instead of the counter maximum | 35:killed | threshold_writes_through_model |
| `reg_file.506.AIM.280` | The clean-run upper clamp tests against the default length instead of the counter maximum, so every target above the default jumps to the counter maximum | 35:survived 109:killed | a_clean_run_clamped, threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.506.AIM.79` | An over-range clean-run target saturates to the default length instead of the counter maximum | 35:killed | threshold_writes_through_model |
| `reg_file.506.AOR.1` | - -> + | 35:survived 109:killed | a_thresholds_in_safe_range, a_clean_run_clamped, threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.506.AOR.2` | - -> + | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.506.CND.1` | if (raw > 24'((2**CLEAN_RUN_W)-1)) -> if (!(...)) | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.506.CSK.1` | if (raw > 24'((2**CLEAN_RUN_W)-1)) -> if (1'b0): never taken | 35:survived 109:killed | a_clean_run_clamped, a_thresholds_in_safe_range, random_walk, threshold_clamp_regions +1 |
| `reg_file.506.CSK.2` | if (raw > 24'((2**CLEAN_RUN_W)-1)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.506.CST.1` | 2 -> 1 | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.506.CST.2` | 2 -> 3 | 35:survived 109:killed | a_clean_run_clamped, a_thresholds_in_safe_range, random_walk, threshold_clamp_regions +1 |
| `reg_file.506.CST.3` | 1 -> 0 | 35:survived 109:killed | a_thresholds_in_safe_range, a_clean_run_clamped, threshold_clamp_regions, threshold_clamp_mid_regions |
| `reg_file.506.CST.4` | 1 -> 2 | 35:survived |  |
| `reg_file.506.CST.5` | 2 -> 1 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.506.CST.6` | 2 -> 3 | 35:killed | threshold_writes_through_model |
| `reg_file.506.CST.7` | 1 -> 0 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.506.CST.8` | 1 -> 2 | 35:killed | threshold_writes_through_model |
| `reg_file.506.EDL.1` | delete the else branch at line 506 | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.506.ROR.1` | > -> < | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.506.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.506.SDL.1` | delete 'clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.507.SDL.1` | delete 'clamp_clean_run = raw[CLEAN_RUN_W-1:0];' | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.525.CST.1` | 8'h00 -> 8'h1 | 35:survived |  |
| `reg_file.525.SDL.1` | delete 'rdata = 8'h00;' | 35:survived |  |
| `reg_file.530.AIM.180` | PMIC_ID address returns the capability value; the capability address returns the PMIC ID | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.530.CID.1` | delete the case item 'ADDR_PMIC_ID': it takes the default branch | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.530.CIS.1` | case labels ADDR_PMIC_ID and ADDR_VERSION swapped | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.530.SDL.1` | delete 'rdata = PMIC_ID;' | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.530.SIB.1` | PMIC_ID -> VERSION_ID | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.530.STK.1` | rdata stuck at all-zeros (was 'PMIC_ID') | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.530.STK.2` | rdata stuck at all-ones (was 'PMIC_ID') | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.530.VNG.1` | rdata inverted (was 'PMIC_ID') | 35:killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.531.CID.1` | delete the case item 'ADDR_VERSION': it takes the default branch | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.531.CIS.1` | case labels ADDR_VERSION and ADDR_CAPABILITY swapped | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.531.SDL.1` | delete 'rdata = VERSION_ID;' | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.531.SIB.1` | VERSION_ID -> PMIC_ID | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.531.STK.1` | rdata stuck at all-zeros (was 'VERSION_ID') | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.531.STK.2` | rdata stuck at all-ones (was 'VERSION_ID') | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.531.VNG.1` | rdata inverted (was 'VERSION_ID') | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.532.AIM.181` | CAPABILITY address returns the PMIC ID byte instead of the capability value | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.532.CID.1` | delete the case item 'ADDR_CAPABILITY': it takes the default branch | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.532.CIS.1` | case labels ADDR_CAPABILITY and ADDR_SCRATCH swapped | 35:killed | a_identity_bytes, read_identity_register, write_scratch_read_back +2 |
| `reg_file.532.SDL.1` | delete 'rdata = CAPABILITY_VAL;' | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.532.STK.1` | rdata stuck at all-zeros (was 'CAPABILITY_VAL') | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.532.STK.2` | rdata stuck at all-ones (was 'CAPABILITY_VAL') | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.532.VNG.1` | rdata inverted (was 'CAPABILITY_VAL') | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.533.CID.1` | delete the case item 'ADDR_SCRATCH': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.533.CIS.1` | case labels ADDR_SCRATCH and ADDR_STATUS swapped | 35:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.533.SDL.1` | delete 'rdata = scratch_r;' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.533.SIB.1` | scratch_r -> scratch_temp | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.533.STK.1` | rdata stuck at all-zeros (was 'scratch_r') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.533.STK.2` | rdata stuck at all-ones (was 'scratch_r') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.533.VNG.1` | rdata inverted (was 'scratch_r') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.540.AIM.233` | STATUS bits 7 and 4 carry en_switch and write_rejected in swapped positions (non-adjacent pair) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.540.AIM.366` | STATUS bits 7 and 5 carry write_rejected and spi_enable in swapped positions (non-adjacent pair) | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.540.AIM.488` | STATUS bit 7 ORs in the live threshold_reject verdict instead of reporting only the flag latched at the last threshold commit | 222:killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.540.AIM.515` | STATUS bit 7 is reported as 'last threshold commit accepted' (inverted write_rejected) instead of the rejection flag | 244:killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.540.CCS.1` | swap 'write_rejected' and 'disable_armed' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.540.CID.1` | delete the case item 'ADDR_STATUS': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.CIS.1` | case labels ADDR_STATUS and ADDR_FAULT_FLAGS swapped | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.540.SDL.1` | delete 'rdata = {write_rejected, disable_armed, spi_enable, en_switc' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.STK.1` | rdata stuck at all-zeros (was '{write_rejected, // [7] disable_armed, /') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.STK.2` | rdata stuck at all-ones (was '{write_rejected, // [7] disable_armed, /') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.VNG.1` | rdata inverted (was '{write_rejected, // [7] disable_armed, /') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.541.AIM.127` | STATUS bits 6 and 5 carry spi_enable and disable_armed in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.541.AIM.255` | STATUS bits 6 and 4 carry disable_armed and en_switch in swapped positions (non-adjacent pair) | 35:killed | telemetry_through_model, random_walk |
| `reg_file.541.AIM.310` | STATUS bit 6 (disable armed) is also set when only the threshold unlock is armed | 35:survived 55:killed | a_status_flag_bits, status_flags_in_long_writes |
| `reg_file.541.AIM.415` | STATUS bit 6 reports the watchdog-restored flag instead of the armed host-disable flag | 186:killed | a_status_flag_bits, watchdog_through_model, random_walk +6 |
| `reg_file.541.SIB.1` | disable_armed -> unlock_armed | 35:survived 55:killed | a_status_flag_bits, status_flags_in_long_writes |
| `reg_file.542.AIM.14` | STATUS bits 5 and 4 carry en_switch and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.542.AIM.256` | STATUS bits 5 and 3 carry spi_enable and latch_state in swapped positions (non-adjacent pair) | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.542.AIM.312` | STATUS bit 5 reports a pending enable intent as if it were the live enable state | 35:survived 55:killed | a_status_flag_bits, status_flags_in_long_writes |
| `reg_file.542.AIM.367` | STATUS bits 5 and 2 carry spi_enable and pgood in swapped positions (non-adjacent pair) | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.542.AIM.388` | STATUS bit 5 reports the host enable ANDed with the physical enable switch instead of the register's own spi_enable state | 178:killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.542.AIM.514` | STATUS bit 5 reports the host veto (spi_enable low) instead of the live host enable state | 244:killed | a_status_flag_bits, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.543.AIM.128` | STATUS bits 4 and 3 carry latch_state and en_switch in swapped positions | 35:killed | telemetry_through_model, random_walk |
| `reg_file.543.AIM.491` | STATUS bit 4 reports the physical enable switch inverted, as if en_switch were an active-low EN_N pin | 224:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.543.SIB.1` | en_switch -> en_pending | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.544.AIM.4` | STATUS bits 3 and 2 carry pgood and latch_state in swapped positions | 35:killed | telemetry_through_model, random_walk |
| `reg_file.544.AIM.487` | STATUS bit 3 reports the SCR latch state inverted, as if latch_state were an active-low latch-ok signal | 222:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.544.SIB.1` | latch_state -> cp_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.544.SIB.2` | latch_state -> otp_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.545.AIM.166` | STATUS bit 2 carries sup_state[1] and bit 1 carries pgood, swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.545.AIM.460` | STATUS bit 2 reports power-good inverted, as if pgood were an active-low PGOOD pin | 208:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.546.AIM.143` | STATUS reports the two sup_state bits in reversed order | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.548.AIM.13` | FAULT_FLAGS bits 1 and 0 carry uvlo_state and otp_state in swapped positions | 35:killed | telemetry_through_model, random_walk |
| `reg_file.548.AIM.319` | FAULT_FLAGS and FAULT_CAUSE addresses return each other's source: the packed uvlo/otp/cp state byte and the logged fault cause | 35:killed | telemetry_through_model, random_walk |
| `reg_file.548.AIM.424` | FAULT_FLAGS packs cp/otp/uvlo into bits [7:5] instead of bits [2:0], with the zero padding at the bottom | 192:killed | telemetry_through_model, random_walk |
| `reg_file.548.AIM.445` | FAULT_FLAGS also reports the SCR latch_state in bit 3, as if the latch were one of the fault flag sources, though latch_state belongs in STATUS only | 206:killed | telemetry_through_model, random_walk |
| `reg_file.548.AIM.461` | FAULT_FLAGS bit 0 reports uvlo_state inverted, as if the input meant 'supply above UVLO' rather than 'undervoltage' | 208:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.548.AIM.486` | FAULT_FLAGS bit 1 reports otp_state inverted, as if the over-temperature input were an active-low OT_N pin | 222:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.548.AIM.492` | FAULT_FLAGS bit 2 reports cp_state inverted, as if the charge-pump input were an active-low 'charge pump OK' signal | 224:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.548.AIM.64` | FAULT_FLAGS bits 2 and 1 carry otp_state and cp_state in swapped positions | 35:killed | telemetry_through_model, random_walk |
| `reg_file.548.AIM.99` | FAULT_FLAGS bits 2 and 0 carry uvlo_state and cp_state in swapped positions | 35:killed | random_walk |
| `reg_file.548.CCS.1` | swap '5'b0' and 'cp_state' | 35:killed | telemetry_through_model |
| `reg_file.548.CID.1` | delete the case item 'ADDR_FAULT_FLAGS': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.CIS.1` | case labels ADDR_FAULT_FLAGS and ADDR_STRIKE_LEVEL swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.548.CST.1` | 5'b0 -> 5'b1 | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.548.SDL.1` | delete 'rdata = {5'b0, cp_state, otp_state, uvlo_state};' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.SIB.1` | cp_state -> latch_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.SIB.2` | cp_state -> otp_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.SIB.3` | otp_state -> cp_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.SIB.4` | otp_state -> latch_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.SIB.5` | uvlo_state -> cp_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.SIB.6` | uvlo_state -> latch_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.STK.1` | rdata stuck at all-zeros (was '{5'b0, cp_state, otp_state, uvlo_state}') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.STK.2` | rdata stuck at all-ones (was '{5'b0, cp_state, otp_state, uvlo_state}') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.548.VNG.1` | rdata inverted (was '{5'b0, cp_state, otp_state, uvlo_state}') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.549.AIM.203` | STRIKE_LEVEL and FCOUNT_RUN telemetry sources swapped at their addresses | 35:killed | telemetry_through_model, random_walk |
| `reg_file.549.AIM.210` | STRIKE_LEVEL and FCOUNT_SS telemetry sources swapped at their addresses | 35:killed | telemetry_through_model, random_walk |
| `reg_file.549.AIM.246` | STRIKE_LEVEL and DUTY_COUNT telemetry sources swapped at their addresses | 35:killed | telemetry_through_model, random_walk |
| `reg_file.549.AIM.282` | STRIKE_LEVEL and PREV_PERIOD telemetry sources are read from each other's addresses (non-adjacent pair) | 35:killed | telemetry_through_model, random_walk |
| `reg_file.549.AIM.523` | The 2-bit strike level is returned left-justified in STRIKE_LEVEL bits [7:6] instead of right-justified in bits [1:0] | 254:killed | telemetry_through_model, random_walk |
| `reg_file.549.CID.1` | delete the case item 'ADDR_STRIKE_LEVEL': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.549.CIS.1` | case labels ADDR_STRIKE_LEVEL and ADDR_DUTY_COUNT swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.549.SDL.1` | delete 'rdata = 8'(strike_level);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.549.STK.1` | rdata stuck at all-zeros (was '8'(strike_level)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.549.STK.2` | rdata stuck at all-ones (was '8'(strike_level)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.549.VNG.1` | rdata inverted (was '8'(strike_level)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.550.AIM.244` | DUTY_COUNT and FCOUNT_RUN telemetry sources swapped at their addresses (non-adjacent pair) | 35:killed | telemetry_through_model, random_walk |
| `reg_file.550.AIM.283` | DUTY_COUNT and FCOUNT_SS telemetry sources swapped at their addresses (non-adjacent pair) | 35:killed | telemetry_through_model, random_walk |
| `reg_file.550.AIM.43` | DUTY_COUNT and PREV_PERIOD telemetry sources swapped at their addresses | 35:killed | telemetry_through_model, random_walk |
| `reg_file.550.CID.1` | delete the case item 'ADDR_DUTY_COUNT': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.550.CIS.1` | case labels ADDR_DUTY_COUNT and ADDR_PREV_PERIOD swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.550.SDL.1` | delete 'rdata = (duty_count);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.550.STK.1` | rdata stuck at all-zeros (was '(duty_count)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.550.STK.2` | rdata stuck at all-ones (was '(duty_count)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.550.VNG.1` | rdata inverted (was '(duty_count)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.551.AIM.245` | PREV_PERIOD and FCOUNT_SS telemetry sources swapped at their addresses (non-adjacent pair) | 35:killed | telemetry_through_model, random_walk |
| `reg_file.551.AIM.399` | PREV_PERIOD and FCOUNT_RUN telemetry sources are returned from each other's addresses | 180:killed | telemetry_through_model, random_walk |
| `reg_file.551.CID.1` | delete the case item 'ADDR_PREV_PERIOD': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.CIS.1` | case labels ADDR_PREV_PERIOD and ADDR_FCOUNT_RUN swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.551.SDL.1` | delete 'rdata = (prev_period);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.STK.1` | rdata stuck at all-zeros (was '(prev_period)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.STK.2` | rdata stuck at all-ones (was '(prev_period)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.VNG.1` | rdata inverted (was '(prev_period)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.552.AIM.524` | The 5-bit run-fault count is returned left-justified in FCOUNT_RUN bits [7:3] instead of right-justified in bits [4:0] | 254:killed | telemetry_through_model, random_walk |
| `reg_file.552.AIM.59` | FCOUNT_RUN and FCOUNT_SS read each other's fault counter | 35:killed | telemetry_through_model, random_walk |
| `reg_file.552.CID.1` | delete the case item 'ADDR_FCOUNT_RUN': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.CIS.1` | case labels ADDR_FCOUNT_RUN and ADDR_FCOUNT_SS swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.552.SDL.1` | delete 'rdata = 8'(fault_count_run);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.STK.1` | rdata stuck at all-zeros (was '8'(fault_count_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.STK.2` | rdata stuck at all-ones (was '8'(fault_count_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.VNG.1` | rdata inverted (was '8'(fault_count_run)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.553.AIM.526` | The 6-bit soft-start fault count is returned left-justified in FCOUNT_SS bits [7:2] instead of right-justified in bits [5:0] | 254:killed | telemetry_through_model, random_walk |
| `reg_file.553.CID.1` | delete the case item 'ADDR_FCOUNT_SS': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.CIS.1` | case labels ADDR_FCOUNT_SS and ADDR_TIME_0 swapped | 35:killed | watchdog_through_model, telemetry_through_model +2 |
| `reg_file.553.SDL.1` | delete 'rdata = 8'(fault_count_ss);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.STK.1` | rdata stuck at all-zeros (was '8'(fault_count_ss)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.STK.2` | rdata stuck at all-ones (was '8'(fault_count_ss)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.VNG.1` | rdata inverted (was '8'(fault_count_ss)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.554.AIM.11` | TIME_0 read has no first-byte bypass of the snapshot | 35:survived 55:killed | a_time0_first_byte_live, timestamp_coherent_across_carry, time_first_byte_live_counter |
| `reg_file.554.AIM.129` | Millisecond timestamp low and middle bytes returned from each other's addresses | 35:killed | watchdog_through_model, telemetry_through_model +1 |
| `reg_file.554.AIM.243` | TIME_0 first-byte bypass returns the live middle byte of the millisecond counter instead of the low byte | 35:survived 55:killed | a_time0_first_byte_live, time_first_byte_live_counter |
| `reg_file.554.AIM.365` | Millisecond timestamp low and top bytes are returned from each other's addresses (non-adjacent pair) | 35:killed | watchdog_through_model, telemetry_through_model +2 |
| `reg_file.554.AIM.429` | The live-counter bypass of the timestamp snapshot is keyed on the end of a read byte (rd_byte_done) instead of the first byte of the read (rd_first) | 194:killed | a_time0_first_byte_live, a_time1_first_byte_live, timestamp_coherent_across_carry, time_first_byte_live_counter +6 |
| `reg_file.554.AIM.469` | The low bytes of the live millisecond timestamp snapshot and the fault-record timestamp are read back from each other's addresses | 210:killed | watchdog_through_model, telemetry_through_model +6 |
| `reg_file.554.BSL.1` | timestamp_ms[7:0] -> [8:1] | 35:survived 55:killed | a_time0_first_byte_live, time_first_byte_live_counter |
| `reg_file.554.BSL.2` | timestamp_snap[7:0] -> [8:1] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.CID.1` | delete the case item 'ADDR_TIME_0': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.CIS.1` | case labels ADDR_TIME_0 and ADDR_TIME_1 swapped | 35:killed | watchdog_through_model, telemetry_through_model +1 |
| `reg_file.554.SDL.1` | delete 'rdata = rd_first ? timestamp_ms[7:0] : timestamp_snap[7:0];' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.SIB.1` | timestamp_ms -> timestamp_snap | 35:survived 55:killed | a_time0_first_byte_live, timestamp_coherent_across_carry, time_first_byte_live_counter |
| `reg_file.554.SIB.2` | timestamp_snap -> timestamp_ms | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.STK.1` | rdata stuck at all-zeros (was 'rd_first ? timestamp_ms[7:0] : timestamp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.STK.2` | rdata stuck at all-ones (was 'rd_first ? timestamp_ms[7:0] : timestamp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.TRN.1` | swap the branches of ?: | 35:survived 55:killed | a_time0_first_byte_live, timestamp_coherent_across_carry, time_first_byte_live_counter |
| `reg_file.554.VNG.1` | rdata inverted (was 'rd_first ? timestamp_ms[7:0] : timestamp') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.555.AIM.12` | TIME_1 read has no first-byte bypass of the snapshot | 35:survived 55:killed | a_time1_first_byte_live, time_first_byte_live_counter |
| `reg_file.555.AIM.251` | The TIME_1 first-byte bypass returns the live low byte of the millisecond counter instead of its middle byte | 35:survived 59:killed | a_time1_first_byte_live, time_first_byte_live_counter, time_2_first_byte_live_counter |
| `reg_file.555.AIM.396` | Millisecond timestamp middle and top bytes are returned from each other's addresses | 180:killed | a_time2_first_byte_live, watchdog_through_model, telemetry_through_model +6 |
| `reg_file.555.BSL.1` | timestamp_ms[15:8] -> [14:7] | 35:survived 59:killed | a_time1_first_byte_live, time_first_byte_live_counter, time_2_first_byte_live_counter |
| `reg_file.555.BSL.2` | timestamp_ms[15:8] -> [16:9] | 35:survived 59:killed | a_time1_first_byte_live, time_first_byte_live_counter, time_2_first_byte_live_counter |
| `reg_file.555.BSL.3` | timestamp_snap[15:8] -> [14:7] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.BSL.4` | timestamp_snap[15:8] -> [16:9] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.CID.1` | delete the case item 'ADDR_TIME_1': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.CIS.1` | case labels ADDR_TIME_1 and ADDR_TIME_2 swapped | 35:killed | watchdog_through_model, telemetry_through_model +2 |
| `reg_file.555.SDL.1` | delete 'rdata = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8]' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.SIB.1` | timestamp_ms -> timestamp_snap | 35:survived 59:killed | a_time1_first_byte_live, time_first_byte_live_counter, time_2_first_byte_live_counter |
| `reg_file.555.SIB.2` | timestamp_snap -> timestamp_ms | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.STK.1` | rdata stuck at all-zeros (was 'rd_first ? timestamp_ms[15:8] : timestam') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.STK.2` | rdata stuck at all-ones (was 'rd_first ? timestamp_ms[15:8] : timestam') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.TRN.1` | swap the branches of ?: | 35:killed | timestamp_coherent_across_carry |
| `reg_file.555.VNG.1` | rdata inverted (was 'rd_first ? timestamp_ms[15:8] : timestam') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.556.AIM.25` | TIME_2 read has no first-byte bypass of the snapshot | 35:survived 59:killed | a_time2_first_byte_live, time_2_first_byte_live_counter |
| `reg_file.556.AIM.257` | TIME_2 first-byte bypass returns the live middle byte of the millisecond counter instead of its top byte | 35:survived 59:killed | a_time2_first_byte_live, time_2_first_byte_live_counter |
| `reg_file.556.AIM.404` | The top bytes of the live millisecond timestamp and of the fault record timestamp are returned from each other's addresses (0x1A and 0x20) | 180:killed | a_time2_first_byte_live, watchdog_through_model, telemetry_through_model +6 |
| `reg_file.556.CID.1` | delete the case item 'ADDR_TIME_2': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.556.CIS.1` | case labels ADDR_TIME_2 and ADDR_BUS_ERR_L swapped | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.556.SDL.1` | delete 'rdata = rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1:16]) : 8'(t' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.556.SIB.1` | timestamp_ms -> timestamp_snap | 35:survived 59:killed | a_time2_first_byte_live, time_2_first_byte_live_counter |
| `reg_file.556.SIB.2` | timestamp_snap -> timestamp_ms | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.556.STK.1` | rdata stuck at all-zeros (was 'rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.556.STK.2` | rdata stuck at all-ones (was 'rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.556.TRN.1` | swap the branches of ?: | 35:killed | timestamp_coherent_across_carry |
| `reg_file.556.VNG.1` | rdata inverted (was 'rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.557.AIM.16` | Bus error counter low and high bytes swapped at their addresses | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.557.BSL.1` | bus_err_count[7:0] -> [8:1] | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.557.CID.1` | delete the case item 'ADDR_BUS_ERR_L': it takes the default branch | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.557.CIS.1` | case labels ADDR_BUS_ERR_L and ADDR_BUS_ERR_H swapped | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.557.SDL.1` | delete 'rdata = (bus_err_count[7:0]);' | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.557.STK.1` | rdata stuck at all-zeros (was '(bus_err_count[7:0])') | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.557.STK.2` | rdata stuck at all-ones (was '(bus_err_count[7:0])') | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.557.VNG.1` | rdata inverted (was '(bus_err_count[7:0])') | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.558.BSL.1` | bus_err_count[15:8] -> [14:7] | 35:survived 59:killed | a_bus_err_bytes_read_back, bus_err_high_byte |
| `reg_file.558.BSL.2` | bus_err_count[15:8] -> [16:9] | 35:lint | make lint: SELRANGE |
| `reg_file.558.CID.1` | delete the case item 'ADDR_BUS_ERR_H': it takes the default branch | 35:killed | bus_error_counter_saturates |
| `reg_file.558.CIS.1` | case labels ADDR_BUS_ERR_H and ADDR_FAULT_CAUSE swapped | 35:killed | telemetry_through_model, random_walk +1 |
| `reg_file.558.SDL.1` | delete 'rdata = (bus_err_count[15:8]);' | 35:killed | bus_error_counter_saturates |
| `reg_file.558.STK.1` | rdata stuck at all-zeros (was '(bus_err_count[15:8])') | 35:killed | bus_error_counter_saturates |
| `reg_file.558.STK.2` | rdata stuck at all-ones (was '(bus_err_count[15:8])') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.558.VNG.1` | rdata inverted (was '(bus_err_count[15:8])') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.559.AIM.397` | The fault record's cause byte and its timestamp low byte are returned from each other's addresses | 180:killed | telemetry_through_model, random_walk +1 |
| `reg_file.559.AIM.470` | The 5-bit fault cause is returned left-justified in FAULT_CAUSE bits [7:3] instead of right-justified in bits [4:0] | 210:killed | telemetry_through_model, random_walk |
| `reg_file.559.CID.1` | delete the case item 'ADDR_FAULT_CAUSE': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.CIS.1` | case labels ADDR_FAULT_CAUSE and ADDR_FTIME_0 swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.559.SDL.1` | delete 'rdata = 8'(fault_reg);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.STK.1` | rdata stuck at all-zeros (was '8'(fault_reg)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.STK.2` | rdata stuck at all-ones (was '8'(fault_reg)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.VNG.1` | rdata inverted (was '8'(fault_reg)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.560.AIM.15` | Fault record timestamp low and middle bytes returned from each other's addresses | 35:killed | telemetry_through_model, random_walk |
| `reg_file.560.AIM.417` | The fault-record timestamp low byte gets the live-timestamp first-byte bypass copied from TIME_0, so a read starting at 0x1E returns the live millisecond counter | 186:survived |  |
| `reg_file.560.AIM.98` | Fault record timestamp low and high bytes returned from each other's addresses | 35:killed | telemetry_through_model, random_walk |
| `reg_file.560.BSL.1` | fault_time[7:0] -> [8:1] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.560.CID.1` | delete the case item 'ADDR_FTIME_0': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.560.CIS.1` | case labels ADDR_FTIME_0 and ADDR_FTIME_1 swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.560.SDL.1` | delete 'rdata = fault_time[7:0];' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.560.STK.1` | rdata stuck at all-zeros (was 'fault_time[7:0]') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.560.STK.2` | rdata stuck at all-ones (was 'fault_time[7:0]') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.560.VNG.1` | rdata inverted (was 'fault_time[7:0]') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.561.AIM.60` | Fault record timestamp middle and high bytes returned from each other's addresses | 35:killed | telemetry_through_model, random_walk |
| `reg_file.561.BSL.1` | fault_time[15:8] -> [14:7] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.561.BSL.2` | fault_time[15:8] -> [16:9] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.561.CID.1` | delete the case item 'ADDR_FTIME_1': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.561.CIS.1` | case labels ADDR_FTIME_1 and ADDR_FTIME_2 swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.561.SDL.1` | delete 'rdata = fault_time[15:8];' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.561.STK.1` | rdata stuck at all-zeros (was 'fault_time[15:8]') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.561.STK.2` | rdata stuck at all-ones (was 'fault_time[15:8]') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.561.VNG.1` | rdata inverted (was 'fault_time[15:8]') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.562.CID.1` | delete the case item 'ADDR_FTIME_2': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.562.CIS.1` | case labels ADDR_FTIME_2 and ADDR_CONTROL swapped | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.562.SDL.1` | delete 'rdata = 8'(fault_time[TIMESTAMP_W-1:16]);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.562.STK.1` | rdata stuck at all-zeros (was '8'(fault_time[TIMESTAMP_W-1:16])') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.562.STK.2` | rdata stuck at all-ones (was '8'(fault_time[TIMESTAMP_W-1:16])') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.562.VNG.1` | rdata inverted (was '8'(fault_time[TIMESTAMP_W-1:16])') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.100` | CONTROL readback bits 2 and 1 carry disable_armed and en_pending in swapped positions | 35:survived 59:killed | a_control_flag_bits, control_writes_through_model, watchdog_through_model +3 |
| `reg_file.569.AIM.133` | CONTROL bits 3 and 1 carry disable_armed and wd_restored in swapped positions | 35:killed | watchdog_through_model, random_walk |
| `reg_file.569.AIM.234` | CONTROL readback bits 2 and 0 carry en_pending and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.254` | CONTROL readback bits 3 and 0 carry wd_restored and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.270` | CONTROL bit 1 (disable armed) is also set when only the threshold unlock is armed | 35:survived 63:killed | a_control_flag_bits, a_control_bits_by_source, key_and_control_flags_third_pass |
| `reg_file.569.AIM.350` | CONTROL bit 0 reports the enable state ANDed with the physical enable switch instead of the register's own spi_enable | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.38` | CONTROL bit 0 reports the pending enable intent instead of the live spi_enable when a change is pending | 35:survived 63:killed | a_control_flag_bits, a_control_bits_by_source, key_and_control_flags_third_pass |
| `reg_file.569.AIM.425` | CONTROL readback places its four status bits in the upper nibble instead of bits [3:0] | 192:killed | a_control_flag_bits, a_control_bits_by_source, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.493` | CONTROL bit 0 reports the host veto (disabled) instead of the live enable state | 224:killed | a_control_flag_bits, a_control_bits_by_source, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.5` | CONTROL readback bits 3 and 2 swapped: wd_restored and en_pending | 35:killed | watchdog_through_model, random_walk |
| `reg_file.569.AIM.518` | CONTROL bit 0 reports the physical enable switch level instead of the register's own live host enable state (spi_enable) | 246:killed | a_control_flag_bits, a_control_bits_by_source, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.69` | CONTROL bits 1 and 0 carry disable_armed and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.93` | CONTROL bit 2 reports the pending enable value instead of the en_pending flag | 35:survived 63:killed | a_control_flag_bits, a_control_bits_by_source, key_and_control_flags_third_pass |
| `reg_file.569.CCS.1` | swap '4'b0' and 'wd_restored' | 35:killed | watchdog_through_model, random_walk |
| `reg_file.569.CID.1` | delete the case item 'ADDR_CONTROL': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.CIS.1` | case labels ADDR_CONTROL and ADDR_WRITE_KEY swapped | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.CST.1` | 4'b0 -> 4'b1 | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.SDL.1` | delete 'rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_e' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.SIB.1` | wd_restored -> wd_expired | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.SIB.2` | en_pending -> en_switch | 35:killed | telemetry_through_model, random_walk |
| `reg_file.569.SIB.3` | en_pending -> scratch_pending | 35:survived 63:killed | a_control_flag_bits, a_control_bits_by_source, key_and_control_flags_third_pass |
| `reg_file.569.SIB.4` | disable_armed -> unlock_armed | 35:survived 63:killed | a_control_flag_bits, a_control_bits_by_source, control_writes_through_model, watchdog_through_model +4 |
| `reg_file.569.STK.1` | rdata stuck at all-zeros (was '{4'b0, wd_restored, en_pending, disable_') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.STK.2` | rdata stuck at all-ones (was '{4'b0, wd_restored, en_pending, disable_') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.VNG.1` | rdata inverted (was '{4'b0, wd_restored, en_pending, disable_') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.570.AIM.24` | WRITE_KEY and DISABLE_KEY readbacks return each other's armed flag | 35:survived 63:killed | a_key_readbacks, key_and_control_flags_third_pass |
| `reg_file.570.AIM.269` | WRITE_KEY readback also reports set when only the host disable is armed | 35:survived |  |
| `reg_file.570.AIM.438` | When the bank is unlocked, the WRITE_KEY readback echoes the magic key byte instead of reporting the armed flag in bit 0 | 198:killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +3 |
| `reg_file.570.CCS.1` | swap '7'b0' and 'unlock_armed' | 35:survived 69:killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed |
| `reg_file.570.CID.1` | delete the case item 'ADDR_WRITE_KEY': it takes the default branch | 35:survived 63:killed | a_key_readbacks, key_and_control_flags_third_pass |
| `reg_file.570.CIS.1` | case labels ADDR_WRITE_KEY and ADDR_DISABLE_KEY swapped | 35:survived 63:killed | a_key_readbacks, key_and_control_flags_third_pass |
| `reg_file.570.CST.1` | 7'b0 -> 7'b1 | 35:killed | random_walk |
| `reg_file.570.SDL.1` | delete 'rdata = {7'b0, unlock_armed};' | 35:survived 69:killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed |
| `reg_file.570.SIB.1` | unlock_armed -> disable_armed | 35:survived 69:killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed |
| `reg_file.570.STK.1` | rdata stuck at all-zeros (was '{7'b0, unlock_armed}') | 35:survived 69:killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed |
| `reg_file.570.STK.2` | rdata stuck at all-ones (was '{7'b0, unlock_armed}') | 35:killed | random_walk |
| `reg_file.570.VNG.1` | rdata inverted (was '{7'b0, unlock_armed}') | 35:killed | random_walk |
| `reg_file.571.AIM.311` | DISABLE_KEY readback also reports set when only the threshold unlock is armed | 35:survived 69:killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed |
| `reg_file.571.AIM.413` | The DISABLE_KEY readback echoes the magic key byte when armed instead of reporting the armed flag in bit 0 | 182:survived |  |
| `reg_file.571.AIM.506` | The DISABLE_KEY readback puts the armed flag in bit 6, its STATUS position, instead of in bit 0 as WRITE_KEY does | 238:survived |  |
| `reg_file.571.CCS.1` | swap '7'b0' and 'disable_armed' | 35:survived |  |
| `reg_file.571.CID.1` | delete the case item 'ADDR_DISABLE_KEY': it takes the default branch | 35:survived |  |
| `reg_file.571.CIS.1` | case labels ADDR_DISABLE_KEY and ADDR_TRIP_RUN swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.571.CST.1` | 7'b0 -> 7'b1 | 35:killed | random_walk |
| `reg_file.571.SDL.1` | delete 'rdata = {7'b0, disable_armed};' | 35:survived |  |
| `reg_file.571.SIB.1` | disable_armed -> unlock_armed | 35:survived 73:killed | a_key_readbacks, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed |
| `reg_file.571.STK.1` | rdata stuck at all-zeros (was '{7'b0, disable_armed}') | 35:survived |  |
| `reg_file.571.STK.2` | rdata stuck at all-ones (was '{7'b0, disable_armed}') | 35:killed | random_walk |
| `reg_file.571.VNG.1` | rdata inverted (was '{7'b0, disable_armed}') | 35:killed | random_walk |
| `reg_file.578.AIM.229` | TRIP_RUN and MAX_STRIKES readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.AIM.284` | TRIP_RUN and MAX_ON readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.AIM.398` | TRIP_RUN and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | 180:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.AIM.443` | TRIP_RUN readback returns the staged temp_trip_run instead of the committed, clamped trip_run | 198:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.AIM.527` | The 6-bit committed TRIP_RUN threshold is read back left-justified in bits [7:2] instead of right-justified | 254:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.AIM.63` | TRIP_RUN and TRIP_SS readbacks return each other's committed threshold | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.CID.1` | delete the case item 'ADDR_TRIP_RUN': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.CIS.1` | case labels ADDR_TRIP_RUN and ADDR_TRIP_SS swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.SDL.1` | delete 'rdata = 8'(trip_run);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.SIB.1` | trip_run -> trip_ss | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.STK.1` | rdata stuck at all-zeros (was '8'(trip_run)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.STK.2` | rdata stuck at all-ones (was '8'(trip_run)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.VNG.1` | rdata inverted (was '8'(trip_run)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.AIM.132` | TRIP_SS and MAX_STRIKES readbacks return each other's committed value | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.AIM.235` | TRIP_SS and MAX_ON readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.AIM.452` | TRIP_SS readback returns the staged temp_trip_ss instead of the committed, clamped trip_ss | 208:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.AIM.467` | TRIP_SS and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | 210:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.CID.1` | delete the case item 'ADDR_TRIP_SS': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.CIS.1` | case labels ADDR_TRIP_SS and ADDR_MAX_STRIKES swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.SDL.1` | delete 'rdata = 8'(trip_ss);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.SIB.1` | trip_ss -> trip_run | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.STK.1` | rdata stuck at all-zeros (was '8'(trip_ss)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.STK.2` | rdata stuck at all-ones (was '8'(trip_ss)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.VNG.1` | rdata inverted (was '8'(trip_ss)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.AIM.101` | MAX_STRIKES and MAX_ON readbacks return each other's committed value | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.AIM.368` | MAX_STRIKES and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.AIM.453` | MAX_STRIKES readback returns the staged temp_max_strk instead of the committed, clamped strike limit | 208:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.AIM.72` | MAX_STRIKES readback returns the live strike counter instead of the committed, clamped strike limit | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.CID.1` | delete the case item 'ADDR_MAX_STRIKES': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.CIS.1` | case labels ADDR_MAX_STRIKES and ADDR_MAX_ON swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.SDL.1` | delete 'rdata = 8'(max_strikes);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.STK.1` | rdata stuck at all-zeros (was '8'(max_strikes)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.STK.2` | rdata stuck at all-ones (was '8'(max_strikes)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.VNG.1` | rdata inverted (was '8'(max_strikes)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.AIM.230` | MAX_ON and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.AIM.28` | MAX_ON readback returns the staged temp register instead of the committed, clamped max_on_limit | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.CID.1` | delete the case item 'ADDR_MAX_ON': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.CIS.1` | case labels ADDR_MAX_ON and ADDR_HICCUP_0 swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.SDL.1` | delete 'rdata = 8'(max_on_limit);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.STK.1` | rdata stuck at all-zeros (was '8'(max_on_limit)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.STK.2` | rdata stuck at all-ones (was '8'(max_on_limit)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.581.VNG.1` | rdata inverted (was '8'(max_on_limit)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.AIM.130` | HICCUP_0 and HICCUP_2 readbacks return each other's byte of hiccup_base | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.AIM.236` | The low bytes of hiccup_base and clean_run_target are read back from each other's addresses | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.AIM.52` | HICCUP_0 and HICCUP_1 readbacks return each other's byte of hiccup_base | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.BSL.1` | hiccup_base[7:0] -> [8:1] | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.CID.1` | delete the case item 'ADDR_HICCUP_0': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.CIS.1` | case labels ADDR_HICCUP_0 and ADDR_HICCUP_1 swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.SDL.1` | delete 'rdata = hiccup_base[7:0];' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.STK.1` | rdata stuck at all-zeros (was 'hiccup_base[7:0]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.STK.2` | rdata stuck at all-ones (was 'hiccup_base[7:0]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.582.VNG.1` | rdata inverted (was 'hiccup_base[7:0]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.AIM.454` | HICCUP_1 readback returns the staged hiccup temp byte instead of the middle byte of the committed hiccup_base | 208:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.AIM.468` | The middle bytes of hiccup_base and clean_run_target are read back from each other's addresses | 210:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.AIM.61` | HICCUP_1 and HICCUP_2 readbacks return each other's byte of hiccup_base | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.BSL.1` | hiccup_base[15:8] -> [14:7] | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.BSL.2` | hiccup_base[15:8] -> [16:9] | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.CID.1` | delete the case item 'ADDR_HICCUP_1': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.CIS.1` | case labels ADDR_HICCUP_1 and ADDR_HICCUP_2 swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.SDL.1` | delete 'rdata = hiccup_base[15:8];' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.STK.1` | rdata stuck at all-zeros (was 'hiccup_base[15:8]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.STK.2` | rdata stuck at all-ones (was 'hiccup_base[15:8]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.583.VNG.1` | rdata inverted (was 'hiccup_base[15:8]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.AIM.231` | The top bytes of hiccup_base and clean_run_target are read back from each other's addresses | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.AIM.478` | The HICCUP_2 readback returns the top bits of hiccup_base left-justified in the byte instead of right-justified, so it no longer matches the little-endian write layout | 212:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.CID.1` | delete the case item 'ADDR_HICCUP_2': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.CIS.1` | case labels ADDR_HICCUP_2 and ADDR_CYC_PER_STEP swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.SDL.1` | delete 'rdata = 8'(hiccup_base[HICCUP_BASE_W-1:16]);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.STK.1` | rdata stuck at all-zeros (was '8'(hiccup_base[HICCUP_BASE_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.STK.2` | rdata stuck at all-ones (was '8'(hiccup_base[HICCUP_BASE_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.584.VNG.1` | rdata inverted (was '8'(hiccup_base[HICCUP_BASE_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.585.AIM.44` | CYC_PER_STEP readback returns the staged temp register instead of the committed, clamped cycles_per_step | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.585.CID.1` | delete the case item 'ADDR_CYC_PER_STEP': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.585.CIS.1` | case labels ADDR_CYC_PER_STEP and ADDR_CLEAN_RUN_0 swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.585.SDL.1` | delete 'rdata = 8'(cycles_per_step);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.585.STK.1` | rdata stuck at all-zeros (was '8'(cycles_per_step)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.585.STK.2` | rdata stuck at all-ones (was '8'(cycles_per_step)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.585.VNG.1` | rdata inverted (was '8'(cycles_per_step)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.AIM.131` | CLEAN_RUN_0 and CLEAN_RUN_2 readbacks return each other's byte of clean_run_target | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.AIM.455` | CLEAN_RUN_0 readback returns the staged clean-run temp byte instead of the low byte of the committed clean_run_target | 208:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.AIM.62` | CLEAN_RUN_0 and CLEAN_RUN_1 readbacks return each other's byte of clean_run_target | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.BSL.1` | clean_run_target[7:0] -> [8:1] | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.CID.1` | delete the case item 'ADDR_CLEAN_RUN_0': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.CIS.1` | case labels ADDR_CLEAN_RUN_0 and ADDR_CLEAN_RUN_1 swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.SDL.1` | delete 'rdata = clean_run_target[7:0];' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.STK.1` | rdata stuck at all-zeros (was 'clean_run_target[7:0]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.STK.2` | rdata stuck at all-ones (was 'clean_run_target[7:0]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.586.VNG.1` | rdata inverted (was 'clean_run_target[7:0]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.AIM.53` | CLEAN_RUN_1 and CLEAN_RUN_2 readbacks return each other's byte of clean_run_target | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.BSL.1` | clean_run_target[15:8] -> [14:7] | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.BSL.2` | clean_run_target[15:8] -> [16:9] | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.CID.1` | delete the case item 'ADDR_CLEAN_RUN_1': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.CIS.1` | case labels ADDR_CLEAN_RUN_1 and ADDR_CLEAN_RUN_2 swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.SDL.1` | delete 'rdata = clean_run_target[15:8];' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.STK.1` | rdata stuck at all-zeros (was 'clean_run_target[15:8]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.STK.2` | rdata stuck at all-ones (was 'clean_run_target[15:8]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.587.VNG.1` | rdata inverted (was 'clean_run_target[15:8]') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.AIM.490` | The CLEAN_RUN_2 readback returns the top bits of clean_run_target left-justified in the byte instead of right-justified, so it no longer matches the little-endian write layout | 222:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.CID.1` | delete the case item 'ADDR_CLEAN_RUN_2': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.SDL.1` | delete 'rdata = 8'(clean_run_target[CLEAN_RUN_W-1:16]);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.STK.1` | rdata stuck at all-zeros (was '8'(clean_run_target[CLEAN_RUN_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.STK.2` | rdata stuck at all-ones (was '8'(clean_run_target[CLEAN_RUN_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.VNG.1` | rdata inverted (was '8'(clean_run_target[CLEAN_RUN_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.590.CST.1` | 8'h00 -> 8'h1 | 35:killed | a_unmapped_reads_zero, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.590.SDL.1` | delete 'rdata = 8'h00;' | 35:survived |  |
| `reg_file.601.EDG.1` | posedge clk -> negedge clk | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.619.BDL.1` | empty the 12-statement body of the if at line 619 | 35:survived 77:killed | a_reset_values, reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset |
| `reg_file.619.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:survived 73:killed | a_reset_values, reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset |
| `reg_file.619.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.619.UOD.1` | drop the '!' before rst_n | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.621.CST.1` | '0 -> '1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.621.SDL.1` | delete 'temp_dirty <= '0;' | 35:survived 77:killed | a_reset_values, reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset |
| `reg_file.622.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.622.SDL.1` | delete 'temp_trip_run <= '0;' | 35:survived |  |
| `reg_file.622.SIB.1` | assigns to temp_trip_ss instead of temp_trip_run | 35:survived |  |
| `reg_file.623.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.623.SDL.1` | delete 'temp_trip_ss <= '0;' | 35:survived |  |
| `reg_file.623.SIB.1` | assigns to temp_trip_run instead of temp_trip_ss | 35:survived |  |
| `reg_file.624.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.624.SDL.1` | delete 'temp_max_strk <= '0;' | 35:survived |  |
| `reg_file.624.SIB.1` | assigns to temp_max_on instead of temp_max_strk | 35:survived |  |
| `reg_file.625.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.625.SDL.1` | delete 'temp_max_on <= '0;' | 35:survived |  |
| `reg_file.625.SIB.1` | assigns to temp_max_strk instead of temp_max_on | 35:survived |  |
| `reg_file.626.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.626.SDL.1` | delete 'temp_hiccup_0 <= '0;' | 35:survived |  |
| `reg_file.626.SIB.1` | assigns to temp_clean_0 instead of temp_hiccup_0 | 35:survived |  |
| `reg_file.626.SIB.2` | assigns to temp_hiccup_1 instead of temp_hiccup_0 | 35:survived |  |
| `reg_file.627.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.627.SDL.1` | delete 'temp_hiccup_1 <= '0;' | 35:survived |  |
| `reg_file.627.SIB.1` | assigns to temp_hiccup_0 instead of temp_hiccup_1 | 35:survived |  |
| `reg_file.627.SIB.2` | assigns to temp_hiccup_2 instead of temp_hiccup_1 | 35:survived |  |
| `reg_file.628.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.628.SDL.1` | delete 'temp_hiccup_2 <= '0;' | 35:survived |  |
| `reg_file.628.SIB.1` | assigns to temp_hiccup_0 instead of temp_hiccup_2 | 35:survived |  |
| `reg_file.628.SIB.2` | assigns to temp_hiccup_1 instead of temp_hiccup_2 | 35:survived |  |
| `reg_file.629.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.629.SDL.1` | delete 'temp_cyc_step <= '0;' | 35:survived |  |
| `reg_file.630.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.630.SDL.1` | delete 'temp_clean_0 <= '0;' | 35:survived |  |
| `reg_file.630.SIB.1` | assigns to temp_clean_1 instead of temp_clean_0 | 35:survived |  |
| `reg_file.630.SIB.2` | assigns to temp_hiccup_0 instead of temp_clean_0 | 35:survived |  |
| `reg_file.631.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.631.SDL.1` | delete 'temp_clean_1 <= '0;' | 35:survived |  |
| `reg_file.631.SIB.1` | assigns to temp_clean_0 instead of temp_clean_1 | 35:survived |  |
| `reg_file.631.SIB.2` | assigns to temp_hiccup_1 instead of temp_clean_1 | 35:survived |  |
| `reg_file.632.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.632.SDL.1` | delete 'temp_clean_2 <= '0;' | 35:survived |  |
| `reg_file.632.SIB.1` | assigns to temp_clean_1 instead of temp_clean_2 | 35:survived |  |
| `reg_file.632.SIB.2` | assigns to temp_hiccup_2 instead of temp_clean_2 | 35:survived |  |
| `reg_file.636.AIM.226` | The end-of-transaction dirty-bit clear loses to a write strobe on the same clock, so the staging path wins over the clear | 35:survived |  |
| `reg_file.636.AIM.262` | Staged threshold dirty bits are consumed only by an accepted commit, so a CRC-valid transaction whose threshold writes were rejected leaves them staged | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.CND.1` | if (txn_abort \|\| integrity_OK) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.CSK.1` | if (txn_abort \|\| integrity_OK) -> if (1'b0): never taken | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.CSK.2` | if (txn_abort \|\| integrity_OK) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.CTD.1` | drop the term 'txn_abort' | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, random_walk |
| `reg_file.636.CTD.2` | drop the term 'integrity_OK' | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.CTN.1` | negate the term 'txn_abort' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.CTN.2` | negate the term 'integrity_OK' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.EDL.1` | delete the else branch at line 636 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.636.LCR.1` | \|\| -> && | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.638.AIM.204` | The CLEAN_RUN dirty bits are not cleared at a transaction boundary, so a staged clean-run byte survives into later transactions | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.638.AIM.219` | The CYC_PER_STEP dirty bit is not cleared at a transaction boundary, so a staged ramp step survives into later transactions | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.638.AIM.224` | The HICCUP dirty bits are not cleared at a transaction boundary, so a staged hiccup_base byte survives into later transactions | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.638.AIM.225` | The live-threshold dirty bits (TRIP_RUN, TRIP_SS, MAX_STRIKES, MAX_ON) are not cleared at a transaction boundary, so a staged threshold survives into later transactions | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.638.CST.1` | 0 -> 1 | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.638.SDL.1` | delete 'temp_dirty <= 0;' | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.642.AIM.125` | Threshold writes are staged only while the unlock key is armed, though the header says they are accepted regardless and checked at commit | 35:killed | threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.642.AIM.419` | Threshold writes are staged only while the supervisor is in S_OFF, applying the S_OFF-only rule to the whole bank at staging time | 186:killed | a_dirty_is_what_was_written, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.642.AIM.475` | The S_OFF-only rule is applied at staging time: outside S_OFF, writes to HICCUP, CYC_PER_STEP and CLEAN_RUN are dropped without being staged, instead of being checked at commit | 212:killed | a_dirty_is_what_was_written, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.642.CND.1` | if (wr_en) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.642.CSK.1` | if (wr_en) -> if (1'b0): never taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.642.CSK.2` | if (wr_en) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, control_writes_through_model +3 |
| `reg_file.642.EDL.1` | delete the else branch at line 642 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.644.AIM.519` | The threshold staging decoder looks only at the offset within a bank (addr[3:0]), so writes to SCRATCH, STATUS, DISABLE_KEY, CONTROL and other low addresses alias onto the threshold temp registers | 246:killed | a_dirty_is_what_was_written, a_trip_ss_clamped_full_width, write_scratch_read_back, bad_crc_write_rejected +7 |
| `reg_file.646.BDL.1` | empty the 2-statement body of the case item at line 646 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.646.CID.1` | delete the case item 'ADDR_TRIP_RUN': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.646.CIS.1` | case labels ADDR_TRIP_RUN and ADDR_TRIP_SS swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.AIM.174` | TRIP_RUN and TRIP_SS writes are staged into each other's temp register while their dirty bits stay put | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.AIM.530` | A TRIP_RUN write is staged with only its low TRIP_W bits, so an over-range threshold wraps before the run-window clamp sees it | 256:killed | a_trip_run_clamped_full_width, random_walk, clamp_over_range_low_bits_small |
| `reg_file.648.SDL.1` | delete 'temp_trip_run <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.SIB.1` | assigns to temp_trip_ss instead of temp_trip_run | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.STK.1` | temp_trip_run stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.STK.2` | temp_trip_run stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.VNG.1` | temp_trip_run inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.649.AIM.188` | TRIP_RUN and TRIP_SS writes set each other's dirty bit while their values go to the right temp registers | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.649.AIM.517` | A TRIP_RUN write is marked dirty only when it differs from the committed trip_run, so writing back the present value is not counted as a threshold write | 244:killed | a_dirty_is_what_was_written, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.649.BSL.1` | temp_dirty[0] -> [1] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.649.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.649.SDL.1` | delete 'temp_dirty[0] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.653.BDL.1` | empty the 2-statement body of the case item at line 653 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.653.CID.1` | delete the case item 'ADDR_TRIP_SS': it takes the default branch | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.653.CIS.1` | case labels ADDR_TRIP_SS and ADDR_MAX_STRIKES swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.AIM.464` | TRIP_SS and MAX_STRIKES writes are staged into each other's temp register while their dirty bits stay put | 210:killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.655.AIM.531` | A TRIP_SS write is staged with only its low TRIP_W bits, so an over-range soft-start threshold wraps before the soft-start clamp sees it | 256:killed | a_trip_ss_clamped_full_width, random_walk, clamp_over_range_low_bits_small |
| `reg_file.655.SDL.1` | delete 'temp_trip_ss <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.SIB.1` | assigns to temp_trip_run instead of temp_trip_ss | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.STK.1` | temp_trip_ss stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.STK.2` | temp_trip_ss stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.VNG.1` | temp_trip_ss inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.656.AIM.295` | A TRIP_SS write also marks the TRIP_RUN dirty bit, so TRIP_RUN commits from a stale temp | 35:survived 109:killed | a_dirty_is_what_was_written, single_register_writes |
| `reg_file.656.AIM.300` | TRIP_SS write sets the MAX_STRIKES dirty bit and a MAX_STRIKES write sets the TRIP_SS dirty bit, while values go to the right temp registers | 35:killed | random_walk |
| `reg_file.656.BSL.1` | temp_dirty[1] -> [0] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.656.BSL.2` | temp_dirty[1] -> [2] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.656.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.656.SDL.1` | delete 'temp_dirty[1] <= 1'b1;' | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.660.BDL.1` | empty the 2-statement body of the case item at line 660 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.660.CID.1` | delete the case item 'ADDR_MAX_STRIKES': it takes the default branch | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.660.CIS.1` | case labels ADDR_MAX_STRIKES and ADDR_MAX_ON swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.662.AIM.175` | MAX_STRIKES and MAX_ON writes are staged into each other's temp register while their dirty bits stay put | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.662.AIM.507` | A MAX_STRIKES write is staged with only its low STRIKE_W bits, so an over-range limit wraps before the downward-only clamp sees it | 238:killed | random_walk, threshold_clamp_regions |
| `reg_file.662.SDL.1` | delete 'temp_max_strk <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.662.SIB.1` | assigns to temp_max_on instead of temp_max_strk | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.662.STK.1` | temp_max_strk stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.662.STK.2` | temp_max_strk stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.662.VNG.1` | temp_max_strk inverted (was 'wdata') | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.663.AIM.187` | MAX_STRIKES and MAX_ON writes set each other's dirty bit while their values go to the right temp registers | 35:killed | random_walk |
| `reg_file.663.BSL.1` | temp_dirty[2] -> [1] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.663.BSL.2` | temp_dirty[2] -> [3] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.663.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.663.SDL.1` | delete 'temp_dirty[2] <= 1'b1;' | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.667.BDL.1` | empty the 2-statement body of the case item at line 667 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.667.CID.1` | delete the case item 'ADDR_MAX_ON': it takes the default branch | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.667.CIS.1` | case labels ADDR_MAX_ON and ADDR_HICCUP_0 swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.669.AIM.465` | MAX_ON and HICCUP_0 writes are staged into each other's temp register while their dirty bits stay put | 210:killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.669.SDL.1` | delete 'temp_max_on <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.669.SIB.1` | assigns to temp_max_strk instead of temp_max_on | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.669.STK.1` | temp_max_on stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.669.STK.2` | temp_max_on stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.669.VNG.1` | temp_max_on inverted (was 'wdata') | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.670.AIM.296` | A MAX_ON write also marks the MAX_STRIKES dirty bit, so MAX_STRIKES commits from a stale temp | 35:survived 109:killed | a_dirty_is_what_was_written, single_register_writes |
| `reg_file.670.BSL.1` | temp_dirty[3] -> [2] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.670.BSL.2` | temp_dirty[3] -> [4] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.670.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.670.SDL.1` | delete 'temp_dirty[3] <= 1'b1;' | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.674.BDL.1` | empty the 2-statement body of the case item at line 674 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.674.CID.1` | delete the case item 'ADDR_HICCUP_0': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.674.CIS.1` | case labels ADDR_HICCUP_0 and ADDR_HICCUP_1 swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.676.AIM.176` | HICCUP_0 and HICCUP_1 writes are staged into each other's byte of the hiccup temp, so the committed hiccup_base has its low two bytes swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.676.SDL.1` | delete 'temp_hiccup_0 <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.676.SIB.1` | assigns to temp_clean_0 instead of temp_hiccup_0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.676.SIB.2` | assigns to temp_hiccup_1 instead of temp_hiccup_0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.676.STK.1` | temp_hiccup_0 stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.676.STK.2` | temp_hiccup_0 stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.676.VNG.1` | temp_hiccup_0 inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.677.AIM.304` | A HICCUP_0 write marks the CLEAN_RUN byte-0 dirty bit instead of the HICCUP byte-0 dirty bit | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.677.BSL.1` | temp_dirty[4] -> [3] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.677.BSL.2` | temp_dirty[4] -> [5] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.677.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.677.SDL.1` | delete 'temp_dirty[4] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.681.BDL.1` | empty the 2-statement body of the case item at line 681 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.681.CID.1` | delete the case item 'ADDR_HICCUP_1': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.681.CIS.1` | case labels ADDR_HICCUP_1 and ADDR_HICCUP_2 swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.683.AIM.194` | HICCUP_1 and HICCUP_2 writes are staged into each other's byte of the hiccup temp, so the committed hiccup_base has its upper two bytes swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.683.SDL.1` | delete 'temp_hiccup_1 <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.683.SIB.1` | assigns to temp_hiccup_0 instead of temp_hiccup_1 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.683.SIB.2` | assigns to temp_hiccup_2 instead of temp_hiccup_1 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.683.STK.1` | temp_hiccup_1 stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.683.STK.2` | temp_hiccup_1 stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.683.VNG.1` | temp_hiccup_1 inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.684.AIM.298` | A HICCUP_1 write also marks the HICCUP_0 dirty bit, so a transaction missing byte 0 looks complete | 35:survived 109:killed | a_dirty_is_what_was_written, single_register_writes |
| `reg_file.684.BSL.1` | temp_dirty[5] -> [4] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.684.BSL.2` | temp_dirty[5] -> [6] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.684.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.684.SDL.1` | delete 'temp_dirty[5] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.688.BDL.1` | empty the 2-statement body of the case item at line 688 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.688.CID.1` | delete the case item 'ADDR_HICCUP_2': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.688.CIS.1` | case labels ADDR_HICCUP_2 and ADDR_CYC_PER_STEP swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.690.AIM.466` | HICCUP_2 and CYC_PER_STEP writes are staged into each other's temp register while their dirty bits stay put | 210:killed | threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.690.SDL.1` | delete 'temp_hiccup_2 <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.690.SIB.1` | assigns to temp_hiccup_0 instead of temp_hiccup_2 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.690.SIB.2` | assigns to temp_hiccup_1 instead of temp_hiccup_2 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.690.STK.1` | temp_hiccup_2 stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.690.STK.2` | temp_hiccup_2 stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.690.VNG.1` | temp_hiccup_2 inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.691.AIM.301` | HICCUP_2 and CYC_PER_STEP writes set each other's dirty bit, so hiccup_base never looks fully written | 35:killed | random_walk |
| `reg_file.691.BSL.1` | temp_dirty[6] -> [5] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.691.BSL.2` | temp_dirty[6] -> [7] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.691.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.691.SDL.1` | delete 'temp_dirty[6] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.695.BDL.1` | empty the 2-statement body of the case item at line 695 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.695.CID.1` | delete the case item 'ADDR_CYC_PER_STEP': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.695.CIS.1` | case labels ADDR_CYC_PER_STEP and ADDR_CLEAN_RUN_0 swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.697.AIM.299` | CYC_PER_STEP and CLEAN_RUN_0 writes are staged into each other's temp register while their dirty bits stay put | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.697.SDL.1` | delete 'temp_cyc_step <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.697.STK.1` | temp_cyc_step stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.697.STK.2` | temp_cyc_step stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.697.VNG.1` | temp_cyc_step inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.698.AIM.261` | A CYC_PER_STEP write marks the MAX_ON dirty bit instead of its own, so the staged ramp step is never committed | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.698.AIM.297` | A CYC_PER_STEP write also marks the HICCUP_2 dirty bit, making hiccup_base look partially written | 35:survived 109:killed | a_dirty_is_what_was_written, single_register_writes |
| `reg_file.698.BSL.1` | temp_dirty[7] -> [6] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.698.BSL.2` | temp_dirty[7] -> [8] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.698.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.698.SDL.1` | delete 'temp_dirty[7] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.702.BDL.1` | empty the 2-statement body of the case item at line 702 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.702.CID.1` | delete the case item 'ADDR_CLEAN_RUN_0': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.702.CIS.1` | case labels ADDR_CLEAN_RUN_0 and ADDR_CLEAN_RUN_1 swapped | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.704.AIM.195` | CLEAN_RUN_0 and CLEAN_RUN_1 writes are staged into each other's byte of the clean-run temp, so the committed clean_run_target has its low two bytes swapped | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.704.SDL.1` | delete 'temp_clean_0 <= wdata;' | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.704.SIB.1` | assigns to temp_clean_1 instead of temp_clean_0 | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.704.SIB.2` | assigns to temp_hiccup_0 instead of temp_clean_0 | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.704.STK.1` | temp_clean_0 stuck at all-zeros (was 'wdata') | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.704.STK.2` | temp_clean_0 stuck at all-ones (was 'wdata') | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.704.VNG.1` | temp_clean_0 inverted (was 'wdata') | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.705.BSL.1` | temp_dirty[8] -> [7] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.705.BSL.2` | temp_dirty[8] -> [9] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.705.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.705.SDL.1` | delete 'temp_dirty[8] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.709.BDL.1` | empty the 2-statement body of the case item at line 709 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.709.CID.1` | delete the case item 'ADDR_CLEAN_RUN_1': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.709.CIS.1` | case labels ADDR_CLEAN_RUN_1 and ADDR_CLEAN_RUN_2 swapped | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.711.AIM.177` | CLEAN_RUN_1 and CLEAN_RUN_2 writes are staged into each other's byte of the clean-run temp, so the committed clean_run_target has its upper two bytes swapped | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.711.SDL.1` | delete 'temp_clean_1 <= wdata;' | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.711.SIB.1` | assigns to temp_clean_0 instead of temp_clean_1 | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.711.SIB.2` | assigns to temp_hiccup_1 instead of temp_clean_1 | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.711.STK.1` | temp_clean_1 stuck at all-zeros (was 'wdata') | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.711.STK.2` | temp_clean_1 stuck at all-ones (was 'wdata') | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.711.VNG.1` | temp_clean_1 inverted (was 'wdata') | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.712.AIM.305` | A CLEAN_RUN_1 write marks the HICCUP byte-1 dirty bit instead of the CLEAN_RUN byte-1 dirty bit | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.712.BSL.1` | temp_dirty[9] -> [10] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.712.BSL.2` | temp_dirty[9] -> [8] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.712.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.712.SDL.1` | delete 'temp_dirty[9] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.716.BDL.1` | empty the 2-statement body of the case item at line 716 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.716.CID.1` | delete the case item 'ADDR_CLEAN_RUN_2': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.718.SDL.1` | delete 'temp_clean_2 <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.718.SIB.1` | assigns to temp_clean_1 instead of temp_clean_2 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.718.SIB.2` | assigns to temp_hiccup_2 instead of temp_clean_2 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.718.STK.1` | temp_clean_2 stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.718.STK.2` | temp_clean_2 stuck at all-ones (was 'wdata') | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.718.VNG.1` | temp_clean_2 inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.719.BSL.1` | temp_dirty[10] -> [11] | 35:lint | make lint: SELRANGE |
| `reg_file.719.BSL.2` | temp_dirty[10] -> [9] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.719.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.719.SDL.1` | delete 'temp_dirty[10] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.734.AIM.6` | hiccup_base assembled big-endian from the three temp bytes instead of little-endian | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.734.CCS.1` | swap 'temp_hiccup_2' and 'temp_hiccup_1' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.734.SDL.1` | delete 'temp_hiccup_full = {temp_hiccup_2, temp_hiccup_1, temp_hiccu' | 35:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `reg_file.734.SIB.1` | temp_hiccup_2 -> temp_hiccup_0 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.SIB.2` | temp_hiccup_2 -> temp_hiccup_1 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.SIB.3` | temp_hiccup_1 -> temp_hiccup_0 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.SIB.4` | temp_hiccup_1 -> temp_hiccup_2 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.SIB.5` | temp_hiccup_0 -> temp_clean_0 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.SIB.6` | temp_hiccup_0 -> temp_hiccup_1 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.STK.1` | temp_hiccup_full stuck at all-zeros (was '{temp_hiccup_2, temp_hiccup_1, temp_hicc') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.STK.2` | temp_hiccup_full stuck at all-ones (was '{temp_hiccup_2, temp_hiccup_1, temp_hicc') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.734.VNG.1` | temp_hiccup_full inverted (was '{temp_hiccup_2, temp_hiccup_1, temp_hicc') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.735.AIM.400` | clean_run_target is reassembled big-endian from the three CLEAN_RUN temp bytes instead of little-endian | 180:killed | bank_writeback_while_running, random_walk +6 |
| `reg_file.735.AIM.7` | clean_run_target middle and low bytes swapped when reassembled | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.735.CCS.1` | swap 'temp_clean_2' and 'temp_clean_1' | 35:killed | bank_writeback_while_running, random_walk |
| `reg_file.735.SDL.1` | delete 'temp_clean_full = {temp_clean_2, temp_clean_1, temp_clean_0}' | 35:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `reg_file.735.SIB.1` | temp_clean_2 -> temp_clean_1 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.SIB.2` | temp_clean_2 -> temp_hiccup_2 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.SIB.3` | temp_clean_1 -> temp_clean_0 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.SIB.4` | temp_clean_1 -> temp_hiccup_1 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.SIB.5` | temp_clean_0 -> temp_clean_1 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.SIB.6` | temp_clean_0 -> temp_hiccup_0 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.STK.1` | temp_clean_full stuck at all-zeros (was '{temp_clean_2, temp_clean_1, temp_clean_') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.STK.2` | temp_clean_full stuck at all-ones (was '{temp_clean_2, temp_clean_1, temp_clean_') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.735.VNG.1` | temp_clean_full inverted (was '{temp_clean_2, temp_clean_1, temp_clean_') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.742.AIM.220` | hiccup_base completeness check looks at the CLEAN_RUN dirty bits instead of the HICCUP dirty bits | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.742.AIM.37` | hiccup_base completeness check ignores the top byte (HICCUP_2), so only two of the three bytes need to be written | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| `reg_file.742.AIM.409` | The hiccup_base completeness check also requires the neighbouring CYC_PER_STEP byte (0x57), as if it were a fourth hiccup byte | 182:killed | a_write_rejected_matches_decision, random_walk, clean_run_alone_and_cut_frames |
| `reg_file.742.AIM.521` | hiccup_base counts as complete once its first byte (HICCUP_0) is written, as if a write to byte 0 meant the auto-increment would cover bytes 1 and 2 | 254:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.742.AIM.76` | The hiccup_base completeness check ignores byte 0 (HICCUP_0), so only the upper two bytes need to be written | 35:survived 158:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| `reg_file.742.BSL.1` | temp_dirty[6:4] -> [5:3] | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| `reg_file.742.BSL.2` | temp_dirty[6:4] -> [7:5] | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.742.RDX.1` | reduction &temp_dirty -> \|temp_dirty | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.742.SDL.1` | delete 'hiccup_all = &temp_dirty[6:4];' | 35:lint | make lint: UNDRIVEN |
| `reg_file.742.STK.1` | hiccup_all stuck at all-zeros (was '&temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.742.STK.2` | hiccup_all stuck at all-ones (was '&temp_dirty[6:4]') | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.742.VNG.1` | hiccup_all inverted (was '&temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.743.AIM.112` | hiccup_any does not see a write to HICCUP_2 on its own | 35:survived 158:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, multibyte_partial_without_byte_0 |
| `reg_file.743.AIM.402` | hiccup_any does not see a write to HICCUP_0 on its own, so a HICCUP_0-only transaction is not treated as a partial hiccup_base write | 180:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| `reg_file.743.AIM.503` | hiccup_any leaves out the middle byte (HICCUP_1), so a transaction that writes only HICCUP_1 is not seen as touching hiccup_base | 232:survived |  |
| `reg_file.743.BSL.1` | temp_dirty[6:4] -> [5:3] | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.743.BSL.2` | temp_dirty[6:4] -> [7:5] | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| `reg_file.743.RDX.1` | reduction \|temp_dirty -> &temp_dirty | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.743.SDL.1` | delete 'hiccup_any = \|temp_dirty[6:4];' | 35:lint | make lint: UNDRIVEN |
| `reg_file.743.STK.1` | hiccup_any stuck at all-zeros (was '\|temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.743.STK.2` | hiccup_any stuck at all-ones (was '\|temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.743.VNG.1` | hiccup_any inverted (was '\|temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.744.AIM.221` | clean_run_target completeness check looks at the HICCUP dirty bits instead of the CLEAN_RUN dirty bits | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.744.AIM.46` | CLEAN_RUN completeness check ignores byte 0, so only the upper two bytes need to be written | 35:survived 158:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| `reg_file.744.AIM.522` | clean_run_target counts as complete once its first byte (CLEAN_RUN_0) is written, as if byte 0 meant the whole register would follow | 254:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.744.AIM.77` | The clean_run_target completeness check ignores the top byte (CLEAN_RUN_2), so only two of three bytes need to be written | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, random_walk +1 |
| `reg_file.744.BSL.1` | temp_dirty[10:8] -> [11:9] | 35:lint | make lint: SELRANGE |
| `reg_file.744.BSL.2` | temp_dirty[10:8] -> [9:7] | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, random_walk +1 |
| `reg_file.744.RDX.1` | reduction &temp_dirty -> \|temp_dirty | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.744.SDL.1` | delete 'clean_all = &temp_dirty[10:8];' | 35:lint | make lint: UNDRIVEN |
| `reg_file.744.STK.1` | clean_all stuck at all-zeros (was '&temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.744.STK.2` | clean_all stuck at all-ones (was '&temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.744.VNG.1` | clean_all inverted (was '&temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.745.AIM.113` | clean_any does not see a write to CLEAN_RUN_2 on its own | 35:survived 158:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, multibyte_partial_without_byte_0 |
| `reg_file.745.AIM.403` | clean_any does not see a write to CLEAN_RUN_0 on its own, so a CLEAN_RUN_0-only transaction is not treated as a partial clean_run_target write | 180:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk |
| `reg_file.745.AIM.410` | clean_any also counts the CYC_PER_STEP dirty bit, as if 0x57 belonged to the clean-run group | 182:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| `reg_file.745.AIM.504` | clean_any leaves out the middle byte (CLEAN_RUN_1), so a transaction that writes only CLEAN_RUN_1 is not seen as touching clean_run_target | 232:survived |  |
| `reg_file.745.BSL.1` | temp_dirty[10:8] -> [11:9] | 35:lint | make lint: SELRANGE |
| `reg_file.745.BSL.2` | temp_dirty[10:8] -> [9:7] | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.745.RDX.1` | reduction \|temp_dirty -> &temp_dirty | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk |
| `reg_file.745.SDL.1` | delete 'clean_any = \|temp_dirty[10:8];' | 35:lint | make lint: UNDRIVEN |
| `reg_file.745.STK.1` | clean_any stuck at all-zeros (was '\|temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| `reg_file.745.STK.2` | clean_any stuck at all-ones (was '\|temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.745.VNG.1` | clean_any inverted (was '\|temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| `reg_file.751.AIM.109` | S_OFF-only registers (hiccup_base, cycles_per_step, clean_run_target) are also changeable during soft start | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, random_walk +1 |
| `reg_file.751.AIM.138` | S_OFF-only registers (hiccup_base, cycles_per_step, clean_run_target) are also changeable in S_RUN | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.751.AIM.277` | S_OFF-only registers are treated as changeable when the host has disabled the converter (spi_enable low) instead of when the supervisor is in S_OFF | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.751.AIM.30` | S_OFF-only registers are also treated as changeable in S_HICCUP | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, random_walk +1 |
| `reg_file.751.AIM.374` | S_OFF-only registers are changeable only in S_OFF while the host veto is held, not in S_OFF whatever spi_enable is | 168:killed | a_write_rejected_matches_decision, a_clean_run_clamped, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.751.AIM.462` | S_OFF-only registers are treated as changeable while the physical enable switch is off, instead of while the supervisor is in S_OFF | 208:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.751.ENM.1` | S_OFF -> S_SS | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.751.ROR.1` | == -> != | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.751.SDL.1` | delete 'off_ok = (sup_state == S_OFF);' | 35:lint | make lint: UNDRIVEN |
| `reg_file.751.STK.1` | off_ok stuck at all-zeros (was '(sup_state == S_OFF)') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.751.STK.2` | off_ok stuck at all-ones (was '(sup_state == S_OFF)') | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.751.VNG.1` | off_ok inverted (was '(sup_state == S_OFF)') | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.780.AIM.105` | The cycles_per_step change test also runs whenever a hiccup_base byte is written, comparing a stale cyc_step temp | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.780.AIM.232` | The cycles_per_step change test is qualified by the MAX_ON dirty bit instead of the CYC_PER_STEP dirty bit | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.780.AIM.267` | Write-back of an S_OFF-only register's present value is treated as a change, so any write to CYC_PER_STEP, HICCUP or CLEAN_RUN is refused outside S_OFF | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.780.AIM.380` | The cycles_per_step write-back test ignores bit 7 of the staged byte, so a value that differs from the live one only in bit 7 counts as a write-back | 170:survived 176:killed | a_off_only_registers, a_write_rejected_matches_decision, writeback_differs_in_unheld_bits +1 |
| `reg_file.780.AIM.449` | MAX_ON is counted as an S_OFF-only register in the change test, so changing the duty ceiling outside S_OFF rejects the whole threshold transaction | 206:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.780.AIM.450` | MAX_STRIKES is counted as an S_OFF-only register in the change test, so changing the strike limit outside S_OFF rejects the whole threshold transaction | 206:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.780.AIM.510` | The CYC_PER_STEP write-back test compares the staged ramp step with the neighbouring live duty ceiling (max_on_limit) instead of the live cycles_per_step | 242:killed | a_trip_run_clamped_full_width, a_write_rejected_matches_decision, bank_writeback_while_running, random_walk +4 |
| `reg_file.780.AIM.65` | cycles_per_step write-back test compares against the default instead of the live register | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.780.AIM.89` | off_change compares the clamped CYC_PER_STEP value with the live register instead of the raw staged value | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running |
| `reg_file.780.BSL.1` | temp_dirty[7] -> [6] | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.780.BSL.2` | temp_dirty[7] -> [8] | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model +1 |
| `reg_file.780.CTD.1` | drop the term '(temp_dirty[7] && (temp_cyc_step != 8'(c' | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.780.CTD.2` | drop the term 'temp_dirty[7]' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.780.CTD.3` | drop the term '(temp_cyc_step != 8'(cycles_per_step))' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.780.CTD.4` | drop the term '(hiccup_any && (temp_hiccup_full != 24'(' | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, bank_writeback_while_running +1 |
| `reg_file.780.CTN.1` | negate the term '(temp_dirty[7] && (temp_cyc_step != 8'(c' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.780.CTN.2` | negate the term 'temp_dirty[7]' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.780.CTN.3` | negate the term '(temp_cyc_step != 8'(cycles_per_step))' | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.780.LCR.1` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.780.ROR.1` | != -> == | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.780.SDL.1` | delete 'off_change = (temp_dirty[7] && (temp_cyc_step != 8'(cycles_p' | 35:lint | make lint: UNDRIVEN |
| `reg_file.780.STK.1` | off_change stuck at all-zeros (was '(temp_dirty[7] && (temp_cyc_step != 8'(c') | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.780.STK.2` | off_change stuck at all-ones (was '(temp_dirty[7] && (temp_cyc_step != 8'(c') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.780.VNG.1` | off_change inverted (was '(temp_dirty[7] && (temp_cyc_step != 8'(c') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.781.AIM.185` | The hiccup_base change test compares the staged value with the reset default instead of the live register | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.781.AIM.222` | off_change compares staged hiccup_base against the live clean_run_target instead of the live hiccup_base | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.781.AIM.29` | off_change compares only the low two bytes of hiccup_base, ignoring the top byte | 35:survived 113:killed | a_off_only_registers, a_write_rejected_matches_decision, off_only_change_per_register +1 |
| `reg_file.781.AIM.379` | The hiccup_base write-back test compares only the staged bits that fit in the register, so a staged value that differs from the live one only above bit HICCUP_BASE_W-1 counts as a write-back | 170:survived 176:killed | a_off_only_registers, a_write_rejected_matches_decision, writeback_differs_in_unheld_bits +1 |
| `reg_file.781.AIM.90` | off_change compares the clamped hiccup_base with the live value instead of the raw staged bytes | 35:survived 113:killed | a_write_rejected_matches_decision, off_only_change_per_register |
| `reg_file.781.CTD.1` | drop the term 'hiccup_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.781.CTD.2` | drop the term '(temp_hiccup_full != 24'(hiccup_base))' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.781.CTD.3` | drop the term '(clean_any && (temp_clean_full != 24'(cl' | 35:survived 113:killed | a_off_only_registers, a_write_rejected_matches_decision, off_only_change_per_register +1 |
| `reg_file.781.CTN.1` | negate the term '(hiccup_any && (temp_hiccup_full != 24'(' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.781.CTN.2` | negate the term 'hiccup_any' | 35:killed | a_write_rejected_matches_decision, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.781.CTN.3` | negate the term '(temp_hiccup_full != 24'(hiccup_base))' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.781.LCR.1` | \|\| -> && | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.781.LCR.2` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.781.ROR.1` | != -> == | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.781.SIB.1` | hiccup_any -> clean_any | 35:survived 113:killed | a_off_only_registers, a_write_rejected_matches_decision, off_only_change_per_register +1 |
| `reg_file.781.SIB.2` | hiccup_any -> hiccup_all | 35:survived |  |
| `reg_file.781.SIB.3` | temp_hiccup_full -> temp_clean_full | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.AIM.186` | The clean_run_target change test compares the staged value with the reset default instead of the live register | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.782.AIM.223` | off_change compares staged clean_run_target against the live hiccup_base instead of the live clean_run_target | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.AIM.441` | The clean_run_target write-back test compares only the staged bits that fit in the register, so a staged value that differs from the live one only above bit CLEAN_RUN_W-1 counts as a write-back | 198:killed | a_write_rejected_matches_decision, off_only_change_per_register |
| `reg_file.782.AIM.57` | off_change compares only the low two bytes of clean_run_target | 35:survived 113:killed | a_off_only_registers, a_write_rejected_matches_decision, off_only_change_per_register +1 |
| `reg_file.782.AIM.91` | off_change compares the clamped clean_run_target with the live value instead of the raw staged bytes | 35:survived 113:killed | a_write_rejected_matches_decision, off_only_change_per_register |
| `reg_file.782.CTD.1` | drop the term 'clean_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.782.CTD.2` | drop the term '(temp_clean_full != 24'(clean_run_target' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.CTN.1` | negate the term '(clean_any && (temp_clean_full != 24'(cl' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.782.CTN.2` | negate the term 'clean_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.782.CTN.3` | negate the term '(temp_clean_full != 24'(clean_run_target' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.LCR.1` | \|\| -> && | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, bank_writeback_while_running +1 |
| `reg_file.782.LCR.2` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.782.ROR.1` | != -> == | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.SIB.1` | clean_any -> clean_all | 35:survived |  |
| `reg_file.782.SIB.2` | clean_any -> hiccup_any | 35:survived 117:killed | a_off_only_registers, a_write_rejected_matches_decision, clean_run_alone_and_cut_frames +1 |
| `reg_file.782.SIB.3` | temp_clean_full -> temp_hiccup_full | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.802.AIM.104` | The write-access key is not required when MAX_STRIKES is the only threshold written in the transaction | 35:survived 117:killed | a_write_rejected_matches_decision, a_no_key_no_change, single_register_writes, keyless_threshold_writes +1 |
| `reg_file.802.AIM.144` | The threshold unlock key is not required when the transaction only writes back the present values of S_OFF-only registers | 35:survived 117:killed | a_write_rejected_matches_decision, keyless_threshold_writes |
| `reg_file.802.AIM.156` | The write-access key is required only for the S_OFF-only registers, so the four live thresholds (TRIP_RUN, TRIP_SS, MAX_STRIKES, MAX_ON) commit without it | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| `reg_file.802.AIM.157` | An armed host-disable key is accepted as the threshold write-access key | 35:survived 117:killed | a_no_key_no_change, a_write_rejected_matches_decision, control_flags_in_long_writes, threshold_commit_with_disable_key_armed +1 |
| `reg_file.802.AIM.31` | The write-access key is only enforced outside S_OFF | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| `reg_file.802.AIM.325` | The write-access key is not required when MAX_ON is the only threshold written in the transaction | 35:survived 117:killed | a_no_key_no_change, a_write_rejected_matches_decision, single_register_writes, keyless_threshold_writes +1 |
| `reg_file.802.AIM.326` | The write-access key is not required when TRIP_RUN is the only threshold written in the transaction | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| `reg_file.802.AIM.340` | The write-access key is required only in S_OFF; outside S_OFF threshold writes commit without it | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, random_walk +1 |
| `reg_file.802.AIM.354` | A threshold transaction is rejected whenever a host-disable arming is still outstanding, even with the unlock key armed | 35:survived 117:killed | a_clean_run_clamped, a_write_rejected_matches_decision, threshold_commit_with_disable_key_armed |
| `reg_file.802.AIM.358` | The write-access key is not required when CYC_PER_STEP is the only register written in the transaction | 35:survived 117:killed | a_no_key_no_change, a_write_rejected_matches_decision, single_register_writes, keyless_threshold_writes +1 |
| `reg_file.802.AIM.359` | The write-access key is not required when TRIP_SS is the only register written in the transaction | 35:survived 117:killed | a_no_key_no_change, a_write_rejected_matches_decision, single_register_writes, keyless_threshold_writes +1 |
| `reg_file.802.AIM.444` | The threshold unlock is treated as already lapsed on the clock the arm-expiry timer saturates, so a commit landing on that clock is rejected although the key is still armed | 198:survived 204:killed | a_commit_at_saturation_accepted, a_write_rejected_matches_decision, threshold_commit_on_saturating_clock |
| `reg_file.802.CTD.1` | drop the term '!unlock_armed' | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| `reg_file.802.CTD.2` | drop the term '(off_change && !off_ok)' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.802.SDL.1` | delete 'threshold_reject = !unlock_armed \|\| (off_change && !off_ok) ' | 35:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `reg_file.802.SIB.1` | unlock_armed -> disable_armed | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.802.STK.1` | threshold_reject stuck at all-zeros (was '!unlock_armed \|\| (off_change && !off_ok)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.802.STK.2` | threshold_reject stuck at all-ones (was '!unlock_armed \|\| (off_change && !off_ok)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.802.UOD.1` | drop the '!' before unlock_armed | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.802.VNG.1` | threshold_reject inverted (was '!unlock_armed \|\| (off_change && !off_ok)') | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.803.CTD.1` | drop the term 'off_change' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.803.CTD.2` | drop the term '!off_ok' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.803.CTD.3` | drop the term '(hiccup_any && !hiccup_all)' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.803.CTN.1` | negate the term '(off_change && !off_ok)' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.803.CTN.2` | negate the term 'off_change' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.803.LCR.1` | \|\| -> && | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.803.LCR.2` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.803.SIB.1` | off_change -> off_ok | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.803.SIB.2` | off_ok -> off_change | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.803.UOD.1` | drop the '!' before off_ok | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.804.AIM.172` | The partial hiccup_base rule fires only when byte 0 was written, so a transaction writing only HICCUP_1 or HICCUP_2 is not seen as partial | 35:survived 117:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| `reg_file.804.AIM.329` | The partial hiccup_base rule is applied only when the transaction also changes an S_OFF-only value | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| `reg_file.804.AIM.339` | The partial multi-byte hiccup_base/clean_run_target rule is enforced only in S_OFF, though the header says it holds in every state | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.804.AIM.387` | The strict multi-byte rule treats hiccup_base and clean_run_target as one six-byte group, so touching either register requires all bytes of both to be written | 178:killed | a_write_rejected_matches_decision, a_clean_run_clamped, threshold_writes_through_model, random_walk +4 |
| `reg_file.804.AIM.41` | The partial multi-byte hiccup_base rule is only enforced outside S_OFF | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| `reg_file.804.AIM.416` | The partial hiccup_base rule only fires when the stale-plus-new staged bytes differ from the live value, so a partial write that happens to reassemble to the live value is accepted | 186:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| `reg_file.804.CTD.1` | drop the term 'hiccup_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.804.CTD.2` | drop the term '!hiccup_all' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.804.CTD.3` | drop the term '(clean_any && !clean_all)' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.804.CTN.1` | negate the term '(hiccup_any && !hiccup_all)' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.804.CTN.2` | negate the term 'hiccup_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.804.LCR.1` | \|\| -> && | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.804.LCR.2` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.804.SIB.1` | hiccup_any -> clean_any | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.804.SIB.2` | hiccup_any -> hiccup_all | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.804.SIB.3` | hiccup_all -> clean_all | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.804.SIB.4` | hiccup_all -> hiccup_any | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.804.UOD.1` | drop the '!' before hiccup_all | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.805.AIM.150` | The partial multi-byte clean_run_target rule is only enforced outside S_OFF | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.805.AIM.173` | The partial clean_run_target rule fires only when byte 0 was written, so a transaction writing only CLEAN_RUN_1 or CLEAN_RUN_2 is not seen as partial | 35:survived 117:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, multibyte_partial_without_byte_0 +1 |
| `reg_file.805.AIM.357` | The partial clean_run_target rule fires only when the staged value differs from the live one, so a partial write that happens to match is accepted | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk |
| `reg_file.805.CTD.1` | drop the term 'clean_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.805.CTD.2` | drop the term '!clean_all' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.805.CTN.1` | negate the term '(clean_any && !clean_all)' | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.805.CTN.2` | negate the term 'clean_any' | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk +1 |
| `reg_file.805.LCR.1` | \|\| -> && | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.805.LCR.2` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.805.SIB.1` | clean_any -> clean_all | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.805.SIB.2` | clean_any -> hiccup_any | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.805.SIB.3` | clean_all -> clean_any | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.805.SIB.4` | clean_all -> hiccup_all | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.805.UOD.1` | drop the '!' before clean_all | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.812.EDG.1` | posedge clk -> negedge clk | 35:killed | a_live_regs_move_only_on_commit, a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.838.BDL.1` | empty the 8-statement body of the if at line 838 | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.838.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.838.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.838.UOD.1` | drop the '!' before rst_n | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, threshold_writes_through_model +4 |
| `reg_file.840.AIM.152` | trip_run resets to the soft-start default threshold instead of the run default | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.840.SDL.1` | delete 'trip_run <= TRIP_W'(TRIP_RUN_DEFAULT);' | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.840.SIB.1` | assigns to trip_ss instead of trip_run | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.840.STK.1` | trip_run stuck at all-zeros (was 'TRIP_W'(TRIP_RUN_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.840.STK.2` | trip_run stuck at all-ones (was 'TRIP_W'(TRIP_RUN_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.840.VNG.1` | trip_run inverted (was 'TRIP_W'(TRIP_RUN_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.841.AIM.108` | trip_ss resets to the run-window default threshold instead of the soft-start default | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.841.SDL.1` | delete 'trip_ss <= TRIP_W'(TRIP_SS_DEFAULT);' | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.841.SIB.1` | assigns to trip_run instead of trip_ss | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.841.STK.1` | trip_ss stuck at all-zeros (was 'TRIP_W'(TRIP_SS_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.841.STK.2` | trip_ss stuck at all-ones (was 'TRIP_W'(TRIP_SS_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.841.VNG.1` | trip_ss inverted (was 'TRIP_W'(TRIP_SS_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.842.AIM.97` | max_strikes resets to a single strike instead of the default strike limit | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.842.SDL.1` | delete 'max_strikes <= STRIKE_W'(MAX_STRIKES_DEFAULT);' | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.842.STK.1` | max_strikes stuck at all-zeros (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.842.STK.2` | max_strikes stuck at all-ones (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)') | 35:survived |  |
| `reg_file.842.VNG.1` | max_strikes inverted (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.843.AIM.68` | max_on_limit resets to the minimum on-time instead of the default ceiling | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.843.SDL.1` | delete 'max_on_limit <= ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);' | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.843.STK.1` | max_on_limit stuck at all-zeros (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.843.STK.2` | max_on_limit stuck at all-ones (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.843.VNG.1` | max_on_limit inverted (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)') | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.844.AIM.67` | hiccup_base resets to the maximum cool-down instead of the default | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.844.SDL.1` | delete 'hiccup_base <= HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS);' | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.844.STK.1` | hiccup_base stuck at all-zeros (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.844.STK.2` | hiccup_base stuck at all-ones (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.844.VNG.1` | hiccup_base inverted (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)') | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.845.AIM.49` | cycles_per_step resets to the maximum ramp step length instead of the default | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.845.SDL.1` | delete 'cycles_per_step <= CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT);' | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.845.STK.1` | cycles_per_step stuck at all-zeros (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.845.STK.2` | cycles_per_step stuck at all-ones (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.845.VNG.1` | cycles_per_step inverted (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.846.AIM.66` | clean_run_target resets to the minimum clean-run length instead of the default | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.846.SDL.1` | delete 'clean_run_target <= CLEAN_RUN_W'(CLEAN_RUN_CYCLES);' | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.846.STK.1` | clean_run_target stuck at all-zeros (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)') | 35:killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.846.STK.2` | clean_run_target stuck at all-ones (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)') | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.846.VNG.1` | clean_run_target inverted (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)') | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.847.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.847.SDL.1` | delete 'write_rejected <= 1'b0;' | 35:killed | a_reset_values, watchdog_through_model, telemetry_through_model +3 |
| `reg_file.850.AIM.512` | write_rejected is cleared by the WRITE_KEY write strobe, as if arming the unlock key started a fresh attempt, instead of only by an accepted threshold commit | 242:killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.854.AIM.102` | Threshold commit/reject also runs on an aborted (bad-CRC) transaction | 35:killed | a_live_regs_move_only_on_commit, a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, random_walk |
| `reg_file.854.AIM.117` | The 'a threshold was written' test ignores the HICCUP dirty bits, so a hiccup_base-only transaction is neither committed nor flagged | 35:survived 121:killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| `reg_file.854.AIM.118` | The 'a threshold was written' test ignores the CYC_PER_STEP dirty bit, so a CYC_PER_STEP-only transaction is neither committed nor flagged | 35:survived 121:killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| `reg_file.854.AIM.119` | The 'a threshold was written' test ignores the MAX_STRIKES dirty bit, so a MAX_STRIKES-only transaction is neither committed nor flagged | 35:survived 121:killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| `reg_file.854.AIM.145` | The 'a threshold was written' test ignores the TRIP_SS dirty bit, so a TRIP_SS-only transaction is neither committed nor flagged | 35:survived 121:killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| `reg_file.854.AIM.26` | Commit and write_rejected update ignore the CLEAN_RUN dirty bits | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.854.AIM.272` | write_rejected is cleared by reading STATUS instead of staying until an accepted threshold commit | 35:killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.854.AIM.317` | Staged threshold writes commit (or get flagged as rejected) only while the host has the converter enabled; with spi_enable low a validated threshold transaction is silently dropped | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.854.AIM.349` | Threshold commit/reject is skipped when a CONTROL enable/disable change is pending in the same transaction | 35:killed | a_write_rejected_matches_decision, control_writes_through_model |
| `reg_file.854.AIM.401` | A validated transaction that only writes WRITE_KEY is treated as a threshold commit, so it clears write_rejected | 180:killed | a_write_rejected_only_at_threshold_commit, key_only_commits_release_keys |
| `reg_file.854.AIM.45` | The 'a threshold was written' test ignores the TRIP_RUN dirty bit, so a TRIP_RUN-only transaction is neither committed nor flagged | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.854.AIM.485` | A SCRATCH-only validated transaction is evaluated as a threshold transaction, so it sets or clears write_rejected | 214:killed | a_write_rejected_only_at_threshold_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.854.AIM.88` | The 'a threshold was written' test ignores the MAX_ON dirty bit, so a MAX_ON-only transaction is neither committed nor flagged | 35:survived 121:killed | a_write_rejected_matches_decision, keyless_refusal_raises_flag |
| `reg_file.854.CND.1` | if (integrity_OK && \|temp_dirty) -> if (!(...)) | 35:killed | a_write_rejected_only_at_threshold_commit, a_live_regs_move_only_on_commit, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.854.CSK.1` | if (integrity_OK && \|temp_dirty) -> if (1'b0): never taken | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.854.CSK.2` | if (integrity_OK && \|temp_dirty) -> if (1'b1): always taken | 35:killed | a_write_rejected_only_at_threshold_commit, a_live_regs_move_only_on_commit, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.854.CTD.1` | drop the term 'integrity_OK' | 35:killed | a_live_regs_move_only_on_commit, a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.854.CTD.2` | drop the term '\|temp_dirty' | 35:killed | a_write_rejected_only_at_threshold_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.854.CTN.1` | negate the term 'integrity_OK' | 35:killed | a_live_regs_move_only_on_commit, a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.854.CTN.2` | negate the term '\|temp_dirty' | 35:killed | a_write_rejected_only_at_threshold_commit, a_write_rejected_matches_decision, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.854.EDL.1` | delete the else branch at line 854 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.854.LCR.1` | && -> \|\| | 35:killed | a_write_rejected_only_at_threshold_commit, a_live_regs_move_only_on_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.854.RDX.1` | reduction \|temp_dirty -> &temp_dirty | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.858.AIM.347` | A previously flagged rejection (write_rejected) makes every later threshold transaction be rejected too, so the flag can never clear | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.858.AIM.348` | Threshold writes are refused while the watchdog-restored flag is set, as if a watchdog release froze the threshold bank | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.858.CND.1` | if (threshold_reject) -> if (!(...)) | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.858.CSK.1` | if (threshold_reject) -> if (1'b0): never taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.858.CSK.2` | if (threshold_reject) -> if (1'b1): always taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.860.AIM.206` | A rejection caused by changing an S_OFF-only register outside S_OFF is not reported in write_rejected | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.860.AIM.207` | A rejection caused by a partial multi-byte hiccup_base/clean_run_target write is not reported in write_rejected | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.860.AIM.264` | A rejected threshold transaction still commits MAX_ON, so the all-or-nothing rule has a hole for the duty ceiling | 35:killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| `reg_file.860.AIM.265` | A rejected threshold transaction still commits MAX_STRIKES, breaking all-or-nothing for the strike limit | 35:killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| `reg_file.860.AIM.266` | A rejected threshold transaction still commits CYC_PER_STEP, even outside S_OFF or without the unlock key | 35:killed | a_off_only_registers, a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| `reg_file.860.AIM.372` | A rejected threshold transaction still commits TRIP_SS, so all-or-nothing has a hole for the soft-start trip threshold | 168:killed | a_rejected_commit_changes_nothing, a_no_key_no_change, threshold_writes_through_model, random_walk +6 |
| `reg_file.860.AIM.373` | A rejected transaction still commits a fully written hiccup_base, bypassing both the key and the S_OFF-only rule | 168:killed | a_off_only_registers, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk +7 |
| `reg_file.860.AIM.42` | A rejected transaction still commits TRIP_RUN when the key is armed, breaking all-or-nothing | 35:killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.860.AIM.84` | A rejection caused by a missing unlock key is not reported in write_rejected | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.860.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.860.SDL.1` | delete 'write_rejected <= 1'b1;' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.861.AIM.473` | A rejected threshold transaction still commits a fully written clean_run_target, so all-or-nothing has a hole for the clean-run length that bypasses both the key and the S_OFF-only rule | 212:killed | a_off_only_registers, a_rejected_commit_changes_nothing, random_walk, control_flags_in_long_writes +7 |
| `reg_file.864.EDL.1` | delete the else branch at line 864 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.866.AIM.200` | write_rejected is cleared only by an accepted transaction that wrote a live threshold (TRIP/MAX), not by an accepted S_OFF-only write | 35:survived 162:killed | a_write_rejected_matches_decision, keyed_commit_without_trip_run, off_only_acceptance_clears_refusal |
| `reg_file.866.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.866.SDL.1` | delete 'write_rejected <= 1'b0;' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.AIM.275` | TRIP_RUN is committed only in S_OFF, as if it were an S_OFF-only register, though it is safe to change live | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.AIM.36` | trip_run is committed through the soft-start clamp (WINDOW_SS) instead of the run-window clamp | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.868.AIM.364` | trip_run is also committed when only TRIP_SS was written, from a stale TRIP_RUN temp | 35:survived 162:killed | a_only_written_thresholds_change, keyed_commit_without_trip_run |
| `reg_file.868.AIM.422` | An accepted TRIP_RUN write is silently dropped while the converter is in S_RUN, as if the run threshold could not change under regulation | 192:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.868.BSL.1` | temp_dirty[0] -> [1] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.868.CND.1` | if (temp_dirty[0]) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.CSK.1` | if (temp_dirty[0]) -> if (1'b1): always taken | 35:survived 162:killed | a_only_written_thresholds_change, keyed_commit_without_trip_run, off_only_acceptance_clears_refusal |
| `reg_file.868.SDL.1` | delete 'trip_run <= clamp_trip_run (temp_trip_run);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.SIB.1` | assigns to trip_ss instead of trip_run | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.SIB.2` | temp_trip_run -> temp_trip_ss | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.STK.1` | trip_run stuck at all-zeros (was 'clamp_trip_run (temp_trip_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.STK.2` | trip_run stuck at all-ones (was 'clamp_trip_run (temp_trip_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.VNG.1` | trip_run inverted (was 'clamp_trip_run (temp_trip_run)') | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.869.AIM.21` | trip_ss is committed through the run-window clamp (WINDOW_RUN) instead of the soft-start clamp (WINDOW_SS) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.869.AIM.321` | TRIP_SS is committed only in S_OFF, treated like an S_OFF-only register though it is safe to change live | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.869.AIM.421` | An accepted TRIP_SS write is silently dropped while the supervisor is in soft start, as if the soft-start threshold could not change during the ramp | 192:killed | random_walk |
| `reg_file.869.BSL.1` | temp_dirty[1] -> [0] | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.869.BSL.2` | temp_dirty[1] -> [2] | 35:killed | random_walk |
| `reg_file.869.CND.1` | if (temp_dirty[1]) -> if (!(...)) | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.869.CSK.1` | if (temp_dirty[1]) -> if (1'b1): always taken | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.869.SDL.1` | delete 'trip_ss <= clamp_trip_ss (temp_trip_ss);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.869.SIB.1` | assigns to trip_run instead of trip_ss | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.869.SIB.2` | temp_trip_ss -> temp_trip_run | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.869.STK.1` | trip_ss stuck at all-zeros (was 'clamp_trip_ss (temp_trip_ss)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.869.STK.2` | trip_ss stuck at all-ones (was 'clamp_trip_ss (temp_trip_ss)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.869.VNG.1` | trip_ss inverted (was 'clamp_trip_ss (temp_trip_ss)') | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.870.AIM.276` | MAX_STRIKES is committed only in S_OFF, though the live thresholds may change in any state | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.870.AIM.363` | max_strikes is also committed when only MAX_ON was written, from a stale MAX_STRIKES temp | 35:survived 121:killed | a_only_written_thresholds_change, stale_temps_not_committed |
| `reg_file.870.AIM.423` | An accepted MAX_STRIKES write is silently dropped during a hiccup cool-down, as if the strike limit were frozen while strikes are being counted | 192:killed | random_walk |
| `reg_file.870.AIM.471` | An accepted MAX_STRIKES write below the present strike level is silently dropped, as if lowering the limit under a live strike count were unsafe | 210:killed | random_walk |
| `reg_file.870.AIM.483` | The 'DOWNWARD ONLY' clamp rule for MAX_STRIKES is misread as 'the strike limit may only be lowered': an accepted write raising max_strikes is dropped | 214:killed | threshold_writes_through_model, random_walk +2 |
| `reg_file.870.BSL.1` | temp_dirty[2] -> [1] | 35:killed | a_only_written_thresholds_change, random_walk |
| `reg_file.870.BSL.2` | temp_dirty[2] -> [3] | 35:killed | random_walk |
| `reg_file.870.CND.1` | if (temp_dirty[2]) -> if (!(...)) | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.870.CSK.1` | if (temp_dirty[2]) -> if (1'b1): always taken | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.870.SDL.1` | delete 'max_strikes <= clamp_max_strikes(temp_max_strk);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.870.SIB.1` | temp_max_strk -> temp_max_on | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.870.STK.1` | max_strikes stuck at all-zeros (was 'clamp_max_strikes(temp_max_strk)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.870.STK.2` | max_strikes stuck at all-ones (was 'clamp_max_strikes(temp_max_strk)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.870.VNG.1` | max_strikes inverted (was 'clamp_max_strikes(temp_max_strk)') | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.871.AIM.320` | A MAX_ON write is committed to max_on_limit only outside S_RUN, as if the duty ceiling could not be changed while running | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.871.AIM.435` | MAX_ON is committed through the ramp-step clamp (1..64) instead of the duty-ceiling clamp (MIN_ON_COUNTS..default), a copy-paste of the neighbouring line | 194:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.871.AIM.482` | The 'DOWNWARD ONLY' rule for MAX_ON is misread as 'may only lower the present limit': an accepted MAX_ON write that would raise max_on_limit is silently dropped | 214:killed | random_walk, threshold_clamp_regions +1 |
| `reg_file.871.BSL.1` | temp_dirty[3] -> [2] | 35:killed | a_only_written_thresholds_change, random_walk |
| `reg_file.871.BSL.2` | temp_dirty[3] -> [4] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.871.CND.1` | if (temp_dirty[3]) -> if (!(...)) | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.871.CSK.1` | if (temp_dirty[3]) -> if (1'b1): always taken | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.871.SDL.1` | delete 'max_on_limit <= clamp_max_on (temp_max_on);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.871.SIB.1` | temp_max_on -> temp_max_strk | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.871.STK.1` | max_on_limit stuck at all-zeros (was 'clamp_max_on (temp_max_on)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.871.STK.2` | max_on_limit stuck at all-ones (was 'clamp_max_on (temp_max_on)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.871.VNG.1` | max_on_limit inverted (was 'clamp_max_on (temp_max_on)') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.AIM.197` | cycles_per_step is committed on the MAX_ON dirty bit instead of its own CYC_PER_STEP dirty bit | 35:killed | a_off_only_registers, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.872.AIM.360` | cycles_per_step is also committed whenever a hiccup_base write is accepted, from a stale CYC_PER_STEP temp | 35:killed | a_only_written_thresholds_change, random_walk |
| `reg_file.872.AIM.381` | CYC_PER_STEP is committed straight from the staged byte, without the ramp-step clamp | 170:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +5 |
| `reg_file.872.AIM.436` | CYC_PER_STEP is committed through the duty-ceiling clamp (MIN_ON_COUNTS..default) instead of the ramp-step clamp (1..64) | 194:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +5 |
| `reg_file.872.BSL.1` | temp_dirty[7] -> [6] | 35:killed | a_only_written_thresholds_change, random_walk |
| `reg_file.872.BSL.2` | temp_dirty[7] -> [8] | 35:killed | threshold_writes_through_model |
| `reg_file.872.CND.1` | if (temp_dirty[7]) -> if (!(...)) | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.CSK.1` | if (temp_dirty[7]) -> if (1'b1): always taken | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.872.SDL.1` | delete 'cycles_per_step <= clamp_cyc_step (temp_cyc_step);' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.STK.1` | cycles_per_step stuck at all-zeros (was 'clamp_cyc_step (temp_cyc_step)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.STK.2` | cycles_per_step stuck at all-ones (was 'clamp_cyc_step (temp_cyc_step)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.VNG.1` | cycles_per_step inverted (was 'clamp_cyc_step (temp_cyc_step)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.873.AIM.361` | hiccup_base is also committed whenever a clean_run_target write is accepted, from stale hiccup temps | 35:survived 121:killed | a_off_only_registers, a_multibyte_whole_or_nothing, clean_run_alone_and_cut_frames, stale_temps_not_committed +1 |
| `reg_file.873.AIM.382` | hiccup_base is committed straight from the three staged bytes, without the cool-down clamp | 170:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk +6 |
| `reg_file.873.CND.1` | if (hiccup_any) -> if (!(...)) | 35:killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.873.CSK.1` | if (hiccup_any) -> if (1'b1): always taken | 35:killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.873.SDL.1` | delete 'hiccup_base <= clamp_hiccup (temp_hiccup_full);' | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.873.SIB.1` | hiccup_any -> clean_any | 35:killed | random_walk |
| `reg_file.873.SIB.2` | hiccup_any -> hiccup_all | 35:survived |  |
| `reg_file.873.SIB.3` | temp_hiccup_full -> temp_clean_full | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.873.STK.1` | hiccup_base stuck at all-zeros (was 'clamp_hiccup (temp_hiccup_full)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.873.STK.2` | hiccup_base stuck at all-ones (was 'clamp_hiccup (temp_hiccup_full)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.873.VNG.1` | hiccup_base inverted (was 'clamp_hiccup (temp_hiccup_full)') | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.874.AIM.362` | clean_run_target is also committed whenever a hiccup_base write is accepted, from stale clean-run temps | 35:killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.874.AIM.383` | clean_run_target is committed straight from the three staged bytes, without the clean-run clamp | 170:killed | a_clean_run_clamped, a_thresholds_in_safe_range, random_walk, status_flags_in_long_writes +6 |
| `reg_file.874.CND.1` | if (clean_any) -> if (!(...)) | 35:killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.874.CSK.1` | if (clean_any) -> if (1'b1): always taken | 35:killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.874.SDL.1` | delete 'clean_run_target <= clamp_clean_run (temp_clean_full);' | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.874.SIB.1` | clean_any -> clean_all | 35:survived |  |
| `reg_file.874.SIB.2` | clean_any -> hiccup_any | 35:killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.874.SIB.3` | temp_clean_full -> temp_hiccup_full | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.874.STK.1` | clean_run_target stuck at all-zeros (was 'clamp_clean_run (temp_clean_full)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.874.STK.2` | clean_run_target stuck at all-ones (was 'clamp_clean_run (temp_clean_full)') | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.874.VNG.1` | clean_run_target inverted (was 'clamp_clean_run (temp_clean_full)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.878.AIM.106` | write_rejected is also cleared by an aborted (bad-CRC) transaction, not only by an accepted threshold commit | 35:killed | a_write_rejected_only_at_threshold_commit, random_walk |
| `reg_file.878.AIM.457` | STATUS bit 7 (write_rejected) is treated as write-1-to-clear: any write strobe to STATUS clears it, though only an accepted threshold commit may | 208:killed | a_write_rejected_only_at_threshold_commit, random_walk, status_flags_in_long_writes +6 |
| `reg_file.878.AIM.477` | write_rejected is also cleared by a rise of the physical enable switch, though only an accepted threshold commit may clear it | 212:killed | a_write_rejected_only_at_threshold_commit, random_walk |
| `reg_file.878.AIM.502` | write_rejected is cleared when the bus-silence watchdog releases the veto, though only an accepted threshold commit may clear it | 232:killed | a_write_rejected_only_at_threshold_commit, random_walk, reset_mid_transaction_reg_file +2 |
| `reg_file.878.AIM.516` | write_rejected is also set by an aborted (bad-CRC) transaction that had staged threshold writes, mixing up a failed frame with a refused threshold write | 244:killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, random_walk |
| `reg_file.878.AIM.92` | write_rejected is cleared by any validated transaction, including one that wrote no threshold | 35:killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.889.EDG.1` | posedge clk -> negedge clk | 35:killed | a_live_regs_move_only_on_commit, a_unlock_key_rises_only_on_key, write_scratch_read_back, bad_crc_write_rejected +12 |
| `reg_file.903.BDL.1` | empty the 10-statement body of the if at line 903 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.903.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.903.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.903.UOD.1` | drop the '!' before rst_n | 35:killed | a_reset_values, idle_bus_after_reset, write_scratch_read_back +6 |
| `reg_file.905.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.905.SDL.1` | delete 'arm_timer <= '0;' | 35:survived |  |
| `reg_file.906.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.906.SDL.1` | delete 'spi_enable <= 1'b1;' | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.907.CST.1` | 8'h00 -> 8'h1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.907.SDL.1` | delete 'scratch_r <= 8'h00;' | 35:killed | a_reset_values, bad_crc_write_rejected, thresholds_reset_defaults +6 |
| `reg_file.907.SIB.1` | assigns to scratch_temp instead of scratch_r | 35:killed | a_reset_values, bad_crc_write_rejected, thresholds_reset_defaults +6 |
| `reg_file.908.CST.1` | 8'h00 -> 8'h1 | 35:survived |  |
| `reg_file.908.SDL.1` | delete 'scratch_temp <= 8'h00;' | 35:survived |  |
| `reg_file.908.SIB.1` | assigns to scratch_r instead of scratch_temp | 35:survived |  |
| `reg_file.909.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.909.SDL.1` | delete 'scratch_pending <= 1'b0;' | 35:survived 77:killed | a_reset_values, reset_mid_transaction, reset_mid_transaction_reg_file +1 |
| `reg_file.909.SIB.1` | assigns to en_pending instead of scratch_pending | 35:survived 77:killed | a_reset_values, reset_mid_transaction, reset_mid_transaction_reg_file +1 |
| `reg_file.910.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.910.SDL.1` | delete 'disable_armed <= 1'b0;' | 35:survived 77:killed | a_reset_values, reset_with_disable_key_armed |
| `reg_file.910.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived 81:killed | a_reset_values, reset_with_disable_key_armed, key_registers_read_in_short_key_frames |
| `reg_file.911.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.911.SDL.1` | delete 'unlock_armed <= 1'b0;' | 35:survived 81:killed | a_reset_values, reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset +1 |
| `reg_file.911.SIB.1` | assigns to disable_armed instead of unlock_armed | 35:survived 81:killed | a_reset_values, reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset +1 |
| `reg_file.912.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.912.SDL.1` | delete 'en_pending <= 1'b0;' | 35:survived 81:killed | a_reset_values, reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset +1 |
| `reg_file.912.SIB.1` | assigns to scratch_pending instead of en_pending | 35:survived 81:killed | a_reset_values, reset_mid_transaction_reg_file, time_before_first_snapshot_after_reset +1 |
| `reg_file.913.CST.1` | 1'b0 -> 1'b1 | 35:survived |  |
| `reg_file.913.SDL.1` | delete 'en_pending_val <= 1'b0;' | 35:survived |  |
| `reg_file.914.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.914.SDL.1` | delete 'wd_restored <= 1'b0;' | 35:killed | a_reset_values, telemetry_through_model, timestamp_coherent_across_carry +2 |
| `reg_file.918.EDL.1` | delete the else branch at line 918 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.920.AIM.346` | The arm-expiry timer counts only while the converter is enabled, so a key armed while spi_enable is low never times out | 35:survived 125:killed | a_arm_timer_counts_while_armed, control_writes_through_model, random_walk +6 |
| `reg_file.920.AIM.50` | The arm-expiry timer also runs while a CONTROL change is pending, though nothing is armed | 35:survived 125:killed | a_arm_timer_idle_without_key, control_writes_through_model, watchdog_through_model +6 |
| `reg_file.920.BDL.1` | empty the 2-statement body of the if at line 920 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.920.CND.1` | if (disable_armed \|\| unlock_armed) -> if (!(...)) | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.CSK.1` | if (disable_armed \|\| unlock_armed) -> if (1'b0): never taken | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.CSK.2` | if (disable_armed \|\| unlock_armed) -> if (1'b1): always taken | 35:killed | random_walk |
| `reg_file.920.CTD.1` | drop the term 'disable_armed' | 35:survived 125:killed | a_arm_timer_counts_while_armed, control_writes_through_model, watchdog_through_model +6 |
| `reg_file.920.CTD.2` | drop the term 'unlock_armed' | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.CTN.1` | negate the term 'disable_armed' | 35:killed | random_walk |
| `reg_file.920.CTN.2` | negate the term 'unlock_armed' | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.LCR.1` | \|\| -> && | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.SIB.1` | disable_armed -> unlock_armed | 35:survived 125:killed | a_arm_timer_counts_while_armed, control_writes_through_model, watchdog_through_model +6 |
| `reg_file.920.SIB.2` | unlock_armed -> disable_armed | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.AIM.165` | The arm-expiry timer restarts on any write strobe, so bus activity keeps an armed key alive | 35:survived 125:killed | a_arm_timer_counts_while_armed, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.922.AIM.414` | The arm-expiry timer advances on write strobes instead of on every clock, so an armed key lapses only after 65536 bus writes rather than 65536 clocks | 186:killed | a_arm_timer_counts_while_armed, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.922.AIM.520` | The arm-expiry timer saturates at all ones like bus_err_count instead of wrapping, so a key re-armed on the expiry clock finds the timer already expired | 246:survived 252:killed | a_rearm_at_saturation_fresh_timer, write_key_on_saturating_clock, disable_key_on_saturating_clock |
| `reg_file.922.AOR.1` | + -> - | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.922.CST.1` | 1 -> 0 | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.CST.2` | 1 -> 2 | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.SDL.1` | delete 'arm_timer <= arm_timer + 1;' | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.STK.1` | arm_timer stuck at all-zeros (was 'arm_timer + 1') | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.STK.2` | arm_timer stuck at all-ones (was 'arm_timer + 1') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.922.VNG.1` | arm_timer inverted (was 'arm_timer + 1') | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.924.AIM.205` | The arm-expiry timeout fires when the timer's top bit sets (half the full count) instead of when it is all ones | 35:killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| `reg_file.924.AIM.353` | Arm-expiry timeout fires one clock early, when the timer is 0xFFFE rather than all ones | 35:killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| `reg_file.924.AIM.408` | The arm-expiry timer is compared against the watchdog's millisecond timeout constant (5000 clocks) instead of its own full count | 182:killed | a_unlock_key_falls_known_ways, random_walk, arm_key_lapses +6 |
| `reg_file.924.BDL.1` | empty the 2-statement body of the if at line 924 | 35:killed | a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.924.CND.1` | if (&arm_timer) -> if (!(...)) | 35:killed | a_unlock_key_falls_known_ways, a_disable_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.924.CSK.1` | if (&arm_timer) -> if (1'b1): always taken | 35:killed | a_unlock_key_falls_known_ways, a_disable_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.924.RDX.1` | reduction &arm_timer -> \|arm_timer | 35:killed | a_unlock_key_falls_known_ways, a_disable_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.926.AIM.134` | Arm-expiry timeout disarms only the host disable, leaving the threshold unlock armed | 35:killed | a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.926.AIM.135` | Arm-expiry timeout drops only the threshold unlock, leaving the host disable armed | 35:survived 125:killed | a_arm_timer_lapses_keys, a_arm_lapse_takes_only_keys, arm_lapse_with_disable_key_armed |
| `reg_file.926.CST.1` | 0 -> 1 | 35:killed | a_disable_key_rises_only_on_key, a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.926.SDL.1` | delete 'disable_armed <= 0;' | 35:survived 125:killed | a_arm_timer_lapses_keys, a_arm_lapse_takes_only_keys, arm_lapse_with_disable_key_armed |
| `reg_file.926.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived 125:killed | a_arm_timer_lapses_keys, a_arm_lapse_takes_only_keys, arm_lapse_with_disable_key_armed |
| `reg_file.927.AIM.179` | Arm-expiry timeout also discards a pending CONTROL enable/disable intent, which the expiry should not touch | 35:survived 125:killed | a_arm_lapse_takes_only_keys, arm_lapse_keeps_pending_writes |
| `reg_file.927.AIM.199` | Arm-expiry timeout also discards a pending SCRATCH write, which the expiry should not touch | 35:survived 125:killed | a_arm_lapse_takes_only_keys, arm_lapse_keeps_pending_writes, arm_lapse_with_disable_key_armed |
| `reg_file.927.CST.1` | 0 -> 1 | 35:killed | a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.927.SDL.1` | delete 'unlock_armed <= 0;' | 35:killed | a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.927.SIB.1` | assigns to disable_armed instead of unlock_armed | 35:killed | a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.935.AIM.121` | The arm-expiry timer is held, not cleared, when nothing is armed | 35:killed | random_walk |
| `reg_file.935.CST.1` | '0 -> '1 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.935.SDL.1` | delete 'arm_timer <= '0;' | 35:killed | random_walk |
| `reg_file.941.CND.1` | if (wr_en) -> if (!(...)) | 35:killed | write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.941.CSK.1` | if (wr_en) -> if (1'b0): never taken | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.941.CSK.2` | if (wr_en) -> if (1'b1): always taken | 35:killed | a_disable_key_falls_known_ways, scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.945.BDL.1` | empty the 2-statement body of the case item at line 945 | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.945.CID.1` | delete the case item 'ADDR_SCRATCH': it takes the default branch | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.945.CIS.1` | case labels ADDR_SCRATCH and ADDR_DISABLE_KEY swapped | 35:killed | write_scratch_read_back, bad_crc_write_rejected +3 |
| `reg_file.947.AIM.338` | A second SCRATCH write in the same transaction is ignored, so the first staged value is committed instead of the last | 35:survived 129:killed | a_scratch_commits_latest, scratch_control_sequencing |
| `reg_file.947.AIM.39` | A SCRATCH write also lands directly in scratch_r, bypassing the integrity_OK staging | 35:killed | a_live_regs_move_only_on_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.947.SDL.1` | delete 'scratch_temp <= wdata;' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.947.SIB.1` | assigns to scratch_r instead of scratch_temp | 35:killed | a_live_regs_move_only_on_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.947.STK.1` | scratch_temp stuck at all-zeros (was 'wdata') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.947.STK.2` | scratch_temp stuck at all-ones (was 'wdata') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.947.VNG.1` | scratch_temp inverted (was 'wdata') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.948.AIM.252` | A SCRATCH write also cancels a pending CONTROL enable/disable intent staged earlier in the same transaction | 35:survived 129:killed | a_scratch_keeps_control_pending, status_flags_in_long_writes, control_flags_in_long_writes +4 |
| `reg_file.948.AIM.285` | A SCRATCH write also drops an armed host disable, so the key is consumed by an unrelated write | 35:survived |  |
| `reg_file.948.AIM.286` | A SCRATCH write also drops the armed threshold unlock, so the write-access key is consumed by an unrelated write | 35:survived 129:killed | a_unlock_key_falls_known_ways, a_unlock_survives_other_writes, status_flags_in_long_writes, key_and_control_flags_third_pass +6 |
| `reg_file.948.CST.1` | 1'b1 -> 1'b0 | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.948.SDL.1` | delete 'scratch_pending <= 1'b1;' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.948.SIB.1` | assigns to en_pending instead of scratch_pending | 35:killed | a_pending_disable_needs_key, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.951.AIM.107` | Writing DISABLE_KEY also drops an armed threshold unlock | 35:survived 129:killed | a_unlock_key_falls_known_ways, a_unlock_survives_other_writes, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +3 |
| `reg_file.951.AIM.110` | The disable key is matched on its upper nibble only | 35:survived 129:killed | a_disable_key_rises_only_on_key, disable_key_value_nibbles |
| `reg_file.951.AIM.120` | Writing DISABLE_KEY restarts the shared arm-expiry timer | 35:survived 129:killed | disable_key_write_keeps_write_key_and_timer |
| `reg_file.951.AIM.140` | The disable key can only be armed while the converter is enabled | 35:survived 129:killed | a_disable_key_arms, control_writes_through_model, random_walk +6 |
| `reg_file.951.AIM.17` | A wrong key written to DISABLE_KEY no longer disarms an already armed disable | 35:survived |  |
| `reg_file.951.AIM.196` | The disable key cannot be armed while a CONTROL enable/disable change is already pending in the same transaction | 35:survived 129:killed | a_disable_key_arms, control_flags_in_long_writes, keyed_disable_after_pending_control |
| `reg_file.951.AIM.211` | The two key addresses arm each other's protection: DISABLE_KEY arms the threshold unlock and WRITE_KEY arms the host disable | 35:killed | a_disable_key_rises_only_on_key, a_unlock_key_rises_only_on_key, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.951.AIM.238` | A write to DISABLE_KEY also cancels a pending CONTROL enable/disable intent | 35:survived 133:killed | a_disable_key_write_keeps_control_pending, control_flags_in_long_writes, key_and_control_flags_third_pass +1 |
| `reg_file.951.AIM.258` | The disable key is matched on its lower nibble only | 35:survived 133:killed | a_disable_key_rises_only_on_key, a_wrong_disable_key_disarms, disable_key_value_nibbles, near_miss_disable_keys |
| `reg_file.951.AIM.278` | A disable key written on the same clock the arm-expiry timer saturates loses to the expiry instead of winning | 35:survived 133:killed | a_disable_key_wins_at_saturation, disable_key_on_saturating_clock |
| `reg_file.951.AIM.290` | The disable key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both arm the host disable | 35:survived 133:killed | a_disable_key_rises_only_on_key, a_wrong_disable_key_disarms, near_miss_disable_keys |
| `reg_file.951.AIM.293` | The host-disable key cannot be armed while the threshold unlock is already armed in the same transaction | 35:survived 133:killed | a_disable_key_arms, a_disable_key_wins_at_saturation, threshold_commit_with_disable_key_armed, arm_lapse_with_disable_key_armed +3 |
| `reg_file.951.AIM.306` | Writing DISABLE_KEY clears wd_restored, as if arming a disable were the host re-commanding the veto | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.951.AIM.369` | The DISABLE_KEY address is matched against the threshold write-access magic byte (0xA7) instead of the disable key (0xD1) | 168:killed | a_disable_key_arms, a_disable_key_wins_at_saturation, control_writes_through_model, watchdog_through_model +6 |
| `reg_file.951.AIM.428` | Writing the correct disable key while a disable is already armed toggles the arming off, as if DISABLE_KEY were a toggle rather than a level arm | 194:survived |  |
| `reg_file.951.AIM.480` | DISABLE_KEY accepts either magic byte, so writing the threshold unlock value 0xA7 there also arms the host disable | 214:survived 220:killed | a_disable_key_rises_only_on_key, a_wrong_disable_key_disarms, disable_key_register_refuses_write_key |
| `reg_file.951.AIM.525` | Writing the correct DISABLE_KEY queues a host disable itself, as if the key were the disable command, instead of only arming the next CONTROL write | 254:killed | a_pending_disable_needs_key, control_writes_through_model, watchdog_through_model +6 |
| `reg_file.951.CID.1` | delete the case item 'ADDR_DISABLE_KEY': it takes the default branch | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.CIS.1` | case labels ADDR_DISABLE_KEY and ADDR_WRITE_KEY swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.951.ROR.1` | == -> != | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.SDL.1` | delete 'disable_armed <= (wdata == DISABLE_KEY_ID);' | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:killed | a_unlock_key_rises_only_on_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.STK.1` | disable_armed stuck at all-zeros (was '(wdata == DISABLE_KEY_ID)') | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.STK.2` | disable_armed stuck at all-ones (was '(wdata == DISABLE_KEY_ID)') | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, random_walk |
| `reg_file.951.VNG.1` | disable_armed inverted (was '(wdata == DISABLE_KEY_ID)') | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.952.AIM.111` | The threshold unlock key is matched on its upper nibble only | 35:survived 133:killed | a_unlock_key_rises_only_on_key, a_wrong_write_key_relocks, near_miss_write_keys, wrong_write_key_relocks |
| `reg_file.952.AIM.115` | Writing WRITE_KEY restarts the shared arm-expiry timer | 35:survived 133:killed | a_write_key_keeps_arm_timer, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +2 |
| `reg_file.952.AIM.18` | A wrong value written to WRITE_KEY no longer relocks the threshold bank | 35:survived 133:killed | a_wrong_write_key_relocks, wrong_write_key_relocks |
| `reg_file.952.AIM.191` | The threshold unlock key can only be armed while the supervisor is in S_OFF | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.952.AIM.239` | A write to WRITE_KEY also cancels a pending CONTROL enable/disable intent | 35:killed | control_writes_through_model |
| `reg_file.952.AIM.259` | The threshold unlock key is matched on its lower nibble only | 35:killed | a_unlock_key_rises_only_on_key, random_walk |
| `reg_file.952.AIM.288` | A WRITE_KEY write on the same clock the arm-expiry timer saturates is dropped instead of winning over the expiry | 35:survived 133:killed | a_write_key_wins_at_saturation, write_key_on_saturating_clock |
| `reg_file.952.AIM.291` | The threshold unlock key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both unlock the bank | 35:survived 133:killed | a_unlock_key_rises_only_on_key, a_wrong_write_key_relocks, near_miss_write_keys |
| `reg_file.952.AIM.294` | The threshold unlock key cannot be armed while the host-disable key is already armed in the same transaction | 35:survived |  |
| `reg_file.952.AIM.302` | The threshold unlock key cannot be armed once a CONTROL enable/disable change is already pending in the same transaction | 35:survived 137:killed | a_write_key_arms, reset_with_enable_pending_and_write_key, arm_lapse_keeps_pending_writes +1 |
| `reg_file.952.AIM.308` | A write to WRITE_KEY also cancels a pending SCRATCH write staged earlier in the transaction | 35:survived 137:killed | a_scratch_survives_key_and_control_writes, a_scratch_commits_latest, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +6 |
| `reg_file.952.AIM.315` | The threshold unlock key can only be armed while the host has the converter enabled (spi_enable high) | 35:killed | random_walk |
| `reg_file.952.AIM.384` | The threshold unlock is treated as a one-shot key consumed by the TRIP_RUN write, instead of lasting until the transaction's commit | 170:killed | a_unlock_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +6 |
| `reg_file.952.AIM.439` | Writing the correct unlock key while the bank is already unlocked toggles the unlock off, as if WRITE_KEY were a toggle and not a level arm | 198:killed | a_write_key_arms, a_write_key_wins_at_saturation, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +2 |
| `reg_file.952.AIM.481` | WRITE_KEY accepts either magic byte, so writing the disable key value 0xD1 there also unlocks the threshold bank | 214:survived 220:killed | a_unlock_key_rises_only_on_key, a_wrong_write_key_relocks, write_key_register_refuses_disable_key |
| `reg_file.952.AIM.8` | WRITE_ACCESS_KEY is checked against the disable key magic byte | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.952.AIM.83` | Writing WRITE_KEY also drops an armed host disable | 35:survived |  |
| `reg_file.952.CID.1` | delete the case item 'ADDR_WRITE_KEY': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.952.CIS.1` | case labels ADDR_WRITE_KEY and ADDR_CONTROL swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.952.ROR.1` | == -> != | 35:killed | a_unlock_key_rises_only_on_key, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.952.SDL.1` | delete 'unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.952.SIB.1` | assigns to disable_armed instead of unlock_armed | 35:killed | a_disable_key_rises_only_on_key, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.952.STK.1` | unlock_armed stuck at all-zeros (was '(wdata == WRITE_ACCESS_KEY_ID)') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.952.STK.2` | unlock_armed stuck at all-ones (was '(wdata == WRITE_ACCESS_KEY_ID)') | 35:killed | a_unlock_key_rises_only_on_key, threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.952.VNG.1` | unlock_armed inverted (was '(wdata == WRITE_ACCESS_KEY_ID)') | 35:killed | a_unlock_key_rises_only_on_key, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.954.AIM.309` | Any CONTROL write cancels a pending SCRATCH write staged earlier in the same transaction | 35:survived 137:killed | a_scratch_survives_key_and_control_writes, a_scratch_commits_latest, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +6 |
| `reg_file.954.CID.1` | delete the case item 'ADDR_CONTROL': it takes the default branch | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.955.AIM.458` | CONTROL bit 3 (wd_restored) is made host-clearable: a CONTROL write with bit 3 set clears it, before validation and without a host disable | 208:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.956.AIM.151` | With a disable armed, a CONTROL write that has bit 0 set is treated as the armed disable instead of as an enable request | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.956.AIM.202` | A CONTROL enable write is ignored as an enable request when a CONTROL change is already pending in the same transaction, so the first intent stands | 35:survived 137:killed | a_control_enable_write_pends, control_writes_order_in_one_transaction |
| `reg_file.956.AIM.27` | A CONTROL write clearing bit 0 without an armed disable is treated as an enable request | 35:killed | random_walk |
| `reg_file.956.AIM.375` | A CONTROL write counts as an enable only when the byte is exactly 0x01, not whenever bit 0 is set | 168:killed | a_control_enable_write_pends, random_walk, control_value_bits +1 |
| `reg_file.956.AIM.446` | A CONTROL enable write is honoured only when the disable key is armed, so enabling is keyed like disabling instead of taking one write | 206:killed | a_control_enable_write_pends, control_writes_through_model, random_walk +6 |
| `reg_file.956.AIM.505` | The CONTROL write decodes the enable request from bit 5, where STATUS reports spi_enable, instead of from CONTROL bit 0 | 238:killed | a_control_enable_write_pends, a_pending_disable_needs_key, control_writes_through_model, random_walk +7 |
| `reg_file.956.AIM.82` | A CONTROL write is treated as an enable request for any non-zero value, not only when bit 0 is set | 35:survived 137:killed | a_control_clear_bit_ignored_without_key, a_control_disable_write_keyed, random_walk, control_value_bits |
| `reg_file.956.BDL.1` | empty the 3-statement body of the if at line 956 | 35:killed | control_writes_through_model, random_walk |
| `reg_file.956.BSL.1` | wdata[0] -> [1] | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.956.CND.1` | if (wdata[0]) -> if (!(...)) | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.956.CSK.1` | if (wdata[0]) -> if (1'b0): never taken | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.956.CSK.2` | if (wdata[0]) -> if (1'b1): always taken | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.958.AIM.142` | An enable write only becomes pending when the converter is currently disabled | 35:survived 137:killed | a_control_enable_write_pends, control_writes_through_model, random_walk +6 |
| `reg_file.958.AIM.40` | A CONTROL enable write takes effect immediately on spi_enable instead of waiting for integrity_OK | 35:killed | a_enable_moves_known_ways, control_writes_through_model, random_walk |
| `reg_file.958.CST.1` | 1'b1 -> 1'b0 | 35:killed | control_writes_through_model, random_walk |
| `reg_file.958.SDL.1` | delete 'en_pending <= 1'b1;' | 35:killed | control_writes_through_model, random_walk |
| `reg_file.958.SIB.1` | assigns to scratch_pending instead of en_pending | 35:killed | control_writes_through_model, random_walk |
| `reg_file.959.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.959.SDL.1` | delete 'en_pending_val <= 1'b1;' | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.960.AIM.184` | A CONTROL enable write also drops the threshold unlock, not just the disable arming | 35:survived 137:killed | a_unlock_key_falls_known_ways, a_control_write_keeps_write_key, disable_key_write_keeps_write_key_and_timer, write_key_survives_control_write |
| `reg_file.960.AIM.356` | wd_restored is cleared by a CONTROL enable write itself, before validation, instead of only by a committed host disable | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.960.CST.1` | 0 -> 1 | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, random_walk |
| `reg_file.960.SDL.1` | delete 'disable_armed <= 0;' | 35:survived 137:killed | a_control_write_spends_disable_key, control_writes_through_model, random_walk +5 |
| `reg_file.960.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived 141:killed | a_control_write_spends_disable_key, a_unlock_key_falls_known_ways, control_writes_through_model, random_walk +7 |
| `reg_file.964.AIM.126` | An armed disable is honoured only when the CONTROL write value is exactly zero, not whenever bit 0 is clear | 35:survived 141:killed | a_control_write_spends_disable_key, a_control_disable_write_keyed, control_value_bits, control_disable_apart_from_commit |
| `reg_file.964.AIM.167` | An armed CONTROL disable is ignored when an enable is already pending in the same transaction, so the earlier enable wins | 35:survived 141:killed | a_control_write_spends_disable_key, a_control_disable_write_keyed, keyed_disable_after_pending_control, control_disable_apart_from_commit +1 |
| `reg_file.964.AIM.190` | An armed CONTROL disable is honoured only while spi_enable is already high | 35:survived 141:killed | a_control_write_spends_disable_key, a_control_disable_write_keyed, random_walk, watchdog_expires_with_disable_pending +7 |
| `reg_file.964.AIM.240` | A host disable through CONTROL is honoured only if the threshold unlock is also armed, not just the disable key | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.AIM.260` | A CONTROL disable is honoured when either the disable key or the threshold unlock key is armed | 35:survived 141:killed | a_pending_disable_needs_key, a_control_clear_bit_ignored_without_key, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +4 |
| `reg_file.964.AIM.289` | A CONTROL disable written on the very clock the arm-expiry timer saturates is not honoured, though the arming was still valid when the write was seen | 35:survived 141:killed | a_control_disable_write_keyed, a_disable_honoured_at_saturation, control_disable_on_saturating_clock |
| `reg_file.964.AIM.476` | CONTROL bit 1 (disable armed, read-only status) is treated as writable, so writing it arms the host disable without DISABLE_KEY | 212:killed | a_pending_disable_needs_key, a_control_clear_bit_ignored_without_key, random_walk, control_value_bits |
| `reg_file.964.BDL.1` | empty the 3-statement body of the if at line 964 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.CND.1` | if (disable_armed) -> if (!(...)) | 35:killed | a_pending_disable_needs_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.CSK.1` | if (disable_armed) -> if (1'b1): always taken | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.964.EDL.1` | delete the else branch at line 964 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.SIB.1` | disable_armed -> unlock_armed | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.966.CST.1` | 1'b1 -> 1'b0 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.966.SDL.1` | delete 'en_pending <= 1'b1;' | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.966.SIB.1` | assigns to scratch_pending instead of en_pending | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.967.AIM.528` | An armed CONTROL disable is treated as a toggle of the live enable state, so a keyed disable sent while the veto is already held re-enables the converter | 256:killed | a_control_disable_write_keyed, a_honoured_disable_replaces_enable, random_walk, watchdog_expires_with_disable_pending +6 |
| `reg_file.967.CST.1` | 1'b0 -> 1'b1 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.967.SDL.1` | delete 'en_pending_val <= 1'b0;' | 35:survived 141:killed | a_control_disable_write_keyed, a_honoured_disable_replaces_enable, keyed_disable_after_pending_control, control_disable_apart_from_commit |
| `reg_file.968.AIM.141` | A CONTROL disable that consumes the disable arming also drops the threshold unlock | 35:survived 141:killed | a_unlock_key_falls_known_ways, a_control_write_keeps_write_key, disable_key_with_write_key_armed, control_disable_on_saturating_clock +3 |
| `reg_file.968.AIM.168` | An armed CONTROL disable drops spi_enable at the write itself instead of waiting for integrity_OK | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.968.AIM.237` | A CONTROL write that honours the armed disable does not consume the arming at the write, so it stays armed until the transaction ends | 35:survived 141:killed | a_control_write_spends_disable_key, a_honoured_disable_keeps_write_key_and_timer, control_writes_through_model, watchdog_through_model +7 |
| `reg_file.968.AIM.253` | Honouring an armed CONTROL disable also restarts the arm-expiry timer shared with the threshold unlock | 35:survived 141:killed | a_honoured_disable_keeps_write_key_and_timer, disable_key_with_write_key_armed, control_disable_on_saturating_clock +2 |
| `reg_file.968.CST.1` | 1'b0 -> 1'b1 | 35:survived 145:killed 146:killed | a_control_write_spends_disable_key, a_honoured_disable_keeps_write_key_and_timer, control_writes_through_model, watchdog_through_model +7 |
| `reg_file.968.SDL.1` | delete 'disable_armed <= 1'b0;' | 35:survived 145:killed 146:killed | a_control_write_spends_disable_key, a_honoured_disable_keeps_write_key_and_timer, control_writes_through_model, watchdog_through_model +6 |
| `reg_file.968.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived 145:killed 146:killed | a_control_write_spends_disable_key, a_unlock_key_falls_known_ways, control_writes_through_model, watchdog_through_model +8 |
| `reg_file.971.AIM.164` | A CONTROL write with bit 0 clear and no disable armed cancels a pending enable instead of being silently ignored | 35:survived 145:killed 146:killed | a_control_clear_bit_ignored_without_key, key_and_control_flags_third_pass, control_writes_order_in_one_transaction +1 |
| `reg_file.971.AIM.287` | A CONTROL write that is ignored (bit 0 clear, no disable armed) also drops the threshold unlock | 35:survived 145:killed 146:killed | a_unlock_key_falls_known_ways, a_control_write_keeps_write_key, key_and_control_flags_third_pass, key_registers_read_with_write_key_armed +4 |
| `reg_file.971.AIM.489` | An unarmed CONTROL write with bit 0 clear is not fully ignored: it overwrites the pending intent value with 'disable', so an enable already pending in the transaction becomes an unkeyed disable | 222:killed | a_pending_disable_needs_key, a_control_clear_bit_ignored_without_key, key_and_control_flags_third_pass, control_writes_order_in_one_transaction +1 |
| `reg_file.982.AIM.114` | A pending CONTROL enable/disable is applied on txn_abort as well as on integrity_OK | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model |
| `reg_file.982.BDL.1` | empty the 2-statement body of the if at line 982 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.982.CND.1` | if (integrity_OK) -> if (!(...)) | 35:killed | a_live_regs_move_only_on_commit, a_enable_falls_only_on_keyed_disable, write_scratch_read_back, bad_crc_write_rejected +7 |
| `reg_file.982.CSK.1` | if (integrity_OK) -> if (1'b1): always taken | 35:killed | a_live_regs_move_only_on_commit, a_enable_falls_only_on_keyed_disable, write_scratch_read_back, bad_crc_write_rejected +7 |
| `reg_file.984.AIM.171` | The validated commit applies only a pending enable; a pending armed disable is never committed to spi_enable | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.AIM.189` | A pending CONTROL enable/disable is not committed when threshold writes in the same transaction are rejected, as if the rejection covered CONTROL too | 35:killed | control_writes_through_model |
| `reg_file.984.AIM.343` | A host-commanded CONTROL change is not committed while wd_restored is still set, so the first disable after a watchdog release is dropped | 35:killed | watchdog_through_model, random_walk |
| `reg_file.984.AIM.344` | A validated CONTROL enable/disable is not committed while write_rejected is still flagged from an earlier transaction | 35:killed | control_writes_through_model, random_walk |
| `reg_file.984.AIM.351` | A committed host enable is applied only while the physical enable switch is high | 35:killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model |
| `reg_file.984.AIM.411` | A validated CONTROL change commits bit 0 of the live wdata bus at integrity_OK instead of the staged intent en_pending_val | 182:killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model, status_flags_in_long_writes +6 |
| `reg_file.984.AIM.412` | The physical enable switch is taken to beat a host disable by its level, so a keyed disable is dropped while en_switch is held high | 182:killed | random_walk |
| `reg_file.984.CND.1` | if (en_pending) -> if (!(...)) | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.984.CSK.1` | if (en_pending) -> if (1'b1): always taken | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.984.SDL.1` | delete 'spi_enable <= en_pending_val;' | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.SIB.1` | en_pending -> en_switch | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.SIB.2` | en_pending -> scratch_pending | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.984.STK.1` | spi_enable stuck at all-zeros (was 'en_pending_val') | 35:killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model, random_walk |
| `reg_file.984.STK.2` | spi_enable stuck at all-ones (was 'en_pending_val') | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.VNG.1` | spi_enable inverted (was 'en_pending_val') | 35:killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.985.AIM.160` | A validated CONTROL change also commits scratch_temp into SCRATCH even when no SCRATCH write is pending | 35:survived 145:killed 146:killed | a_scratch_holds_without_write, watchdog_through_model, random_walk +1 |
| `reg_file.985.AIM.178` | A validated SCRATCH write is not committed when a CONTROL enable/disable change is pending in the same transaction | 35:survived 145:killed 146:killed | a_scratch_commits_latest, key_and_control_flags_third_pass, arm_lapse_keeps_pending_writes +3 |
| `reg_file.985.AIM.201` | A validated SCRATCH write is dropped when threshold writes in the same transaction are rejected, as if the rejection covered SCRATCH | 35:survived 145:killed 146:killed | a_scratch_commits_latest, key_and_control_flags_third_pass, arm_lapse_keeps_pending_writes +2 |
| `reg_file.985.AIM.345` | A validated SCRATCH write is not committed while write_rejected is still flagged from an earlier transaction | 35:killed | random_walk |
| `reg_file.985.AIM.484` | SCRATCH is treated as part of the locked bank: a validated SCRATCH write commits only if the threshold unlock key is armed | 214:killed | a_scratch_commits_latest, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.985.CND.1` | if (scratch_pending) -> if (!(...)) | 35:killed | write_scratch_read_back, bad_crc_write_rejected |
| `reg_file.985.CSK.1` | if (scratch_pending) -> if (1'b1): always taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.SDL.1` | delete 'scratch_r <= scratch_temp;' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.SIB.1` | scratch_pending -> en_pending | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.STK.1` | scratch_r stuck at all-zeros (was 'scratch_temp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.STK.2` | scratch_r stuck at all-ones (was 'scratch_temp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.VNG.1` | scratch_r inverted (was 'scratch_temp') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.987.AIM.35` | A SCRATCH write is committed on txn_abort as well as on integrity_OK | 35:killed | a_live_regs_move_only_on_commit, bad_crc_write_rejected, scratch_through_model +3 |
| `reg_file.988.AIM.500` | An aborted (bad-CRC) transaction clears the committed SCRATCH byte instead of only discarding the staged scratch_temp | 232:killed | a_live_regs_move_only_on_commit, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.988.BDL.1` | empty the 5-statement body of the if at line 988 | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.988.CND.1` | if (txn_abort \|\| integrity_OK) -> if (!(...)) | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.CSK.1` | if (txn_abort \|\| integrity_OK) -> if (1'b1): always taken | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.CTD.1` | drop the term 'txn_abort' | 35:killed | a_no_state_survives_transaction, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.988.CTD.2` | drop the term 'integrity_OK' | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.988.CTN.1` | negate the term 'txn_abort' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.CTN.2` | negate the term 'integrity_OK' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.LCR.1` | \|\| -> && | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.990.AIM.303` | A DISABLE_KEY write on the same clock as the end-of-transaction clear wins over the clear, so the disable arming survives the transaction that should consume it | 35:survived |  |
| `reg_file.990.AIM.427` | The host-disable arming is consumed at the end of a transaction only if that transaction also staged a CONTROL change, so a transaction that writes only DISABLE_KEY leaves the disable armed | 194:killed | a_no_state_survives_transaction, key_registers_read_in_short_key_frames, threshold_commit_with_disable_key_armed +3 |
| `reg_file.990.AIM.71` | The disable arming is consumed only by a validated transaction; an aborted transaction leaves the disable key armed | 35:survived 145:killed 146:killed | a_no_state_survives_transaction, keys_armed_then_aborted |
| `reg_file.990.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_disable_key_rises_only_on_key, a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.990.SDL.1` | delete 'disable_armed <= 1'b0;' | 35:survived 150:killed | a_no_state_survives_transaction, control_flags_in_long_writes, key_registers_read_in_short_key_frames +4 |
| `reg_file.990.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived 150:killed | a_no_state_survives_transaction, control_flags_in_long_writes, key_registers_read_in_short_key_frames +4 |
| `reg_file.991.AIM.139` | The threshold unlock key is consumed only by a transaction that staged a threshold, so a key-only transaction leaves it armed | 35:survived 150:killed | a_no_state_survives_transaction, key_registers_read_in_short_key_frames, key_only_commits_release_keys |
| `reg_file.991.AIM.162` | The threshold unlock key survives a transaction whose threshold writes were rejected, and is consumed only by accepted or non-threshold transactions | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.991.AIM.19` | unlock_armed is cleared only on txn_abort, so it survives a successful commit | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.991.AIM.292` | A WRITE_KEY write landing on the same clock as the end-of-transaction clear wins over the clear, so the unlock survives the transaction that should consume it | 35:survived |  |
| `reg_file.991.AIM.70` | The threshold unlock key is consumed only by a validated transaction; an aborted (bad-CRC) transaction leaves it armed | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, random_walk |
| `reg_file.991.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_unlock_key_rises_only_on_key, a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.991.SDL.1` | delete 'unlock_armed <= 1'b0;' | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.991.SIB.1` | assigns to disable_armed instead of unlock_armed | 35:killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.992.AIM.22` | A pending CONTROL enable/disable intent is cleared only on integrity_OK, so it survives a txn_abort | 35:killed | a_no_state_survives_transaction, control_writes_through_model, random_walk |
| `reg_file.992.AIM.324` | A CONTROL write landing on the same clock as the end-of-transaction clear no longer loses to the clear, so a stale pending enable/disable intent survives | 35:survived |  |
| `reg_file.992.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_pending_disable_needs_key, a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.992.SDL.1` | delete 'en_pending <= 1'b0;' | 35:killed | a_pending_disable_needs_key, a_no_state_survives_transaction, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.992.SIB.1` | assigns to scratch_pending instead of en_pending | 35:killed | a_pending_disable_needs_key, a_no_state_survives_transaction, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.993.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.993.SDL.1` | delete 'en_pending_val <= 1'b0;' | 35:killed | a_no_state_survives_transaction, control_writes_through_model, random_walk |
| `reg_file.994.AIM.23` | scratch_pending is cleared only on integrity_OK, not on txn_abort | 35:killed | a_no_state_survives_transaction, bad_crc_write_rejected, scratch_through_model +4 |
| `reg_file.994.AIM.323` | A SCRATCH write landing on the same clock as the end-of-transaction clear keeps scratch_pending set instead of losing to the clear | 35:survived |  |
| `reg_file.994.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.994.SDL.1` | delete 'scratch_pending <= 1'b0;' | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.994.SIB.1` | assigns to en_pending instead of scratch_pending | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.1003.AIM.136` | Watchdog release of the veto is deferred while a CONTROL change is pending | 35:survived 89:killed | a_watchdog_restores, a_watchdog_restores_on_enable_commit, watchdog_expires_with_enable_pending, watchdog_expires_with_disable_pending +1 |
| `reg_file.1003.AIM.307` | The watchdog release of the veto is skipped on the clock a bad-CRC write aborts | 35:survived 89:killed | a_watchdog_restores_on_abort_clock, a_watchdog_restores, watchdog_expires_on_abort_clock |
| `reg_file.1003.AIM.33` | A committing CONTROL write takes priority over the watchdog release on the same clock | 35:survived 89:killed | a_watchdog_restores_on_enable_commit, watchdog_expires_on_enable_commit_clock |
| `reg_file.1003.BDL.1` | empty the 2-statement body of the if at line 1003 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1003.CND.1` | if (wd_expired) -> if (!(...)) | 35:killed | a_wd_restored_rises_only_on_expiry, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.1003.CSK.1` | if (wd_expired) -> if (1'b1): always taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.1003.SIB.1` | wd_expired -> wd_restored | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.1005.AIM.529` | The bus-silence watchdog release goes through the deferred CONTROL path (en_pending) like a host enable, so it takes effect only at the next CRC-validated write | 256:killed | a_watchdog_restores, a_wd_release_keeps_pending_state, watchdog_through_model, random_walk +10 |
| `reg_file.1005.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1005.SDL.1` | delete 'spi_enable <= 1'b1;' | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1006.AIM.137` | A watchdog release also discards a pending CONTROL enable/disable intent | 35:survived 93:killed | a_wd_release_keeps_pending_state, watchdog_expires_with_enable_pending, watchdog_expires_with_disable_pending |
| `reg_file.1006.AIM.158` | A watchdog release of the veto also drops an armed host disable | 35:survived 93:killed | a_disable_key_falls_known_ways, a_wd_release_keeps_pending_state, watchdog_expires_with_key_armed |
| `reg_file.1006.AIM.159` | A watchdog release of the veto also drops an armed threshold unlock | 35:survived 93:killed | a_unlock_key_falls_known_ways, a_wd_release_keeps_pending_state, watchdog_expires_with_key_armed |
| `reg_file.1006.AIM.241` | A watchdog release of the veto also discards a pending SCRATCH write | 35:survived 97:killed | a_wd_release_keeps_pending_state, watchdog_expires_with_scratch_pending |
| `reg_file.1006.AIM.247` | A watchdog release of the veto also restarts the shared arm-expiry timer | 35:survived 97:killed | a_wd_release_keeps_arm_timer, watchdog_expires_with_key_armed |
| `reg_file.1006.AIM.263` | The watchdog release records wd_restored only when no CONTROL change is pending, and clears it otherwise | 35:survived 97:killed | a_watchdog_restores, a_watchdog_restores_on_enable_commit, watchdog_expires_with_enable_pending, watchdog_expires_with_disable_pending +1 |
| `reg_file.1006.AIM.355` | A watchdog release is not recorded in wd_restored when a host enable is already pending, as if the host had re-enabled it | 35:survived 97:killed | a_watchdog_restores, a_watchdog_restores_on_enable_commit, watchdog_expires_with_enable_pending, watchdog_expires_on_enable_commit_clock |
| `reg_file.1006.AIM.474` | A watchdog release of the veto is recorded in wd_restored only while the physical enable switch is off, as if a held switch rather than the watchdog had restored the converter | 212:killed | a_watchdog_restores, random_walk |
| `reg_file.1006.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1006.SDL.1` | delete 'wd_restored <= 1'b1;' | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1012.AIM.103` | wd_restored is cleared by any validated write, not only by a host-commanded disable | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.1012.AIM.123` | On the clock the watchdog releases the veto, a committing host disable no longer clears wd_restored | 35:survived 97:killed | a_wd_restored_cleared_by_disable_on_expiry_clock, watchdog_expires_on_disable_commit_clock |
| `reg_file.1012.AIM.169` | wd_restored is cleared when the armed disable is written to CONTROL, not when the disable commits on integrity_OK | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.1012.AIM.193` | wd_restored is also cleared by an aborted (bad-CRC) write, not only by a committed host disable | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.1012.AIM.273` | wd_restored is cleared by reading CONTROL instead of only by a host-commanded disable | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.1012.AIM.330` | wd_restored is cleared by a commit that still sees disable_armed, instead of by a committing host disable (en_pending with en_pending_val low) | 35:killed | watchdog_through_model, random_walk |
| `reg_file.1012.CND.1` | if (integrity_OK && en_pending && !en_pending_val) -> if (!(...)) | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1012.CSK.1` | if (integrity_OK && en_pending && !en_pending_val) -> if (1'b1): always taken | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1012.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_wd_restored_rises_only_on_expiry, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.1012.CTD.1` | drop the term 'integrity_OK' | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.1012.CTD.2` | drop the term 'en_pending' | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.1012.CTD.3` | drop the term '!en_pending_val' | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.1012.CTN.1` | negate the term 'integrity_OK' | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.1012.CTN.2` | negate the term 'en_pending' | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.1012.LCR.1` | && -> \|\| | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.1012.LCR.2` | && -> \|\| | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1012.SDL.1` | delete 'wd_restored <= 1'b0;' | 35:killed | watchdog_through_model, random_walk |
| `reg_file.1012.SIB.1` | en_pending -> en_switch | 35:killed | watchdog_through_model, random_walk |
| `reg_file.1012.SIB.2` | en_pending -> scratch_pending | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.1012.UOD.1` | drop the '!' before en_pending_val | 35:killed | watchdog_through_model, random_walk |
| `reg_file.1013.AIM.155` | A physical enable-switch rise is recorded in wd_restored as if the watchdog had released the veto | 35:killed | a_wd_restored_rises_only_on_expiry, control_writes_through_model, random_walk |
| `reg_file.1013.AIM.182` | A physical enable-switch rise also drops an armed host disable | 35:survived 150:killed | a_switch_rise_keeps_keys, a_disable_key_falls_known_ways, switch_press_beside_armed_keys |
| `reg_file.1013.AIM.183` | A physical enable-switch rise also drops an armed threshold unlock | 35:survived 150:killed | a_switch_rise_keeps_keys, a_unlock_key_falls_known_ways, switch_press_beside_armed_keys |
| `reg_file.1013.AIM.20` | Physical enable-switch rise is ignored while a CONTROL write is pending | 35:survived 150:killed | a_switch_wins, a_switch_beats_pending_control, switch_press_beside_pending_control, switch_press_on_disable_commit_clock +1 |
| `reg_file.1013.AIM.32` | A host disable committing on the same clock beats the physical enable-switch rise | 35:survived 150:killed | a_switch_wins, a_switch_beats_disable_commit, switch_press_on_disable_commit_clock |
| `reg_file.1013.AIM.327` | A physical enable-switch rise is ignored while a host disable is armed | 35:survived 154:killed | a_switch_wins, a_switch_beats_armed_disable_key, switch_press_with_veto_beside_pending_state |
| `reg_file.1013.AIM.34` | wd_restored is also cleared by the physical enable-switch rise | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.1013.AIM.342` | A physical enable-switch rise also discards a pending SCRATCH write, which it should not touch | 35:survived 154:killed | a_switch_keeps_pending_scratch, a_scratch_commits_latest, switch_press_beside_pending_control, switch_press_with_veto_beside_pending_state |
| `reg_file.1013.AIM.370` | The physical enable switch forces spi_enable high on its level for as long as it is held, not only on its rising edge | 168:killed | a_enable_moves_known_ways, random_walk |
| `reg_file.1013.AIM.73` | A physical enable-switch rise also cancels a pending host CONTROL change instead of leaving it to commit | 35:survived 154:killed | a_switch_keeps_pending_control, switch_press_beside_pending_control, switch_press_with_veto_beside_pending_state |
| `reg_file.1013.CND.1` | if (en_switch_rise) -> if (!(...)) | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.1013.CSK.1` | if (en_switch_rise) -> if (1'b1): always taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.1013.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_switch_wins, a_enable_falls_only_on_keyed_disable, control_writes_through_model, random_walk |
| `reg_file.1013.SDL.1` | delete 'spi_enable <= 1'b1;' | 35:killed | a_switch_wins, control_writes_through_model |
