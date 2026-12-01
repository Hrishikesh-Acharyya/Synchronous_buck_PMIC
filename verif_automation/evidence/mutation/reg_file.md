# Mutation record: reg_file

`rtl-systemverilog/telemetry/reg_file.sv`. Written by `tools/mutation/record.py` from `reg_file.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 1174 | 795 | 229 | 11 | 0 | 139 | 0 | 0 | 88.2% |
| AI-written | 368 | 227 | 0 | 0 | 0 | 141 | 0 | 0 | 61.7% |
| all | 1542 | 1022 | 229 | 11 | 0 | 280 | 0 | 0 | 81.8% |

Survivors: 280 - 77 decided equivalent, 0 accepted, 203 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 86.1%.

## Survivors (280)

### `reg_file.260.AIM.316` - The fault record is not cleared when 0x20 is the first byte of its read transaction, so a one-byte read of 0x20 alone no longer clears it

- before: `fault_reg_read_done = rd_byte_done && (addr == ADDR_FTIME_2);`
- after: `fault_reg_read_done = rd_byte_done && (addr == ADDR_FTIME_2) && !rd_first;`
- AI judgement (step 36): **plausible**, high confidence - Line 260: rd_first can coincide with rd_byte_done on a one-byte read of 0x20, and the mutant would then not pulse fault_reg_read_done, which is a port output.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.292.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n)        timestamp_snap <= '0;`
- after: `if(1'b0)        timestamp_snap <= '0;`
- AI judgement (step 36): **plausible**, medium confidence - Line 292: timestamp_snap would no longer be reset, so a TIME_x read without a prior rd_first after reset could return a stale or unknown snapshot.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.292.CST.1` - '0 -> '1

- before: `if(!rst_n)        timestamp_snap <= '0;`
- after: `if(!rst_n)        timestamp_snap <= '1;`
- AI judgement (step 36): **plausible**, medium confidence - Line 292: timestamp_snap resets to all ones, which is visible on ADDR_TIME_0..2 reads (554-556) before any rd_first snapshot.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.292.SDL.1` - delete 'timestamp_snap <= '0;'

- before: `if(!rst_n)        timestamp_snap <= '0;`
- after: `if(!rst_n)        ;`
- AI judgement (step 36): **plausible**, medium confidence - Line 292: same as the CSK mutant, timestamp_snap keeps its old value across reset and is visible through ADDR_TIME_x (556) when rd_first is low.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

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

### `reg_file.324.AIM.124` - Watchdog proof-of-life is withheld from a CRC-valid write while the previous threshold rejection is still flagged in write_rejected

- before: `else if (integrity_OK) wd_mark <= timestamp_ms;`
- after: `else if (integrity_OK && !write_rejected) wd_mark <= timestamp_ms;`
- AI judgement (step 36): **plausible**, high confidence - Line 324: a CRC-valid write while write_rejected is set no longer refreshes wd_mark, so the watchdog expires earlier. This is visible on spi_enable and wd_restored.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.324.AIM.170` - Watchdog proof-of-life is withheld from a CRC-valid transaction whose threshold writes are being rejected (threshold_reject)

- before: `else if (integrity_OK) wd_mark <= timestamp_ms;`
- after: `else if (integrity_OK && !(|temp_dirty && threshold_reject)) wd_mark <= timestamp_ms;`
- AI judgement (step 36): **plausible**, high confidence - Line 324: a valid write whose threshold writes are rejected no longer refreshes wd_mark, so the watchdog expires earlier, as the comment at 316-317 intends it not to.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.324.AIM.58` - Watchdog proof-of-life also accepted from an aborted (bad-CRC) write

- before: `else if (integrity_OK) wd_mark <= timestamp_ms;`
- after: `else if (integrity_OK || txn_abort) wd_mark <= timestamp_ms;`
- AI judgement (step 36): **plausible**, high confidence - Line 324: txn_abort would refresh wd_mark while spi_enable=0, which delays watchdog expiry and changes spi_enable timing.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.342.AIM.161` - The watchdog expiry is suppressed on the clock a CRC-valid write completes

- before: `wd_expired = !spi_enable`
- after: `wd_expired = !spi_enable && !integrity_OK`
- AI judgement (step 36): **plausible**, medium confidence - Line 342: expiry is suppressed on an integrity_OK clock. If expiry coincides with a valid write, the original sets spi_enable and wd_restored (1005-1006) and the mutant does not.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.342.AIM.198` - Watchdog expiry is suppressed while a host enable is pending, though the veto is still held

- before: `wd_expired = !spi_enable`
- after: `wd_expired = !spi_enable && !(en_pending && en_pending_val)`
- AI judgement (step 36): **plausible**, high confidence - Line 342: expiry is suppressed while en_pending && en_pending_val, so a pending enable can change when spi_enable and wd_restored are set.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.342.AIM.227` - The bus-silence watchdog cannot expire while a host disable key is armed

- before: `wd_expired = !spi_enable`
- after: `wd_expired = !spi_enable && !disable_armed`
- AI judgement (step 36): **plausible**, medium confidence - Line 342: disable_armed can be set while spi_enable=0 and the timeout has elapsed, since the arm timer lasts about 1.3 ms. Expiry would then be blocked in the mutant, changing spi_enable and wd_restored.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.342.AIM.242` - The bus-silence watchdog cannot expire while the threshold unlock key is armed

- before: `wd_expired = !spi_enable`
- after: `wd_expired = !spi_enable && !unlock_armed`
- AI judgement (step 36): **plausible**, medium confidence - Line 342: unlock_armed can be set while spi_enable=0 and the timeout has elapsed, so the mutant blocks an expiry that the original takes.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.369.AIM.218` - bus_err_count saturation tested on the low 15 bits, so it freezes at 0x7FFF

- before: `else if (txn_abort && !(&bus_err_count)) bus_err_count <= bus_err_count + 1'b1;`
- after: `else if (txn_abort && !(&bus_err_count[14:0])) bus_err_count <= bus_err_count + 1'b1;`
- AI judgement (step 36): **plausible**, medium confidence - Line 369: the counter would freeze at 0x7FFF instead of 0xFFFF. This needs about 32k aborts, but it is reachable and visible on ADDR_BUS_ERR_H.
- designer's decision (step 41): **gap** - BUS_ERR is never driven past 255 aborts, so its saturation at 0xFFFF is untested

### `reg_file.369.AIM.3` - bus_err_count saturation tested on the low byte only, so it freezes at 0x00FF

- before: `else if (txn_abort && !(&bus_err_count)) bus_err_count <= bus_err_count + 1'b1;`
- after: `else if (txn_abort && !(&bus_err_count[7:0])) bus_err_count <= bus_err_count + 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - Line 369: the counter freezes at 0x00FF instead of continuing to 0xFFFF, which is visible on BUS_ERR_L/H after 256 aborts.
- designer's decision (step 41): **gap** - BUS_ERR is never driven past 255 aborts, so its saturation at 0xFFFF is untested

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

### `reg_file.429.AIM.48` - A MAX_STRIKES write of zero saturates to the default strike limit instead of 1

- before: `if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(1);`
- after: `if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(MAX_STRIKES_DEFAULT);`
- AI judgement (step 36): **plausible**, high confidence - Line 429: a MAX_STRIKES write of 0 would clamp to 3 instead of 1, which is visible on the readback at ADDR_MAX_STRIKES (580).
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.429.CST.2` - 8'd1 -> 8'd2

- before: `if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(1);`
- after: `if      (input_max_strikes < 8'd2)                    clamp_max_strikes = STRIKE_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 429: <2 matches 0 and 1, and both give 1, the same as the original.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.429.CST.4` - 1 -> 2

- before: `if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(1);`
- after: `if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(2);`
- AI judgement (step 36): **plausible**, high confidence - Line 429: a zero write would clamp to 2 instead of 1, which is visible on the readback and on the strike limit.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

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

### `reg_file.472.AIM.212` - A zero CYC_PER_STEP write saturates to the maximum step length instead of 1

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_MAX);`
- AI judgement (step 36): **plausible**, high confidence - Line 472: a zero write would clamp to 64 instead of 1, which is visible on the readback at ADDR_CYC_PER_STEP (585).
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.472.AIM.78` - A zero CYC_PER_STEP write saturates to the default ramp step length instead of the minimum of 1

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT);`
- AI judgement (step 36): **plausible**, high confidence - Line 472: a zero write would clamp to 16 instead of 1, which is visible on the readback.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.472.CSK.1` - if (input_cyc_step < 8'd1) -> if (1'b0): never taken

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (1'b0)                       clamp_cyc_step = CYC_STEP_W'(1);`
- AI judgement (step 36): **plausible**, high confidence - Line 472: a zero write would no longer clamp to 1 and would pass through as 0.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.472.CST.2` - 8'd1 -> 8'd2

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step < 8'd2)                       clamp_cyc_step = CYC_STEP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 472: <2 matches 0 and 1, and both give 1, the same as the original.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.472.CST.3` - 1 -> 0

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(0);`
- AI judgement (step 36): **plausible**, high confidence - Line 472: a zero write would clamp to 0 instead of 1, the exact case the clamp comment at 469 guards against.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.472.CST.4` - 1 -> 2

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(2);`
- AI judgement (step 36): **plausible**, high confidence - Line 472: a zero write would clamp to 2 instead of 1, which is visible on the readback.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.472.ROR.1` - < -> <=

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step <= 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- AI judgement (step 36): **equivalent**, high confidence - Line 472: input 1 gives 1 either way, because the else branch passes input[6:0]=1 through.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.472.SDL.1` - delete 'clamp_cyc_step = CYC_STEP_W'(1);'

- before: `if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);`
- after: `if      (input_cyc_step < 8'd1)                       ;`
- AI judgement (step 36): **plausible**, high confidence - Line 472: with the assignment deleted, a zero write leaves clamp_cyc_step unassigned (0 or a latch) instead of 1, which is visible on the readback.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.473.ROR.2` - > -> >=

- before: `else if (input_cyc_step > 8'(CYCLES_PER_STEP_MAX))    clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_MAX);`
- after: `else if (input_cyc_step >= 8'(CYCLES_PER_STEP_MAX))    clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_MAX);`
- AI judgement (step 36): **equivalent**, high confidence - Line 473: input 64 gives 64 either way (CYCLES_PER_STEP_MAX=64, which fits in CYC_STEP_W=7). Other inputs are unchanged.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.489.AIM.216` - An under-range hiccup base saturates to the maximum cool-down instead of the minimum

- before: `if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- after: `if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);`
- AI judgement (step 36): **plausible**, high confidence - Under-range hiccup writes (<MIN, line 489) would commit MAX instead of MIN into hiccup_base, observable via HICCUP readback.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.489.AIM.249` - The hiccup lower clamp tests against the default cool-down instead of the minimum, so every base below the default collapses to the minimum

- before: `if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- after: `if      (input_hiccup < 24'(HICCUP_BASE_DEFAULT_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- AI judgement (step 36): **plausible**, high confidence - Bases between MIN and DEFAULT would collapse to MIN instead of passing through at line 489; visible on HICCUP readback.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.489.AIM.54` - An under-range hiccup base saturates to the default cool-down instead of the minimum

- before: `if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- after: `if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS);`
- AI judgement (step 36): **plausible**, high confidence - Under-range hiccup values would saturate to DEFAULT rather than MIN at line 489; visible on readback.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.489.ROR.1` - < -> <=

- before: `if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- after: `if      (input_hiccup <= 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);`
- AI judgement (step 36): **equivalent**, high confidence - The only new case is input_hiccup == MIN, where line 489 yields MIN, identical to the passthrough at 491 (MIN fits in HICCUP_BASE_W).
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.490.AIM.279` - The hiccup upper clamp tests against the default cool-down instead of the maximum, so any base above the default is forced up to the maximum

- before: `else if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);`
- after: `else if (input_hiccup > 24'(HICCUP_BASE_DEFAULT_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);`
- AI judgement (step 36): **plausible**, high confidence - Any base between DEFAULT and MAX would be forced to MAX at line 490 instead of passing through.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.490.ROR.2` - > -> >=

- before: `else if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);`
- after: `else if (input_hiccup >= 24'(HICCUP_BASE_MAX_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);`
- AI judgement (step 36): **equivalent**, high confidence - Only the case input_hiccup == MAX changes, and line 490 then yields MAX, which equals the passthrough value at 491.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.505.AIM.149` - The clean-run lower clamp only catches a zero write, so values between 1 and the minimum pass through

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (raw == 24'd0)                     clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- AI judgement (step 36): **plausible**, high confidence - Values 1..MIN-1 would no longer be raised to the floor at line 505; they would pass through.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.505.AIM.217` - An under-range clean-run target saturates to the counter maximum instead of the minimum

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **plausible**, high confidence - Under-range clean-run writes would commit the counter max rather than MIN at line 505.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.505.AIM.248` - The clean-run lower clamp tests against the default length instead of the minimum, so any target below the default is forced to the minimum

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (raw < 24'(CLEAN_RUN_CYCLES))      clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- AI judgement (step 36): **plausible**, high confidence - Targets between MIN and DEFAULT would be forced to MIN at line 505 instead of passing through.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.505.AIM.55` - An under-range clean-run target saturates to the default instead of the minimum

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_CYCLES);`
- AI judgement (step 36): **plausible**, high confidence - Under-range clean-run writes would commit DEFAULT instead of MIN at line 505.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.505.CSK.1` - if (raw < 24'(CLEAN_RUN_MIN_CYCLES)) -> if (1'b0): never taken

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (1'b0)  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- AI judgement (step 36): **plausible**, high confidence - The lower clamp never fires, so raw below MIN (including 0) passes through to clean_run_target.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.505.ROR.1` - < -> <=

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (raw <= 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- AI judgement (step 36): **equivalent**, high confidence - The only new case is raw == MIN, where line 505 gives MIN, identical to the passthrough at 507.
- designer's decision (step 42): **equivalent** - the changed comparison only adds the boundary value itself, which the clamp maps to the same value as the pass-through

### `reg_file.505.SDL.1` - delete 'clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);'

- before: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);`
- after: `if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  ;`
- AI judgement (step 36): **plausible**, high confidence - Under-range raw values would no longer be assigned the MIN floor at line 505, so the function result is left unassigned (no floor).
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.506.AIM.280` - The clean-run upper clamp tests against the default length instead of the counter maximum, so every target above the default jumps to the counter maximum

- before: `else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- after: `else if (raw > 24'(CLEAN_RUN_CYCLES))      clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **plausible**, high confidence - Raw values between CLEAN_RUN_CYCLES and 2^W-1 would jump to the counter max at line 506 instead of passing through.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.506.AOR.1` - - -> +

- before: `else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- after: `else if (raw > 24'((2**CLEAN_RUN_W)+1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **plausible**, high confidence - Threshold becomes 2^W+1: raw == 2^W or 2^W+1 would truncate (to 0/1) instead of saturating.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.506.CSK.1` - if (raw > 24'((2**CLEAN_RUN_W)-1)) -> if (1'b0): never taken

- before: `else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- after: `else if (1'b0)    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **plausible**, high confidence - Raw above 2^W-1 (24-bit raw can exceed it) would truncate at line 507 instead of saturating.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.506.CST.2` - 2 -> 3

- before: `else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- after: `else if (raw > 24'((3**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **plausible**, high confidence - The threshold becomes 3^W-1, far higher, so raws in (2^W-1, 3^W-1] would truncate instead of saturating.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

### `reg_file.506.CST.3` - 1 -> 0

- before: `else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- after: `else if (raw > 24'((2**CLEAN_RUN_W)-0))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);`
- AI judgement (step 36): **plausible**, high confidence - Threshold becomes 2^W: raw == 2^W is no longer clamped and truncates to 0 instead of saturating.
- designer's decision (step 43): **gap** - threshold clamps are not checked at every region: a write of 0, values between the minimum and the default, between the default and the maximum, and a CLEAN_RUN raw value above the counter maximum, each read back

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

### `reg_file.541.AIM.310` - STATUS bit 6 (disable armed) is also set when only the threshold unlock is armed

- before: `disable_armed,    // [6]`
- after: `(disable_armed || unlock_armed), // [6]`
- AI judgement (step 36): **plausible**, high confidence - STATUS bit 6 would also be set when only unlock_armed is set, which is reachable by writing the write key.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.541.SIB.1` - disable_armed -> unlock_armed

- before: `disable_armed,    // [6]`
- after: `unlock_armed,    // [6]`
- AI judgement (step 36): **plausible**, high confidence - STATUS bit 6 would show unlock_armed rather than disable_armed; the two arm independently.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.542.AIM.312` - STATUS bit 5 reports a pending enable intent as if it were the live enable state

- before: `spi_enable,       // [5]`
- after: `(spi_enable || (en_pending && en_pending_val)), // [5]`
- AI judgement (step 36): **plausible**, high confidence - STATUS bit 5 would be 1 when an enable is pending while spi_enable is 0, differing from live state.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.554.AIM.11` - TIME_0 read has no first-byte bypass of the snapshot

- before: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[7:0]  : timestamp_snap[7:0];`
- after: `ADDR_TIME_0       :  rdata   = timestamp_snap[7:0];`
- AI judgement (step 36): **plausible**, high confidence - On the rd_first cycle TIME_0 would return the stale snapshot rather than the live byte; they differ whenever the counter has ticked.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.554.AIM.243` - TIME_0 first-byte bypass returns the live middle byte of the millisecond counter instead of the low byte

- before: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[7:0]  : timestamp_snap[7:0];`
- after: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[15:8] : timestamp_snap[7:0];`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_0 would return the middle byte of timestamp_ms instead of the low byte.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.554.BSL.1` - timestamp_ms[7:0] -> [8:1]

- before: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[7:0]  : timestamp_snap[7:0];`
- after: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[8:1]  : timestamp_snap[7:0];`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_0 would return bits [8:1], a shifted value that differs from [7:0].
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.554.SIB.1` - timestamp_ms -> timestamp_snap

- before: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[7:0]  : timestamp_snap[7:0];`
- after: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_snap[7:0]  : timestamp_snap[7:0];`
- AI judgement (step 36): **plausible**, high confidence - With rd_first, the combinational read shows live timestamp_ms while snap updates only at the next edge, so they differ.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.554.TRN.1` - swap the branches of ?:

- before: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[7:0]  : timestamp_snap[7:0];`
- after: `ADDR_TIME_0       :  rdata   = rd_first ? timestamp_snap[7:0]  : timestamp_ms[7:0];`
- AI judgement (step 36): **plausible**, high confidence - Swapping branches returns snapshot on rd_first and live value otherwise, which changes the TIME_0 read.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.555.AIM.12` - TIME_1 read has no first-byte bypass of the snapshot

- before: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8];`
- after: `ADDR_TIME_1       :  rdata   = timestamp_snap[15:8];`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_1 would return the stale snapshot instead of the live byte.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.555.AIM.251` - The TIME_1 first-byte bypass returns the live low byte of the millisecond counter instead of its middle byte

- before: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8];`
- after: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[7:0] : timestamp_snap[15:8];`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_1 would return the low byte instead of the middle byte.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.555.BSL.1` - timestamp_ms[15:8] -> [14:7]

- before: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8];`
- after: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[14:7] : timestamp_snap[15:8];`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_1 would return bits [14:7], a different slice.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.555.BSL.2` - timestamp_ms[15:8] -> [16:9]

- before: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8];`
- after: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[16:9] : timestamp_snap[15:8];`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_1 would return bits [16:9], a different slice.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.555.SIB.1` - timestamp_ms -> timestamp_snap

- before: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8];`
- after: `ADDR_TIME_1       :  rdata   = rd_first ? timestamp_snap[15:8] : timestamp_snap[15:8];`
- AI judgement (step 36): **plausible**, high confidence - On rd_first the live timestamp_ms[15:8] differs from the snapshot whenever it has changed.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.556.AIM.25` - TIME_2 read has no first-byte bypass of the snapshot

- before: `ADDR_TIME_2       :  rdata   = rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1:16])                                 : 8'(timestamp_snap[TIMESTAMP_W-1:16]);`
- after: `ADDR_TIME_2       :  rdata   = 8'(timestamp_snap[TIMESTAMP_W-1:16]);`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_2 would return the stale snapshot rather than the live top byte.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.556.AIM.257` - TIME_2 first-byte bypass returns the live middle byte of the millisecond counter instead of its top byte

- before: `ADDR_TIME_2       :  rdata   = rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1:16])                                 : 8'(timestamp_snap[TIMESTAMP_W-1:16]);`
- after: `ADDR_TIME_2       :  rdata   = rd_first ? 8'(timestamp_ms[15:8])                                 : 8'(timestamp_snap[TIMESTAMP_W-1:16]);`
- AI judgement (step 36): **plausible**, high confidence - First-byte TIME_2 would return the middle byte instead of the top byte.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.556.SIB.1` - timestamp_ms -> timestamp_snap

- before: `ADDR_TIME_2       :  rdata   = rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1:16])                                 : 8'(timestamp_snap[TIMESTAMP_W-1:16]);`
- after: `ADDR_TIME_2       :  rdata   = rd_first ? 8'(timestamp_snap[TIMESTAMP_W-1:16])                                 : 8'(timestamp_snap[TIMESTAMP_W-1:16]);`
- AI judgement (step 36): **plausible**, high confidence - On rd_first the live top byte differs from the snapshot after a carry into it.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.558.BSL.1` - bus_err_count[15:8] -> [14:7]

- before: `ADDR_BUS_ERR_H    :  rdata   = (bus_err_count[15:8]);`
- after: `ADDR_BUS_ERR_H    :  rdata   = (bus_err_count[14:7]);`
- AI judgement (step 36): **plausible**, high confidence - BUS_ERR_H would read bits [14:7] instead of [15:8], differing once the count is nonzero.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.569.AIM.100` - CONTROL readback bits 2 and 1 carry disable_armed and en_pending in swapped positions

- before: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_enable};`
- after: `ADDR_CONTROL : rdata = {4'b0, wd_restored, disable_armed, en_pending, spi_enable};`
- AI judgement (step 36): **plausible**, high confidence - CONTROL readback bits 2 and 1 are swapped, observable whenever exactly one of disable_armed or en_pending is set.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.569.AIM.270` - CONTROL bit 1 (disable armed) is also set when only the threshold unlock is armed

- before: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_enable};`
- after: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed || unlock_armed, spi_enable};`
- AI judgement (step 36): **plausible**, high confidence - Line 569 CONTROL bit 1 would read 1 when only unlock_armed is set (WRITE_KEY written, disable not armed), a state reachable via line 952, so rdata differs.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.569.AIM.38` - CONTROL bit 0 reports the pending enable intent instead of the live spi_enable when a change is pending

- before: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_enable};`
- after: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, (en_pending ? en_pending_val : spi_enable)};`
- AI judgement (step 36): **plausible**, high confidence - With en_pending set (lines 958/966) bit 0 reads en_pending_val instead of live spi_enable; they differ e.g. a pending disable while spi_enable=1.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.569.AIM.93` - CONTROL bit 2 reports the pending enable value instead of the en_pending flag

- before: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_enable};`
- after: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending_val, disable_armed, spi_enable};`
- AI judgement (step 36): **plausible**, high confidence - Bit 2 would show en_pending_val rather than en_pending; a pending disable (pending=1, val=0) reads differently at line 569.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.569.SIB.3` - en_pending -> scratch_pending

- before: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_enable};`
- after: `ADDR_CONTROL : rdata = {4'b0, wd_restored, scratch_pending, disable_armed, spi_enable};`
- AI judgement (step 36): **plausible**, high confidence - scratch_pending (set at line 948 on a SCRATCH write) replaces en_pending in CONTROL bit 2; they differ whenever only one is pending.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.569.SIB.4` - disable_armed -> unlock_armed

- before: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_enable};`
- after: `ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, unlock_armed, spi_enable};`
- AI judgement (step 36): **plausible**, high confidence - CONTROL bit 1 would show unlock_armed instead of disable_armed; the two are independently settable (lines 951-952), so reads differ.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.AIM.24` - WRITE_KEY and DISABLE_KEY readbacks return each other's armed flag

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed}; / ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_WRITE_KEY    : rdata = {7'b0, disable_armed}; / ADDR_DISABLE_KEY :  rdata = {7'b0, unlock_armed};`
- AI judgement (step 36): **plausible**, high confidence - Swaps the armed flags returned at 0x4F and 0x40; they differ whenever only one key is armed.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.AIM.269` - WRITE_KEY readback also reports set when only the host disable is armed

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed || disable_armed};`
- AI judgement (step 36): **plausible**, high confidence - WRITE_KEY readback at line 570 would be 1 when only disable_armed is set, which is reachable via line 951.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.CCS.1` - swap '7'b0' and 'unlock_armed'

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: `ADDR_WRITE_KEY    : rdata = {unlock_armed, 7'b0};`
- AI judgement (step 36): **plausible**, high confidence - The armed flag moves to bit 7, so readback is 0x80 instead of 0x01 when armed.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.CID.1` - delete the case item 'ADDR_WRITE_KEY': it takes the default branch

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: ``
- AI judgement (step 36): **plausible**, high confidence - Without the item, 0x4F reads 0 via the default (line 590) even when unlock_armed=1.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.CIS.1` - case labels ADDR_WRITE_KEY and ADDR_DISABLE_KEY swapped

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: `ADDR_DISABLE_KEY    : rdata = {7'b0, unlock_armed};`
- AI judgement (step 36): **plausible**, high confidence - Duplicate label ADDR_DISABLE_KEY: the first match returns unlock_armed for 0x40 and 0x4F falls to default 0, so both readbacks change.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.SDL.1` - delete 'rdata = {7'b0, unlock_armed};'

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: `ADDR_WRITE_KEY    : ;`
- AI judgement (step 36): **plausible**, high confidence - rdata stays at the 0x00 default from line 525, so reading 0x4F with unlock_armed=1 returns 0 instead of 1.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.SIB.1` - unlock_armed -> disable_armed

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: `ADDR_WRITE_KEY    : rdata = {7'b0, disable_armed};`
- AI judgement (step 36): **plausible**, high confidence - 0x4F would report disable_armed instead of unlock_armed; they are independently settable.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.570.STK.1` - rdata stuck at all-zeros (was '{7'b0, unlock_armed}')

- before: `ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};`
- after: `ADDR_WRITE_KEY    : rdata = '0;`
- AI judgement (step 36): **plausible**, high confidence - 0x4F always reads 0 although unlock_armed can be 1 (line 952).
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.571.AIM.311` - DISABLE_KEY readback also reports set when only the threshold unlock is armed

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed | unlock_armed};`
- AI judgement (step 36): **plausible**, high confidence - 0x40 would read 1 when only unlock_armed is set, which is reachable via line 952.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.571.CCS.1` - swap '7'b0' and 'disable_armed'

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = {disable_armed, 7'b0};`
- AI judgement (step 36): **plausible**, high confidence - The flag moves to bit 7, so the armed readback is 0x80 instead of 0x01.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.571.CID.1` - delete the case item 'ADDR_DISABLE_KEY': it takes the default branch

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: ``
- AI judgement (step 36): **plausible**, high confidence - 0x40 would fall to default 0 (line 590) even when disable_armed=1.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.571.SDL.1` - delete 'rdata = {7'b0, disable_armed};'

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  ;`
- AI judgement (step 36): **plausible**, high confidence - rdata remains 0x00, so a read of 0x40 with disable_armed=1 returns 0 instead of 1.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.571.SIB.1` - disable_armed -> unlock_armed

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = {7'b0, unlock_armed};`
- AI judgement (step 36): **plausible**, high confidence - 0x40 would report unlock_armed instead of disable_armed; they are independently settable.
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.571.STK.1` - rdata stuck at all-zeros (was '{7'b0, disable_armed}')

- before: `ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};`
- after: `ADDR_DISABLE_KEY :  rdata = '0;`
- AI judgement (step 36): **plausible**, high confidence - 0x40 always reads 0 though disable_armed can be 1 (line 951).
- designer's decision (step 37): **gap** - readbacks not checked bit by bit where the flags differ: STATUS, CONTROL and the key registers with one key armed and not the other or a change pending, first-byte TIME reads while the counter moves, BUS_ERR_H above 255, and a one-byte read of 0x20

### `reg_file.590.SDL.1` - delete 'rdata = 8'h00;'

- before: `default: rdata = 8'h00;`
- after: `default: ;`
- AI judgement (step 36): **equivalent**, high confidence - rdata is already assigned 8'h00 at line 525 before the case, so an empty default (line 590) leaves the same value and creates no latch.
- designer's decision (step 44): **equivalent** - every case item and the default assign rdata, so the initial and default 8'h00 assignments are never the final value

### `reg_file.619.BDL.1` - empty the 12-statement body of the if at line 619

- before: `if(!rst_n) begin`
- after: `if(!rst_n) begin end`
- AI judgement (step 36): **plausible**, high confidence - Reset does nothing, so temp_dirty is never cleared by reset and a reset with stale dirty bits can still commit or reject later.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.619.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n) begin`
- after: `if(1'b0) begin`
- AI judgement (step 36): **plausible**, high confidence - Reset branch (lines 619-634) never runs, so temp_dirty is not cleared by reset, which can change commit/reject behaviour after a mid-transaction reset.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.621.SDL.1` - delete 'temp_dirty <= '0;'

- before: `temp_dirty    <= '0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - temp_dirty is no longer reset; stale dirty bits at reset make |temp_dirty (line 854) true and can trigger a commit or write_rejected.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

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

### `reg_file.656.AIM.295` - A TRIP_SS write also marks the TRIP_RUN dirty bit, so TRIP_RUN commits from a stale temp

- before: `temp_dirty[1] <= 1'b1;`
- after: `temp_dirty[1:0] <= 2'b11;`
- AI judgement (step 36): **plausible**, high confidence - A TRIP_SS write also sets dirty[0], so TRIP_RUN commits (line 868) from a stale temp_trip_run, changing trip_run readback.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.670.AIM.296` - A MAX_ON write also marks the MAX_STRIKES dirty bit, so MAX_STRIKES commits from a stale temp

- before: `temp_dirty[3] <= 1'b1;`
- after: `temp_dirty[3:2] <= 2'b11;`
- AI judgement (step 36): **plausible**, high confidence - A MAX_ON write also sets dirty[2], so max_strikes commits (line 870) from a stale temp_max_strk.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.684.AIM.298` - A HICCUP_1 write also marks the HICCUP_0 dirty bit, so a transaction missing byte 0 looks complete

- before: `temp_dirty[5] <= 1'b1;`
- after: `temp_dirty[5:4] <= 2'b11;`
- AI judgement (step 36): **plausible**, high confidence - HICCUP_1 write also sets dirty[4], so a transaction missing byte 0 passes hiccup_all (742) and commits a mixed value instead of being rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.698.AIM.297` - A CYC_PER_STEP write also marks the HICCUP_2 dirty bit, making hiccup_base look partially written

- before: `temp_dirty[7] <= 1'b1;`
- after: `temp_dirty[7:6] <= 2'b11;`
- AI judgement (step 36): **plausible**, high confidence - CYC_PER_STEP write also sets dirty[6], making hiccup_any true with hiccup_all false, so threshold_reject at 804 fires and write_rejected/commit behaviour changes.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.742.AIM.76` - The hiccup_base completeness check ignores byte 0 (HICCUP_0), so only the upper two bytes need to be written

- before: `always_comb hiccup_all = &temp_dirty[6:4];`
- after: `always_comb hiccup_all = &temp_dirty[6:5];`
- AI judgement (step 36): **plausible**, high confidence - hiccup_all ignoring dirty[4] lets a write of only bytes 1 and 2 commit hiccup_base instead of being rejected at 804.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.743.AIM.112` - hiccup_any does not see a write to HICCUP_2 on its own

- before: `always_comb hiccup_any = |temp_dirty[6:4];`
- after: `always_comb hiccup_any = |temp_dirty[5:4];`
- AI judgement (step 36): **plausible**, high confidence - A lone HICCUP_2 write no longer sets hiccup_any, so it is not rejected as partial (804) and write_rejected/commit behaviour changes.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.744.AIM.46` - CLEAN_RUN completeness check ignores byte 0, so only the upper two bytes need to be written

- before: `always_comb clean_all  = &temp_dirty[10:8];`
- after: `always_comb clean_all  = &temp_dirty[10:9];`
- AI judgement (step 36): **plausible**, high confidence - clean_all ignoring dirty[8] lets a two-byte clean_run write commit rather than be rejected at 805.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.745.AIM.113` - clean_any does not see a write to CLEAN_RUN_2 on its own

- before: `always_comb clean_any  = |temp_dirty[10:8];`
- after: `always_comb clean_any  = |temp_dirty[9:8];`
- AI judgement (step 36): **plausible**, high confidence - A lone CLEAN_RUN_2 write no longer counts as clean_any, so the partial-write rejection at 805 is bypassed.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.781.AIM.29` - off_change compares only the low two bytes of hiccup_base, ignoring the top byte

- before: `|| (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)))`
- after: `|| (hiccup_any    && (temp_hiccup_full[15:0] != 16'(hiccup_base)))`
- AI judgement (step 36): **plausible**, medium confidence - Comparing only 16 bits can miss a change confined to the top byte of hiccup_base (HICCUP_BASE_W is likely above 16), so an S_OFF-only change outside S_OFF would be accepted at 803.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.781.AIM.90` - off_change compares the clamped hiccup_base with the live value instead of the raw staged bytes

- before: `|| (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)))`
- after: `|| (hiccup_any    && (24'(clamp_hiccup(temp_hiccup_full)) != 24'(hiccup_base)))`
- AI judgement (step 36): **plausible**, high confidence - Comparing the clamped staged value rather than the raw one changes off_change when a raw out-of-range value clamps to the live value, altering the rejection at 803.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.781.CTD.3` - drop the term '(clean_any && (temp_clean_full != 24'(cl'

- before: `|| (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)))`
- after: `|| (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)));`
- AI judgement (step 36): **plausible**, high confidence - The edit ends the expression at 781 and drops the clean_run_target change term (782), so a changed CLEAN_RUN outside S_OFF is no longer rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.781.SIB.1` - hiccup_any -> clean_any

- before: `|| (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)))`
- after: `|| (clean_any    && (temp_hiccup_full != 24'(hiccup_base)))`
- AI judgement (step 36): **plausible**, high confidence - Gating the hiccup compare on clean_any instead of hiccup_any changes off_change whenever only one of the two registers is written, altering the rejection at 803.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.781.SIB.2` - hiccup_any -> hiccup_all

- before: `|| (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)))`
- after: `|| (hiccup_all    && (temp_hiccup_full != 24'(hiccup_base)))`
- AI judgement (step 36): **equivalent**, high confidence - off_change is used only at line 803. When hiccup_all is true it equals hiccup_any. When hiccup_any && !hiccup_all, line 804 already forces threshold_reject to 1, so off_change cannot matter.
- designer's decision (step 47): **equivalent** - a write that stages only part of hiccup_base or clean_run_target is rejected at 804/805, so where the term is read the any and all conditions are equal

### `reg_file.782.AIM.57` - off_change compares only the low two bytes of clean_run_target

- before: `|| (clean_any     && (temp_clean_full  != 24'(clean_run_target)));`
- after: `|| (clean_any     && (temp_clean_full[15:0] != 16'(clean_run_target)));`
- AI judgement (step 36): **plausible**, medium confidence - Comparing only the low 16 bits can miss a change in the top byte of clean_run_target (CLEAN_RUN_W is likely above 16), so the rejection at 803 can be skipped.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.782.AIM.91` - off_change compares the clamped clean_run_target with the live value instead of the raw staged bytes

- before: `|| (clean_any     && (temp_clean_full  != 24'(clean_run_target)));`
- after: `|| (clean_any     && (24'(clamp_clean_run(temp_clean_full)) != 24'(clean_run_target)));`
- AI judgement (step 36): **plausible**, high confidence - Comparing the clamped staged value to the live value changes off_change when a raw value clamps to the live one, altering rejection outside S_OFF.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.782.SIB.1` - clean_any -> clean_all

- before: `|| (clean_any     && (temp_clean_full  != 24'(clean_run_target)));`
- after: `|| (clean_all     && (temp_clean_full  != 24'(clean_run_target)));`
- AI judgement (step 36): **equivalent**, high confidence - off_change is used only at line 803. When clean_all is true it equals clean_any. When clean_any && !clean_all, line 805 already forces threshold_reject to 1, so the difference is masked.
- designer's decision (step 47): **equivalent** - a write that stages only part of hiccup_base or clean_run_target is rejected at 804/805, so where the term is read the any and all conditions are equal

### `reg_file.782.SIB.2` - clean_any -> hiccup_any

- before: `|| (clean_any     && (temp_clean_full  != 24'(clean_run_target)));`
- after: `|| (hiccup_any     && (temp_clean_full  != 24'(clean_run_target)));`
- AI judgement (step 36): **plausible**, high confidence - Gating the clean compare on hiccup_any instead of clean_any changes off_change when only one of the two registers is written, altering the rejection at 803.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.802.AIM.104` - The write-access key is not required when MAX_STRIKES is the only threshold written in the transaction

- before: `threshold_reject = !unlock_armed`
- after: `threshold_reject = (!unlock_armed && !(temp_dirty[2] && temp_dirty[10:3] == 8'h00 && temp_dirty[1:0] == 2'b00))`
- AI judgement (step 36): **plausible**, high confidence - A transaction writing only MAX_STRIKES without the unlock key is no longer rejected at 802 and commits (870), changing max_strikes and write_rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.802.AIM.144` - The threshold unlock key is not required when the transaction only writes back the present values of S_OFF-only registers

- before: `threshold_reject = !unlock_armed`
- after: `threshold_reject = (!unlock_armed && (off_change || (|temp_dirty[3:0])))`
- AI judgement (step 36): **plausible**, high confidence - Line 802 would accept keyless transactions that write back unchanged S_OFF-only registers, changing write_rejected (866/860) and commits.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.802.AIM.157` - An armed host-disable key is accepted as the threshold write-access key

- before: `threshold_reject = !unlock_armed`
- after: `threshold_reject = !(unlock_armed || disable_armed)`
- AI judgement (step 36): **plausible**, high confidence - An armed disable key alone would unlock threshold writes, and unlock_armed alone would no longer be enough only when disable_armed is also set; both change commit/write_rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.802.AIM.325` - The write-access key is not required when MAX_ON is the only threshold written in the transaction

- before: `threshold_reject = !unlock_armed`
- after: `threshold_reject = (!unlock_armed && (temp_dirty[10:0] != 11'h008))`
- AI judgement (step 36): **plausible**, high confidence - A MAX_ON-only transaction without the key would commit (871) instead of being rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.802.AIM.354` - A threshold transaction is rejected whenever a host-disable arming is still outstanding, even with the unlock key armed

- before: `threshold_reject = !unlock_armed`
- after: `threshold_reject = !unlock_armed || disable_armed`
- AI judgement (step 36): **plausible**, high confidence - With unlock_armed and disable_armed both set, the threshold write is now rejected (858-860); both flags can be set together via lines 951-952.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.802.AIM.358` - The write-access key is not required when CYC_PER_STEP is the only register written in the transaction

- before: `threshold_reject = !unlock_armed`
- after: `threshold_reject = (!unlock_armed && (temp_dirty != 11'h080))`
- AI judgement (step 36): **plausible**, high confidence - A CYC_PER_STEP-only write (dirty 0x080) without the key would commit at 872 instead of being rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.802.AIM.359` - The write-access key is not required when TRIP_SS is the only register written in the transaction

- before: `threshold_reject = !unlock_armed`
- after: `threshold_reject = (!unlock_armed && (temp_dirty != 11'h002))`
- AI judgement (step 36): **plausible**, high confidence - A TRIP_SS-only write (dirty 0x002) without the key would commit at 869 instead of being rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.804.AIM.172` - The partial hiccup_base rule fires only when byte 0 was written, so a transaction writing only HICCUP_1 or HICCUP_2 is not seen as partial

- before: `|| (hiccup_any && !hiccup_all)`
- after: `|| (temp_dirty[4] && !hiccup_all)`
- AI judgement (step 36): **plausible**, high confidence - A HICCUP_1- or HICCUP_2-only write is no longer rejected as partial and would commit hiccup_base from stale bytes at 873.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.805.AIM.173` - The partial clean_run_target rule fires only when byte 0 was written, so a transaction writing only CLEAN_RUN_1 or CLEAN_RUN_2 is not seen as partial

- before: `|| (clean_any  && !clean_all);`
- after: `|| (temp_dirty[8] && !clean_all);`
- AI judgement (step 36): **plausible**, high confidence - A CLEAN_RUN_1- or CLEAN_RUN_2-only write is no longer rejected as partial and would commit clean_run_target from stale bytes at 874.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.842.STK.2` - max_strikes stuck at all-ones (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)')

- before: `max_strikes      <= STRIKE_W'(MAX_STRIKES_DEFAULT);`
- after: `max_strikes      <= '1;`
- AI judgement (step 36): **equivalent**, high confidence - STRIKE_W = clog2(MAX_STRIKES_DEFAULT+1) = clog2(4) = 2 (pkg line 171) and MAX_STRIKES_DEFAULT = 3 (line 168), so '1 is 2'b11 = 3, the same reset value.
- designer's decision (step 48): **equivalent** - STRIKE_W is 2 and MAX_STRIKES_DEFAULT is 3, so all-ones is the same reset value

### `reg_file.854.AIM.117` - The 'a threshold was written' test ignores the HICCUP dirty bits, so a hiccup_base-only transaction is neither committed nor flagged

- before: `else if (integrity_OK && |temp_dirty) begin`
- after: `else if (integrity_OK && |{temp_dirty[10:7], temp_dirty[3:0]}) begin`
- AI judgement (step 36): **plausible**, high confidence - A HICCUP-only transaction (dirty bits 4-6) no longer enters the commit block at 854, so hiccup_base is not committed and write_rejected is not updated.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.854.AIM.118` - The 'a threshold was written' test ignores the CYC_PER_STEP dirty bit, so a CYC_PER_STEP-only transaction is neither committed nor flagged

- before: `else if (integrity_OK && |temp_dirty) begin`
- after: `else if (integrity_OK && |temp_dirty[10:8] || integrity_OK && |temp_dirty[6:0]) begin`
- AI judgement (step 36): **plausible**, high confidence - A CYC_PER_STEP-only transaction (dirty bit 7) no longer enters the commit block, so cycles_per_step and write_rejected are not updated.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.854.AIM.119` - The 'a threshold was written' test ignores the MAX_STRIKES dirty bit, so a MAX_STRIKES-only transaction is neither committed nor flagged

- before: `else if (integrity_OK && |temp_dirty) begin`
- after: `else if (integrity_OK && |{temp_dirty[10:3], temp_dirty[1:0]}) begin`
- AI judgement (step 36): **plausible**, high confidence - A MAX_STRIKES-only transaction (dirty bit 2) no longer commits or sets/clears write_rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.854.AIM.145` - The 'a threshold was written' test ignores the TRIP_SS dirty bit, so a TRIP_SS-only transaction is neither committed nor flagged

- before: `else if (integrity_OK && |temp_dirty) begin`
- after: `else if (integrity_OK && |{temp_dirty[10:2], temp_dirty[0]}) begin`
- AI judgement (step 36): **plausible**, high confidence - A TRIP_SS-only transaction (dirty bit 1) no longer commits or sets/clears write_rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.854.AIM.88` - The 'a threshold was written' test ignores the MAX_ON dirty bit, so a MAX_ON-only transaction is neither committed nor flagged

- before: `else if (integrity_OK && |temp_dirty) begin`
- after: `else if (integrity_OK && (|temp_dirty[10:4] || |temp_dirty[2:0])) begin`
- AI judgement (step 36): **plausible**, high confidence - A MAX_ON-only transaction (dirty bit 3) no longer commits or sets/clears write_rejected.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.866.AIM.200` - write_rejected is cleared only by an accepted transaction that wrote a live threshold (TRIP/MAX), not by an accepted S_OFF-only write

- before: `write_rejected <= 1'b0;`
- after: `if (|temp_dirty[3:0]) write_rejected <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - An accepted S_OFF-only write-back no longer clears write_rejected, so the STATUS bit stays set where the original clears it.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.868.AIM.364` - trip_run is also committed when only TRIP_SS was written, from a stale TRIP_RUN temp

- before: `if (temp_dirty[0]) trip_run         <= clamp_trip_run   (temp_trip_run);`
- after: `if (temp_dirty[0] || temp_dirty[1]) trip_run         <= clamp_trip_run   (temp_trip_run);`
- AI judgement (step 36): **plausible**, high confidence - A TRIP_SS-only accepted transaction would also overwrite trip_run from a stale temp_trip_run (reset 0 or an earlier value), changing TRIP_RUN readback.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.868.CSK.1` - if (temp_dirty[0]) -> if (1'b1): always taken

- before: `if (temp_dirty[0]) trip_run         <= clamp_trip_run   (temp_trip_run);`
- after: `if (1'b1) trip_run         <= clamp_trip_run   (temp_trip_run);`
- AI judgement (step 36): **plausible**, high confidence - trip_run is overwritten on every accepted transaction from a stale temp_trip_run, even when TRIP_RUN was not written.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.870.AIM.363` - max_strikes is also committed when only MAX_ON was written, from a stale MAX_STRIKES temp

- before: `if (temp_dirty[2]) max_strikes      <= clamp_max_strikes(temp_max_strk);`
- after: `if (temp_dirty[2] || temp_dirty[3]) max_strikes      <= clamp_max_strikes(temp_max_strk);`
- AI judgement (step 36): **plausible**, high confidence - A MAX_ON-only accepted transaction would also overwrite max_strikes from a stale temp_max_strk.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

### `reg_file.873.AIM.361` - hiccup_base is also committed whenever a clean_run_target write is accepted, from stale hiccup temps

- before: `if (hiccup_any)    hiccup_base      <= clamp_hiccup     (temp_hiccup_full);`
- after: `if (hiccup_any || clean_any) hiccup_base      <= clamp_hiccup     (temp_hiccup_full);`
- AI judgement (step 36): **plausible**, high confidence - An accepted clean_run_target write would also commit hiccup_base from stale or reset-zero hiccup temps, clamped, changing HICCUP readback.
- designer's decision (step 46): **gap** - threshold staging and commit not checked per register: a transaction writing one threshold alone, bytes 1 or 2 of a multi-byte register alone, keyless or unchanged write-backs, a value that clamps to the live one, a change in the top byte only outside S_OFF, and a write strobe on the end-of-transaction clock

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

### `reg_file.909.SDL.1` - delete 'scratch_pending <= 1'b0;'

- before: `scratch_pending <= 1'b0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - Without resetting scratch_pending, a reset in mid-transaction leaves it set, and the next integrity_OK commits a stale scratch_temp into scratch_r (985).
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.909.SIB.1` - assigns to en_pending instead of scratch_pending

- before: `scratch_pending <= 1'b0;`
- after: `en_pending <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - scratch_pending is no longer reset, so a stale pending flag can commit stale scratch data after reset (985). The extra en_pending reset is already done at line 912.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.910.SDL.1` - delete 'disable_armed <= 1'b0;'

- before: `disable_armed  <= 1'b0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - disable_armed would survive a reset and could allow a disable (964-968) or be read at ADDR_CONTROL/DISABLE_KEY.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.910.SIB.1` - assigns to unlock_armed instead of disable_armed

- before: `disable_armed  <= 1'b0;`
- after: `unlock_armed  <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - disable_armed is no longer reset (unlock_armed is already reset at line 911), so a stale armed disable can survive a reset.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.911.SDL.1` - delete 'unlock_armed <= 1'b0;'

- before: `unlock_armed   <= 1'b0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - unlock_armed would survive a reset, so a threshold write could be accepted without a fresh key and the WRITE_KEY readback would differ.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.911.SIB.1` - assigns to disable_armed instead of unlock_armed

- before: `unlock_armed   <= 1'b0;`
- after: `disable_armed   <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - unlock_armed is no longer reset (disable_armed is already reset at line 910), so a stale unlock can survive a reset.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.912.SDL.1` - delete 'en_pending <= 1'b0;'

- before: `en_pending     <= 1'b0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - en_pending would survive a reset, so a stale CONTROL change could be applied at the next integrity_OK (984), and CONTROL bit 2 reads it.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

### `reg_file.912.SIB.1` - assigns to scratch_pending instead of en_pending

- before: `en_pending     <= 1'b0;`
- after: `scratch_pending     <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - en_pending is no longer reset, so a stale pending enable change can apply after reset. The extra scratch_pending reset is already done at line 909.
- designer's decision (step 38): **gap** - reset is applied only at time zero: no reset in the middle of a transaction with dirty bits, a key armed, or a CONTROL or SCRATCH change pending, and no TIME read before the first snapshot after a reset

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

### `reg_file.920.AIM.346` - The arm-expiry timer counts only while the converter is enabled, so a key armed while spi_enable is low never times out

- before: `if(disable_armed || unlock_armed) begin`
- after: `if((disable_armed || unlock_armed) && spi_enable) begin`
- AI judgement (step 36): **plausible**, high confidence - With spi_enable low the arm timer would stop, so a key armed while disabled never expires. That changes the key readbacks and later accept/reject behaviour.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.920.AIM.50` - The arm-expiry timer also runs while a CONTROL change is pending, though nothing is armed

- before: `if(disable_armed || unlock_armed) begin`
- after: `if(disable_armed || unlock_armed || en_pending) begin`
- AI judgement (step 36): **plausible**, high confidence - The timer would also run while en_pending is set with nothing armed. It is not cleared when a key is then armed, so expiry comes early and the flags clear sooner.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.920.CTD.1` - drop the term 'disable_armed'

- before: `if(disable_armed || unlock_armed) begin`
- after: `if(unlock_armed) begin`
- AI judgement (step 36): **plausible**, high confidence - A lone armed disable key would no longer run the timer, so it never times out and the DISABLE_KEY/CONTROL readbacks and later disable behaviour change.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.920.SIB.1` - disable_armed -> unlock_armed

- before: `if(disable_armed || unlock_armed) begin`
- after: `if(unlock_armed || unlock_armed) begin`
- AI judgement (step 36): **plausible**, high confidence - This is the same as dropping disable_armed from line 920: a lone disable arm never times out, which changes the key readbacks and disable behaviour.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.922.AIM.165` - The arm-expiry timer restarts on any write strobe, so bus activity keeps an armed key alive

- before: `arm_timer <= arm_timer + 1;`
- after: `arm_timer <= wr_en ? '0 : arm_timer + 1;`
- AI judgement (step 36): **plausible**, high confidence - Line 922: a wr_en during an armed window resets arm_timer, which delays the expiry at lines 924-927 and so changes how long a key stays armed.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.926.AIM.135` - Arm-expiry timeout drops only the threshold unlock, leaving the host disable armed

- before: `disable_armed <= 0; / unlock_armed  <= 0;`
- after: `unlock_armed  <= 0;`
- AI judgement (step 36): **plausible**, high confidence - Without line 926 disable_armed survives the timeout, so a later CONTROL disable (line 964) is still honoured. That differs from the original.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.926.SDL.1` - delete 'disable_armed <= 0;'

- before: `disable_armed <= 0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - disable_armed is no longer cleared on timeout, so a stale host-disable arm persists and can still be honoured at line 964.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.926.SIB.1` - assigns to unlock_armed instead of disable_armed

- before: `disable_armed <= 0;`
- after: `unlock_armed <= 0;`
- AI judgement (step 36): **plausible**, high confidence - Line 926 clears unlock_armed instead of disable_armed, so disable_armed is not expired and keeps its arm.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.927.AIM.179` - Arm-expiry timeout also discards a pending CONTROL enable/disable intent, which the expiry should not touch

- before: `unlock_armed  <= 0;`
- after: `unlock_armed  <= 0; / en_pending    <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - Expiry would clear en_pending, so a pending CONTROL change staged earlier is lost before the integrity_OK commit at line 984.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.927.AIM.199` - Arm-expiry timeout also discards a pending SCRATCH write, which the expiry should not touch

- before: `unlock_armed  <= 0;`
- after: `unlock_armed  <= 0; / scratch_pending <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - Expiry would clear scratch_pending, so a staged SCRATCH write would not be committed at line 985.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.947.AIM.338` - A second SCRATCH write in the same transaction is ignored, so the first staged value is committed instead of the last

- before: `scratch_temp    <= wdata;`
- after: `if (!scratch_pending) scratch_temp <= wdata;`
- AI judgement (step 36): **plausible**, high confidence - With two SCRATCH writes in one transaction the first value is committed instead of the last, which shows in scratch_r at line 985.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.948.AIM.252` - A SCRATCH write also cancels a pending CONTROL enable/disable intent staged earlier in the same transaction

- before: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort`
- after: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort / en_pending      <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - A SCRATCH write after a CONTROL write would clear en_pending, so the enable or disable is not committed at line 984.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.948.AIM.285` - A SCRATCH write also drops an armed host disable, so the key is consumed by an unrelated write

- before: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort`
- after: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort / disable_armed   <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - A SCRATCH write would clear disable_armed, so a following CONTROL disable would be ignored at line 964.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.948.AIM.286` - A SCRATCH write also drops the armed threshold unlock, so the write-access key is consumed by an unrelated write

- before: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort`
- after: `scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort / unlock_armed    <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - A SCRATCH write would clear unlock_armed, so the threshold-bank unlock is consumed early.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.107` - Writing DISABLE_KEY also drops an armed threshold unlock

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : begin / disable_armed <= (wdata == DISABLE_KEY_ID); / unlock_armed  <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - Writing DISABLE_KEY would clear unlock_armed, so a threshold unlock armed earlier in the transaction is lost.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.110` - The disable key is matched on its upper nibble only

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata[7:4] == DISABLE_KEY_ID[7:4]);`
- AI judgement (step 36): **plausible**, high confidence - Matching only the upper nibble makes other values arm disable_armed that the full compare at line 951 rejects.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.120` - Writing DISABLE_KEY restarts the shared arm-expiry timer

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : begin disable_armed <= (wdata == DISABLE_KEY_ID); arm_timer <= '0; end`
- AI judgement (step 36): **plausible**, high confidence - Resetting arm_timer on a DISABLE_KEY write changes the expiry time of an armed key, because the timer is shared with line 922.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.140` - The disable key can only be armed while the converter is enabled

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID) && spi_enable;`
- AI judgement (step 36): **plausible**, high confidence - Arming is gated on spi_enable, which is reachable as 0, so the disable cannot be armed while the converter is disabled.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.17` - A wrong key written to DISABLE_KEY no longer disarms an already armed disable

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : if (wdata == DISABLE_KEY_ID) disable_armed <= 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - A wrong key no longer clears an armed disable, so a later CONTROL disable is wrongly honoured.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.196` - The disable key cannot be armed while a CONTROL enable/disable change is already pending in the same transaction

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID) && !en_pending;`
- AI judgement (step 36): **plausible**, high confidence - Arming is blocked when en_pending is already set earlier in the transaction, which changes whether a later CONTROL disable is honoured.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.238` - A write to DISABLE_KEY also cancels a pending CONTROL enable/disable intent

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : begin / disable_armed <= (wdata == DISABLE_KEY_ID); / en_pending    <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A DISABLE_KEY write would clear en_pending, so a staged CONTROL change is lost before the commit at line 984.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.258` - The disable key is matched on its lower nibble only

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata[3:0] == DISABLE_KEY_ID[3:0]);`
- AI judgement (step 36): **plausible**, high confidence - Matching only the lower nibble makes other values arm the disable that the full compare at line 951 rejects.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.278` - A disable key written on the same clock the arm-expiry timer saturates loses to the expiry instead of winning

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID) && !(&arm_timer);`
- AI judgement (step 36): **plausible**, high confidence - At timer saturation the original key write wins over the expiry, because the later nonblocking assignment at line 951 overrides line 926. The mutant drops the arm in that case.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.290` - The disable key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both arm the host disable

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata[6:0] == DISABLE_KEY_ID[6:0]);`
- AI judgement (step 36): **plausible**, high confidence - Ignoring bit 7 lets the top-bit-flipped value arm the disable, which the original rejects.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.951.AIM.293` - The host-disable key cannot be armed while the threshold unlock is already armed in the same transaction

- before: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);`
- after: `ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID) && !unlock_armed;`
- AI judgement (step 36): **plausible**, high confidence - Arming is blocked when unlock_armed is set in the same transaction, which changes whether the disable is honoured later.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.111` - The threshold unlock key is matched on its upper nibble only

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : unlock_armed <= (wdata[7:4] == WRITE_ACCESS_KEY_ID[7:4]);`
- AI judgement (step 36): **plausible**, high confidence - Matching only the upper nibble lets other values unlock the threshold bank that the full compare at line 952 rejects.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.115` - Writing WRITE_KEY restarts the shared arm-expiry timer

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : begin unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID); arm_timer <= '0; end`
- AI judgement (step 36): **plausible**, high confidence - Resetting arm_timer on a WRITE_KEY write extends an armed window, which changes when the shared expiry fires.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.18` - A wrong value written to WRITE_KEY no longer relocks the threshold bank

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : if (wdata == WRITE_ACCESS_KEY_ID) unlock_armed <= 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - A wrong WRITE_KEY value no longer clears unlock_armed, so the bank stays unlocked when the original relocks it.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.288` - A WRITE_KEY write on the same clock the arm-expiry timer saturates is dropped instead of winning over the expiry

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : begin / if(!(&arm_timer)) unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID); / end`
- AI judgement (step 36): **plausible**, high confidence - A key write on the saturation clock is dropped in the mutant, but wins over the expiry in the original at line 952.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.291` - The threshold unlock key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both unlock the bank

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : unlock_armed <= (wdata[6:0] == WRITE_ACCESS_KEY_ID[6:0]);`
- AI judgement (step 36): **plausible**, high confidence - Ignoring bit 7 lets the flipped-key value unlock the bank, which the original rejects.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.294` - The threshold unlock key cannot be armed while the host-disable key is already armed in the same transaction

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID) && !disable_armed;`
- AI judgement (step 36): **plausible**, high confidence - Unlock arming is blocked when disable_armed is set, which changes the combined key sequences.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.302` - The threshold unlock key cannot be armed once a CONTROL enable/disable change is already pending in the same transaction

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID) && !en_pending;`
- AI judgement (step 36): **plausible**, high confidence - Unlock arming is blocked when en_pending is set, so a WRITE_KEY after a CONTROL write behaves differently.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.308` - A write to WRITE_KEY also cancels a pending SCRATCH write staged earlier in the transaction

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : begin / unlock_armed    <= (wdata == WRITE_ACCESS_KEY_ID); / scratch_pending <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A WRITE_KEY write would clear scratch_pending, so an earlier staged SCRATCH value is not committed at line 985.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.952.AIM.83` - Writing WRITE_KEY also drops an armed host disable

- before: `ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);`
- after: `ADDR_WRITE_KEY : begin / unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID); / disable_armed <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A WRITE_KEY write would clear disable_armed, so a later CONTROL disable is ignored.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.954.AIM.309` - Any CONTROL write cancels a pending SCRATCH write staged earlier in the same transaction

- before: `ADDR_CONTROL: begin`
- after: `ADDR_CONTROL: begin / scratch_pending <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - Any CONTROL write would clear scratch_pending, so an earlier SCRATCH write in the same transaction is not committed.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.956.AIM.202` - A CONTROL enable write is ignored as an enable request when a CONTROL change is already pending in the same transaction, so the first intent stands

- before: `if(wdata[0]) begin`
- after: `if(wdata[0] && !en_pending) begin`
- AI judgement (step 36): **plausible**, high confidence - A second CONTROL enable write is ignored when en_pending is already set. An earlier disable intent then stands and the final spi_enable differs.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.956.AIM.82` - A CONTROL write is treated as an enable request for any non-zero value, not only when bit 0 is set

- before: `if(wdata[0]) begin`
- after: `if(|wdata) begin`
- AI judgement (step 36): **plausible**, high confidence - A nonzero value with bit 0 clear, such as 0x02, is treated as an enable instead of falling to the disable branch at line 964.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.958.AIM.142` - An enable write only becomes pending when the converter is currently disabled

- before: `en_pending     <= 1'b1;`
- after: `en_pending     <= !spi_enable;`
- AI judgement (step 36): **plausible**, high confidence - en_pending is set only when spi_enable is 0, so an enable write while already enabled no longer stages a pending change. That also affects the disable_armed clear and wd_restored at line 1012.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.960.AIM.184` - A CONTROL enable write also drops the threshold unlock, not just the disable arming

- before: `disable_armed <= 0;`
- after: `disable_armed <= 0; / unlock_armed  <= 0;`
- AI judgement (step 36): **plausible**, high confidence - A CONTROL enable write would also clear unlock_armed, so a threshold unlock armed earlier is lost.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.960.SDL.1` - delete 'disable_armed <= 0;'

- before: `disable_armed <= 0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - An enable write no longer clears disable_armed, so a later CONTROL disable in the same transaction is honoured at line 964.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.960.SIB.1` - assigns to unlock_armed instead of disable_armed

- before: `disable_armed <= 0;`
- after: `unlock_armed <= 0;`
- AI judgement (step 36): **plausible**, high confidence - An enable write clears unlock_armed instead of disable_armed, which changes both keys' state.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.964.AIM.126` - An armed disable is honoured only when the CONTROL write value is exactly zero, not whenever bit 0 is clear

- before: `else if (disable_armed) begin`
- after: `else if (disable_armed && (wdata == 8'h00)) begin`
- AI judgement (step 36): **plausible**, high confidence - A disable is honoured only for wdata==0, so a value such as 0xFE with bit 0 clear is ignored.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.964.AIM.167` - An armed CONTROL disable is ignored when an enable is already pending in the same transaction, so the earlier enable wins

- before: `else if (disable_armed) begin`
- after: `else if (disable_armed && !en_pending) begin`
- AI judgement (step 36): **plausible**, high confidence - An armed disable after a pending enable is ignored in the mutant, so the earlier enable wins, while the original lets the later disable override it.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.964.AIM.190` - An armed CONTROL disable is honoured only while spi_enable is already high

- before: `else if (disable_armed) begin`
- after: `else if (disable_armed && spi_enable) begin`
- AI judgement (step 36): **plausible**, high confidence - A disable is honoured only when spi_enable is 1, so a disable while already disabled is not staged. That changes wd_restored at line 1012 and the clearing of disable_armed.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.964.AIM.260` - A CONTROL disable is honoured when either the disable key or the threshold unlock key is armed

- before: `else if (disable_armed) begin`
- after: `else if (disable_armed || unlock_armed) begin`
- AI judgement (step 36): **plausible**, high confidence - With only unlock_armed set, a CONTROL write with bit0=0 now sets en_pending (line 966), so the commit at line 984 disables spi_enable. The original ignores that write.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.964.AIM.289` - A CONTROL disable written on the very clock the arm-expiry timer saturates is not honoured, though the arming was still valid when the write was seen

- before: `else if (disable_armed) begin`
- after: `else if (disable_armed && !(&arm_timer)) begin`
- AI judgement (step 36): **plausible**, high confidence - When arm_timer is saturated, line 926 clears disable_armed on the same clock. The original still honours the CONTROL disable written then, because it reads the old disable_armed. The mutant ignores it, so en_pending and spi_enable differ.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.967.SDL.1` - delete 'en_pending_val <= 1'b0;'

- before: `en_pending_val <= 1'b0;   // disable: armed, so honoured at commit`
- after: `;   // disable: armed, so honoured at commit`
- AI judgement (step 36): **plausible**, high confidence - Deleting line 967 means a disable after an earlier enable in the same transaction leaves en_pending_val=1. The commit at line 984 then enables instead of disabling.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.968.AIM.141` - A CONTROL disable that consumes the disable arming also drops the threshold unlock

- before: `disable_armed <= 1'b0;`
- after: `disable_armed <= 1'b0; / unlock_armed  <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - Clearing unlock_armed on a CONTROL disable drops the threshold unlock, so a threshold write later in the same transaction is rejected by line 802 where the original accepts it.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.968.AIM.237` - A CONTROL write that honours the armed disable does not consume the arming at the write, so it stays armed until the transaction ends

- before: `disable_armed <= 1'b0;`
- after: `disable_armed <= disable_armed;`
- AI judgement (step 36): **plausible**, medium confidence - disable_armed stays set after the disable is accepted until the end-of-transaction clear at line 990. That is visible in CONTROL bit1 and affects the shared arm_timer and a later write in the same transaction, so I can't rule out a port-level difference.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.968.AIM.253` - Honouring an armed CONTROL disable also restarts the arm-expiry timer shared with the threshold unlock

- before: `disable_armed <= 1'b0;`
- after: `disable_armed <= 1'b0; / arm_timer     <= '0;`
- AI judgement (step 36): **plausible**, medium confidence - Resetting arm_timer on a disable changes when the shared timer expires and clears unlock_armed (lines 924-927). That changes threshold acceptance after a long transaction.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.968.CST.1` - 1'b0 -> 1'b1

- before: `disable_armed <= 1'b0;`
- after: `disable_armed <= 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - disable_armed is set to 1 instead of cleared. CONTROL bit1 reads high, and a later disable write in the same transaction is still honoured.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.968.SDL.1` - delete 'disable_armed <= 1'b0;'

- before: `disable_armed <= 1'b0;`
- after: `;`
- AI judgement (step 36): **plausible**, medium confidence - disable_armed is no longer consumed at the CONTROL write, so it stays visible in CONTROL bit1 and keeps the shared arm_timer running until line 990. The effect is subtle but observable.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.968.SIB.1` - assigns to unlock_armed instead of disable_armed

- before: `disable_armed <= 1'b0;`
- after: `unlock_armed <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - This clears unlock_armed instead of disable_armed. The threshold unlock is lost, which changes threshold rejection, and disable_armed stays set.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.971.AIM.164` - A CONTROL write with bit 0 clear and no disable armed cancels a pending enable instead of being silently ignored

- before: `// A disable attempt with no arm is silently ignored here;`
- after: `else begin / en_pending <= 1'b0; / end / // A disable attempt with no arm is silently ignored here;`
- AI judgement (step 36): **plausible**, high confidence - An ignored disable write now clears en_pending. An earlier pending enable in the same transaction is dropped and spi_enable at commit differs.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.971.AIM.287` - A CONTROL write that is ignored (bit 0 clear, no disable armed) also drops the threshold unlock

- before: `// A disable attempt with no arm is silently ignored here;`
- after: `else begin / unlock_armed <= 1'b0; / end / // A disable attempt with no arm is silently ignored here;`
- AI judgement (step 36): **plausible**, high confidence - An ignored CONTROL write now clears unlock_armed, so a following threshold write in the same transaction is rejected where the original accepts it.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.985.AIM.160` - A validated CONTROL change also commits scratch_temp into SCRATCH even when no SCRATCH write is pending

- before: `if (scratch_pending) scratch_r  <= scratch_temp;`
- after: `if (scratch_pending || en_pending) scratch_r  <= scratch_temp;`
- AI judgement (step 36): **plausible**, medium confidence - A CONTROL commit now also copies scratch_temp into scratch_r. scratch_temp can hold a value from an aborted SCRATCH write, so SCRATCH readback can change.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.985.AIM.178` - A validated SCRATCH write is not committed when a CONTROL enable/disable change is pending in the same transaction

- before: `if (scratch_pending) scratch_r  <= scratch_temp;`
- after: `if (scratch_pending && !en_pending) scratch_r  <= scratch_temp;`
- AI judgement (step 36): **plausible**, high confidence - A SCRATCH write combined with a CONTROL write in one transaction is no longer committed, so the SCRATCH readback at line 533 differs.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.985.AIM.201` - A validated SCRATCH write is dropped when threshold writes in the same transaction are rejected, as if the rejection covered SCRATCH

- before: `if (scratch_pending) scratch_r  <= scratch_temp;`
- after: `if (scratch_pending && !(|temp_dirty && threshold_reject)) scratch_r  <= scratch_temp;`
- AI judgement (step 36): **plausible**, high confidence - A SCRATCH write in a transaction whose threshold writes are rejected is dropped by the mutant. The original commits it.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.990.AIM.303` - A DISABLE_KEY write on the same clock as the end-of-transaction clear wins over the clear, so the disable arming survives the transaction that should consume it

- before: `disable_armed  <= 1'b0;`
- after: `if (!(wr_en && addr == ADDR_DISABLE_KEY)) begin / disable_armed <= 1'b0; / end`
- AI judgement (step 36): **plausible**, medium confidence - If a DISABLE_KEY write lands on the clock of integrity_OK or txn_abort, the arm survives past the transaction. A later CONTROL disable then succeeds without a new key.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.990.AIM.71` - The disable arming is consumed only by a validated transaction; an aborted transaction leaves the disable key armed

- before: `disable_armed  <= 1'b0;`
- after: `if (integrity_OK) disable_armed <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - After txn_abort the disable arm is not cleared, so a later CONTROL disable is honoured where the original ignores it.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.990.SDL.1` - delete 'disable_armed <= 1'b0;'

- before: `disable_armed  <= 1'b0;`
- after: `;`
- AI judgement (step 36): **plausible**, high confidence - The disable arm is no longer cleared at the end of a transaction. It stays armed until the arm_timer expiry at line 926, so a later CONTROL disable succeeds without a new key.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.990.SIB.1` - assigns to unlock_armed instead of disable_armed

- before: `disable_armed  <= 1'b0;`
- after: `unlock_armed  <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - Line 990 clears unlock_armed (already cleared at line 991) instead of disable_armed, so the disable arm persists past the transaction.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.991.AIM.139` - The threshold unlock key is consumed only by a transaction that staged a threshold, so a key-only transaction leaves it armed

- before: `unlock_armed   <= 1'b0;`
- after: `if (txn_abort || (|temp_dirty)) unlock_armed <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - On integrity_OK with no threshold staged, unlock_armed is no longer cleared. A later transaction can then write thresholds without a key.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.991.AIM.292` - A WRITE_KEY write landing on the same clock as the end-of-transaction clear wins over the clear, so the unlock survives the transaction that should consume it

- before: `unlock_armed   <= 1'b0;`
- after: `if (!(wr_en && addr == ADDR_WRITE_KEY)) begin / unlock_armed   <= 1'b0; / end`
- AI judgement (step 36): **plausible**, medium confidence - A WRITE_KEY write on the clock of the end-of-transaction clear keeps unlock_armed set. If those can coincide, the unlock carries into the next transaction and thresholds are accepted.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.992.AIM.324` - A CONTROL write landing on the same clock as the end-of-transaction clear no longer loses to the clear, so a stale pending enable/disable intent survives

- before: `en_pending     <= 1'b0; / en_pending_val <= 1'b0;`
- after: `if (!(wr_en && (addr == ADDR_CONTROL))) begin / en_pending     <= 1'b0; / en_pending_val <= 1'b0; / end`
- AI judgement (step 36): **plausible**, medium confidence - A CONTROL write on the end-of-transaction clock keeps en_pending. If this can happen, the stale intent commits in a later transaction and changes spi_enable.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.994.AIM.323` - A SCRATCH write landing on the same clock as the end-of-transaction clear keeps scratch_pending set instead of losing to the clear

- before: `scratch_pending <= 1'b0;`
- after: `if (!(wr_en && (addr == ADDR_SCRATCH))) scratch_pending <= 1'b0;`
- AI judgement (step 36): **plausible**, medium confidence - A SCRATCH write on the end-of-transaction clock keeps scratch_pending set. If these can coincide, a later integrity_OK commits a stale scratch_temp.
- designer's decision (step 50): **gap** - key arming and CONTROL/SCRATCH sequencing within one transaction untested: wrong keys close to the right value, a key combined with other writes, expiry on the same clock as a key or CONTROL write, aborted transactions, and several CONTROL or SCRATCH writes in one transaction

### `reg_file.1003.AIM.136` - Watchdog release of the veto is deferred while a CONTROL change is pending

- before: `if (wd_expired) begin`
- after: `if (wd_expired && !en_pending) begin`
- AI judgement (step 36): **plausible**, high confidence - The watchdog release at lines 1005-1006 is skipped while en_pending is set. spi_enable and wd_restored then differ on that clock.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1003.AIM.307` - The watchdog release of the veto is skipped on the clock a bad-CRC write aborts

- before: `if (wd_expired) begin`
- after: `if (wd_expired && !txn_abort) begin`
- AI judgement (step 36): **plausible**, high confidence - The watchdog release is skipped on a txn_abort clock. wd_expired depends only on elapsed time and !spi_enable, so it can coincide, and spi_enable and wd_restored then differ.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1003.AIM.33` - A committing CONTROL write takes priority over the watchdog release on the same clock

- before: `if (wd_expired) begin`
- after: `if (wd_expired && !(integrity_OK && en_pending)) begin`
- AI judgement (step 36): **plausible**, high confidence - A committing CONTROL write now suppresses the watchdog release on the same clock. wd_expired can be true on the integrity_OK clock because wd_mark is only updated afterwards, so spi_enable differs.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1006.AIM.137` - A watchdog release also discards a pending CONTROL enable/disable intent

- before: `wd_restored <= 1'b1;`
- after: `wd_restored <= 1'b1; / en_pending  <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - The release cancels a pending CONTROL change. The later nonblocking assignment overrides line 992, and the commit at line 984 is lost on the next clock, so spi_enable differs.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1006.AIM.158` - A watchdog release of the veto also drops an armed host disable

- before: `wd_restored <= 1'b1;`
- after: `wd_restored <= 1'b1; / disable_armed <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - A watchdog release clears disable_armed, which is visible in CONTROL bit1 and affects whether a later disable is honoured.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1006.AIM.159` - A watchdog release of the veto also drops an armed threshold unlock

- before: `wd_restored <= 1'b1;`
- after: `wd_restored <= 1'b1; / unlock_armed <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - A watchdog release clears unlock_armed, so a following threshold write is rejected.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1006.AIM.241` - A watchdog release of the veto also discards a pending SCRATCH write

- before: `wd_restored <= 1'b1;`
- after: `wd_restored <= 1'b1; / scratch_pending <= 1'b0;`
- AI judgement (step 36): **plausible**, high confidence - A watchdog release drops scratch_pending, so a SCRATCH write staged before the release is not committed.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1006.AIM.247` - A watchdog release of the veto also restarts the shared arm-expiry timer

- before: `wd_restored <= 1'b1;`
- after: `wd_restored <= 1'b1; / arm_timer   <= '0;`
- AI judgement (step 36): **plausible**, medium confidence - A watchdog release resets arm_timer, which changes when armed keys expire at lines 924-927. Whether that is observable depends on the timing.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1006.AIM.263` - The watchdog release records wd_restored only when no CONTROL change is pending, and clears it otherwise

- before: `wd_restored <= 1'b1;`
- after: `wd_restored <= !en_pending;`
- AI judgement (step 36): **plausible**, high confidence - wd_restored is set to !en_pending, so with a pending change it is cleared instead of set. That shows in CONTROL bit4.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1006.AIM.355` - A watchdog release is not recorded in wd_restored when a host enable is already pending, as if the host had re-enabled it

- before: `wd_restored <= 1'b1;`
- after: `wd_restored <= !(en_pending && en_pending_val);`
- AI judgement (step 36): **plausible**, high confidence - wd_restored is not set when an enable is pending, which shows in CONTROL bit4.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1012.AIM.123` - On the clock the watchdog releases the veto, a committing host disable no longer clears wd_restored

- before: `if (integrity_OK && en_pending && !en_pending_val) wd_restored <= 1'b0;`
- after: `if (integrity_OK && en_pending && !en_pending_val && !wd_expired) wd_restored <= 1'b0;`
- AI judgement (step 36): **plausible**, medium confidence - wd_expired can be true on the clock a host disable commits, because wd_mark updates only after that clock. The mutant then leaves wd_restored set, where the original clears it.
- designer's decision (step 40): **gap** - the bus-silence watchdog is tested only by a plain expiry with forced time: expiry on the clock of a valid write, an abort or a host disable, with a change pending or a key armed, and proof-of-life from rejected or aborted writes are untested

### `reg_file.1013.AIM.182` - A physical enable-switch rise also drops an armed host disable

- before: `if(en_switch_rise) spi_enable <= 1'b1;`
- after: `if(en_switch_rise) begin / spi_enable    <= 1'b1; / disable_armed <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A switch rise also clears disable_armed, which is visible in CONTROL bit1 and affects a later disable.
- designer's decision (step 51): **gap** - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock

### `reg_file.1013.AIM.183` - A physical enable-switch rise also drops an armed threshold unlock

- before: `if(en_switch_rise) spi_enable <= 1'b1;`
- after: `if(en_switch_rise) begin / spi_enable   <= 1'b1; / unlock_armed <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A switch rise also clears unlock_armed, so a following threshold write is rejected.
- designer's decision (step 51): **gap** - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock

### `reg_file.1013.AIM.20` - Physical enable-switch rise is ignored while a CONTROL write is pending

- before: `if(en_switch_rise) spi_enable <= 1'b1;`
- after: `if(en_switch_rise && !en_pending) spi_enable <= 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - The switch rise is ignored while en_pending is set. spi_enable can stay low where the original forces it high at line 1013.
- designer's decision (step 51): **gap** - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock

### `reg_file.1013.AIM.32` - A host disable committing on the same clock beats the physical enable-switch rise

- before: `if(en_switch_rise) spi_enable <= 1'b1;`
- after: `if(en_switch_rise && !(integrity_OK && en_pending && !en_pending_val)) spi_enable <= 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - On a clock where a disable commits at line 984 and the switch rises, the original ends with spi_enable=1 and the mutant with 0.
- designer's decision (step 51): **gap** - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock

### `reg_file.1013.AIM.327` - A physical enable-switch rise is ignored while a host disable is armed

- before: `if(en_switch_rise) spi_enable <= 1'b1;`
- after: `if(en_switch_rise && !disable_armed) spi_enable <= 1'b1;`
- AI judgement (step 36): **plausible**, high confidence - The switch rise is ignored while disable_armed is set, so spi_enable differs.
- designer's decision (step 51): **gap** - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock

### `reg_file.1013.AIM.342` - A physical enable-switch rise also discards a pending SCRATCH write, which it should not touch

- before: `if(en_switch_rise) spi_enable <= 1'b1;`
- after: `if(en_switch_rise) begin / spi_enable      <= 1'b1; / scratch_pending <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A switch rise also drops scratch_pending, so a pending SCRATCH write fails to commit.
- designer's decision (step 51): **gap** - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock

### `reg_file.1013.AIM.73` - A physical enable-switch rise also cancels a pending host CONTROL change instead of leaving it to commit

- before: `if(en_switch_rise) spi_enable <= 1'b1;`
- after: `if(en_switch_rise) begin / spi_enable <= 1'b1; / en_pending <= 1'b0; / end`
- AI judgement (step 36): **plausible**, high confidence - A switch rise cancels en_pending, so a pending disable or enable is not committed, and CONTROL bit2 and spi_enable differ.
- designer's decision (step 51): **gap** - the switch press restoring spi_enable is not combined with a pending CONTROL change, an armed key, a pending SCRATCH write or a host disable committing on the same clock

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

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (368)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | wrong_event | timestamp_snap is refreshed at the end of every read byte instead of once at the start of the read transaction | killed | a_snapshot_takes_live_time, a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +2 |
| 2 | 1 | wrong_event | Watchdog proof-of-life is taken from any write strobe instead of a CRC-validated write (integrity_OK) | killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| 3 | 1 | boundary | bus_err_count saturation tested on the low byte only, so it freezes at 0x00FF | survived |  |
| 4 | 1 | field | STATUS bits 3 and 2 carry pgood and latch_state in swapped positions | killed | telemetry_through_model, random_walk |
| 5 | 1 | field | CONTROL readback bits 3 and 2 swapped: wd_restored and en_pending | killed | watchdog_through_model, random_walk |
| 6 | 1 | field | hiccup_base assembled big-endian from the three temp bytes instead of little-endian | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 7 | 1 | field | clean_run_target middle and low bytes swapped when reassembled | killed | bank_writeback_while_running, random_walk |
| 8 | 1 | other | WRITE_ACCESS_KEY is checked against the disable key magic byte | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 9 | 1 | boundary | cycles_per_step upper clamp uses the default instead of the maximum | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 10 | 1 | wrong_event | Fault record clear also fires on a write strobe at 0x20, not only on a read byte leaving 0x20 | killed | a_fault_clear_exact, fault_record_clear_pulse, random_walk |
| 11 | 1 | missing_case | TIME_0 read has no first-byte bypass of the snapshot | survived |  |
| 12 | 1 | missing_case | TIME_1 read has no first-byte bypass of the snapshot | survived |  |
| 13 | 1 | field | FAULT_FLAGS bits 1 and 0 carry uvlo_state and otp_state in swapped positions | killed | telemetry_through_model, random_walk |
| 14 | 1 | field | STATUS bits 5 and 4 carry en_switch and spi_enable in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 15 | 1 | field | Fault record timestamp low and middle bytes returned from each other's addresses | killed | telemetry_through_model, random_walk |
| 16 | 1 | field | Bus error counter low and high bytes swapped at their addresses | killed | bad_crc_write_rejected, scratch_through_model +6 |
| 17 | 1 | wrong_event | A wrong key written to DISABLE_KEY no longer disarms an already armed disable | survived |  |
| 18 | 1 | wrong_event | A wrong value written to WRITE_KEY no longer relocks the threshold bank | survived |  |
| 19 | 1 | reset_init | unlock_armed is cleared only on txn_abort, so it survives a successful commit | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 20 | 1 | priority | Physical enable-switch rise is ignored while a CONTROL write is pending | survived |  |
| 21 | 1 | missing_case | trip_ss is committed through the run-window clamp (WINDOW_RUN) instead of the soft-start clamp (WINDOW_SS) | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 22 | 1 | reset_init | A pending CONTROL enable/disable intent is cleared only on integrity_OK, so it survives a txn_abort | killed | a_no_state_survives_transaction, control_writes_through_model, random_walk |
| 23 | 1 | reset_init | scratch_pending is cleared only on integrity_OK, not on txn_abort | killed | a_no_state_survives_transaction, bad_crc_write_rejected, scratch_through_model +4 |
| 24 | 1 | field | WRITE_KEY and DISABLE_KEY readbacks return each other's armed flag | survived |  |
| 25 | 1 | sequencing | TIME_2 read has no first-byte bypass of the snapshot | survived |  |
| 26 | 1 | missing_case | Commit and write_rejected update ignore the CLEAN_RUN dirty bits | killed | a_write_rejected_matches_decision, random_walk |
| 27 | 1 | priority | A CONTROL write clearing bit 0 without an armed disable is treated as an enable request | killed | random_walk |
| 28 | 2 | field | MAX_ON readback returns the staged temp register instead of the committed, clamped max_on_limit | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 29 | 2 | missing_case | off_change compares only the low two bytes of hiccup_base, ignoring the top byte | survived |  |
| 30 | 2 | missing_case | S_OFF-only registers are also treated as changeable in S_HICCUP | killed | a_off_only_registers, a_write_rejected_matches_decision, random_walk +1 |
| 31 | 2 | missing_case | The write-access key is only enforced outside S_OFF | killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| 32 | 2 | priority | A host disable committing on the same clock beats the physical enable-switch rise | survived |  |
| 33 | 2 | priority | A committing CONTROL write takes priority over the watchdog release on the same clock | survived |  |
| 34 | 2 | wrong_event | wd_restored is also cleared by the physical enable-switch rise | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 35 | 2 | wrong_event | A SCRATCH write is committed on txn_abort as well as on integrity_OK | killed | a_live_regs_move_only_on_commit, bad_crc_write_rejected, scratch_through_model +3 |
| 36 | 2 | field | trip_run is committed through the soft-start clamp (WINDOW_SS) instead of the run-window clamp | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| 37 | 2 | boundary | hiccup_base completeness check ignores the top byte (HICCUP_2), so only two of the three bytes need to be written | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| 38 | 2 | field | CONTROL bit 0 reports the pending enable intent instead of the live spi_enable when a change is pending | survived |  |
| 39 | 2 | sequencing | A SCRATCH write also lands directly in scratch_r, bypassing the integrity_OK staging | killed | a_live_regs_move_only_on_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| 40 | 2 | sequencing | A CONTROL enable write takes effect immediately on spi_enable instead of waiting for integrity_OK | killed | a_enable_moves_known_ways, control_writes_through_model, random_walk |
| 41 | 2 | missing_case | The partial multi-byte hiccup_base rule is only enforced outside S_OFF | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| 42 | 2 | priority | A rejected transaction still commits TRIP_RUN when the key is armed, breaking all-or-nothing | killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| 43 | 2 | field | DUTY_COUNT and PREV_PERIOD telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 44 | 2 | field | CYC_PER_STEP readback returns the staged temp register instead of the committed, clamped cycles_per_step | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 45 | 2 | missing_case | The 'a threshold was written' test ignores the TRIP_RUN dirty bit, so a TRIP_RUN-only transaction is neither committed nor flagged | killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| 46 | 2 | missing_case | CLEAN_RUN completeness check ignores byte 0, so only the upper two bytes need to be written | survived |  |
| 47 | 2 | boundary | An over-range hiccup base saturates to the minimum cool-down instead of the maximum | killed | threshold_writes_through_model, random_walk |
| 48 | 2 | boundary | A MAX_STRIKES write of zero saturates to the default strike limit instead of 1 | survived |  |
| 49 | 2 | reset_init | cycles_per_step resets to the maximum ramp step length instead of the default | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 50 | 2 | wrong_event | The arm-expiry timer also runs while a CONTROL change is pending, though nothing is armed | survived |  |
| 51 | 3 | wrong_event | bus_err_count counts validated writes (integrity_OK) instead of failed transactions (txn_abort) | killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, write_scratch_read_back, bad_crc_write_rejected +6 |
| 52 | 3 | field | HICCUP_0 and HICCUP_1 readbacks return each other's byte of hiccup_base | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 53 | 3 | field | CLEAN_RUN_1 and CLEAN_RUN_2 readbacks return each other's byte of clean_run_target | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 54 | 3 | boundary | An under-range hiccup base saturates to the default cool-down instead of the minimum | survived |  |
| 55 | 3 | boundary | An under-range clean-run target saturates to the default instead of the minimum | survived |  |
| 56 | 3 | boundary | A too-small MAX_ON write saturates to the maximum duty ceiling instead of the minimum | killed | threshold_writes_through_model, random_walk |
| 57 | 3 | field | off_change compares only the low two bytes of clean_run_target | survived |  |
| 58 | 3 | wrong_event | Watchdog proof-of-life also accepted from an aborted (bad-CRC) write | survived |  |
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
| 71 | 3 | reset_init | The disable arming is consumed only by a validated transaction; an aborted transaction leaves the disable key armed | survived |  |
| 72 | 3 | field | MAX_STRIKES readback returns the live strike counter instead of the committed, clamped strike limit | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 73 | 3 | priority | A physical enable-switch rise also cancels a pending host CONTROL change instead of leaving it to commit | survived |  |
| 74 | 4 | boundary | An over-range TRIP_SS saturates to the run-window depth (WINDOW_RUN) instead of the soft-start depth (WINDOW_SS) | killed | threshold_writes_through_model, random_walk |
| 75 | 4 | boundary | The TRIP_RUN clamp uses the deeper soft-start window as its limit instead of the run window | killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| 76 | 4 | missing_case | The hiccup_base completeness check ignores byte 0 (HICCUP_0), so only the upper two bytes need to be written | survived |  |
| 77 | 4 | missing_case | The clean_run_target completeness check ignores the top byte (CLEAN_RUN_2), so only two of three bytes need to be written | killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, random_walk +1 |
| 78 | 4 | boundary | A zero CYC_PER_STEP write saturates to the default ramp step length instead of the minimum of 1 | survived |  |
| 79 | 4 | boundary | An over-range clean-run target saturates to the default length instead of the counter maximum | killed | threshold_writes_through_model |
| 80 | 4 | boundary | A zero TRIP_SS write saturates to the default soft-start threshold instead of 1 | killed | random_walk |
| 81 | 4 | wrong_event | The fault record is cleared when its first byte (cause) leaves, not when the top timestamp byte leaves | killed | a_fault_clear_exact, scratch_through_model, threshold_writes_through_model +6 |
| 82 | 4 | field | A CONTROL write is treated as an enable request for any non-zero value, not only when bit 0 is set | survived |  |
| 83 | 4 | other | Writing WRITE_KEY also drops an armed host disable | survived |  |
| 84 | 4 | missing_case | A rejection caused by a missing unlock key is not reported in write_rejected | killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| 85 | 4 | wrong_event | The timestamp snapshot is taken only when a read transaction starts at TIME_0, not at the start of any read | killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| 86 | 4 | boundary | An over-range MAX_STRIKES write saturates to a single strike instead of the default limit | killed | threshold_writes_through_model, random_walk |
| 87 | 4 | boundary | An over-range TRIP_RUN write saturates to the default run threshold instead of the window depth | killed | threshold_writes_through_model, random_walk |
| 88 | 4 | missing_case | The 'a threshold was written' test ignores the MAX_ON dirty bit, so a MAX_ON-only transaction is neither committed nor flagged | survived |  |
| 89 | 5 | boundary | off_change compares the clamped CYC_PER_STEP value with the live register instead of the raw staged value | killed | a_write_rejected_matches_decision, bank_writeback_while_running |
| 90 | 5 | boundary | off_change compares the clamped hiccup_base with the live value instead of the raw staged bytes | survived |  |
| 91 | 5 | boundary | off_change compares the clamped clean_run_target with the live value instead of the raw staged bytes | survived |  |
| 92 | 5 | wrong_event | write_rejected is cleared by any validated transaction, including one that wrote no threshold | killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, control_writes_through_model +1 |
| 93 | 5 | field | CONTROL bit 2 reports the pending enable value instead of the en_pending flag | survived |  |
| 94 | 5 | boundary | A zero TRIP_RUN write saturates to the default run threshold instead of 1 | killed | random_walk |
| 95 | 5 | boundary | An over-range MAX_ON write saturates to the minimum on-time instead of the safe maximum | killed | random_walk |
| 96 | 5 | boundary | Watchdog expiry compares the absolute time against mark plus timeout instead of using wrap-safe elapsed subtraction | killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model |
| 97 | 5 | reset_init | max_strikes resets to a single strike instead of the default strike limit | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 98 | 5 | field | Fault record timestamp low and high bytes returned from each other's addresses | killed | telemetry_through_model, random_walk |
| 99 | 5 | field | FAULT_FLAGS bits 2 and 0 carry uvlo_state and cp_state in swapped positions | killed | random_walk |
| 100 | 5 | field | CONTROL readback bits 2 and 1 carry disable_armed and en_pending in swapped positions | survived |  |
| 101 | 5 | field | MAX_STRIKES and MAX_ON readbacks return each other's committed value | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 102 | 5 | wrong_event | Threshold commit/reject also runs on an aborted (bad-CRC) transaction | killed | a_live_regs_move_only_on_commit, a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, random_walk |
| 103 | 5 | wrong_event | wd_restored is cleared by any validated write, not only by a host-commanded disable | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 104 | 5 | missing_case | The write-access key is not required when MAX_STRIKES is the only threshold written in the transaction | survived |  |
| 105 | 5 | wrong_event | The cycles_per_step change test also runs whenever a hiccup_base byte is written, comparing a stale cyc_step temp | killed | a_write_rejected_matches_decision, random_walk |
| 106 | 6 | wrong_event | write_rejected is also cleared by an aborted (bad-CRC) transaction, not only by an accepted threshold commit | killed | a_write_rejected_only_at_threshold_commit, random_walk |
| 107 | 6 | missing_case | Writing DISABLE_KEY also drops an armed threshold unlock | survived |  |
| 108 | 6 | reset_init | trip_ss resets to the run-window default threshold instead of the soft-start default | killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| 109 | 6 | missing_case | S_OFF-only registers (hiccup_base, cycles_per_step, clean_run_target) are also changeable during soft start | killed | a_off_only_registers, a_write_rejected_matches_decision, random_walk +1 |
| 110 | 6 | boundary | The disable key is matched on its upper nibble only | survived |  |
| 111 | 6 | boundary | The threshold unlock key is matched on its upper nibble only | survived |  |
| 112 | 6 | missing_case | hiccup_any does not see a write to HICCUP_2 on its own | survived |  |
| 113 | 6 | missing_case | clean_any does not see a write to CLEAN_RUN_2 on its own | survived |  |
| 114 | 6 | wrong_event | A pending CONTROL enable/disable is applied on txn_abort as well as on integrity_OK | killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model |
| 115 | 6 | sequencing | Writing WRITE_KEY restarts the shared arm-expiry timer | survived |  |
| 116 | 6 | wrong_event | Watchdog proof-of-life is also taken from the start of a read transaction, not only from a CRC-validated write | killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| 117 | 6 | missing_case | The 'a threshold was written' test ignores the HICCUP dirty bits, so a hiccup_base-only transaction is neither committed nor flagged | survived |  |
| 118 | 6 | missing_case | The 'a threshold was written' test ignores the CYC_PER_STEP dirty bit, so a CYC_PER_STEP-only transaction is neither committed nor flagged | survived |  |
| 119 | 6 | missing_case | The 'a threshold was written' test ignores the MAX_STRIKES dirty bit, so a MAX_STRIKES-only transaction is neither committed nor flagged | survived |  |
| 120 | 7 | sequencing | Writing DISABLE_KEY restarts the shared arm-expiry timer | survived |  |
| 121 | 7 | reset_init | The arm-expiry timer is held, not cleared, when nothing is armed | killed | random_walk |
| 122 | 7 | boundary | MAX_ON lower clamp only catches a zero write, so values between 1 and MIN_ON_COUNTS-1 pass through unclamped | killed | a_thresholds_in_safe_range, random_walk |
| 123 | 7 | priority | On the clock the watchdog releases the veto, a committing host disable no longer clears wd_restored | survived |  |
| 124 | 7 | sequencing | Watchdog proof-of-life is withheld from a CRC-valid write while the previous threshold rejection is still flagged in write_rejected | survived |  |
| 125 | 7 | missing_case | Threshold writes are staged only while the unlock key is armed, though the header says they are accepted regardless and checked at commit | killed | threshold_writes_through_model, control_writes_through_model +1 |
| 126 | 7 | field | An armed disable is honoured only when the CONTROL write value is exactly zero, not whenever bit 0 is clear | survived |  |
| 127 | 7 | field | STATUS bits 6 and 5 carry spi_enable and disable_armed in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 128 | 7 | field | STATUS bits 4 and 3 carry latch_state and en_switch in swapped positions | killed | telemetry_through_model, random_walk |
| 129 | 7 | field | Millisecond timestamp low and middle bytes returned from each other's addresses | killed | watchdog_through_model, telemetry_through_model +1 |
| 130 | 7 | field | HICCUP_0 and HICCUP_2 readbacks return each other's byte of hiccup_base | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 131 | 7 | field | CLEAN_RUN_0 and CLEAN_RUN_2 readbacks return each other's byte of clean_run_target | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 132 | 7 | field | TRIP_SS and MAX_STRIKES readbacks return each other's committed value | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 133 | 7 | field | CONTROL bits 3 and 1 carry disable_armed and wd_restored in swapped positions | killed | watchdog_through_model, random_walk |
| 134 | 7 | missing_case | Arm-expiry timeout disarms only the host disable, leaving the threshold unlock armed | killed | a_arm_timer_lapses_keys, arm_key_lapses |
| 135 | 7 | missing_case | Arm-expiry timeout drops only the threshold unlock, leaving the host disable armed | survived |  |
| 136 | 7 | sequencing | Watchdog release of the veto is deferred while a CONTROL change is pending | survived |  |
| 137 | 7 | other | A watchdog release also discards a pending CONTROL enable/disable intent | survived |  |
| 138 | 8 | missing_case | S_OFF-only registers (hiccup_base, cycles_per_step, clean_run_target) are also changeable in S_RUN | killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| 139 | 8 | reset_init | The threshold unlock key is consumed only by a transaction that staged a threshold, so a key-only transaction leaves it armed | survived |  |
| 140 | 8 | missing_case | The disable key can only be armed while the converter is enabled | survived |  |
| 141 | 8 | other | A CONTROL disable that consumes the disable arming also drops the threshold unlock | survived |  |
| 142 | 8 | missing_case | An enable write only becomes pending when the converter is currently disabled | survived |  |
| 143 | 8 | field | STATUS reports the two sup_state bits in reversed order | killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| 144 | 8 | missing_case | The threshold unlock key is not required when the transaction only writes back the present values of S_OFF-only registers | survived |  |
| 145 | 8 | missing_case | The 'a threshold was written' test ignores the TRIP_SS dirty bit, so a TRIP_SS-only transaction is neither committed nor flagged | survived |  |
| 146 | 8 | boundary | A zero TRIP_RUN write saturates to the window depth instead of 1 | killed | random_walk |
| 147 | 8 | boundary | A zero TRIP_SS write saturates to the soft-start window depth instead of 1 | killed | random_walk |
| 148 | 8 | boundary | An over-range CYC_PER_STEP write saturates to 1 (fastest ramp) instead of the maximum step length | killed | threshold_writes_through_model, random_walk |
| 149 | 8 | boundary | The clean-run lower clamp only catches a zero write, so values between 1 and the minimum pass through | survived |  |
| 150 | 8 | missing_case | The partial multi-byte clean_run_target rule is only enforced outside S_OFF | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| 151 | 9 | priority | With a disable armed, a CONTROL write that has bit 0 set is treated as the armed disable instead of as an enable request | killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| 152 | 9 | reset_init | trip_run resets to the soft-start default threshold instead of the run default | killed | a_reset_values, a_thresholds_in_safe_range, idle_bus_after_reset, read_identity_register +6 |
| 153 | 9 | boundary | An over-range hiccup base saturates to the default cool-down instead of the maximum | killed | threshold_writes_through_model, random_walk |
| 154 | 9 | boundary | The hiccup lower clamp only catches a zero write, so values between 1 and the minimum pass through unclamped | killed | a_thresholds_in_safe_range, random_walk |
| 155 | 9 | wrong_event | A physical enable-switch rise is recorded in wd_restored as if the watchdog had released the veto | killed | a_wd_restored_rises_only_on_expiry, control_writes_through_model, random_walk |
| 156 | 10 | missing_case | The write-access key is required only for the S_OFF-only registers, so the four live thresholds (TRIP_RUN, TRIP_SS, MAX_STRIKES, MAX_ON) commit without it | killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| 157 | 10 | wrong_event | An armed host-disable key is accepted as the threshold write-access key | survived |  |
| 158 | 10 | reset_init | A watchdog release of the veto also drops an armed host disable | survived |  |
| 159 | 10 | reset_init | A watchdog release of the veto also drops an armed threshold unlock | survived |  |
| 160 | 10 | wrong_event | A validated CONTROL change also commits scratch_temp into SCRATCH even when no SCRATCH write is pending | survived |  |
| 161 | 10 | sequencing | The watchdog expiry is suppressed on the clock a CRC-valid write completes | survived |  |
| 162 | 10 | wrong_event | The threshold unlock key survives a transaction whose threshold writes were rejected, and is consumed only by accepted or non-threshold transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 163 | 11 | wrong_event | bus_err_count also counts a CRC-valid transaction whose threshold writes were rejected, not only aborted transactions | killed | a_bus_err_moves_only_on_abort, threshold_writes_through_model, bank_writeback_while_running +2 |
| 164 | 11 | missing_case | A CONTROL write with bit 0 clear and no disable armed cancels a pending enable instead of being silently ignored | survived |  |
| 165 | 11 | wrong_event | The arm-expiry timer restarts on any write strobe, so bus activity keeps an armed key alive | survived |  |
| 166 | 11 | field | STATUS bit 2 carries sup_state[1] and bit 1 carries pgood, swapped | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 167 | 11 | priority | An armed CONTROL disable is ignored when an enable is already pending in the same transaction, so the earlier enable wins | survived |  |
| 168 | 11 | sequencing | An armed CONTROL disable drops spi_enable at the write itself instead of waiting for integrity_OK | killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| 169 | 11 | wrong_event | wd_restored is cleared when the armed disable is written to CONTROL, not when the disable commits on integrity_OK | killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| 170 | 12 | missing_case | Watchdog proof-of-life is withheld from a CRC-valid transaction whose threshold writes are being rejected (threshold_reject) | survived |  |
| 171 | 12 | missing_case | The validated commit applies only a pending enable; a pending armed disable is never committed to spi_enable | killed | control_writes_through_model, watchdog_through_model +1 |
| 172 | 12 | missing_case | The partial hiccup_base rule fires only when byte 0 was written, so a transaction writing only HICCUP_1 or HICCUP_2 is not seen as partial | survived |  |
| 173 | 12 | missing_case | The partial clean_run_target rule fires only when byte 0 was written, so a transaction writing only CLEAN_RUN_1 or CLEAN_RUN_2 is not seen as partial | survived |  |
| 174 | 12 | field | TRIP_RUN and TRIP_SS writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 175 | 12 | field | MAX_STRIKES and MAX_ON writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 176 | 12 | field | HICCUP_0 and HICCUP_1 writes are staged into each other's byte of the hiccup temp, so the committed hiccup_base has its low two bytes swapped | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 177 | 12 | field | CLEAN_RUN_1 and CLEAN_RUN_2 writes are staged into each other's byte of the clean-run temp, so the committed clean_run_target has its upper two bytes swapped | killed | bank_writeback_while_running, random_walk |
| 178 | 12 | priority | A validated SCRATCH write is not committed when a CONTROL enable/disable change is pending in the same transaction | survived |  |
| 179 | 12 | wrong_event | Arm-expiry timeout also discards a pending CONTROL enable/disable intent, which the expiry should not touch | survived |  |
| 180 | 12 | field | PMIC_ID address returns the capability value; the capability address returns the PMIC ID | killed | a_identity_bytes, idle_bus_after_reset, read_identity_register +6 |
| 181 | 12 | field | CAPABILITY address returns the PMIC ID byte instead of the capability value | killed | a_identity_bytes, read_identity_register, random_walk |
| 182 | 13 | wrong_event | A physical enable-switch rise also drops an armed host disable | survived |  |
| 183 | 13 | wrong_event | A physical enable-switch rise also drops an armed threshold unlock | survived |  |
| 184 | 13 | wrong_event | A CONTROL enable write also drops the threshold unlock, not just the disable arming | survived |  |
| 185 | 13 | boundary | The hiccup_base change test compares the staged value with the reset default instead of the live register | killed | a_write_rejected_matches_decision, random_walk |
| 186 | 13 | boundary | The clean_run_target change test compares the staged value with the reset default instead of the live register | killed | a_write_rejected_matches_decision, random_walk |
| 187 | 13 | field | MAX_STRIKES and MAX_ON writes set each other's dirty bit while their values go to the right temp registers | killed | random_walk |
| 188 | 13 | field | TRIP_RUN and TRIP_SS writes set each other's dirty bit while their values go to the right temp registers | killed | threshold_writes_through_model, random_walk |
| 189 | 13 | other | A pending CONTROL enable/disable is not committed when threshold writes in the same transaction are rejected, as if the rejection covered CONTROL too | killed | control_writes_through_model |
| 190 | 13 | missing_case | An armed CONTROL disable is honoured only while spi_enable is already high | survived |  |
| 191 | 14 | missing_case | The threshold unlock key can only be armed while the supervisor is in S_OFF | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 192 | 14 | boundary | The clean-run upper clamp saturates at half the counter range (one bit narrower) instead of the full counter maximum | killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| 193 | 14 | wrong_event | wd_restored is also cleared by an aborted (bad-CRC) write, not only by a committed host disable | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 194 | 14 | field | HICCUP_1 and HICCUP_2 writes are staged into each other's byte of the hiccup temp, so the committed hiccup_base has its upper two bytes swapped | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 195 | 14 | field | CLEAN_RUN_0 and CLEAN_RUN_1 writes are staged into each other's byte of the clean-run temp, so the committed clean_run_target has its low two bytes swapped | killed | bank_writeback_while_running, random_walk |
| 196 | 14 | missing_case | The disable key cannot be armed while a CONTROL enable/disable change is already pending in the same transaction | survived |  |
| 197 | 14 | field | cycles_per_step is committed on the MAX_ON dirty bit instead of its own CYC_PER_STEP dirty bit | killed | a_off_only_registers, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| 198 | 15 | missing_case | Watchdog expiry is suppressed while a host enable is pending, though the veto is still held | survived |  |
| 199 | 15 | wrong_event | Arm-expiry timeout also discards a pending SCRATCH write, which the expiry should not touch | survived |  |
| 200 | 15 | missing_case | write_rejected is cleared only by an accepted transaction that wrote a live threshold (TRIP/MAX), not by an accepted S_OFF-only write | survived |  |
| 201 | 15 | other | A validated SCRATCH write is dropped when threshold writes in the same transaction are rejected, as if the rejection covered SCRATCH | survived |  |
| 202 | 15 | priority | A CONTROL enable write is ignored as an enable request when a CONTROL change is already pending in the same transaction, so the first intent stands | survived |  |
| 203 | 15 | field | STRIKE_LEVEL and FCOUNT_RUN telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 204 | 15 | reset_init | The CLEAN_RUN dirty bits are not cleared at a transaction boundary, so a staged clean-run byte survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 205 | 15 | boundary | The arm-expiry timeout fires when the timer's top bit sets (half the full count) instead of when it is all ones | killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| 206 | 16 | missing_case | A rejection caused by changing an S_OFF-only register outside S_OFF is not reported in write_rejected | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 207 | 16 | missing_case | A rejection caused by a partial multi-byte hiccup_base/clean_run_target write is not reported in write_rejected | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 208 | 16 | boundary | An over-range TRIP_SS write saturates to the default soft-start threshold instead of the window depth | killed | threshold_writes_through_model, random_walk |
| 209 | 16 | wrong_event | The fault record is also cleared at the start of a read transaction that begins at 0x20, not only after the 0x20 byte is delivered | killed | a_fault_clear_exact, fault_record_clear_pulse |
| 210 | 16 | field | STRIKE_LEVEL and FCOUNT_SS telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 211 | 16 | wrong_event | The two key addresses arm each other's protection: DISABLE_KEY arms the threshold unlock and WRITE_KEY arms the host disable | killed | a_disable_key_rises_only_on_key, a_unlock_key_rises_only_on_key, threshold_writes_through_model, bank_writeback_while_running +4 |
| 212 | 16 | boundary | A zero CYC_PER_STEP write saturates to the maximum step length instead of 1 | survived |  |
| 213 | 16 | boundary | An over-range TRIP_RUN write saturates to 1 instead of the window depth | killed | threshold_writes_through_model, random_walk |
| 214 | 16 | boundary | An over-range TRIP_SS write saturates to 1 instead of the soft-start window depth | killed | threshold_writes_through_model, random_walk |
| 215 | 16 | boundary | An over-range clean-run target saturates to the minimum length instead of the counter maximum | killed | threshold_writes_through_model |
| 216 | 16 | boundary | An under-range hiccup base saturates to the maximum cool-down instead of the minimum | survived |  |
| 217 | 16 | boundary | An under-range clean-run target saturates to the counter maximum instead of the minimum | survived |  |
| 218 | 16 | boundary | bus_err_count saturation tested on the low 15 bits, so it freezes at 0x7FFF | survived |  |
| 219 | 16 | reset_init | The CYC_PER_STEP dirty bit is not cleared at a transaction boundary, so a staged ramp step survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 220 | 17 | field | hiccup_base completeness check looks at the CLEAN_RUN dirty bits instead of the HICCUP dirty bits | killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| 221 | 17 | field | clean_run_target completeness check looks at the HICCUP dirty bits instead of the CLEAN_RUN dirty bits | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| 222 | 17 | field | off_change compares staged hiccup_base against the live clean_run_target instead of the live hiccup_base | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 223 | 17 | field | off_change compares staged clean_run_target against the live hiccup_base instead of the live clean_run_target | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 224 | 18 | reset_init | The HICCUP dirty bits are not cleared at a transaction boundary, so a staged hiccup_base byte survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +1 |
| 225 | 18 | reset_init | The live-threshold dirty bits (TRIP_RUN, TRIP_SS, MAX_STRIKES, MAX_ON) are not cleared at a transaction boundary, so a staged threshold survives into later transactions | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| 226 | 18 | priority | The end-of-transaction dirty-bit clear loses to a write strobe on the same clock, so the staging path wins over the clear | survived |  |
| 227 | 18 | missing_case | The bus-silence watchdog cannot expire while a host disable key is armed | survived |  |
| 228 | 18 | field | Watchdog elapsed time is computed as mark minus now instead of now minus mark | killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk |
| 229 | 18 | field | TRIP_RUN and MAX_STRIKES readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 230 | 18 | field | MAX_ON and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 231 | 18 | field | The top bytes of hiccup_base and clean_run_target are read back from each other's addresses | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 232 | 18 | missing_case | The cycles_per_step change test is qualified by the MAX_ON dirty bit instead of the CYC_PER_STEP dirty bit | killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| 233 | 18 | field | STATUS bits 7 and 4 carry en_switch and write_rejected in swapped positions (non-adjacent pair) | killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| 234 | 18 | field | CONTROL readback bits 2 and 0 carry en_pending and spi_enable in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 235 | 18 | field | TRIP_SS and MAX_ON readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 236 | 18 | field | The low bytes of hiccup_base and clean_run_target are read back from each other's addresses | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 237 | 18 | sequencing | A CONTROL write that honours the armed disable does not consume the arming at the write, so it stays armed until the transaction ends | survived |  |
| 238 | 19 | other | A write to DISABLE_KEY also cancels a pending CONTROL enable/disable intent | survived |  |
| 239 | 19 | other | A write to WRITE_KEY also cancels a pending CONTROL enable/disable intent | killed | control_writes_through_model |
| 240 | 19 | missing_case | A host disable through CONTROL is honoured only if the threshold unlock is also armed, not just the disable key | killed | control_writes_through_model, watchdog_through_model +1 |
| 241 | 19 | other | A watchdog release of the veto also discards a pending SCRATCH write | survived |  |
| 242 | 19 | other | The bus-silence watchdog cannot expire while the threshold unlock key is armed | survived |  |
| 243 | 19 | field | TIME_0 first-byte bypass returns the live middle byte of the millisecond counter instead of the low byte | survived |  |
| 244 | 19 | field | DUTY_COUNT and FCOUNT_RUN telemetry sources swapped at their addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 245 | 19 | field | PREV_PERIOD and FCOUNT_SS telemetry sources swapped at their addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 246 | 19 | field | STRIKE_LEVEL and DUTY_COUNT telemetry sources swapped at their addresses | killed | telemetry_through_model, random_walk |
| 247 | 19 | reset_init | A watchdog release of the veto also restarts the shared arm-expiry timer | survived |  |
| 248 | 20 | boundary | The clean-run lower clamp tests against the default length instead of the minimum, so any target below the default is forced to the minimum | survived |  |
| 249 | 20 | boundary | The hiccup lower clamp tests against the default cool-down instead of the minimum, so every base below the default collapses to the minimum | survived |  |
| 250 | 20 | boundary | The ramp step upper clamp tests against the default step length instead of the maximum, jumping to the maximum for anything above the default | killed | threshold_writes_through_model |
| 251 | 20 | field | The TIME_1 first-byte bypass returns the live low byte of the millisecond counter instead of its middle byte | survived |  |
| 252 | 20 | other | A SCRATCH write also cancels a pending CONTROL enable/disable intent staged earlier in the same transaction | survived |  |
| 253 | 20 | wrong_event | Honouring an armed CONTROL disable also restarts the arm-expiry timer shared with the threshold unlock | survived |  |
| 254 | 20 | field | CONTROL readback bits 3 and 0 carry wd_restored and spi_enable in swapped positions | killed | scratch_through_model, threshold_writes_through_model +6 |
| 255 | 20 | field | STATUS bits 6 and 4 carry disable_armed and en_switch in swapped positions (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 256 | 20 | field | STATUS bits 5 and 3 carry spi_enable and latch_state in swapped positions (non-adjacent pair) | killed | scratch_through_model, threshold_writes_through_model +6 |
| 257 | 20 | field | TIME_2 first-byte bypass returns the live middle byte of the millisecond counter instead of its top byte | survived |  |
| 258 | 20 | boundary | The disable key is matched on its lower nibble only | survived |  |
| 259 | 20 | boundary | The threshold unlock key is matched on its lower nibble only | killed | a_unlock_key_rises_only_on_key, random_walk |
| 260 | 20 | missing_case | A CONTROL disable is honoured when either the disable key or the threshold unlock key is armed | survived |  |
| 261 | 20 | field | A CYC_PER_STEP write marks the MAX_ON dirty bit instead of its own, so the staged ramp step is never committed | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 262 | 21 | wrong_event | Staged threshold dirty bits are consumed only by an accepted commit, so a CRC-valid transaction whose threshold writes were rejected leaves them staged | killed | a_no_state_survives_transaction, threshold_writes_through_model, bank_writeback_while_running +2 |
| 263 | 21 | sequencing | The watchdog release records wd_restored only when no CONTROL change is pending, and clears it otherwise | survived |  |
| 264 | 22 | missing_case | A rejected threshold transaction still commits MAX_ON, so the all-or-nothing rule has a hole for the duty ceiling | killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| 265 | 22 | missing_case | A rejected threshold transaction still commits MAX_STRIKES, breaking all-or-nothing for the strike limit | killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| 266 | 22 | missing_case | A rejected threshold transaction still commits CYC_PER_STEP, even outside S_OFF or without the unlock key | killed | a_off_only_registers, a_rejected_commit_changes_nothing, threshold_writes_through_model, random_walk |
| 267 | 22 | missing_case | Write-back of an S_OFF-only register's present value is treated as a change, so any write to CYC_PER_STEP, HICCUP or CLEAN_RUN is refused outside S_OFF | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 268 | 22 | missing_case | Watchdog proof-of-life counts only validated writes that staged a threshold or a CONTROL change, not a key-only or SCRATCH-only write | killed | watchdog_through_model |
| 269 | 22 | field | WRITE_KEY readback also reports set when only the host disable is armed | survived |  |
| 270 | 22 | field | CONTROL bit 1 (disable armed) is also set when only the threshold unlock is armed | survived |  |
| 271 | 22 | wrong_event | bus_err_count is cleared when its high byte is read, though only rst_n may clear it | killed | a_bus_err_moves_only_on_abort, bad_crc_write_rejected, scratch_through_model +6 |
| 272 | 22 | wrong_event | write_rejected is cleared by reading STATUS instead of staying until an accepted threshold commit | killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +2 |
| 273 | 22 | wrong_event | wd_restored is cleared by reading CONTROL instead of only by a host-commanded disable | killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| 274 | 23 | wrong_event | The watchdog mark is not refreshed while spi_enable is high if wd_restored is still set, so it goes stale after a watchdog release | survived |  |
| 275 | 23 | missing_case | TRIP_RUN is committed only in S_OFF, as if it were an S_OFF-only register, though it is safe to change live | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 276 | 23 | missing_case | MAX_STRIKES is committed only in S_OFF, though the live thresholds may change in any state | killed | threshold_writes_through_model, random_walk |
| 277 | 23 | other | S_OFF-only registers are treated as changeable when the host has disabled the converter (spi_enable low) instead of when the supervisor is in S_OFF | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 278 | 23 | priority | A disable key written on the same clock the arm-expiry timer saturates loses to the expiry instead of winning | survived |  |
| 279 | 23 | boundary | The hiccup upper clamp tests against the default cool-down instead of the maximum, so any base above the default is forced up to the maximum | survived |  |
| 280 | 23 | boundary | The clean-run upper clamp tests against the default length instead of the counter maximum, so every target above the default jumps to the counter maximum | survived |  |
| 281 | 23 | boundary | The TRIP_SS over-range test uses the run-window depth as the limit while still saturating to the soft-start depth | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 282 | 24 | field | STRIKE_LEVEL and PREV_PERIOD telemetry sources are read from each other's addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 283 | 24 | field | DUTY_COUNT and FCOUNT_SS telemetry sources swapped at their addresses (non-adjacent pair) | killed | telemetry_through_model, random_walk |
| 284 | 24 | field | TRIP_RUN and MAX_ON readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |
| 285 | 24 | wrong_event | A SCRATCH write also drops an armed host disable, so the key is consumed by an unrelated write | survived |  |
| 286 | 24 | wrong_event | A SCRATCH write also drops the armed threshold unlock, so the write-access key is consumed by an unrelated write | survived |  |
| 287 | 24 | missing_case | A CONTROL write that is ignored (bit 0 clear, no disable armed) also drops the threshold unlock | survived |  |
| 288 | 24 | priority | A WRITE_KEY write on the same clock the arm-expiry timer saturates is dropped instead of winning over the expiry | survived |  |
| 289 | 24 | boundary | A CONTROL disable written on the very clock the arm-expiry timer saturates is not honoured, though the arming was still valid when the write was seen | survived |  |
| 290 | 25 | missing_case | The disable key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both arm the host disable | survived |  |
| 291 | 25 | missing_case | The threshold unlock key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both unlock the bank | survived |  |
| 292 | 25 | priority | A WRITE_KEY write landing on the same clock as the end-of-transaction clear wins over the clear, so the unlock survives the transaction that should consume it | survived |  |
| 293 | 25 | priority | The host-disable key cannot be armed while the threshold unlock is already armed in the same transaction | survived |  |
| 294 | 25 | priority | The threshold unlock key cannot be armed while the host-disable key is already armed in the same transaction | survived |  |
| 295 | 25 | field | A TRIP_SS write also marks the TRIP_RUN dirty bit, so TRIP_RUN commits from a stale temp | survived |  |
| 296 | 25 | field | A MAX_ON write also marks the MAX_STRIKES dirty bit, so MAX_STRIKES commits from a stale temp | survived |  |
| 297 | 25 | field | A CYC_PER_STEP write also marks the HICCUP_2 dirty bit, making hiccup_base look partially written | survived |  |
| 298 | 25 | field | A HICCUP_1 write also marks the HICCUP_0 dirty bit, so a transaction missing byte 0 looks complete | survived |  |
| 299 | 26 | field | CYC_PER_STEP and CLEAN_RUN_0 writes are staged into each other's temp register while their dirty bits stay put | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 300 | 26 | wrong_event | TRIP_SS write sets the MAX_STRIKES dirty bit and a MAX_STRIKES write sets the TRIP_SS dirty bit, while values go to the right temp registers | killed | random_walk |
| 301 | 26 | field | HICCUP_2 and CYC_PER_STEP writes set each other's dirty bit, so hiccup_base never looks fully written | killed | random_walk |
| 302 | 26 | priority | The threshold unlock key cannot be armed once a CONTROL enable/disable change is already pending in the same transaction | survived |  |
| 303 | 26 | priority | A DISABLE_KEY write on the same clock as the end-of-transaction clear wins over the clear, so the disable arming survives the transaction that should consume it | survived |  |
| 304 | 26 | field | A HICCUP_0 write marks the CLEAN_RUN byte-0 dirty bit instead of the HICCUP byte-0 dirty bit | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 305 | 26 | field | A CLEAN_RUN_1 write marks the HICCUP byte-1 dirty bit instead of the CLEAN_RUN byte-1 dirty bit | killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| 306 | 26 | wrong_event | Writing DISABLE_KEY clears wd_restored, as if arming a disable were the host re-commanding the veto | killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| 307 | 26 | sequencing | The watchdog release of the veto is skipped on the clock a bad-CRC write aborts | survived |  |
| 308 | 27 | missing_case | A write to WRITE_KEY also cancels a pending SCRATCH write staged earlier in the transaction | survived |  |
| 309 | 27 | other | Any CONTROL write cancels a pending SCRATCH write staged earlier in the same transaction | survived |  |
| 310 | 27 | field | STATUS bit 6 (disable armed) is also set when only the threshold unlock is armed | survived |  |
| 311 | 27 | field | DISABLE_KEY readback also reports set when only the threshold unlock is armed | survived |  |
| 312 | 27 | field | STATUS bit 5 reports a pending enable intent as if it were the live enable state | survived |  |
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
| 325 | 29 | missing_case | The write-access key is not required when MAX_ON is the only threshold written in the transaction | survived |  |
| 326 | 29 | missing_case | The write-access key is not required when TRIP_RUN is the only threshold written in the transaction | killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| 327 | 29 | priority | A physical enable-switch rise is ignored while a host disable is armed | survived |  |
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
| 338 | 30 | priority | A second SCRATCH write in the same transaction is ignored, so the first staged value is committed instead of the last | survived |  |
| 339 | 30 | missing_case | The partial multi-byte hiccup_base/clean_run_target rule is enforced only in S_OFF, though the header says it holds in every state | killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| 340 | 30 | missing_case | The write-access key is required only in S_OFF; outside S_OFF threshold writes commit without it | killed | a_write_rejected_matches_decision, a_no_key_no_change, random_walk +1 |
| 341 | 31 | wrong_event | The watchdog mark is re-stamped continuously while the physical enable switch is high, instead of while spi_enable (no veto) is high | killed | a_veto_mark_moves_only_on_write, random_walk |
| 342 | 31 | missing_case | A physical enable-switch rise also discards a pending SCRATCH write, which it should not touch | survived |  |
| 343 | 32 | sequencing | A host-commanded CONTROL change is not committed while wd_restored is still set, so the first disable after a watchdog release is dropped | killed | watchdog_through_model, random_walk |
| 344 | 32 | sequencing | A validated CONTROL enable/disable is not committed while write_rejected is still flagged from an earlier transaction | killed | control_writes_through_model, random_walk |
| 345 | 32 | sequencing | A validated SCRATCH write is not committed while write_rejected is still flagged from an earlier transaction | killed | random_walk |
| 346 | 32 | missing_case | The arm-expiry timer counts only while the converter is enabled, so a key armed while spi_enable is low never times out | survived |  |
| 347 | 32 | sequencing | A previously flagged rejection (write_rejected) makes every later threshold transaction be rejected too, so the flag can never clear | killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| 348 | 32 | other | Threshold writes are refused while the watchdog-restored flag is set, as if a watchdog release froze the threshold bank | killed | a_write_rejected_matches_decision, random_walk |
| 349 | 32 | missing_case | Threshold commit/reject is skipped when a CONTROL enable/disable change is pending in the same transaction | killed | a_write_rejected_matches_decision, control_writes_through_model |
| 350 | 32 | field | CONTROL bit 0 reports the enable state ANDed with the physical enable switch instead of the register's own spi_enable | killed | scratch_through_model, threshold_writes_through_model +6 |
| 351 | 32 | missing_case | A committed host enable is applied only while the physical enable switch is high | killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model |
| 352 | 32 | wrong_event | The bus-silence watchdog is gated on the physical enable switch being low instead of on the host veto (spi_enable low) | killed | a_wd_restored_rises_only_on_expiry, a_watchdog_restores, telemetry_through_model, timestamp_coherent_across_carry +1 |
| 353 | 33 | boundary | Arm-expiry timeout fires one clock early, when the timer is 0xFFFE rather than all ones | killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| 354 | 33 | other | A threshold transaction is rejected whenever a host-disable arming is still outstanding, even with the unlock key armed | survived |  |
| 355 | 33 | missing_case | A watchdog release is not recorded in wd_restored when a host enable is already pending, as if the host had re-enabled it | survived |  |
| 356 | 33 | wrong_event | wd_restored is cleared by a CONTROL enable write itself, before validation, instead of only by a committed host disable | killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| 357 | 34 | missing_case | The partial clean_run_target rule fires only when the staged value differs from the live one, so a partial write that happens to match is accepted | killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk |
| 358 | 34 | missing_case | The write-access key is not required when CYC_PER_STEP is the only register written in the transaction | survived |  |
| 359 | 34 | missing_case | The write-access key is not required when TRIP_SS is the only register written in the transaction | survived |  |
| 360 | 34 | wrong_event | cycles_per_step is also committed whenever a hiccup_base write is accepted, from a stale CYC_PER_STEP temp | killed | a_only_written_thresholds_change, random_walk |
| 361 | 34 | wrong_event | hiccup_base is also committed whenever a clean_run_target write is accepted, from stale hiccup temps | survived |  |
| 362 | 34 | wrong_event | clean_run_target is also committed whenever a hiccup_base write is accepted, from stale clean-run temps | killed | a_multibyte_whole_or_nothing, a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| 363 | 34 | wrong_event | max_strikes is also committed when only MAX_ON was written, from a stale MAX_STRIKES temp | survived |  |
| 364 | 34 | wrong_event | trip_run is also committed when only TRIP_SS was written, from a stale TRIP_RUN temp | survived |  |
| 365 | 34 | field | Millisecond timestamp low and top bytes are returned from each other's addresses (non-adjacent pair) | killed | watchdog_through_model, telemetry_through_model +2 |
| 366 | 34 | field | STATUS bits 7 and 5 carry write_rejected and spi_enable in swapped positions (non-adjacent pair) | killed | scratch_through_model, threshold_writes_through_model +6 |
| 367 | 34 | field | STATUS bits 5 and 2 carry spi_enable and pgood in swapped positions (non-adjacent pair) | killed | scratch_through_model, threshold_writes_through_model +6 |
| 368 | 34 | field | MAX_STRIKES and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | killed | thresholds_reset_defaults, scratch_through_model +6 |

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
| `reg_file.165.CST.1` | localparam CAPABILITY_VAL: 8'b0011_1101 -> 8'b111100 | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.165.CST.2` | localparam CAPABILITY_VAL: 8'b0011_1101 -> 8'b111110 | 35:killed | a_identity_bytes, read_identity_register, random_walk |
| `reg_file.174.CST.1` | localparam WD_TIMEOUT_MS: 5000 -> 4999 | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk |
| `reg_file.174.CST.2` | localparam WD_TIMEOUT_MS: 5000 -> 5001 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.260.AIM.10` | Fault record clear also fires on a write strobe at 0x20, not only on a read byte leaving 0x20 | 35:killed | a_fault_clear_exact, fault_record_clear_pulse, random_walk |
| `reg_file.260.AIM.209` | The fault record is also cleared at the start of a read transaction that begins at 0x20, not only after the 0x20 byte is delivered | 35:killed | a_fault_clear_exact, fault_record_clear_pulse |
| `reg_file.260.AIM.316` | The fault record is not cleared when 0x20 is the first byte of its read transaction, so a one-byte read of 0x20 alone no longer clears it | 35:survived |  |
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
| `reg_file.292.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:survived |  |
| `reg_file.292.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.292.CST.1` | '0 -> '1 | 35:survived |  |
| `reg_file.292.SDL.1` | delete 'timestamp_snap <= '0;' | 35:survived |  |
| `reg_file.292.UOD.1` | drop the '!' before rst_n | 35:killed | a_snapshot_takes_live_time, watchdog_through_model, telemetry_through_model +2 |
| `reg_file.293.AIM.1` | timestamp_snap is refreshed at the end of every read byte instead of once at the start of the read transaction | 35:killed | a_snapshot_takes_live_time, a_snapshot_moves_only_on_rd_first, watchdog_through_model, telemetry_through_model +2 |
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
| `reg_file.324.AIM.124` | Watchdog proof-of-life is withheld from a CRC-valid write while the previous threshold rejection is still flagged in write_rejected | 35:survived |  |
| `reg_file.324.AIM.170` | Watchdog proof-of-life is withheld from a CRC-valid transaction whose threshold writes are being rejected (threshold_reject) | 35:survived |  |
| `reg_file.324.AIM.2` | Watchdog proof-of-life is taken from any write strobe instead of a CRC-validated write (integrity_OK) | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.324.AIM.268` | Watchdog proof-of-life counts only validated writes that staged a threshold or a CONTROL change, not a key-only or SCRATCH-only write | 35:killed | watchdog_through_model |
| `reg_file.324.AIM.58` | Watchdog proof-of-life also accepted from an aborted (bad-CRC) write | 35:survived |  |
| `reg_file.324.CND.1` | if (integrity_OK) -> if (!(...)) | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.324.CSK.1` | if (integrity_OK) -> if (1'b1): always taken | 35:killed | a_veto_mark_moves_only_on_write, watchdog_through_model, random_walk |
| `reg_file.324.EDL.1` | delete the else branch at line 324 | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.SDL.1` | delete 'wd_mark <= timestamp_ms;' | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.SIB.1` | timestamp_ms -> timestamp_snap | 35:killed | random_walk |
| `reg_file.324.STK.1` | wd_mark stuck at all-zeros (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.STK.2` | wd_mark stuck at all-ones (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.324.VNG.1` | wd_mark inverted (was 'timestamp_ms') | 35:killed | watchdog_through_model, random_walk |
| `reg_file.342.AIM.161` | The watchdog expiry is suppressed on the clock a CRC-valid write completes | 35:survived |  |
| `reg_file.342.AIM.198` | Watchdog expiry is suppressed while a host enable is pending, though the veto is still held | 35:survived |  |
| `reg_file.342.AIM.227` | The bus-silence watchdog cannot expire while a host disable key is armed | 35:survived |  |
| `reg_file.342.AIM.242` | The bus-silence watchdog cannot expire while the threshold unlock key is armed | 35:survived |  |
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
| `reg_file.343.AIM.96` | Watchdog expiry compares the absolute time against mark plus timeout instead of using wrap-safe elapsed subtraction | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model |
| `reg_file.343.AOR.1` | - -> + | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, watchdog_through_model, random_walk |
| `reg_file.343.CTN.1` | negate the term '((timestamp_ms - wd_mark) >= TIMESTAMP_W' | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.343.LCR.1` | && -> \|\| | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +3 |
| `reg_file.343.ROR.1` | >= -> <= | 35:killed | a_wd_restored_rises_only_on_expiry, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.343.ROR.2` | >= -> > | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.343.SIB.1` | timestamp_ms -> timestamp_snap | 35:killed | a_watchdog_restores, a_wd_restored_rises_only_on_expiry, watchdog_through_model, random_walk +1 |
| `reg_file.347.EDG.1` | posedge clk -> negedge clk | 35:killed | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.368.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:killed | a_reset_values, thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.368.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.368.CST.1` | '0 -> '1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.368.SDL.1` | delete 'bus_err_count <= '0;' | 35:killed | a_reset_values, thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.368.UOD.1` | drop the '!' before rst_n | 35:killed | a_bus_err_counts_one, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.AIM.163` | bus_err_count also counts a CRC-valid transaction whose threshold writes were rejected, not only aborted transactions | 35:killed | a_bus_err_moves_only_on_abort, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.369.AIM.218` | bus_err_count saturation tested on the low 15 bits, so it freezes at 0x7FFF | 35:survived |  |
| `reg_file.369.AIM.271` | bus_err_count is cleared when its high byte is read, though only rst_n may clear it | 35:killed | a_bus_err_moves_only_on_abort, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.369.AIM.3` | bus_err_count saturation tested on the low byte only, so it freezes at 0x00FF | 35:survived |  |
| `reg_file.369.AIM.328` | Failed transactions are counted only while the host has the converter enabled | 35:killed | a_bus_err_counts_one, watchdog_through_model, random_walk |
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
| `reg_file.413.AIM.74` | An over-range TRIP_SS saturates to the run-window depth (WINDOW_RUN) instead of the soft-start depth (WINDOW_SS) | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.413.CND.1` | if (input_trip_ss>8'(WINDOW_SS)) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.CSK.1` | if (input_trip_ss>8'(WINDOW_SS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.413.CSK.2` | if (input_trip_ss>8'(WINDOW_SS)) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.EDL.1` | delete the else branch at line 413 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.ROR.1` | > -> < | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.413.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.413.SDL.1` | delete 'clamp_trip_ss = TRIP_W'(WINDOW_SS);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.414.SDL.1` | delete 'clamp_trip_ss = input_trip_ss[TRIP_W-1:0];' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.429.AIM.48` | A MAX_STRIKES write of zero saturates to the default strike limit instead of 1 | 35:survived |  |
| `reg_file.429.CND.1` | if (input_max_strikes < 8'd1) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.429.CSK.1` | if (input_max_strikes < 8'd1) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.429.CSK.2` | if (input_max_strikes < 8'd1) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.429.CST.1` | 8'd1 -> 8'd0 | 35:lint | make lint: UNSIGNED |
| `reg_file.429.CST.2` | 8'd1 -> 8'd2 | 35:survived |  |
| `reg_file.429.CST.3` | 1 -> 0 | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.429.CST.4` | 1 -> 2 | 35:survived |  |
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
| `reg_file.458.AIM.56` | A too-small MAX_ON write saturates to the maximum duty ceiling instead of the minimum | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.458.CND.1` | if (input_max_on< 8'(MIN_ON_COUNTS)) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.CSK.1` | if (input_max_on< 8'(MIN_ON_COUNTS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.458.CSK.2` | if (input_max_on< 8'(MIN_ON_COUNTS)) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.EDL.1` | delete the else branch at line 458 | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.458.ROR.2` | < -> > | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.458.SDL.1` | delete 'clamp_max_on = ON_TIME_W'(MIN_ON_COUNTS);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.459.SDL.1` | delete 'clamp_max_on = input_max_on[ON_TIME_W-1:0];' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.AIM.212` | A zero CYC_PER_STEP write saturates to the maximum step length instead of 1 | 35:survived |  |
| `reg_file.472.AIM.78` | A zero CYC_PER_STEP write saturates to the default ramp step length instead of the minimum of 1 | 35:survived |  |
| `reg_file.472.CND.1` | if (input_cyc_step < 8'd1) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.CSK.1` | if (input_cyc_step < 8'd1) -> if (1'b0): never taken | 35:survived |  |
| `reg_file.472.CSK.2` | if (input_cyc_step < 8'd1) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.CST.1` | 8'd1 -> 8'd0 | 35:lint | make lint: UNSIGNED |
| `reg_file.472.CST.2` | 8'd1 -> 8'd2 | 35:survived |  |
| `reg_file.472.CST.3` | 1 -> 0 | 35:survived |  |
| `reg_file.472.CST.4` | 1 -> 2 | 35:survived |  |
| `reg_file.472.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.472.ROR.2` | < -> > | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.472.SDL.1` | delete 'clamp_cyc_step = CYC_STEP_W'(1);' | 35:survived |  |
| `reg_file.473.AIM.148` | An over-range CYC_PER_STEP write saturates to 1 (fastest ramp) instead of the maximum step length | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.473.AIM.250` | The ramp step upper clamp tests against the default step length instead of the maximum, jumping to the maximum for anything above the default | 35:killed | threshold_writes_through_model |
| `reg_file.473.AIM.335` | An over-range CYC_PER_STEP write saturates one below the maximum ramp step length | 35:killed | threshold_writes_through_model, random_walk |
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
| `reg_file.489.AIM.216` | An under-range hiccup base saturates to the maximum cool-down instead of the minimum | 35:survived |  |
| `reg_file.489.AIM.249` | The hiccup lower clamp tests against the default cool-down instead of the minimum, so every base below the default collapses to the minimum | 35:survived |  |
| `reg_file.489.AIM.54` | An under-range hiccup base saturates to the default cool-down instead of the minimum | 35:survived |  |
| `reg_file.489.CND.1` | if (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.489.CSK.1` | if (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.489.CSK.2` | if (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.489.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.489.ROR.2` | < -> > | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.489.SDL.1` | delete 'clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);' | 35:killed | a_thresholds_in_safe_range, random_walk |
| `reg_file.490.AIM.153` | An over-range hiccup base saturates to the default cool-down instead of the maximum | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.490.AIM.279` | The hiccup upper clamp tests against the default cool-down instead of the maximum, so any base above the default is forced up to the maximum | 35:survived |  |
| `reg_file.490.AIM.336` | An over-range hiccup base saturates one clock below the maximum cool-down | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.490.AIM.47` | An over-range hiccup base saturates to the minimum cool-down instead of the maximum | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.490.CND.1` | if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.CSK.1` | if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) -> if (1'b0): never taken | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.490.CSK.2` | if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.EDL.1` | delete the else branch at line 490 | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.ROR.1` | > -> < | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.490.ROR.2` | > -> >= | 35:survived |  |
| `reg_file.490.SDL.1` | delete 'clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);' | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.491.SDL.1` | delete 'clamp_hiccup = input_hiccup[HICCUP_BASE_W-1:0];' | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.AIM.149` | The clean-run lower clamp only catches a zero write, so values between 1 and the minimum pass through | 35:survived |  |
| `reg_file.505.AIM.217` | An under-range clean-run target saturates to the counter maximum instead of the minimum | 35:survived |  |
| `reg_file.505.AIM.248` | The clean-run lower clamp tests against the default length instead of the minimum, so any target below the default is forced to the minimum | 35:survived |  |
| `reg_file.505.AIM.55` | An under-range clean-run target saturates to the default instead of the minimum | 35:survived |  |
| `reg_file.505.CND.1` | if (raw < 24'(CLEAN_RUN_MIN_CYCLES)) -> if (!(...)) | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.CSK.1` | if (raw < 24'(CLEAN_RUN_MIN_CYCLES)) -> if (1'b0): never taken | 35:survived |  |
| `reg_file.505.CSK.2` | if (raw < 24'(CLEAN_RUN_MIN_CYCLES)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.ROR.1` | < -> <= | 35:survived |  |
| `reg_file.505.ROR.2` | < -> > | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.505.SDL.1` | delete 'clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);' | 35:survived |  |
| `reg_file.506.AIM.192` | The clean-run upper clamp saturates at half the counter range (one bit narrower) instead of the full counter maximum | 35:killed | a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.506.AIM.215` | An over-range clean-run target saturates to the minimum length instead of the counter maximum | 35:killed | threshold_writes_through_model |
| `reg_file.506.AIM.280` | The clean-run upper clamp tests against the default length instead of the counter maximum, so every target above the default jumps to the counter maximum | 35:survived |  |
| `reg_file.506.AIM.79` | An over-range clean-run target saturates to the default length instead of the counter maximum | 35:killed | threshold_writes_through_model |
| `reg_file.506.AOR.1` | - -> + | 35:survived |  |
| `reg_file.506.AOR.2` | - -> + | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.506.CND.1` | if (raw > 24'((2**CLEAN_RUN_W)-1)) -> if (!(...)) | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.506.CSK.1` | if (raw > 24'((2**CLEAN_RUN_W)-1)) -> if (1'b0): never taken | 35:survived |  |
| `reg_file.506.CSK.2` | if (raw > 24'((2**CLEAN_RUN_W)-1)) -> if (1'b1): always taken | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.506.CST.1` | 2 -> 1 | 35:killed | a_off_only_registers, bank_writeback_while_running, random_walk |
| `reg_file.506.CST.2` | 2 -> 3 | 35:survived |  |
| `reg_file.506.CST.3` | 1 -> 0 | 35:survived |  |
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
| `reg_file.540.CCS.1` | swap 'write_rejected' and 'disable_armed' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.540.CID.1` | delete the case item 'ADDR_STATUS': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.CIS.1` | case labels ADDR_STATUS and ADDR_FAULT_FLAGS swapped | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.540.SDL.1` | delete 'rdata = {write_rejected, disable_armed, spi_enable, en_switc' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.STK.1` | rdata stuck at all-zeros (was '{write_rejected, // [7] disable_armed, /') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.STK.2` | rdata stuck at all-ones (was '{write_rejected, // [7] disable_armed, /') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.540.VNG.1` | rdata inverted (was '{write_rejected, // [7] disable_armed, /') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.541.AIM.127` | STATUS bits 6 and 5 carry spi_enable and disable_armed in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.541.AIM.255` | STATUS bits 6 and 4 carry disable_armed and en_switch in swapped positions (non-adjacent pair) | 35:killed | telemetry_through_model, random_walk |
| `reg_file.541.AIM.310` | STATUS bit 6 (disable armed) is also set when only the threshold unlock is armed | 35:survived |  |
| `reg_file.541.SIB.1` | disable_armed -> unlock_armed | 35:survived |  |
| `reg_file.542.AIM.14` | STATUS bits 5 and 4 carry en_switch and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.542.AIM.256` | STATUS bits 5 and 3 carry spi_enable and latch_state in swapped positions (non-adjacent pair) | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.542.AIM.312` | STATUS bit 5 reports a pending enable intent as if it were the live enable state | 35:survived |  |
| `reg_file.542.AIM.367` | STATUS bits 5 and 2 carry spi_enable and pgood in swapped positions (non-adjacent pair) | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.543.AIM.128` | STATUS bits 4 and 3 carry latch_state and en_switch in swapped positions | 35:killed | telemetry_through_model, random_walk |
| `reg_file.543.SIB.1` | en_switch -> en_pending | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.544.AIM.4` | STATUS bits 3 and 2 carry pgood and latch_state in swapped positions | 35:killed | telemetry_through_model, random_walk |
| `reg_file.544.SIB.1` | latch_state -> cp_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.544.SIB.2` | latch_state -> otp_state | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.545.AIM.166` | STATUS bit 2 carries sup_state[1] and bit 1 carries pgood, swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.546.AIM.143` | STATUS reports the two sup_state bits in reversed order | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.548.AIM.13` | FAULT_FLAGS bits 1 and 0 carry uvlo_state and otp_state in swapped positions | 35:killed | telemetry_through_model, random_walk |
| `reg_file.548.AIM.319` | FAULT_FLAGS and FAULT_CAUSE addresses return each other's source: the packed uvlo/otp/cp state byte and the logged fault cause | 35:killed | telemetry_through_model, random_walk |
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
| `reg_file.551.CID.1` | delete the case item 'ADDR_PREV_PERIOD': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.CIS.1` | case labels ADDR_PREV_PERIOD and ADDR_FCOUNT_RUN swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.551.SDL.1` | delete 'rdata = (prev_period);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.STK.1` | rdata stuck at all-zeros (was '(prev_period)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.STK.2` | rdata stuck at all-ones (was '(prev_period)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.551.VNG.1` | rdata inverted (was '(prev_period)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.552.AIM.59` | FCOUNT_RUN and FCOUNT_SS read each other's fault counter | 35:killed | telemetry_through_model, random_walk |
| `reg_file.552.CID.1` | delete the case item 'ADDR_FCOUNT_RUN': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.CIS.1` | case labels ADDR_FCOUNT_RUN and ADDR_FCOUNT_SS swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.552.SDL.1` | delete 'rdata = 8'(fault_count_run);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.STK.1` | rdata stuck at all-zeros (was '8'(fault_count_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.STK.2` | rdata stuck at all-ones (was '8'(fault_count_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.552.VNG.1` | rdata inverted (was '8'(fault_count_run)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.553.CID.1` | delete the case item 'ADDR_FCOUNT_SS': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.CIS.1` | case labels ADDR_FCOUNT_SS and ADDR_TIME_0 swapped | 35:killed | watchdog_through_model, telemetry_through_model +2 |
| `reg_file.553.SDL.1` | delete 'rdata = 8'(fault_count_ss);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.STK.1` | rdata stuck at all-zeros (was '8'(fault_count_ss)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.STK.2` | rdata stuck at all-ones (was '8'(fault_count_ss)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.553.VNG.1` | rdata inverted (was '8'(fault_count_ss)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.554.AIM.11` | TIME_0 read has no first-byte bypass of the snapshot | 35:survived |  |
| `reg_file.554.AIM.129` | Millisecond timestamp low and middle bytes returned from each other's addresses | 35:killed | watchdog_through_model, telemetry_through_model +1 |
| `reg_file.554.AIM.243` | TIME_0 first-byte bypass returns the live middle byte of the millisecond counter instead of the low byte | 35:survived |  |
| `reg_file.554.AIM.365` | Millisecond timestamp low and top bytes are returned from each other's addresses (non-adjacent pair) | 35:killed | watchdog_through_model, telemetry_through_model +2 |
| `reg_file.554.BSL.1` | timestamp_ms[7:0] -> [8:1] | 35:survived |  |
| `reg_file.554.BSL.2` | timestamp_snap[7:0] -> [8:1] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.CID.1` | delete the case item 'ADDR_TIME_0': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.CIS.1` | case labels ADDR_TIME_0 and ADDR_TIME_1 swapped | 35:killed | watchdog_through_model, telemetry_through_model +1 |
| `reg_file.554.SDL.1` | delete 'rdata = rd_first ? timestamp_ms[7:0] : timestamp_snap[7:0];' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.SIB.1` | timestamp_ms -> timestamp_snap | 35:survived |  |
| `reg_file.554.SIB.2` | timestamp_snap -> timestamp_ms | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.STK.1` | rdata stuck at all-zeros (was 'rd_first ? timestamp_ms[7:0] : timestamp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.STK.2` | rdata stuck at all-ones (was 'rd_first ? timestamp_ms[7:0] : timestamp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.554.TRN.1` | swap the branches of ?: | 35:survived |  |
| `reg_file.554.VNG.1` | rdata inverted (was 'rd_first ? timestamp_ms[7:0] : timestamp') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.555.AIM.12` | TIME_1 read has no first-byte bypass of the snapshot | 35:survived |  |
| `reg_file.555.AIM.251` | The TIME_1 first-byte bypass returns the live low byte of the millisecond counter instead of its middle byte | 35:survived |  |
| `reg_file.555.BSL.1` | timestamp_ms[15:8] -> [14:7] | 35:survived |  |
| `reg_file.555.BSL.2` | timestamp_ms[15:8] -> [16:9] | 35:survived |  |
| `reg_file.555.BSL.3` | timestamp_snap[15:8] -> [14:7] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.BSL.4` | timestamp_snap[15:8] -> [16:9] | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.CID.1` | delete the case item 'ADDR_TIME_1': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.CIS.1` | case labels ADDR_TIME_1 and ADDR_TIME_2 swapped | 35:killed | watchdog_through_model, telemetry_through_model +2 |
| `reg_file.555.SDL.1` | delete 'rdata = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8]' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.SIB.1` | timestamp_ms -> timestamp_snap | 35:survived |  |
| `reg_file.555.SIB.2` | timestamp_snap -> timestamp_ms | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.STK.1` | rdata stuck at all-zeros (was 'rd_first ? timestamp_ms[15:8] : timestam') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.STK.2` | rdata stuck at all-ones (was 'rd_first ? timestamp_ms[15:8] : timestam') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.555.TRN.1` | swap the branches of ?: | 35:killed | timestamp_coherent_across_carry |
| `reg_file.555.VNG.1` | rdata inverted (was 'rd_first ? timestamp_ms[15:8] : timestam') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.556.AIM.25` | TIME_2 read has no first-byte bypass of the snapshot | 35:survived |  |
| `reg_file.556.AIM.257` | TIME_2 first-byte bypass returns the live middle byte of the millisecond counter instead of its top byte | 35:survived |  |
| `reg_file.556.CID.1` | delete the case item 'ADDR_TIME_2': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.556.CIS.1` | case labels ADDR_TIME_2 and ADDR_BUS_ERR_L swapped | 35:killed | bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.556.SDL.1` | delete 'rdata = rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1:16]) : 8'(t' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.556.SIB.1` | timestamp_ms -> timestamp_snap | 35:survived |  |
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
| `reg_file.558.BSL.1` | bus_err_count[15:8] -> [14:7] | 35:survived |  |
| `reg_file.558.BSL.2` | bus_err_count[15:8] -> [16:9] | 35:lint | make lint: SELRANGE |
| `reg_file.558.CID.1` | delete the case item 'ADDR_BUS_ERR_H': it takes the default branch | 35:killed | bus_error_counter_saturates |
| `reg_file.558.CIS.1` | case labels ADDR_BUS_ERR_H and ADDR_FAULT_CAUSE swapped | 35:killed | telemetry_through_model, random_walk +1 |
| `reg_file.558.SDL.1` | delete 'rdata = (bus_err_count[15:8]);' | 35:killed | bus_error_counter_saturates |
| `reg_file.558.STK.1` | rdata stuck at all-zeros (was '(bus_err_count[15:8])') | 35:killed | bus_error_counter_saturates |
| `reg_file.558.STK.2` | rdata stuck at all-ones (was '(bus_err_count[15:8])') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.558.VNG.1` | rdata inverted (was '(bus_err_count[15:8])') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.559.CID.1` | delete the case item 'ADDR_FAULT_CAUSE': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.CIS.1` | case labels ADDR_FAULT_CAUSE and ADDR_FTIME_0 swapped | 35:killed | telemetry_through_model, random_walk |
| `reg_file.559.SDL.1` | delete 'rdata = 8'(fault_reg);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.STK.1` | rdata stuck at all-zeros (was '8'(fault_reg)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.STK.2` | rdata stuck at all-ones (was '8'(fault_reg)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.559.VNG.1` | rdata inverted (was '8'(fault_reg)') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.560.AIM.15` | Fault record timestamp low and middle bytes returned from each other's addresses | 35:killed | telemetry_through_model, random_walk |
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
| `reg_file.569.AIM.100` | CONTROL readback bits 2 and 1 carry disable_armed and en_pending in swapped positions | 35:survived |  |
| `reg_file.569.AIM.133` | CONTROL bits 3 and 1 carry disable_armed and wd_restored in swapped positions | 35:killed | watchdog_through_model, random_walk |
| `reg_file.569.AIM.234` | CONTROL readback bits 2 and 0 carry en_pending and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.254` | CONTROL readback bits 3 and 0 carry wd_restored and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.270` | CONTROL bit 1 (disable armed) is also set when only the threshold unlock is armed | 35:survived |  |
| `reg_file.569.AIM.350` | CONTROL bit 0 reports the enable state ANDed with the physical enable switch instead of the register's own spi_enable | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.38` | CONTROL bit 0 reports the pending enable intent instead of the live spi_enable when a change is pending | 35:survived |  |
| `reg_file.569.AIM.5` | CONTROL readback bits 3 and 2 swapped: wd_restored and en_pending | 35:killed | watchdog_through_model, random_walk |
| `reg_file.569.AIM.69` | CONTROL bits 1 and 0 carry disable_armed and spi_enable in swapped positions | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.AIM.93` | CONTROL bit 2 reports the pending enable value instead of the en_pending flag | 35:survived |  |
| `reg_file.569.CCS.1` | swap '4'b0' and 'wd_restored' | 35:killed | watchdog_through_model, random_walk |
| `reg_file.569.CID.1` | delete the case item 'ADDR_CONTROL': it takes the default branch | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.CIS.1` | case labels ADDR_CONTROL and ADDR_WRITE_KEY swapped | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.CST.1` | 4'b0 -> 4'b1 | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.569.SDL.1` | delete 'rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_e' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.SIB.1` | wd_restored -> wd_expired | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.SIB.2` | en_pending -> en_switch | 35:killed | telemetry_through_model, random_walk |
| `reg_file.569.SIB.3` | en_pending -> scratch_pending | 35:survived |  |
| `reg_file.569.SIB.4` | disable_armed -> unlock_armed | 35:survived |  |
| `reg_file.569.STK.1` | rdata stuck at all-zeros (was '{4'b0, wd_restored, en_pending, disable_') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.STK.2` | rdata stuck at all-ones (was '{4'b0, wd_restored, en_pending, disable_') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.569.VNG.1` | rdata inverted (was '{4'b0, wd_restored, en_pending, disable_') | 35:killed | scratch_through_model, threshold_writes_through_model +6 |
| `reg_file.570.AIM.24` | WRITE_KEY and DISABLE_KEY readbacks return each other's armed flag | 35:survived |  |
| `reg_file.570.AIM.269` | WRITE_KEY readback also reports set when only the host disable is armed | 35:survived |  |
| `reg_file.570.CCS.1` | swap '7'b0' and 'unlock_armed' | 35:survived |  |
| `reg_file.570.CID.1` | delete the case item 'ADDR_WRITE_KEY': it takes the default branch | 35:survived |  |
| `reg_file.570.CIS.1` | case labels ADDR_WRITE_KEY and ADDR_DISABLE_KEY swapped | 35:survived |  |
| `reg_file.570.CST.1` | 7'b0 -> 7'b1 | 35:killed | random_walk |
| `reg_file.570.SDL.1` | delete 'rdata = {7'b0, unlock_armed};' | 35:survived |  |
| `reg_file.570.SIB.1` | unlock_armed -> disable_armed | 35:survived |  |
| `reg_file.570.STK.1` | rdata stuck at all-zeros (was '{7'b0, unlock_armed}') | 35:survived |  |
| `reg_file.570.STK.2` | rdata stuck at all-ones (was '{7'b0, unlock_armed}') | 35:killed | random_walk |
| `reg_file.570.VNG.1` | rdata inverted (was '{7'b0, unlock_armed}') | 35:killed | random_walk |
| `reg_file.571.AIM.311` | DISABLE_KEY readback also reports set when only the threshold unlock is armed | 35:survived |  |
| `reg_file.571.CCS.1` | swap '7'b0' and 'disable_armed' | 35:survived |  |
| `reg_file.571.CID.1` | delete the case item 'ADDR_DISABLE_KEY': it takes the default branch | 35:survived |  |
| `reg_file.571.CIS.1` | case labels ADDR_DISABLE_KEY and ADDR_TRIP_RUN swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.571.CST.1` | 7'b0 -> 7'b1 | 35:killed | random_walk |
| `reg_file.571.SDL.1` | delete 'rdata = {7'b0, disable_armed};' | 35:survived |  |
| `reg_file.571.SIB.1` | disable_armed -> unlock_armed | 35:survived |  |
| `reg_file.571.STK.1` | rdata stuck at all-zeros (was '{7'b0, disable_armed}') | 35:survived |  |
| `reg_file.571.STK.2` | rdata stuck at all-ones (was '{7'b0, disable_armed}') | 35:killed | random_walk |
| `reg_file.571.VNG.1` | rdata inverted (was '{7'b0, disable_armed}') | 35:killed | random_walk |
| `reg_file.578.AIM.229` | TRIP_RUN and MAX_STRIKES readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.578.AIM.284` | TRIP_RUN and MAX_ON readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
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
| `reg_file.579.CID.1` | delete the case item 'ADDR_TRIP_SS': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.CIS.1` | case labels ADDR_TRIP_SS and ADDR_MAX_STRIKES swapped | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.SDL.1` | delete 'rdata = 8'(trip_ss);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.SIB.1` | trip_ss -> trip_run | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.STK.1` | rdata stuck at all-zeros (was '8'(trip_ss)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.STK.2` | rdata stuck at all-ones (was '8'(trip_ss)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.579.VNG.1` | rdata inverted (was '8'(trip_ss)') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.AIM.101` | MAX_STRIKES and MAX_ON readbacks return each other's committed value | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.580.AIM.368` | MAX_STRIKES and CYC_PER_STEP readbacks return each other's committed value (non-adjacent pair) | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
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
| `reg_file.588.CID.1` | delete the case item 'ADDR_CLEAN_RUN_2': it takes the default branch | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.SDL.1` | delete 'rdata = 8'(clean_run_target[CLEAN_RUN_W-1:16]);' | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.STK.1` | rdata stuck at all-zeros (was '8'(clean_run_target[CLEAN_RUN_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.STK.2` | rdata stuck at all-ones (was '8'(clean_run_target[CLEAN_RUN_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.588.VNG.1` | rdata inverted (was '8'(clean_run_target[CLEAN_RUN_W-1:16])') | 35:killed | thresholds_reset_defaults, scratch_through_model +6 |
| `reg_file.590.CST.1` | 8'h00 -> 8'h1 | 35:killed | a_unmapped_reads_zero, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.590.SDL.1` | delete 'rdata = 8'h00;' | 35:survived |  |
| `reg_file.601.EDG.1` | posedge clk -> negedge clk | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.619.BDL.1` | empty the 12-statement body of the if at line 619 | 35:survived |  |
| `reg_file.619.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 35:survived |  |
| `reg_file.619.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.619.UOD.1` | drop the '!' before rst_n | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.621.CST.1` | '0 -> '1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.621.SDL.1` | delete 'temp_dirty <= '0;' | 35:survived |  |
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
| `reg_file.642.CND.1` | if (wr_en) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.642.CSK.1` | if (wr_en) -> if (1'b0): never taken | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.642.CSK.2` | if (wr_en) -> if (1'b1): always taken | 35:killed | threshold_writes_through_model, control_writes_through_model +3 |
| `reg_file.642.EDL.1` | delete the else branch at line 642 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.646.BDL.1` | empty the 2-statement body of the case item at line 646 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.646.CID.1` | delete the case item 'ADDR_TRIP_RUN': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.646.CIS.1` | case labels ADDR_TRIP_RUN and ADDR_TRIP_SS swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.AIM.174` | TRIP_RUN and TRIP_SS writes are staged into each other's temp register while their dirty bits stay put | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.SDL.1` | delete 'temp_trip_run <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.SIB.1` | assigns to temp_trip_ss instead of temp_trip_run | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.STK.1` | temp_trip_run stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.STK.2` | temp_trip_run stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.648.VNG.1` | temp_trip_run inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.649.AIM.188` | TRIP_RUN and TRIP_SS writes set each other's dirty bit while their values go to the right temp registers | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.649.BSL.1` | temp_dirty[0] -> [1] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.649.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.649.SDL.1` | delete 'temp_dirty[0] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.653.BDL.1` | empty the 2-statement body of the case item at line 653 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.653.CID.1` | delete the case item 'ADDR_TRIP_SS': it takes the default branch | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.653.CIS.1` | case labels ADDR_TRIP_SS and ADDR_MAX_STRIKES swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.SDL.1` | delete 'temp_trip_ss <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.SIB.1` | assigns to temp_trip_run instead of temp_trip_ss | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.STK.1` | temp_trip_ss stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.STK.2` | temp_trip_ss stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.655.VNG.1` | temp_trip_ss inverted (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.656.AIM.295` | A TRIP_SS write also marks the TRIP_RUN dirty bit, so TRIP_RUN commits from a stale temp | 35:survived |  |
| `reg_file.656.AIM.300` | TRIP_SS write sets the MAX_STRIKES dirty bit and a MAX_STRIKES write sets the TRIP_SS dirty bit, while values go to the right temp registers | 35:killed | random_walk |
| `reg_file.656.BSL.1` | temp_dirty[1] -> [0] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.656.BSL.2` | temp_dirty[1] -> [2] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.656.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.656.SDL.1` | delete 'temp_dirty[1] <= 1'b1;' | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.660.BDL.1` | empty the 2-statement body of the case item at line 660 | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.660.CID.1` | delete the case item 'ADDR_MAX_STRIKES': it takes the default branch | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.660.CIS.1` | case labels ADDR_MAX_STRIKES and ADDR_MAX_ON swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.662.AIM.175` | MAX_STRIKES and MAX_ON writes are staged into each other's temp register while their dirty bits stay put | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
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
| `reg_file.669.SDL.1` | delete 'temp_max_on <= wdata;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.669.SIB.1` | assigns to temp_max_strk instead of temp_max_on | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.669.STK.1` | temp_max_on stuck at all-zeros (was 'wdata') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.669.STK.2` | temp_max_on stuck at all-ones (was 'wdata') | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.669.VNG.1` | temp_max_on inverted (was 'wdata') | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.670.AIM.296` | A MAX_ON write also marks the MAX_STRIKES dirty bit, so MAX_STRIKES commits from a stale temp | 35:survived |  |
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
| `reg_file.684.AIM.298` | A HICCUP_1 write also marks the HICCUP_0 dirty bit, so a transaction missing byte 0 looks complete | 35:survived |  |
| `reg_file.684.BSL.1` | temp_dirty[5] -> [4] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.684.BSL.2` | temp_dirty[5] -> [6] | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.684.CST.1` | 1'b1 -> 1'b0 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.684.SDL.1` | delete 'temp_dirty[5] <= 1'b1;' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.688.BDL.1` | empty the 2-statement body of the case item at line 688 | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.688.CID.1` | delete the case item 'ADDR_HICCUP_2': it takes the default branch | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.688.CIS.1` | case labels ADDR_HICCUP_2 and ADDR_CYC_PER_STEP swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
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
| `reg_file.698.AIM.297` | A CYC_PER_STEP write also marks the HICCUP_2 dirty bit, making hiccup_base look partially written | 35:survived |  |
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
| `reg_file.742.AIM.76` | The hiccup_base completeness check ignores byte 0 (HICCUP_0), so only the upper two bytes need to be written | 35:survived |  |
| `reg_file.742.BSL.1` | temp_dirty[6:4] -> [5:3] | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
| `reg_file.742.BSL.2` | temp_dirty[6:4] -> [7:5] | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.742.RDX.1` | reduction &temp_dirty -> \|temp_dirty | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.742.SDL.1` | delete 'hiccup_all = &temp_dirty[6:4];' | 35:lint | make lint: UNDRIVEN |
| `reg_file.742.STK.1` | hiccup_all stuck at all-zeros (was '&temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.742.STK.2` | hiccup_all stuck at all-ones (was '&temp_dirty[6:4]') | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.742.VNG.1` | hiccup_all inverted (was '&temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.743.AIM.112` | hiccup_any does not see a write to HICCUP_2 on its own | 35:survived |  |
| `reg_file.743.BSL.1` | temp_dirty[6:4] -> [5:3] | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.743.BSL.2` | temp_dirty[6:4] -> [7:5] | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| `reg_file.743.RDX.1` | reduction \|temp_dirty -> &temp_dirty | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.743.SDL.1` | delete 'hiccup_any = \|temp_dirty[6:4];' | 35:lint | make lint: UNDRIVEN |
| `reg_file.743.STK.1` | hiccup_any stuck at all-zeros (was '\|temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.743.STK.2` | hiccup_any stuck at all-ones (was '\|temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.743.VNG.1` | hiccup_any inverted (was '\|temp_dirty[6:4]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.744.AIM.221` | clean_run_target completeness check looks at the HICCUP dirty bits instead of the CLEAN_RUN dirty bits | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.744.AIM.46` | CLEAN_RUN completeness check ignores byte 0, so only the upper two bytes need to be written | 35:survived |  |
| `reg_file.744.AIM.77` | The clean_run_target completeness check ignores the top byte (CLEAN_RUN_2), so only two of three bytes need to be written | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, random_walk +1 |
| `reg_file.744.BSL.1` | temp_dirty[10:8] -> [11:9] | 35:lint | make lint: SELRANGE |
| `reg_file.744.BSL.2` | temp_dirty[10:8] -> [9:7] | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, random_walk +1 |
| `reg_file.744.RDX.1` | reduction &temp_dirty -> \|temp_dirty | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.744.SDL.1` | delete 'clean_all = &temp_dirty[10:8];' | 35:lint | make lint: UNDRIVEN |
| `reg_file.744.STK.1` | clean_all stuck at all-zeros (was '&temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.744.STK.2` | clean_all stuck at all-ones (was '&temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, random_walk +1 |
| `reg_file.744.VNG.1` | clean_all inverted (was '&temp_dirty[10:8]') | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.745.AIM.113` | clean_any does not see a write to CLEAN_RUN_2 on its own | 35:survived |  |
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
| `reg_file.751.ENM.1` | S_OFF -> S_SS | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.751.ROR.1` | == -> != | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.751.SDL.1` | delete 'off_ok = (sup_state == S_OFF);' | 35:lint | make lint: UNDRIVEN |
| `reg_file.751.STK.1` | off_ok stuck at all-zeros (was '(sup_state == S_OFF)') | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.751.STK.2` | off_ok stuck at all-ones (was '(sup_state == S_OFF)') | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.751.VNG.1` | off_ok inverted (was '(sup_state == S_OFF)') | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.780.AIM.105` | The cycles_per_step change test also runs whenever a hiccup_base byte is written, comparing a stale cyc_step temp | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.780.AIM.232` | The cycles_per_step change test is qualified by the MAX_ON dirty bit instead of the CYC_PER_STEP dirty bit | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.780.AIM.267` | Write-back of an S_OFF-only register's present value is treated as a change, so any write to CYC_PER_STEP, HICCUP or CLEAN_RUN is refused outside S_OFF | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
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
| `reg_file.781.AIM.29` | off_change compares only the low two bytes of hiccup_base, ignoring the top byte | 35:survived |  |
| `reg_file.781.AIM.90` | off_change compares the clamped hiccup_base with the live value instead of the raw staged bytes | 35:survived |  |
| `reg_file.781.CTD.1` | drop the term 'hiccup_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.781.CTD.2` | drop the term '(temp_hiccup_full != 24'(hiccup_base))' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.781.CTD.3` | drop the term '(clean_any && (temp_clean_full != 24'(cl' | 35:survived |  |
| `reg_file.781.CTN.1` | negate the term '(hiccup_any && (temp_hiccup_full != 24'(' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.781.CTN.2` | negate the term 'hiccup_any' | 35:killed | a_write_rejected_matches_decision, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.781.CTN.3` | negate the term '(temp_hiccup_full != 24'(hiccup_base))' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.781.LCR.1` | \|\| -> && | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.781.LCR.2` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.781.ROR.1` | != -> == | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.781.SIB.1` | hiccup_any -> clean_any | 35:survived |  |
| `reg_file.781.SIB.2` | hiccup_any -> hiccup_all | 35:survived |  |
| `reg_file.781.SIB.3` | temp_hiccup_full -> temp_clean_full | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.AIM.186` | The clean_run_target change test compares the staged value with the reset default instead of the live register | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.782.AIM.223` | off_change compares staged clean_run_target against the live hiccup_base instead of the live clean_run_target | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.AIM.57` | off_change compares only the low two bytes of clean_run_target | 35:survived |  |
| `reg_file.782.AIM.91` | off_change compares the clamped clean_run_target with the live value instead of the raw staged bytes | 35:survived |  |
| `reg_file.782.CTD.1` | drop the term 'clean_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.782.CTD.2` | drop the term '(temp_clean_full != 24'(clean_run_target' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.CTN.1` | negate the term '(clean_any && (temp_clean_full != 24'(cl' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.782.CTN.2` | negate the term 'clean_any' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, random_walk |
| `reg_file.782.CTN.3` | negate the term '(temp_clean_full != 24'(clean_run_target' | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.LCR.1` | \|\| -> && | 35:killed | a_off_only_registers, a_write_rejected_matches_decision, bank_writeback_while_running +1 |
| `reg_file.782.LCR.2` | && -> \|\| | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.782.ROR.1` | != -> == | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.782.SIB.1` | clean_any -> clean_all | 35:survived |  |
| `reg_file.782.SIB.2` | clean_any -> hiccup_any | 35:survived |  |
| `reg_file.782.SIB.3` | temp_clean_full -> temp_hiccup_full | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.802.AIM.104` | The write-access key is not required when MAX_STRIKES is the only threshold written in the transaction | 35:survived |  |
| `reg_file.802.AIM.144` | The threshold unlock key is not required when the transaction only writes back the present values of S_OFF-only registers | 35:survived |  |
| `reg_file.802.AIM.156` | The write-access key is required only for the S_OFF-only registers, so the four live thresholds (TRIP_RUN, TRIP_SS, MAX_STRIKES, MAX_ON) commit without it | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| `reg_file.802.AIM.157` | An armed host-disable key is accepted as the threshold write-access key | 35:survived |  |
| `reg_file.802.AIM.31` | The write-access key is only enforced outside S_OFF | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| `reg_file.802.AIM.325` | The write-access key is not required when MAX_ON is the only threshold written in the transaction | 35:survived |  |
| `reg_file.802.AIM.326` | The write-access key is not required when TRIP_RUN is the only threshold written in the transaction | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, threshold_writes_through_model, control_writes_through_model +2 |
| `reg_file.802.AIM.340` | The write-access key is required only in S_OFF; outside S_OFF threshold writes commit without it | 35:killed | a_write_rejected_matches_decision, a_no_key_no_change, random_walk +1 |
| `reg_file.802.AIM.354` | A threshold transaction is rejected whenever a host-disable arming is still outstanding, even with the unlock key armed | 35:survived |  |
| `reg_file.802.AIM.358` | The write-access key is not required when CYC_PER_STEP is the only register written in the transaction | 35:survived |  |
| `reg_file.802.AIM.359` | The write-access key is not required when TRIP_SS is the only register written in the transaction | 35:survived |  |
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
| `reg_file.804.AIM.172` | The partial hiccup_base rule fires only when byte 0 was written, so a transaction writing only HICCUP_1 or HICCUP_2 is not seen as partial | 35:survived |  |
| `reg_file.804.AIM.329` | The partial hiccup_base rule is applied only when the transaction also changes an S_OFF-only value | 35:killed | a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, bank_writeback_while_running, random_walk |
| `reg_file.804.AIM.339` | The partial multi-byte hiccup_base/clean_run_target rule is enforced only in S_OFF, though the header says it holds in every state | 35:killed | a_write_rejected_matches_decision, bank_writeback_while_running, random_walk |
| `reg_file.804.AIM.41` | The partial multi-byte hiccup_base rule is only enforced outside S_OFF | 35:killed | a_multibyte_whole_or_nothing, a_write_rejected_matches_decision, threshold_writes_through_model, random_walk +1 |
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
| `reg_file.805.AIM.173` | The partial clean_run_target rule fires only when byte 0 was written, so a transaction writing only CLEAN_RUN_1 or CLEAN_RUN_2 is not seen as partial | 35:survived |  |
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
| `reg_file.854.AIM.102` | Threshold commit/reject also runs on an aborted (bad-CRC) transaction | 35:killed | a_live_regs_move_only_on_commit, a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, random_walk |
| `reg_file.854.AIM.117` | The 'a threshold was written' test ignores the HICCUP dirty bits, so a hiccup_base-only transaction is neither committed nor flagged | 35:survived |  |
| `reg_file.854.AIM.118` | The 'a threshold was written' test ignores the CYC_PER_STEP dirty bit, so a CYC_PER_STEP-only transaction is neither committed nor flagged | 35:survived |  |
| `reg_file.854.AIM.119` | The 'a threshold was written' test ignores the MAX_STRIKES dirty bit, so a MAX_STRIKES-only transaction is neither committed nor flagged | 35:survived |  |
| `reg_file.854.AIM.145` | The 'a threshold was written' test ignores the TRIP_SS dirty bit, so a TRIP_SS-only transaction is neither committed nor flagged | 35:survived |  |
| `reg_file.854.AIM.26` | Commit and write_rejected update ignore the CLEAN_RUN dirty bits | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.854.AIM.272` | write_rejected is cleared by reading STATUS instead of staying until an accepted threshold commit | 35:killed | a_write_rejected_only_at_threshold_commit, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.854.AIM.317` | Staged threshold writes commit (or get flagged as rejected) only while the host has the converter enabled; with spi_enable low a validated threshold transaction is silently dropped | 35:killed | a_write_rejected_matches_decision, random_walk |
| `reg_file.854.AIM.349` | Threshold commit/reject is skipped when a CONTROL enable/disable change is pending in the same transaction | 35:killed | a_write_rejected_matches_decision, control_writes_through_model |
| `reg_file.854.AIM.45` | The 'a threshold was written' test ignores the TRIP_RUN dirty bit, so a TRIP_RUN-only transaction is neither committed nor flagged | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.854.AIM.88` | The 'a threshold was written' test ignores the MAX_ON dirty bit, so a MAX_ON-only transaction is neither committed nor flagged | 35:survived |  |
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
| `reg_file.860.AIM.42` | A rejected transaction still commits TRIP_RUN when the key is armed, breaking all-or-nothing | 35:killed | a_rejected_commit_changes_nothing, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.860.AIM.84` | A rejection caused by a missing unlock key is not reported in write_rejected | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, control_writes_through_model +1 |
| `reg_file.860.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.860.SDL.1` | delete 'write_rejected <= 1'b1;' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +2 |
| `reg_file.864.EDL.1` | delete the else branch at line 864 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.866.AIM.200` | write_rejected is cleared only by an accepted transaction that wrote a live threshold (TRIP/MAX), not by an accepted S_OFF-only write | 35:survived |  |
| `reg_file.866.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.866.SDL.1` | delete 'write_rejected <= 1'b0;' | 35:killed | a_write_rejected_matches_decision, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.AIM.275` | TRIP_RUN is committed only in S_OFF, as if it were an S_OFF-only register, though it is safe to change live | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.AIM.36` | trip_run is committed through the soft-start clamp (WINDOW_SS) instead of the run-window clamp | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, random_walk |
| `reg_file.868.AIM.364` | trip_run is also committed when only TRIP_SS was written, from a stale TRIP_RUN temp | 35:survived |  |
| `reg_file.868.BSL.1` | temp_dirty[0] -> [1] | 35:killed | threshold_writes_through_model, random_walk |
| `reg_file.868.CND.1` | if (temp_dirty[0]) -> if (!(...)) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.CSK.1` | if (temp_dirty[0]) -> if (1'b1): always taken | 35:survived |  |
| `reg_file.868.SDL.1` | delete 'trip_run <= clamp_trip_run (temp_trip_run);' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.SIB.1` | assigns to trip_ss instead of trip_run | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.868.SIB.2` | temp_trip_run -> temp_trip_ss | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.STK.1` | trip_run stuck at all-zeros (was 'clamp_trip_run (temp_trip_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.STK.2` | trip_run stuck at all-ones (was 'clamp_trip_run (temp_trip_run)') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.868.VNG.1` | trip_run inverted (was 'clamp_trip_run (temp_trip_run)') | 35:killed | a_thresholds_in_safe_range, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.869.AIM.21` | trip_ss is committed through the run-window clamp (WINDOW_RUN) instead of the soft-start clamp (WINDOW_SS) | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.869.AIM.321` | TRIP_SS is committed only in S_OFF, treated like an S_OFF-only register though it is safe to change live | 35:killed | threshold_writes_through_model, random_walk |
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
| `reg_file.870.AIM.363` | max_strikes is also committed when only MAX_ON was written, from a stale MAX_STRIKES temp | 35:survived |  |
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
| `reg_file.872.BSL.1` | temp_dirty[7] -> [6] | 35:killed | a_only_written_thresholds_change, random_walk |
| `reg_file.872.BSL.2` | temp_dirty[7] -> [8] | 35:killed | threshold_writes_through_model |
| `reg_file.872.CND.1` | if (temp_dirty[7]) -> if (!(...)) | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.CSK.1` | if (temp_dirty[7]) -> if (1'b1): always taken | 35:killed | a_only_written_thresholds_change, threshold_writes_through_model, random_walk |
| `reg_file.872.SDL.1` | delete 'cycles_per_step <= clamp_cyc_step (temp_cyc_step);' | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.STK.1` | cycles_per_step stuck at all-zeros (was 'clamp_cyc_step (temp_cyc_step)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.STK.2` | cycles_per_step stuck at all-ones (was 'clamp_cyc_step (temp_cyc_step)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.872.VNG.1` | cycles_per_step inverted (was 'clamp_cyc_step (temp_cyc_step)') | 35:killed | a_thresholds_in_safe_range, a_off_only_registers, threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.873.AIM.361` | hiccup_base is also committed whenever a clean_run_target write is accepted, from stale hiccup temps | 35:survived |  |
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
| `reg_file.909.SDL.1` | delete 'scratch_pending <= 1'b0;' | 35:survived |  |
| `reg_file.909.SIB.1` | assigns to en_pending instead of scratch_pending | 35:survived |  |
| `reg_file.910.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.910.SDL.1` | delete 'disable_armed <= 1'b0;' | 35:survived |  |
| `reg_file.910.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived |  |
| `reg_file.911.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.911.SDL.1` | delete 'unlock_armed <= 1'b0;' | 35:survived |  |
| `reg_file.911.SIB.1` | assigns to disable_armed instead of unlock_armed | 35:survived |  |
| `reg_file.912.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.912.SDL.1` | delete 'en_pending <= 1'b0;' | 35:survived |  |
| `reg_file.912.SIB.1` | assigns to scratch_pending instead of en_pending | 35:survived |  |
| `reg_file.913.CST.1` | 1'b0 -> 1'b1 | 35:survived |  |
| `reg_file.913.SDL.1` | delete 'en_pending_val <= 1'b0;' | 35:survived |  |
| `reg_file.914.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_reset_values, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.914.SDL.1` | delete 'wd_restored <= 1'b0;' | 35:killed | a_reset_values, telemetry_through_model, timestamp_coherent_across_carry +2 |
| `reg_file.918.EDL.1` | delete the else branch at line 918 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.920.AIM.346` | The arm-expiry timer counts only while the converter is enabled, so a key armed while spi_enable is low never times out | 35:survived |  |
| `reg_file.920.AIM.50` | The arm-expiry timer also runs while a CONTROL change is pending, though nothing is armed | 35:survived |  |
| `reg_file.920.BDL.1` | empty the 2-statement body of the if at line 920 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.920.CND.1` | if (disable_armed \|\| unlock_armed) -> if (!(...)) | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.CSK.1` | if (disable_armed \|\| unlock_armed) -> if (1'b0): never taken | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.CSK.2` | if (disable_armed \|\| unlock_armed) -> if (1'b1): always taken | 35:killed | random_walk |
| `reg_file.920.CTD.1` | drop the term 'disable_armed' | 35:survived |  |
| `reg_file.920.CTD.2` | drop the term 'unlock_armed' | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.CTN.1` | negate the term 'disable_armed' | 35:killed | random_walk |
| `reg_file.920.CTN.2` | negate the term 'unlock_armed' | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.LCR.1` | \|\| -> && | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.920.SIB.1` | disable_armed -> unlock_armed | 35:survived |  |
| `reg_file.920.SIB.2` | unlock_armed -> disable_armed | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.AIM.165` | The arm-expiry timer restarts on any write strobe, so bus activity keeps an armed key alive | 35:survived |  |
| `reg_file.922.AOR.1` | + -> - | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.922.CST.1` | 1 -> 0 | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.CST.2` | 1 -> 2 | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.SDL.1` | delete 'arm_timer <= arm_timer + 1;' | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.STK.1` | arm_timer stuck at all-zeros (was 'arm_timer + 1') | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.922.STK.2` | arm_timer stuck at all-ones (was 'arm_timer + 1') | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.922.VNG.1` | arm_timer inverted (was 'arm_timer + 1') | 35:covers | hit 65 SVA covers, the unmutated run 66 |
| `reg_file.924.AIM.205` | The arm-expiry timeout fires when the timer's top bit sets (half the full count) instead of when it is all ones | 35:killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| `reg_file.924.AIM.353` | Arm-expiry timeout fires one clock early, when the timer is 0xFFFE rather than all ones | 35:killed | a_unlock_key_falls_known_ways, arm_key_lapses |
| `reg_file.924.BDL.1` | empty the 2-statement body of the if at line 924 | 35:killed | a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.924.CND.1` | if (&arm_timer) -> if (!(...)) | 35:killed | a_unlock_key_falls_known_ways, a_disable_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.924.CSK.1` | if (&arm_timer) -> if (1'b1): always taken | 35:killed | a_unlock_key_falls_known_ways, a_disable_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.924.RDX.1` | reduction &arm_timer -> \|arm_timer | 35:killed | a_unlock_key_falls_known_ways, a_disable_key_falls_known_ways, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.926.AIM.134` | Arm-expiry timeout disarms only the host disable, leaving the threshold unlock armed | 35:killed | a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.926.AIM.135` | Arm-expiry timeout drops only the threshold unlock, leaving the host disable armed | 35:survived |  |
| `reg_file.926.CST.1` | 0 -> 1 | 35:killed | a_disable_key_rises_only_on_key, a_arm_timer_lapses_keys, arm_key_lapses |
| `reg_file.926.SDL.1` | delete 'disable_armed <= 0;' | 35:survived |  |
| `reg_file.926.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived |  |
| `reg_file.927.AIM.179` | Arm-expiry timeout also discards a pending CONTROL enable/disable intent, which the expiry should not touch | 35:survived |  |
| `reg_file.927.AIM.199` | Arm-expiry timeout also discards a pending SCRATCH write, which the expiry should not touch | 35:survived |  |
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
| `reg_file.947.AIM.338` | A second SCRATCH write in the same transaction is ignored, so the first staged value is committed instead of the last | 35:survived |  |
| `reg_file.947.AIM.39` | A SCRATCH write also lands directly in scratch_r, bypassing the integrity_OK staging | 35:killed | a_live_regs_move_only_on_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.947.SDL.1` | delete 'scratch_temp <= wdata;' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.947.SIB.1` | assigns to scratch_r instead of scratch_temp | 35:killed | a_live_regs_move_only_on_commit, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.947.STK.1` | scratch_temp stuck at all-zeros (was 'wdata') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.947.STK.2` | scratch_temp stuck at all-ones (was 'wdata') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.947.VNG.1` | scratch_temp inverted (was 'wdata') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.948.AIM.252` | A SCRATCH write also cancels a pending CONTROL enable/disable intent staged earlier in the same transaction | 35:survived |  |
| `reg_file.948.AIM.285` | A SCRATCH write also drops an armed host disable, so the key is consumed by an unrelated write | 35:survived |  |
| `reg_file.948.AIM.286` | A SCRATCH write also drops the armed threshold unlock, so the write-access key is consumed by an unrelated write | 35:survived |  |
| `reg_file.948.CST.1` | 1'b1 -> 1'b0 | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.948.SDL.1` | delete 'scratch_pending <= 1'b1;' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.948.SIB.1` | assigns to en_pending instead of scratch_pending | 35:killed | a_pending_disable_needs_key, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.951.AIM.107` | Writing DISABLE_KEY also drops an armed threshold unlock | 35:survived |  |
| `reg_file.951.AIM.110` | The disable key is matched on its upper nibble only | 35:survived |  |
| `reg_file.951.AIM.120` | Writing DISABLE_KEY restarts the shared arm-expiry timer | 35:survived |  |
| `reg_file.951.AIM.140` | The disable key can only be armed while the converter is enabled | 35:survived |  |
| `reg_file.951.AIM.17` | A wrong key written to DISABLE_KEY no longer disarms an already armed disable | 35:survived |  |
| `reg_file.951.AIM.196` | The disable key cannot be armed while a CONTROL enable/disable change is already pending in the same transaction | 35:survived |  |
| `reg_file.951.AIM.211` | The two key addresses arm each other's protection: DISABLE_KEY arms the threshold unlock and WRITE_KEY arms the host disable | 35:killed | a_disable_key_rises_only_on_key, a_unlock_key_rises_only_on_key, threshold_writes_through_model, bank_writeback_while_running +4 |
| `reg_file.951.AIM.238` | A write to DISABLE_KEY also cancels a pending CONTROL enable/disable intent | 35:survived |  |
| `reg_file.951.AIM.258` | The disable key is matched on its lower nibble only | 35:survived |  |
| `reg_file.951.AIM.278` | A disable key written on the same clock the arm-expiry timer saturates loses to the expiry instead of winning | 35:survived |  |
| `reg_file.951.AIM.290` | The disable key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both arm the host disable | 35:survived |  |
| `reg_file.951.AIM.293` | The host-disable key cannot be armed while the threshold unlock is already armed in the same transaction | 35:survived |  |
| `reg_file.951.AIM.306` | Writing DISABLE_KEY clears wd_restored, as if arming a disable were the host re-commanding the veto | 35:killed | a_wd_restored_falls_only_on_host_disable, watchdog_through_model, random_walk |
| `reg_file.951.CID.1` | delete the case item 'ADDR_DISABLE_KEY': it takes the default branch | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.CIS.1` | case labels ADDR_DISABLE_KEY and ADDR_WRITE_KEY swapped | 35:killed | threshold_writes_through_model, bank_writeback_while_running +3 |
| `reg_file.951.ROR.1` | == -> != | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.SDL.1` | delete 'disable_armed <= (wdata == DISABLE_KEY_ID);' | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:killed | a_unlock_key_rises_only_on_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.STK.1` | disable_armed stuck at all-zeros (was '(wdata == DISABLE_KEY_ID)') | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.951.STK.2` | disable_armed stuck at all-ones (was '(wdata == DISABLE_KEY_ID)') | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, random_walk |
| `reg_file.951.VNG.1` | disable_armed inverted (was '(wdata == DISABLE_KEY_ID)') | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.952.AIM.111` | The threshold unlock key is matched on its upper nibble only | 35:survived |  |
| `reg_file.952.AIM.115` | Writing WRITE_KEY restarts the shared arm-expiry timer | 35:survived |  |
| `reg_file.952.AIM.18` | A wrong value written to WRITE_KEY no longer relocks the threshold bank | 35:survived |  |
| `reg_file.952.AIM.191` | The threshold unlock key can only be armed while the supervisor is in S_OFF | 35:killed | threshold_writes_through_model, bank_writeback_while_running +1 |
| `reg_file.952.AIM.239` | A write to WRITE_KEY also cancels a pending CONTROL enable/disable intent | 35:killed | control_writes_through_model |
| `reg_file.952.AIM.259` | The threshold unlock key is matched on its lower nibble only | 35:killed | a_unlock_key_rises_only_on_key, random_walk |
| `reg_file.952.AIM.288` | A WRITE_KEY write on the same clock the arm-expiry timer saturates is dropped instead of winning over the expiry | 35:survived |  |
| `reg_file.952.AIM.291` | The threshold unlock key match ignores bit 7 of the written byte, so the key and its top-bit-flipped twin both unlock the bank | 35:survived |  |
| `reg_file.952.AIM.294` | The threshold unlock key cannot be armed while the host-disable key is already armed in the same transaction | 35:survived |  |
| `reg_file.952.AIM.302` | The threshold unlock key cannot be armed once a CONTROL enable/disable change is already pending in the same transaction | 35:survived |  |
| `reg_file.952.AIM.308` | A write to WRITE_KEY also cancels a pending SCRATCH write staged earlier in the transaction | 35:survived |  |
| `reg_file.952.AIM.315` | The threshold unlock key can only be armed while the host has the converter enabled (spi_enable high) | 35:killed | random_walk |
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
| `reg_file.954.AIM.309` | Any CONTROL write cancels a pending SCRATCH write staged earlier in the same transaction | 35:survived |  |
| `reg_file.954.CID.1` | delete the case item 'ADDR_CONTROL': it takes the default branch | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.956.AIM.151` | With a disable armed, a CONTROL write that has bit 0 set is treated as the armed disable instead of as an enable request | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.956.AIM.202` | A CONTROL enable write is ignored as an enable request when a CONTROL change is already pending in the same transaction, so the first intent stands | 35:survived |  |
| `reg_file.956.AIM.27` | A CONTROL write clearing bit 0 without an armed disable is treated as an enable request | 35:killed | random_walk |
| `reg_file.956.AIM.82` | A CONTROL write is treated as an enable request for any non-zero value, not only when bit 0 is set | 35:survived |  |
| `reg_file.956.BDL.1` | empty the 3-statement body of the if at line 956 | 35:killed | control_writes_through_model, random_walk |
| `reg_file.956.BSL.1` | wdata[0] -> [1] | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.956.CND.1` | if (wdata[0]) -> if (!(...)) | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.956.CSK.1` | if (wdata[0]) -> if (1'b0): never taken | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.956.CSK.2` | if (wdata[0]) -> if (1'b1): always taken | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.958.AIM.142` | An enable write only becomes pending when the converter is currently disabled | 35:survived |  |
| `reg_file.958.AIM.40` | A CONTROL enable write takes effect immediately on spi_enable instead of waiting for integrity_OK | 35:killed | a_enable_moves_known_ways, control_writes_through_model, random_walk |
| `reg_file.958.CST.1` | 1'b1 -> 1'b0 | 35:killed | control_writes_through_model, random_walk |
| `reg_file.958.SDL.1` | delete 'en_pending <= 1'b1;' | 35:killed | control_writes_through_model, random_walk |
| `reg_file.958.SIB.1` | assigns to scratch_pending instead of en_pending | 35:killed | control_writes_through_model, random_walk |
| `reg_file.959.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.959.SDL.1` | delete 'en_pending_val <= 1'b1;' | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.960.AIM.184` | A CONTROL enable write also drops the threshold unlock, not just the disable arming | 35:survived |  |
| `reg_file.960.AIM.356` | wd_restored is cleared by a CONTROL enable write itself, before validation, instead of only by a committed host disable | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.960.CST.1` | 0 -> 1 | 35:killed | a_disable_key_rises_only_on_key, control_writes_through_model, random_walk |
| `reg_file.960.SDL.1` | delete 'disable_armed <= 0;' | 35:survived |  |
| `reg_file.960.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived |  |
| `reg_file.964.AIM.126` | An armed disable is honoured only when the CONTROL write value is exactly zero, not whenever bit 0 is clear | 35:survived |  |
| `reg_file.964.AIM.167` | An armed CONTROL disable is ignored when an enable is already pending in the same transaction, so the earlier enable wins | 35:survived |  |
| `reg_file.964.AIM.190` | An armed CONTROL disable is honoured only while spi_enable is already high | 35:survived |  |
| `reg_file.964.AIM.240` | A host disable through CONTROL is honoured only if the threshold unlock is also armed, not just the disable key | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.AIM.260` | A CONTROL disable is honoured when either the disable key or the threshold unlock key is armed | 35:survived |  |
| `reg_file.964.AIM.289` | A CONTROL disable written on the very clock the arm-expiry timer saturates is not honoured, though the arming was still valid when the write was seen | 35:survived |  |
| `reg_file.964.BDL.1` | empty the 3-statement body of the if at line 964 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.CND.1` | if (disable_armed) -> if (!(...)) | 35:killed | a_pending_disable_needs_key, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.CSK.1` | if (disable_armed) -> if (1'b1): always taken | 35:killed | a_pending_disable_needs_key, control_writes_through_model, random_walk |
| `reg_file.964.EDL.1` | delete the else branch at line 964 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.964.SIB.1` | disable_armed -> unlock_armed | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.966.CST.1` | 1'b1 -> 1'b0 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.966.SDL.1` | delete 'en_pending <= 1'b1;' | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.966.SIB.1` | assigns to scratch_pending instead of en_pending | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.967.CST.1` | 1'b0 -> 1'b1 | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.967.SDL.1` | delete 'en_pending_val <= 1'b0;' | 35:survived |  |
| `reg_file.968.AIM.141` | A CONTROL disable that consumes the disable arming also drops the threshold unlock | 35:survived |  |
| `reg_file.968.AIM.168` | An armed CONTROL disable drops spi_enable at the write itself instead of waiting for integrity_OK | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.968.AIM.237` | A CONTROL write that honours the armed disable does not consume the arming at the write, so it stays armed until the transaction ends | 35:survived |  |
| `reg_file.968.AIM.253` | Honouring an armed CONTROL disable also restarts the arm-expiry timer shared with the threshold unlock | 35:survived |  |
| `reg_file.968.CST.1` | 1'b0 -> 1'b1 | 35:survived |  |
| `reg_file.968.SDL.1` | delete 'disable_armed <= 1'b0;' | 35:survived |  |
| `reg_file.968.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived |  |
| `reg_file.971.AIM.164` | A CONTROL write with bit 0 clear and no disable armed cancels a pending enable instead of being silently ignored | 35:survived |  |
| `reg_file.971.AIM.287` | A CONTROL write that is ignored (bit 0 clear, no disable armed) also drops the threshold unlock | 35:survived |  |
| `reg_file.982.AIM.114` | A pending CONTROL enable/disable is applied on txn_abort as well as on integrity_OK | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, control_writes_through_model |
| `reg_file.982.BDL.1` | empty the 2-statement body of the if at line 982 | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.982.CND.1` | if (integrity_OK) -> if (!(...)) | 35:killed | a_live_regs_move_only_on_commit, a_enable_falls_only_on_keyed_disable, write_scratch_read_back, bad_crc_write_rejected +7 |
| `reg_file.982.CSK.1` | if (integrity_OK) -> if (1'b1): always taken | 35:killed | a_live_regs_move_only_on_commit, a_enable_falls_only_on_keyed_disable, write_scratch_read_back, bad_crc_write_rejected +7 |
| `reg_file.984.AIM.171` | The validated commit applies only a pending enable; a pending armed disable is never committed to spi_enable | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.AIM.189` | A pending CONTROL enable/disable is not committed when threshold writes in the same transaction are rejected, as if the rejection covered CONTROL too | 35:killed | control_writes_through_model |
| `reg_file.984.AIM.343` | A host-commanded CONTROL change is not committed while wd_restored is still set, so the first disable after a watchdog release is dropped | 35:killed | watchdog_through_model, random_walk |
| `reg_file.984.AIM.344` | A validated CONTROL enable/disable is not committed while write_rejected is still flagged from an earlier transaction | 35:killed | control_writes_through_model, random_walk |
| `reg_file.984.AIM.351` | A committed host enable is applied only while the physical enable switch is high | 35:killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model |
| `reg_file.984.CND.1` | if (en_pending) -> if (!(...)) | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.984.CSK.1` | if (en_pending) -> if (1'b1): always taken | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.984.SDL.1` | delete 'spi_enable <= en_pending_val;' | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.SIB.1` | en_pending -> en_switch | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.SIB.2` | en_pending -> scratch_pending | 35:killed | a_enable_falls_only_on_keyed_disable, a_enable_moves_known_ways, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.984.STK.1` | spi_enable stuck at all-zeros (was 'en_pending_val') | 35:killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model, random_walk |
| `reg_file.984.STK.2` | spi_enable stuck at all-ones (was 'en_pending_val') | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.984.VNG.1` | spi_enable inverted (was 'en_pending_val') | 35:killed | a_enable_falls_only_on_keyed_disable, control_writes_through_model, watchdog_through_model +1 |
| `reg_file.985.AIM.160` | A validated CONTROL change also commits scratch_temp into SCRATCH even when no SCRATCH write is pending | 35:survived |  |
| `reg_file.985.AIM.178` | A validated SCRATCH write is not committed when a CONTROL enable/disable change is pending in the same transaction | 35:survived |  |
| `reg_file.985.AIM.201` | A validated SCRATCH write is dropped when threshold writes in the same transaction are rejected, as if the rejection covered SCRATCH | 35:survived |  |
| `reg_file.985.AIM.345` | A validated SCRATCH write is not committed while write_rejected is still flagged from an earlier transaction | 35:killed | random_walk |
| `reg_file.985.CND.1` | if (scratch_pending) -> if (!(...)) | 35:killed | write_scratch_read_back, bad_crc_write_rejected |
| `reg_file.985.CSK.1` | if (scratch_pending) -> if (1'b1): always taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.SDL.1` | delete 'scratch_r <= scratch_temp;' | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.SIB.1` | scratch_pending -> en_pending | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.STK.1` | scratch_r stuck at all-zeros (was 'scratch_temp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.STK.2` | scratch_r stuck at all-ones (was 'scratch_temp') | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.985.VNG.1` | scratch_r inverted (was 'scratch_temp') | 35:killed | write_scratch_read_back, bad_crc_write_rejected +1 |
| `reg_file.987.AIM.35` | A SCRATCH write is committed on txn_abort as well as on integrity_OK | 35:killed | a_live_regs_move_only_on_commit, bad_crc_write_rejected, scratch_through_model +3 |
| `reg_file.988.BDL.1` | empty the 5-statement body of the if at line 988 | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.988.CND.1` | if (txn_abort \|\| integrity_OK) -> if (!(...)) | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.CSK.1` | if (txn_abort \|\| integrity_OK) -> if (1'b1): always taken | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.CTD.1` | drop the term 'txn_abort' | 35:killed | a_no_state_survives_transaction, bad_crc_write_rejected, scratch_through_model +6 |
| `reg_file.988.CTD.2` | drop the term 'integrity_OK' | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.988.CTN.1` | negate the term 'txn_abort' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.CTN.2` | negate the term 'integrity_OK' | 35:killed | write_scratch_read_back, bad_crc_write_rejected +5 |
| `reg_file.988.LCR.1` | \|\| -> && | 35:killed | a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.990.AIM.303` | A DISABLE_KEY write on the same clock as the end-of-transaction clear wins over the clear, so the disable arming survives the transaction that should consume it | 35:survived |  |
| `reg_file.990.AIM.71` | The disable arming is consumed only by a validated transaction; an aborted transaction leaves the disable key armed | 35:survived |  |
| `reg_file.990.CST.1` | 1'b0 -> 1'b1 | 35:killed | a_disable_key_rises_only_on_key, a_no_state_survives_transaction, write_scratch_read_back, bad_crc_write_rejected +6 |
| `reg_file.990.SDL.1` | delete 'disable_armed <= 1'b0;' | 35:survived |  |
| `reg_file.990.SIB.1` | assigns to unlock_armed instead of disable_armed | 35:survived |  |
| `reg_file.991.AIM.139` | The threshold unlock key is consumed only by a transaction that staged a threshold, so a key-only transaction leaves it armed | 35:survived |  |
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
| `reg_file.1003.AIM.136` | Watchdog release of the veto is deferred while a CONTROL change is pending | 35:survived |  |
| `reg_file.1003.AIM.307` | The watchdog release of the veto is skipped on the clock a bad-CRC write aborts | 35:survived |  |
| `reg_file.1003.AIM.33` | A committing CONTROL write takes priority over the watchdog release on the same clock | 35:survived |  |
| `reg_file.1003.BDL.1` | empty the 2-statement body of the if at line 1003 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1003.CND.1` | if (wd_expired) -> if (!(...)) | 35:killed | a_wd_restored_rises_only_on_expiry, idle_bus_after_reset, read_identity_register +6 |
| `reg_file.1003.CSK.1` | if (wd_expired) -> if (1'b1): always taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.1003.SIB.1` | wd_expired -> wd_restored | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.1005.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1005.SDL.1` | delete 'spi_enable <= 1'b1;' | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1006.AIM.137` | A watchdog release also discards a pending CONTROL enable/disable intent | 35:survived |  |
| `reg_file.1006.AIM.158` | A watchdog release of the veto also drops an armed host disable | 35:survived |  |
| `reg_file.1006.AIM.159` | A watchdog release of the veto also drops an armed threshold unlock | 35:survived |  |
| `reg_file.1006.AIM.241` | A watchdog release of the veto also discards a pending SCRATCH write | 35:survived |  |
| `reg_file.1006.AIM.247` | A watchdog release of the veto also restarts the shared arm-expiry timer | 35:survived |  |
| `reg_file.1006.AIM.263` | The watchdog release records wd_restored only when no CONTROL change is pending, and clears it otherwise | 35:survived |  |
| `reg_file.1006.AIM.355` | A watchdog release is not recorded in wd_restored when a host enable is already pending, as if the host had re-enabled it | 35:survived |  |
| `reg_file.1006.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1006.SDL.1` | delete 'wd_restored <= 1'b1;' | 35:killed | a_watchdog_restores, watchdog_through_model, random_walk |
| `reg_file.1012.AIM.103` | wd_restored is cleared by any validated write, not only by a host-commanded disable | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.1012.AIM.123` | On the clock the watchdog releases the veto, a committing host disable no longer clears wd_restored | 35:survived |  |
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
| `reg_file.1013.AIM.182` | A physical enable-switch rise also drops an armed host disable | 35:survived |  |
| `reg_file.1013.AIM.183` | A physical enable-switch rise also drops an armed threshold unlock | 35:survived |  |
| `reg_file.1013.AIM.20` | Physical enable-switch rise is ignored while a CONTROL write is pending | 35:survived |  |
| `reg_file.1013.AIM.32` | A host disable committing on the same clock beats the physical enable-switch rise | 35:survived |  |
| `reg_file.1013.AIM.327` | A physical enable-switch rise is ignored while a host disable is armed | 35:survived |  |
| `reg_file.1013.AIM.34` | wd_restored is also cleared by the physical enable-switch rise | 35:killed | a_wd_restored_falls_only_on_host_disable, random_walk |
| `reg_file.1013.AIM.342` | A physical enable-switch rise also discards a pending SCRATCH write, which it should not touch | 35:survived |  |
| `reg_file.1013.AIM.73` | A physical enable-switch rise also cancels a pending host CONTROL change instead of leaving it to commit | 35:survived |  |
| `reg_file.1013.CND.1` | if (en_switch_rise) -> if (!(...)) | 35:killed | control_writes_through_model, watchdog_through_model +1 |
| `reg_file.1013.CSK.1` | if (en_switch_rise) -> if (1'b1): always taken | 35:lint | make lint: UNUSEDSIGNAL |
| `reg_file.1013.CST.1` | 1'b1 -> 1'b0 | 35:killed | a_switch_wins, a_enable_falls_only_on_keyed_disable, control_writes_through_model, random_walk |
| `reg_file.1013.SDL.1` | delete 'spi_enable <= 1'b1;' | 35:killed | a_switch_wins, control_writes_through_model |
