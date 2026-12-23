# Shadow model of `reg_file` - 2026-12-21 - commit 68c3366

Scratch run: `2026-12-21_015625_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 8, 20000 clocks each, 1600133 values compared, 157 left undefined (None), 65.2 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | not_modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | modelled |
| C7 | description | modelled |
| C8 | description | modelled |
| C9 | description | modelled |
| C10 | description | modelled |
| C11 | description | modelled |
| C12 | description | modelled |
| C13 | description | modelled |
| C14 | description | modelled |
| C15 | description | modelled |
| C16 | description | modelled |
| C17 | description | modelled |
| C18 | description | modelled |
| C19 | description | modelled |
| C20 | description | modelled |
| C21 | description | modelled |
| C22 | description | modelled |
| C23 | description | modelled |
| C24 | description | modelled |
| C25 | description | modelled |
| C26 | description | modelled |
| C27 | description | modelled |
| C28 | description | modelled |
| C29 | description | modelled |
| C30 | description | modelled |
| C31 | description | modelled |
| C32 | description | modelled |
| C33 | description | modelled |
| C34 | description | modelled |
| C35 | description | modelled |
| C36 | description | modelled |
| C37 | description | modelled |
| C38 | description | modelled |
| C39 | description | modelled |
| C40 | description | modelled |
| C41 | description | modelled |
| C42 | description | modelled |
| C43 | description | modelled |
| C44 | description | modelled |
| C45 | description | modelled |
| C46 | description | modelled |
| C47 | description | modelled |
| C48 | description | modelled |
| C49 | description | modelled |
| C50 | description | modelled |
| C51 | param:PMIC_ID | modelled |
| C52 | param:VERSION_ID | modelled |
| C53 | param:DISABLE_KEY_ID | modelled |
| C54 | param:WRITE_ACCESS_KEY_ID | modelled |
| C55 | param:ARM_TIMEOUT_W | modelled |
| C56 | port:rd_first | modelled |
| C57 | port:integrity_OK | modelled |
| C58 | port:txn_abort | modelled |
| C59 | port:sup_state | modelled |
| C60 | port:pgood | modelled |
| C61 | port:latch_state | modelled |
| C62 | port:en_switch | modelled |
| C63 | port:en_switch_rise | modelled |
| C64 | port:cp_state | modelled |
| C65 | port:otp_state | modelled |
| C66 | port:uvlo_state | modelled |
| C67 | port:strike_level | modelled |
| C68 | port:duty_count | modelled |
| C69 | port:prev_period | modelled |
| C70 | port:fault_count_run | modelled |
| C71 | port:fault_count_ss | modelled |
| C72 | port:fault_reg | modelled |
| C73 | port:fault_time | modelled |
| C74 | port:timestamp_ms | modelled |
| C75 | port:hiccup_base | modelled |
| C76 | port:fault_reg_read_done | modelled |

- C1: "Register map for the PMIC supervisor." - A title.

- C2: "Presents a byte-addressable view of supervisor status to a host, and holds the writable control bits and protection thresholds.." - rdata is the byte at addr (C3-C31); the control and threshold registers are the model's state and outputs.

- C3: "Every address not listed reads 0x00 and ignores writes: 0x04-0x0F, 0x17, 0x21-0x3F, 0x42-0x4E, 0x5B-0x7F." - read() returns 0 for every unlisted address; write() does nothing there.

- C4: "R = read only (writes ignored)." - write() acts only at 0x03, 0x40, 0x41, 0x4F and 0x50-0x5A.

- C5: "Multi-byte values are little endian (byte 0 = bits 7:0); narrow fields read zero-extended." - Byte i of a multi-byte value is (value >> 8i) & 0xFF; narrow fields are returned as unsigned values.

- C6: "0x00 PMIC_ID R - PMIC_ID parameter (0xB5)" - rdata = PMIC_ID parameter at 0x00.

- C7: "0x01 VERSION R - VERSION_ID parameter (0x01)" - rdata = VERSION_ID parameter at 0x01.

- C8: "0x02 CAPABILITY R - 0x3D" - rdata = 0x3D at 0x02.

- C9: "0x03 SCRATCH RW 0x00 last committed SCRATCH write" - scratch: 0 in reset, takes the staged byte at a commit; read at 0x03.

- C10: "0x10 STATUS R - {write_rejected, disable_armed, spi_enable, en_switch, latch_state, pgood, sup_state[1:0]}" - rdata = write_rejected<<7 | disable_armed<<6 | spi_enable<<5 | en_switch<<4 | latch_state<<3 | pgood<<2 | sup_state, from the registers after the edge and the inputs of the clock.

- C11: "0x11 FAULT_FLAGS R - {5'b0, cp_state, otp_state, uvlo_state}" - rdata = cp_state<<2 | otp_state<<1 | uvlo_state.

- C12: "0x12 STRIKE_LEVEL R - strike_level (2 bits)" - rdata = strike_level.

- C13: "0x13 DUTY_COUNT R - duty_count (CNT_W = 8 bits)" - rdata = duty_count.

- C14: "0x14 PREV_PERIOD R - prev_period (8 bits)" - rdata = prev_period.

- C15: "0x15 FCOUNT_RUN R - fault_count_run (5 bits)" - rdata = fault_count_run.

- C16: "0x16 FCOUNT_SS R - fault_count_ss (6 bits)" - rdata = fault_count_ss.

- C17: "0x18-0x1A TIME_0..2 R - timestamp_ms bytes; the live value while rd_first = 1, else timestamp_snap" - rdata = byte of timestamp_ms while rd_first is 1, else byte of timestamp_snap; None until timestamp_snap is first loaded after a reset (its reset value is never stated).

- C18: "0x1B-0x1C BUS_ERR_L/H R 0x0000 bus_err_count" - rdata = low / high byte of bus_err_count.

- C19: "0x1D FAULT_CAUSE R - fault_reg (5 bits)" - rdata = fault_reg.

- C20: "0x1E-0x20 FTIME_0..2 R - fault_time bytes" - rdata = byte 0..2 of fault_time.

- C21: "0x40 DISABLE_KEY RW* 0 {7'b0, disable_armed}" - rdata = disable_armed.

- C22: "0x41 CONTROL RW* 0x01 {4'b0, wd_restored, en_pending, disable_armed, spi_enable}" - rdata = wd_restored<<3 | en_pending<<2 | disable_armed<<1 | spi_enable, reset 0x01. en_pending is 1 with an enable pending and 0 with nothing pending; with a disable pending the contract's en_pending can be read as the pending flag (1) or the pending value (0), so the byte is None then.

- C23: "0x4F WRITE_KEY RW* 0 {7'b0, unlock_armed}" - rdata = unlock_armed.

- C24: "0x50 TRIP_RUN RW 12 trip_run, clamp 1..WINDOW_RUN (16)" - trip_run: reset 12; a committed write takes clamp(byte, 1, 16); read at 0x50 and on its port.

- C25: "0x51 TRIP_SS RW 28 trip_ss, clamp 1..WINDOW_SS (32)" - trip_ss: reset 28; clamp(byte, 1, 32).

- C26: "0x52 MAX_STRIKES RW 3 max_strikes, clamp 1..3" - max_strikes: reset 3; clamp(byte, 1, 3).

- C27: "0x53 MAX_ON RW 83 max_on_limit, clamp MIN_ON_COUNTS (12)..MAX_ON_COUNTS_DEFAULT (83)" - max_on_limit: reset 83; clamp(byte, 12, 83).

- C28: "0x54-0x56 HICCUP_0..2 RW# 250000 hiccup_base (20 bits), clamp (0x03D090) 50000..1000000 (1 ms..20 ms)" - hiccup_base: reset 250000; a committed group (all three bytes) takes clamp(b0 | b1<<8 | b2<<16, 50000, 1000000); read byte by byte at 0x54-0x56.

- C29: "0x57 CYC_PER_STEP RW# 16 cycles_per_step, clamp 1..64" - cycles_per_step: reset 16; clamp(byte, 1, 64).

- C30: "0x58-0x5A CLEAN_RUN_0..2 RW# 450000 clean_run_target (19 bits), clamp (0x06DDD0) 45000..524287 (2^19 - 1)" - clean_run_target: reset 450000; a committed group takes clamp(b0 | b1<<8 | b2<<16, 45000, 524287).

- C31: "RW* = read value is state, not the byte written (see below)." - 0x40, 0x41 and 0x4F read the key and control state (C21-C23), never the byte written.

- C32: "RW# = S_OFF-only: changeable only while sup_state == S_OFF." - As C43: outside S_OFF a commit that would change HICCUP, CYC_PER_STEP or CLEAN_RUN rejects the whole set.

- C33: "Reset 1 for spi_enable; 0 for write_rejected, wd_restored, keys." - reset_state(): spi_enable 1, write_rejected, wd_restored and both keys 0.

- C34: "sup_state encoding (pmic_types_pkg::state_t): S_OFF = 2'b00, S_SS = 2'b01, S_RUN = 2'b10, S_HICCUP = 2'b11." - S_OFF is sup_state 0.

- C35: "Read: rdata is combinational from addr - no strobe, no latency." - rdata is computed in each step from that clock's addr (and inputs) and the registers as they stand after the edge.

- C36: "Reads have no side effect except: at a clk edge with rd_first = 1, timestamp_snap <= timestamp_ms; and fault_reg_read_done = rd_byte_done && (addr == 0x20), combinational (clears the fault record in fault_cause once its top byte has been read)." - snap = timestamp_ms at an edge with rd_first 1; fault_reg_read_done = rd_byte_done and addr == 0x20 of the same clock.

- C37: "Write, step 1 - at a clk edge with wr_en = 1, wdata is staged by addr: SCRATCH -> scratch_temp; 0x50-0x5A -> a temp byte and its dirty bit; CONTROL -> en_pending (below)." - write(): 0x03 stages scratch_temp and scratch_pending; 0x50-0x5A stage a temp byte and set its dirty bit; 0x41 sets the pending CONTROL value (C39).

- C38: "The KEY addresses act at once: disable_armed / unlock_armed <= (wdata == DISABLE_KEY_ID 0xD1 / WRITE_ACCESS_KEY_ID 0xA7), so a wrong byte disarms." - A write at 0x40 / 0x4F sets disable_armed / unlock_armed to (wdata == the key parameter) at that edge.

- C39: "CONTROL write uses bit 0 only: 1 = pending enable (no key needed; also disarms the disable key); 0 = pending disable only if disable_armed, which it consumes; 0 with no arm is ignored." - bit 0 = 1: pending enable, disable_armed 0; bit 0 = 0 with disable_armed: pending disable, disable_armed 0; bit 0 = 0 without: nothing changes.

- C40: "Step 2 - at a clk edge with integrity_OK = 1 the staged values commit (visible from the next cycle)." - commit() at an edge with integrity_OK; the new values are returned by that step. A write at the same edge is never placed by the contract, so it is kept staged-and-committed, lost, or staged after the clear; with txn_abort also high the commit is kept done and not done. Outputs that differ are None.

- C41: "At integrity_OK OR txn_abort every dirty bit, scratch_pending, en_pending, disable_armed and unlock_armed is cleared, so a key lives for one frame: unlock_armed must still be 1 when integrity_OK arrives (a frame from 0x4F auto-increments into 0x50), and disable_armed must already be 1 when CONTROL is written (0x40 then 0x41)." - clear() after the commit at integrity_OK and at txn_abort; the threshold commit tests unlock_armed as it stands before the edge.

- C42: "arm_timer counts every clk while either key is armed and disarms both 2^ARM_TIMEOUT_W clks after it started." - The timer starts at the edge that arms a key with neither armed before, counts each edge while either stays armed, stops when neither is, and disarms both 2^ARM_TIMEOUT_W edges after its start. Which edge is the last is not exact, so one clock either side is kept, and a key write or a commit at that edge is kept on either side of the expiry; outputs that differ are None.

- C43: "Threshold commit (only when the frame wrote a threshold): the whole set is rejected - nothing changes, write_rejected <= 1 - if unlock_armed is 0 at the commit, or a HICCUP or CLEAN_RUN group was written partly (all three bytes or none), or sup_state != S_OFF and the RAW staged CYC_PER_STEP / HICCUP / CLEAN_RUN value differs from the live value (rewriting the present value is allowed in any state)." - commit(): with any dirty bit set, reject when unlock_armed is 0, when 0x54-0x56 or 0x58-0x5A are dirty in part, or when sup_state != 0 and a dirty CYC_PER_STEP byte or complete HICCUP / CLEAN_RUN group differs, unclamped, from the live value; a reject sets write_rejected and changes no threshold.

- C44: "Otherwise each written register takes its clamped value and write_rejected <= 0." - Each dirty register (each complete group) takes its clamped value; write_rejected 0.

- C45: "Clamps saturate, never reject." - clamp() saturates.

- C46: "A frame with no threshold write leaves write_rejected unchanged." - No dirty bit: write_rejected unchanged.

- C47: "spi_enable: takes the pending value at integrity_OK; then the watchdog (while spi_enable = 0 and timestamp_ms - wd_mark >= 5000 ms, 24-bit unsigned: spi_enable <= 1, wd_restored <= 1) and last en_switch_rise (spi_enable <= 1) override." - At integrity_OK a pending enable sets spi_enable 1, a pending disable 0; then, if spi_enable was 0 before the edge and (timestamp_ms - wd_mark) mod 2^24 >= 5000, spi_enable 1 and wd_restored 1; then en_switch_rise sets spi_enable 1.

- C48: "wd_mark follows timestamp_ms every clk while spi_enable = 1 and at each integrity_OK." - wd_mark = timestamp_ms at every edge with spi_enable 1 before the edge, and at every edge with integrity_OK.

- C49: "A committed disable clears wd_restored." - A pending disable committed sets wd_restored 0 (the watchdog, applied after, may set it again).

- C50: "bus_err_count: +1 per txn_abort, saturating at 0xFFFF, reset only by rst_n." - bus_err_count + 1 at each edge with txn_abort, at most 0xFFFF; 0 in reset.

- C51: "PMIC_ID: fixed identifier byte; lets the host confirm it is talking to this device rather than another slave answering on the same select" - As C6.

- C52: "VERSION_ID: {major[3:0], minor[3:0]} revision of the REGISTER MAP, not the RTL." - As C7.

- C53: "DISABLE_KEY_ID: magic byte arming a host-commanded disable" - As C38.

- C54: "WRITE_ACCESS_KEY_ID: magic byte unlocking the threshold bank" - As C38.

- C55: "ARM_TIMEOUT_W: width of the arm expiry counter." - As C42, with the width taken from the parameters (8 in this build).

- C56: "rd_first : first data byte of a read -> triggers snapshot" - As C36.

- C57: "integrity_OK : write transaction passed length check and CRC" - As C40.

- C58: "txn_abort : transaction ended unvalidated -> discard temporary flop data." - As C41 and C50.

- C59: "sup_state: supervisor FSM state. Telemetry, and ALSO the gate on hiccup_base, cycles_per_step and clean_run_target - those never change outside S_OFF (writing back their present value is allowed in any state)" - As C10 and C43.

- C60: "pgood: read at STATUS (0x10) bit 2" - As C10.

- C61: "latch_state: read at STATUS (0x10) bit 3" - As C10.

- C62: "en_switch: read at STATUS (0x10) bit 4" - As C10.

- C63: "en_switch_rise: one-clk pulse; sets spi_enable to 1, overriding all else" - As C47: applied last.

- C64: "cp_state: read at FAULT_FLAGS (0x11) bit 2" - As C11.

- C65: "otp_state: read at FAULT_FLAGS (0x11) bit 1" - As C11.

- C66: "uvlo_state: read at FAULT_FLAGS (0x11) bit 0" - As C11.

- C67: "strike_level: read at 0x12, zero-extended" - As C12.

- C68: "duty_count: read at 0x13" - As C13.

- C69: "prev_period: read at 0x14" - As C14.

- C70: "fault_count_run: read at 0x15, zero-extended" - As C15.

- C71: "fault_count_ss: read at 0x16, zero-extended" - As C16.

- C72: "fault_reg: read at FAULT_CAUSE (0x1D), zero-extended" - As C19.

- C73: "fault_time: read at 0x1E-0x20, low byte first" - As C20.

- C74: "timestamp_ms: free-running millisecond counter; timestamp source for the fault log" - Used by C17, C36, C47 and C48.

- C75: "hiccup_base: strike-level-0 cool-down in clk counts, not milliseconds" - As C28.

- C76: "fault_reg_read_done: Indicated that the fault_register was read" - As C36.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. Every register of the map is modelled with its reset value, staging, commit, clamps, keys, arm timer, watchdog and bus error count, and rdata is computed for every address. The model is a set of candidate states, so the choices the contract leaves open are all kept and an output is returned only where they agree: a write on the same clock as integrity_OK or txn_abort (committed, lost, or kept for the next frame), integrity_OK with txn_abort, the arm timer's last clock (one either side) and its order against a key write or a commit there. CONTROL reads None while a disable is pending (en_pending is both the pending flag and the pending value in the contract), TIME_0..2 read None until timestamp_snap is first loaded after a reset.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
