# reg_file

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_15 (76 clauses); 1 mine_traces runs (9 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- shadow model: 2026-12-21_shadow_model_15 (contract at 68c3366): rtl-systemverilog/telemetry/reg_file.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| reg_file.R001 | none | active | Register map for the PMIC supervisor. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| reg_file.R002 | assertion | active | Presents a byte-addressable view of supervisor status to a host, and holds the writable... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R003 | assertion | active | Every address not listed reads 0x00 and ignores writes: 0x04-0x0F, 0x17, 0x21-0x3F, 0x4... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R004 | assertion | active | R = read only (writes ignored). | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R005 | assertion | active | Multi-byte values are little endian (byte 0 = bits 7:0); narrow fields read zero-extended. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R006 | assertion | active | 0x00 PMIC_ID R - PMIC_ID parameter (0xB5) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R007 | assertion | active | 0x01 VERSION R - VERSION_ID parameter (0x01) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R008 | assertion | active | 0x02 CAPABILITY R - 0x3D | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R009 | assertion | active | 0x03 SCRATCH RW 0x00 last committed SCRATCH write | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R010 | assertion | active | 0x10 STATUS R - {write_rejected, disable_armed, spi_enable, en_switch, latch_state, pgo... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R011 | assertion | active | 0x11 FAULT_FLAGS R - {5'b0, cp_state, otp_state, uvlo_state} | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R012 | assertion | active | 0x12 STRIKE_LEVEL R - strike_level (2 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R013 | assertion | active | 0x13 DUTY_COUNT R - duty_count (CNT_W = 8 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R014 | assertion | active | 0x14 PREV_PERIOD R - prev_period (8 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R015 | assertion | active | 0x15 FCOUNT_RUN R - fault_count_run (5 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R016 | assertion | active | 0x16 FCOUNT_SS R - fault_count_ss (6 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R017 | assertion | active | 0x18-0x1A TIME_0..2 R - timestamp_ms bytes; the live value while rd_first = 1, else tim... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R018 | assertion | active | 0x1B-0x1C BUS_ERR_L/H R 0x0000 bus_err_count | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R019 | assertion | active | 0x1D FAULT_CAUSE R - fault_reg (5 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R020 | assertion | active | 0x1E-0x20 FTIME_0..2 R - fault_time bytes | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R021 | assertion | active | 0x40 DISABLE_KEY RW* 0 {7'b0, disable_armed} | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R022 | assertion | active | 0x41 CONTROL RW* 0x01 {4'b0, wd_restored, en_pending, disable_armed, spi_enable} | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R023 | assertion | active | 0x4F WRITE_KEY RW* 0 {7'b0, unlock_armed} | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R024 | assertion | active | 0x50 TRIP_RUN RW 12 trip_run, clamp 1..WINDOW_RUN (16) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R025 | assertion | active | 0x51 TRIP_SS RW 28 trip_ss, clamp 1..WINDOW_SS (32) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R026 | assertion | active | 0x52 MAX_STRIKES RW 3 max_strikes, clamp 1..3 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R027 | assertion | active | 0x53 MAX_ON RW 83 max_on_limit, clamp MIN_ON_COUNTS (12)..MAX_ON_COUNTS_DEFAULT (83) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R028 | assertion | active | 0x54-0x56 HICCUP_0..2 RW# 250000 hiccup_base (20 bits), clamp (0x03D090) 50000..1000000... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R029 | assertion | active | 0x57 CYC_PER_STEP RW# 16 cycles_per_step, clamp 1..64 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R030 | assertion | active | 0x58-0x5A CLEAN_RUN_0..2 RW# 450000 clean_run_target (19 bits), clamp (0x06DDD0) 45000.... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R031 | assertion | active | RW* = read value is state, not the byte written (see below). | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R032 | assertion | active | RW# = S_OFF-only: changeable only while sup_state == S_OFF. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R033 | assertion | active | Reset 1 for spi_enable; 0 for write_rejected, wd_restored, keys. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R034 | assertion | active | sup_state encoding (pmic_types_pkg::state_t): S_OFF = 2'b00, S_SS = 2'b01, S_RUN = 2'b1... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R035 | assertion | active | Read: rdata is combinational from addr - no strobe, no latency. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R036 | assertion | active | Reads have no side effect except: at a clk edge with rd_first = 1, timestamp_snap <= ti... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R037 | assertion | active | Write, step 1 - at a clk edge with wr_en = 1, wdata is staged by addr: SCRATCH -> scrat... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R038 | assertion | active | The KEY addresses act at once: disable_armed / unlock_armed <= (wdata == DISABLE_KEY_ID... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R039 | assertion | active | CONTROL write uses bit 0 only: 1 = pending enable (no key needed; also disarms the disa... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R040 | assertion | active | Step 2 - at a clk edge with integrity_OK = 1 the staged values commit (visible from the... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R041 | assertion | active | At integrity_OK OR txn_abort every dirty bit, scratch_pending, en_pending, disable_arme... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R042 | assertion | active | arm_timer counts every clk while either key is armed and disarms both 2^ARM_TIMEOUT_W c... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R043 | assertion | active | Threshold commit (only when the frame wrote a threshold): the whole set is rejected - n... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R044 | assertion | active | Otherwise each written register takes its clamped value and write_rejected <= 0. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R045 | assertion | active | Clamps saturate, never reject. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R046 | assertion | active | A frame with no threshold write leaves write_rejected unchanged. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R047 | assertion | active | spi_enable: takes the pending value at integrity_OK; then the watchdog (while spi_enabl... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R048 | assertion | active | wd_mark follows timestamp_ms every clk while spi_enable = 1 and at each integrity_OK. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R049 | assertion | active | A committed disable clears wd_restored. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R050 | assertion | active | bus_err_count: +1 per txn_abort, saturating at 0xFFFF, reset only by rst_n. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R051 | assertion | active | PMIC_ID: fixed identifier byte; lets the host confirm it is talking to this device rath... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R052 | assertion | active | VERSION_ID: {major[3:0], minor[3:0]} revision of the REGISTER MAP, not the RTL. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R053 | assertion | active | DISABLE_KEY_ID: magic byte arming a host-commanded disable | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R054 | assertion | active | WRITE_ACCESS_KEY_ID: magic byte unlocking the threshold bank | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R055 | assertion | active | ARM_TIMEOUT_W: width of the arm expiry counter. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R056 | assertion | active | rd_first : first data byte of a read -> triggers snapshot | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R057 | assertion | active | integrity_OK : write transaction passed length check and CRC | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R058 | assertion | active | txn_abort : transaction ended unvalidated -> discard temporary flop data. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R059 | assertion | active | sup_state: supervisor FSM state. Telemetry, and ALSO the gate on hiccup_base, cycles_pe... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R060 | assertion | active | pgood: read at STATUS (0x10) bit 2 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R061 | assertion | active | latch_state: read at STATUS (0x10) bit 3 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R062 | assertion | active | en_switch: read at STATUS (0x10) bit 4 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R063 | assertion | active | en_switch_rise: one-clk pulse; sets spi_enable to 1, overriding all else | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R064 | assertion | active | cp_state: read at FAULT_FLAGS (0x11) bit 2 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R065 | assertion | active | otp_state: read at FAULT_FLAGS (0x11) bit 1 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R066 | assertion | active | uvlo_state: read at FAULT_FLAGS (0x11) bit 0 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R067 | assertion | active | strike_level: read at 0x12, zero-extended | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R068 | assertion | active | duty_count: read at 0x13 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R069 | assertion | active | prev_period: read at 0x14 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R070 | assertion | active | fault_count_run: read at 0x15, zero-extended | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R071 | assertion | active | fault_count_ss: read at 0x16, zero-extended | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R072 | assertion | active | fault_reg: read at FAULT_CAUSE (0x1D), zero-extended | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R073 | assertion | active | fault_time: read at 0x1E-0x20, low byte first | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R074 | assertion | active | timestamp_ms: free-running millisecond counter; timestamp source for the fault log | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R075 | assertion | active | hiccup_base: strike-level-0 cool-down in clk counts, not milliseconds | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.R076 | assertion | active | fault_reg_read_done: Indicated that the fault_register was read | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reg_file.D001 | assertion | active | A pending enable or disable value exists only with its pending flag: a CONTROL write se... | 0 (1) | 0/0 (1/1) | 0 (8) | 0/0 (11/11) | 0 (0) | - (100%) | - (-) |
| reg_file.D002 | assertion | active | CONTROL bit 3 says the watchdog re-enabled the converter: wd_restored rises only with s... | 0 (1) | 0/0 (1/1) | 0 (3) | 0/0 (10/7) | 0 (0) | - (100%) | - (-) |
| reg_file.D003 | assertion | active | Whenever the bus-silence watchdog expires the converter is re-enabled on the next clock... | 0 (1) | 0/0 (1/1) | 0 (7) | 0/0 (17/14) | 0 (0) | - (100%) | - (-) |
| reg_file.D004 | assertion | active | The staged CYC_PER_STEP byte is written only by a data strobe: with wr_en low it holds ... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| reg_file.D005 | assertion | active | The three staged HICCUP bytes are written only by data strobes: with wr_en low they hol... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| reg_file.D006 | assertion | active | The three staged CLEAN_RUN bytes are written only by data strobes: with wr_en low they ... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| reg_file.D007 | assertion | active | A change of the staged HICCUP bytes always comes with a HICCUP dirty bit, set by the sa... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (5/5) | 0 (0) | - (100%) | - (-) |
| reg_file.D008 | assertion | active | A change of the staged CLEAN_RUN bytes always comes with a CLEAN_RUN dirty bit, set by ... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (5/5) | 0 (0) | - (100%) | - (-) |
| reg_file.D009 | assertion | active | While the converter is enabled the watchdog mark follows the millisecond counter on eve... | 0 (1) | 0/0 (1/1) | 0 (3) | 0/0 (12/12) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### reg_file.R001

`description` - informative, verify by none (shadow not_modelled: A title.)

> Register map for the PMIC supervisor.

Aliases: `shadow:2026-12-21_shadow_model_15:C1`, `shadow:2026-12-18_shadow_model_9:C1`, `shadow:2026-12-18_shadow_model_11:C1`

### reg_file.R002

`description` - functional, verify by assertion (shadow status modelled)

> Presents a byte-addressable view of supervisor status to a host, and holds the writable control bits and protection thresholds..

Aliases: `shadow:2026-12-21_shadow_model_15:C2`, `shadow:2026-12-18_shadow_model_9:C2`, `shadow:2026-12-18_shadow_model_11:C2`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R003

`description` - functional, verify by assertion (shadow status modelled)

> Every address not listed reads 0x00 and ignores writes: 0x04-0x0F, 0x17, 0x21-0x3F, 0x42-0x4E, 0x5B-0x7F.

Aliases: `shadow:2026-12-21_shadow_model_15:C3`, `shadow:2026-12-18_shadow_model_11:C3`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R004

`description` - functional, verify by assertion (shadow status modelled)

> R = read only (writes ignored).

Aliases: `shadow:2026-12-21_shadow_model_15:C4`, `shadow:2026-12-18_shadow_model_11:C4`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R005

`description` - functional, verify by assertion (shadow status modelled)

> Multi-byte values are little endian (byte 0 = bits 7:0); narrow fields read zero-extended.

Aliases: `shadow:2026-12-21_shadow_model_15:C5`, `shadow:2026-12-18_shadow_model_11:C5`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R006

`regmap:0x00` - register, verify by assertion (shadow status modelled)

> 0x00 PMIC_ID R - PMIC_ID parameter (0xB5)

Aliases: `shadow:2026-12-21_shadow_model_15:C6`, `shadow:2026-12-18_shadow_model_11:C6`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R007

`regmap:0x01` - register, verify by assertion (shadow status modelled)

> 0x01 VERSION R - VERSION_ID parameter (0x01)

Aliases: `shadow:2026-12-21_shadow_model_15:C7`, `shadow:2026-12-18_shadow_model_11:C7`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R008

`regmap:0x02` - register, verify by assertion (shadow status modelled)

> 0x02 CAPABILITY R - 0x3D

Aliases: `shadow:2026-12-21_shadow_model_15:C8`, `shadow:2026-12-18_shadow_model_11:C8`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R009

`regmap:0x03` - register, verify by assertion (shadow status modelled)

> 0x03 SCRATCH RW 0x00 last committed SCRATCH write

Aliases: `shadow:2026-12-21_shadow_model_15:C9`, `shadow:2026-12-18_shadow_model_11:C9`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R010

`regmap:0x10` - register, verify by assertion (shadow status modelled)

> 0x10 STATUS R - {write_rejected, disable_armed, spi_enable, en_switch, latch_state, pgood, sup_state[1:0]}

Aliases: `shadow:2026-12-21_shadow_model_15:C10`, `shadow:2026-12-18_shadow_model_11:C10`
Parent: SYS.R042
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R011

`regmap:0x11` - register, verify by assertion (shadow status modelled)

> 0x11 FAULT_FLAGS R - {5'b0, cp_state, otp_state, uvlo_state}

Aliases: `shadow:2026-12-21_shadow_model_15:C11`, `shadow:2026-12-18_shadow_model_11:C11`
Parent: SYS.R043
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R012

`regmap:0x12` - register, verify by assertion (shadow status modelled)

> 0x12 STRIKE_LEVEL R - strike_level (2 bits)

Aliases: `shadow:2026-12-21_shadow_model_15:C12`, `shadow:2026-12-18_shadow_model_11:C12`
Parent: SYS.R044
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R013

`regmap:0x13` - register, verify by assertion (shadow status modelled)

> 0x13 DUTY_COUNT R - duty_count (CNT_W = 8 bits)

Aliases: `shadow:2026-12-21_shadow_model_15:C13`, `shadow:2026-12-18_shadow_model_11:C13`
Parent: SYS.R045
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R014

`regmap:0x14` - register, verify by assertion (shadow status modelled)

> 0x14 PREV_PERIOD R - prev_period (8 bits)

Aliases: `shadow:2026-12-21_shadow_model_15:C14`, `shadow:2026-12-18_shadow_model_11:C14`
Parent: SYS.R046
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R015

`regmap:0x15` - register, verify by assertion (shadow status modelled)

> 0x15 FCOUNT_RUN R - fault_count_run (5 bits)

Aliases: `shadow:2026-12-21_shadow_model_15:C15`, `shadow:2026-12-18_shadow_model_11:C15`
Parent: SYS.R047
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R016

`regmap:0x16` - register, verify by assertion (shadow status modelled)

> 0x16 FCOUNT_SS R - fault_count_ss (6 bits)

Aliases: `shadow:2026-12-21_shadow_model_15:C16`, `shadow:2026-12-18_shadow_model_11:C16`
Parent: SYS.R048
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R017

`regmap:0x18-0x1A` - register, verify by assertion (shadow status modelled)

> 0x18-0x1A TIME_0..2 R - timestamp_ms bytes; the live value while rd_first = 1, else timestamp_snap

Aliases: `shadow:2026-12-21_shadow_model_15:C17`, `shadow:2026-12-18_shadow_model_11:C17`
Parent: SYS.R049
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R018

`regmap:0x1B-0x1C` - register, verify by assertion (shadow status modelled)

> 0x1B-0x1C BUS_ERR_L/H R 0x0000 bus_err_count

Aliases: `shadow:2026-12-21_shadow_model_15:C18`, `shadow:2026-12-18_shadow_model_11:C18`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R019

`regmap:0x1D` - register, verify by assertion (shadow status modelled)

> 0x1D FAULT_CAUSE R - fault_reg (5 bits)

Aliases: `shadow:2026-12-21_shadow_model_15:C19`, `shadow:2026-12-18_shadow_model_11:C19`
Parent: SYS.R050
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R020

`regmap:0x1E-0x20` - register, verify by assertion (shadow status modelled)

> 0x1E-0x20 FTIME_0..2 R - fault_time bytes

Aliases: `shadow:2026-12-21_shadow_model_15:C20`, `shadow:2026-12-18_shadow_model_11:C20`
Parent: SYS.R051
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R021

`regmap:0x40` - register, verify by assertion (shadow status modelled)

> 0x40 DISABLE_KEY RW* 0 {7'b0, disable_armed}

Aliases: `shadow:2026-12-21_shadow_model_15:C21`, `shadow:2026-12-18_shadow_model_11:C21`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R022

`regmap:0x41` - register, verify by assertion (shadow status modelled)

> 0x41 CONTROL RW* 0x01 {4'b0, wd_restored, en_pending, disable_armed, spi_enable}

Aliases: `shadow:2026-12-21_shadow_model_15:C22`, `shadow:2026-12-18_shadow_model_11:C22`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R023

`regmap:0x4F` - register, verify by assertion (shadow status modelled)

> 0x4F WRITE_KEY RW* 0 {7'b0, unlock_armed}

Aliases: `shadow:2026-12-21_shadow_model_15:C23`, `shadow:2026-12-18_shadow_model_11:C23`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R024

`regmap:0x50` - register, verify by assertion (shadow status modelled)

> 0x50 TRIP_RUN RW 12 trip_run, clamp 1..WINDOW_RUN (16)

Aliases: `shadow:2026-12-21_shadow_model_15:C24`, `shadow:2026-12-18_shadow_model_11:C24`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R025

`regmap:0x51` - register, verify by assertion (shadow status modelled)

> 0x51 TRIP_SS RW 28 trip_ss, clamp 1..WINDOW_SS (32)

Aliases: `shadow:2026-12-21_shadow_model_15:C25`, `shadow:2026-12-18_shadow_model_11:C25`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R026

`regmap:0x52` - register, verify by assertion (shadow status modelled)

> 0x52 MAX_STRIKES RW 3 max_strikes, clamp 1..3

Aliases: `shadow:2026-12-21_shadow_model_15:C26`, `shadow:2026-12-18_shadow_model_11:C26`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R027

`regmap:0x53` - register, verify by assertion (shadow status modelled)

> 0x53 MAX_ON RW 83 max_on_limit, clamp MIN_ON_COUNTS (12)..MAX_ON_COUNTS_DEFAULT (83)

Aliases: `shadow:2026-12-21_shadow_model_15:C27`, `shadow:2026-12-18_shadow_model_11:C27`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R028

`regmap:0x54-0x56` - register, verify by assertion (shadow status modelled)

> 0x54-0x56 HICCUP_0..2 RW# 250000 hiccup_base (20 bits), clamp (0x03D090) 50000..1000000 (1 ms..20 ms)

Aliases: `shadow:2026-12-21_shadow_model_15:C28`, `shadow:2026-12-18_shadow_model_11:C28`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R029

`regmap:0x57` - register, verify by assertion (shadow status modelled)

> 0x57 CYC_PER_STEP RW# 16 cycles_per_step, clamp 1..64

Aliases: `shadow:2026-12-21_shadow_model_15:C29`, `shadow:2026-12-18_shadow_model_11:C29`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R030

`regmap:0x58-0x5A` - register, verify by assertion (shadow status modelled)

> 0x58-0x5A CLEAN_RUN_0..2 RW# 450000 clean_run_target (19 bits), clamp (0x06DDD0) 45000..524287 (2^19 - 1)

Aliases: `shadow:2026-12-21_shadow_model_15:C30`, `shadow:2026-12-18_shadow_model_11:C30`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R031

`description` - functional, verify by assertion (shadow status modelled)

> RW* = read value is state, not the byte written (see below).

Aliases: `shadow:2026-12-21_shadow_model_15:C31`, `shadow:2026-12-18_shadow_model_11:C31`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R032

`description` - functional, verify by assertion (shadow status modelled)

> RW# = S_OFF-only: changeable only while sup_state == S_OFF.

Aliases: `shadow:2026-12-21_shadow_model_15:C32`, `shadow:2026-12-18_shadow_model_11:C32`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R033

`description` - functional, verify by assertion (shadow status modelled)

> Reset 1 for spi_enable; 0 for write_rejected, wd_restored, keys.

Aliases: `shadow:2026-12-21_shadow_model_15:C33`, `shadow:2026-12-18_shadow_model_11:C33`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R034

`description` - functional, verify by assertion (shadow status modelled)

> sup_state encoding (pmic_types_pkg::state_t): S_OFF = 2'b00, S_SS = 2'b01, S_RUN = 2'b10, S_HICCUP = 2'b11.

Aliases: `shadow:2026-12-21_shadow_model_15:C34`, `shadow:2026-12-18_shadow_model_11:C34`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R035

`description` - functional, verify by assertion (shadow status modelled)

> Read: rdata is combinational from addr - no strobe, no latency.

Aliases: `shadow:2026-12-21_shadow_model_15:C35`, `shadow:2026-12-18_shadow_model_11:C35`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R036

`description` - functional, verify by assertion (shadow status modelled)

> Reads have no side effect except: at a clk edge with rd_first = 1, timestamp_snap <= timestamp_ms; and fault_reg_read_done = rd_byte_done && (addr == 0x20), combinational (clears the fault record in fault_cause once its top byte has been read).

Aliases: `shadow:2026-12-21_shadow_model_15:C36`, `shadow:2026-12-18_shadow_model_11:C36`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R037

`description` - functional, verify by assertion (shadow status modelled)

> Write, step 1 - at a clk edge with wr_en = 1, wdata is staged by addr: SCRATCH -> scratch_temp; 0x50-0x5A -> a temp byte and its dirty bit; CONTROL -> en_pending (below).

Aliases: `shadow:2026-12-21_shadow_model_15:C37`, `shadow:2026-12-18_shadow_model_11:C37`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R038

`description` - functional, verify by assertion (shadow status modelled)

> The KEY addresses act at once: disable_armed / unlock_armed <= (wdata == DISABLE_KEY_ID 0xD1 / WRITE_ACCESS_KEY_ID 0xA7), so a wrong byte disarms.

Aliases: `shadow:2026-12-21_shadow_model_15:C38`, `shadow:2026-12-18_shadow_model_11:C38`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R039

`description` - functional, verify by assertion (shadow status modelled)

> CONTROL write uses bit 0 only: 1 = pending enable (no key needed; also disarms the disable key); 0 = pending disable only if disable_armed, which it consumes; 0 with no arm is ignored.

Aliases: `shadow:2026-12-21_shadow_model_15:C39`, `shadow:2026-12-18_shadow_model_11:C39`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R040

`description` - functional, verify by assertion (shadow status modelled)

> Step 2 - at a clk edge with integrity_OK = 1 the staged values commit (visible from the next cycle).

Aliases: `shadow:2026-12-21_shadow_model_15:C40`, `shadow:2026-12-18_shadow_model_11:C40`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R041

`description` - functional, verify by assertion (shadow status modelled)

> At integrity_OK OR txn_abort every dirty bit, scratch_pending, en_pending, disable_armed and unlock_armed is cleared, so a key lives for one frame: unlock_armed must still be 1 when integrity_OK arrives (a frame from 0x4F auto-increments into 0x50), and disable_armed must already be 1 when CONTROL is written (0x40 then 0x41).

Aliases: `shadow:2026-12-21_shadow_model_15:C41`, `shadow:2026-12-18_shadow_model_11:C41`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R042

`description` - functional, verify by assertion (shadow status modelled)

> arm_timer counts every clk while either key is armed and disarms both 2^ARM_TIMEOUT_W clks after it started.

Aliases: `shadow:2026-12-21_shadow_model_15:C42`, `shadow:2026-12-18_shadow_model_11:C42`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R043

`description` - functional, verify by assertion (shadow status modelled)

> Threshold commit (only when the frame wrote a threshold): the whole set is rejected - nothing changes, write_rejected <= 1 - if unlock_armed is 0 at the commit, or a HICCUP or CLEAN_RUN group was written partly (all three bytes or none), or sup_state != S_OFF and the RAW staged CYC_PER_STEP / HICCUP / CLEAN_RUN value differs from the live value (rewriting the present value is allowed in any state).

Aliases: `shadow:2026-12-21_shadow_model_15:C43`, `shadow:2026-12-18_shadow_model_11:C43`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R044

`description` - functional, verify by assertion (shadow status modelled)

> Otherwise each written register takes its clamped value and write_rejected <= 0.

Aliases: `shadow:2026-12-21_shadow_model_15:C44`, `shadow:2026-12-18_shadow_model_11:C44`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R045

`description` - functional, verify by assertion (shadow status modelled)

> Clamps saturate, never reject.

Aliases: `shadow:2026-12-21_shadow_model_15:C45`, `shadow:2026-12-18_shadow_model_11:C45`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R046

`description` - functional, verify by assertion (shadow status modelled)

> A frame with no threshold write leaves write_rejected unchanged.

Aliases: `shadow:2026-12-21_shadow_model_15:C46`, `shadow:2026-12-18_shadow_model_11:C46`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R047

`description` - functional, verify by assertion (shadow status modelled)

> spi_enable: takes the pending value at integrity_OK; then the watchdog (while spi_enable = 0 and timestamp_ms - wd_mark >= 5000 ms, 24-bit unsigned: spi_enable <= 1, wd_restored <= 1) and last en_switch_rise (spi_enable <= 1) override.

Aliases: `shadow:2026-12-21_shadow_model_15:C47`, `shadow:2026-12-18_shadow_model_11:C47`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R048

`description` - functional, verify by assertion (shadow status modelled)

> wd_mark follows timestamp_ms every clk while spi_enable = 1 and at each integrity_OK.

Aliases: `shadow:2026-12-21_shadow_model_15:C48`, `shadow:2026-12-18_shadow_model_11:C48`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R049

`description` - functional, verify by assertion (shadow status modelled)

> A committed disable clears wd_restored.

Aliases: `shadow:2026-12-21_shadow_model_15:C49`, `shadow:2026-12-18_shadow_model_11:C49`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R050

`description` - functional, verify by assertion (shadow status modelled)

> bus_err_count: +1 per txn_abort, saturating at 0xFFFF, reset only by rst_n.

Aliases: `shadow:2026-12-21_shadow_model_15:C50`, `shadow:2026-12-18_shadow_model_11:C50`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R051

`param:PMIC_ID` - parameter, verify by assertion (shadow status modelled)

> PMIC_ID: fixed identifier byte; lets the host confirm it is talking to this device rather than another slave answering on the same select

Aliases: `shadow:2026-12-21_shadow_model_15:C51`, `shadow:2026-12-18_shadow_model_9:C3`, `shadow:2026-12-18_shadow_model_11:C51`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R052

`param:VERSION_ID` - parameter, verify by assertion (shadow status modelled)

> VERSION_ID: {major[3:0], minor[3:0]} revision of the REGISTER MAP, not the RTL.

Aliases: `shadow:2026-12-21_shadow_model_15:C52`, `shadow:2026-12-18_shadow_model_9:C4`, `shadow:2026-12-18_shadow_model_11:C52`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R053

`param:DISABLE_KEY_ID` - parameter, verify by assertion (shadow status modelled)

> DISABLE_KEY_ID: magic byte arming a host-commanded disable

Aliases: `shadow:2026-12-21_shadow_model_15:C53`, `shadow:2026-12-18_shadow_model_9:C6`, `shadow:2026-12-18_shadow_model_11:C53`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R054

`param:WRITE_ACCESS_KEY_ID` - parameter, verify by assertion (shadow status modelled)

> WRITE_ACCESS_KEY_ID: magic byte unlocking the threshold bank

Aliases: `shadow:2026-12-21_shadow_model_15:C54`, `shadow:2026-12-18_shadow_model_9:C7`, `shadow:2026-12-18_shadow_model_11:C54`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R055

`param:ARM_TIMEOUT_W` - parameter, verify by assertion (shadow status modelled)

> ARM_TIMEOUT_W: width of the arm expiry counter.

Aliases: `shadow:2026-12-21_shadow_model_15:C55`, `shadow:2026-12-18_shadow_model_9:C8`, `shadow:2026-12-18_shadow_model_11:C55`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R056

`port:rd_first` - interface, verify by assertion (shadow status modelled)

> rd_first : first data byte of a read -> triggers snapshot

Aliases: `shadow:2026-12-21_shadow_model_15:C56`, `shadow:2026-12-18_shadow_model_9:C13`, `shadow:2026-12-18_shadow_model_11:C56`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R057

`port:integrity_OK` - interface, verify by assertion (shadow status modelled)

> integrity_OK : write transaction passed length check and CRC

Aliases: `shadow:2026-12-21_shadow_model_15:C57`, `shadow:2026-12-18_shadow_model_9:C15`, `shadow:2026-12-18_shadow_model_11:C57`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R058

`port:txn_abort` - interface, verify by assertion (shadow status modelled)

> txn_abort : transaction ended unvalidated -> discard temporary flop data.

Aliases: `shadow:2026-12-21_shadow_model_15:C58`, `shadow:2026-12-18_shadow_model_9:C16`, `shadow:2026-12-18_shadow_model_11:C58`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R059

`port:sup_state` - interface, verify by assertion (shadow status modelled)

> sup_state: supervisor FSM state. Telemetry, and ALSO the gate on hiccup_base, cycles_per_step and clean_run_target - those never change outside S_OFF (writing back their present value is allowed in any state)

Aliases: `shadow:2026-12-21_shadow_model_15:C59`, `shadow:2026-12-18_shadow_model_11:C59`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R060

`port:pgood` - interface, verify by assertion (shadow status modelled)

> pgood: read at STATUS (0x10) bit 2

Aliases: `shadow:2026-12-21_shadow_model_15:C60`, `shadow:2026-12-18_shadow_model_11:C60`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R061

`port:latch_state` - interface, verify by assertion (shadow status modelled)

> latch_state: read at STATUS (0x10) bit 3

Aliases: `shadow:2026-12-21_shadow_model_15:C61`, `shadow:2026-12-18_shadow_model_11:C61`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R062

`port:en_switch` - interface, verify by assertion (shadow status modelled)

> en_switch: read at STATUS (0x10) bit 4

Aliases: `shadow:2026-12-21_shadow_model_15:C62`, `shadow:2026-12-18_shadow_model_11:C62`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R063

`port:en_switch_rise` - interface, verify by assertion (shadow status modelled)

> en_switch_rise: one-clk pulse; sets spi_enable to 1, overriding all else

Aliases: `shadow:2026-12-21_shadow_model_15:C63`, `shadow:2026-12-18_shadow_model_11:C63`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R064

`port:cp_state` - interface, verify by assertion (shadow status modelled)

> cp_state: read at FAULT_FLAGS (0x11) bit 2

Aliases: `shadow:2026-12-21_shadow_model_15:C64`, `shadow:2026-12-18_shadow_model_11:C64`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R065

`port:otp_state` - interface, verify by assertion (shadow status modelled)

> otp_state: read at FAULT_FLAGS (0x11) bit 1

Aliases: `shadow:2026-12-21_shadow_model_15:C65`, `shadow:2026-12-18_shadow_model_11:C65`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R066

`port:uvlo_state` - interface, verify by assertion (shadow status modelled)

> uvlo_state: read at FAULT_FLAGS (0x11) bit 0

Aliases: `shadow:2026-12-21_shadow_model_15:C66`, `shadow:2026-12-18_shadow_model_11:C66`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R067

`port:strike_level` - interface, verify by assertion (shadow status modelled)

> strike_level: read at 0x12, zero-extended

Aliases: `shadow:2026-12-21_shadow_model_15:C67`, `shadow:2026-12-18_shadow_model_11:C67`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R068

`port:duty_count` - interface, verify by assertion (shadow status modelled)

> duty_count: read at 0x13

Aliases: `shadow:2026-12-21_shadow_model_15:C68`, `shadow:2026-12-18_shadow_model_11:C68`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R069

`port:prev_period` - interface, verify by assertion (shadow status modelled)

> prev_period: read at 0x14

Aliases: `shadow:2026-12-21_shadow_model_15:C69`, `shadow:2026-12-18_shadow_model_11:C69`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R070

`port:fault_count_run` - interface, verify by assertion (shadow status modelled)

> fault_count_run: read at 0x15, zero-extended

Aliases: `shadow:2026-12-21_shadow_model_15:C70`, `shadow:2026-12-18_shadow_model_11:C70`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R071

`port:fault_count_ss` - interface, verify by assertion (shadow status modelled)

> fault_count_ss: read at 0x16, zero-extended

Aliases: `shadow:2026-12-21_shadow_model_15:C71`, `shadow:2026-12-18_shadow_model_11:C71`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R072

`port:fault_reg` - interface, verify by assertion (shadow status modelled)

> fault_reg: read at FAULT_CAUSE (0x1D), zero-extended

Aliases: `shadow:2026-12-21_shadow_model_15:C72`, `shadow:2026-12-18_shadow_model_11:C72`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R073

`port:fault_time` - interface, verify by assertion (shadow status modelled)

> fault_time: read at 0x1E-0x20, low byte first

Aliases: `shadow:2026-12-21_shadow_model_15:C73`, `shadow:2026-12-18_shadow_model_11:C73`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R074

`port:timestamp_ms` - interface, verify by assertion (shadow status modelled)

> timestamp_ms: free-running millisecond counter; timestamp source for the fault log

Aliases: `shadow:2026-12-21_shadow_model_15:C74`, `shadow:2026-12-18_shadow_model_9:C19`, `shadow:2026-12-18_shadow_model_11:C74`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R075

`port:hiccup_base` - interface, verify by assertion (shadow status modelled)

> hiccup_base: strike-level-0 cool-down in clk counts, not milliseconds

Aliases: `shadow:2026-12-21_shadow_model_15:C75`, `shadow:2026-12-18_shadow_model_9:C21`, `shadow:2026-12-18_shadow_model_11:C75`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.R076

`port:fault_reg_read_done` - interface, verify by assertion (shadow status modelled)

> fault_reg_read_done: Indicated that the fault_register was read

Aliases: `shadow:2026-12-21_shadow_model_15:C76`, `shadow:2026-12-18_shadow_model_9:C24`, `shadow:2026-12-18_shadow_model_11:C76`
Shadow model: 2026-12-21_shadow_model_15 - modelled; contract at 68c3366; 8 seeds x 20000 clocks, 1600133 values compared; 0 divergences

### reg_file.D001

`mined:2026-12-23_mine_traces:M178` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> A pending enable or disable value exists only with its pending flag: a CONTROL write sets en_pending and en_pending_val on the same edge, and every frame end clears both, so en_pending_val is never high alone.

Aliases: `mined:2026-12-23_mine_traces:M178`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_pending_value_needs_pending`
Covers: `reg_file_sva:c_pending_value_needs_pending` 734967
Tests: suite:host_if; through kills: 7 cocotb tests

### reg_file.D002

`mined:2026-12-23_mine_traces:M182` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> CONTROL bit 3 says the watchdog re-enabled the converter: wd_restored rises only with spi_enable on an expiry, and the committed disable that takes spi_enable down clears it on the same edge, so wd_restored is never high while spi_enable is low.

Aliases: `mined:2026-12-23_mine_traces:M182`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_restored_means_enabled`
Covers: `reg_file_sva:c_restored_means_enabled` 867688
Tests: suite:host_if; through kills: 2 cocotb tests

### reg_file.D003

`mined:2026-12-23_mine_traces:M346` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> Whenever the bus-silence watchdog expires the converter is re-enabled on the next clock, whatever else happens on that clock - a committed keyed disable included, which the watchdog overrides by the header's order of precedence (pending value, then watchdog, then switch).

Aliases: `mined:2026-12-23_mine_traces:M346`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_watchdog_always_enables`
Covers: `reg_file_sva:c_watchdog_always_enables` 1
Tests: suite:host_if; through kills: 6 cocotb tests

### reg_file.D004

`mined:2026-12-23_mine_traces:M529` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The staged CYC_PER_STEP byte is written only by a data strobe: with wr_en low it holds on the next clock, so what commits is what the host wrote.

Aliases: `mined:2026-12-23_mine_traces:M529`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_staged_cyc_step_moves_only_on_strobe`
Covers: `reg_file_sva:c_staged_cyc_step_moves_only_on_strobe` 104
Tests: suite:host_if; through kills: 0 cocotb tests

### reg_file.D005

`mined:2026-12-23_mine_traces:M540` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The three staged HICCUP bytes are written only by data strobes: with wr_en low they hold on the next clock, so the commit clamps what the host wrote.

Aliases: `mined:2026-12-23_mine_traces:M540`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_staged_hiccup_moves_only_on_strobe`
Covers: `reg_file_sva:c_staged_hiccup_moves_only_on_strobe` 348
Tests: suite:host_if; through kills: 0 cocotb tests

### reg_file.D006

`mined:2026-12-23_mine_traces:M542` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The three staged CLEAN_RUN bytes are written only by data strobes: with wr_en low they hold on the next clock, so the commit clamps what the host wrote.

Aliases: `mined:2026-12-23_mine_traces:M542`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_staged_clean_run_moves_only_on_strobe`
Covers: `reg_file_sva:c_staged_clean_run_moves_only_on_strobe` 254
Tests: suite:host_if; through kills: 0 cocotb tests

### reg_file.D007

`mined:2026-12-23_mine_traces:M571` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> A change of the staged HICCUP bytes always comes with a HICCUP dirty bit, set by the same strobe, so the all-three-bytes rule and the commit see every staged byte.

Aliases: `mined:2026-12-23_mine_traces:M571`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_staged_hiccup_change_is_marked`
Covers: `reg_file_sva:c_staged_hiccup_change_is_marked` 348
Tests: suite:host_if; through kills: 1 cocotb tests

### reg_file.D008

`mined:2026-12-23_mine_traces:M572` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> A change of the staged CLEAN_RUN bytes always comes with a CLEAN_RUN dirty bit, set by the same strobe, so the all-three-bytes rule and the commit see every staged byte.

Aliases: `mined:2026-12-23_mine_traces:M572`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_staged_clean_run_change_is_marked`
Covers: `reg_file_sva:c_staged_clean_run_change_is_marked` 254
Tests: suite:host_if; through kills: 1 cocotb tests

### reg_file.D009

`mined:2026-12-23_mine_traces:M976` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> While the converter is enabled the watchdog mark follows the millisecond counter on every clock, so a veto's 5000 ms timeout is measured from the moment the veto is applied.

Aliases: `mined:2026-12-23_mine_traces:M976`
Assertions (imported, unconfirmed unless marked): `reg_file_sva:a_mark_follows_time_while_enabled`
Covers: `reg_file_sva:c_mark_follows_time_while_enabled` 51
Tests: suite:host_if; through kills: 2 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_arm_lapse_takes_only_keys` | assertion | gap_closure |  | 11 | **none** |
| `a_arm_timer_counts_while_armed` | assertion | gap_closure |  | 15 | **none** |
| `a_arm_timer_idle_without_key` | assertion | gap_closure |  | 5 | **none** |
| `a_arm_timer_lapses_keys` | assertion | handwritten |  | 9 | **none** |
| `a_bus_err_bytes_read_back` | assertion | gap_closure |  | 16 | **none** |
| `a_bus_err_counts_one` | assertion | handwritten |  | 17 | **none** |
| `a_bus_err_moves_only_on_abort` | assertion | handwritten |  | 14 | **none** |
| `a_bus_err_saturates` | assertion | handwritten |  | 1 | **none** |
| `a_clean_run_clamped` | assertion | gap_closure |  | 42 | **none** |
| `a_commit_at_saturation_accepted` | assertion | gap_closure |  | 1 | **none** |
| `a_control_bits_by_source` | assertion | gap_closure |  | 20 | **none** |
| `a_control_clear_bit_ignored_without_key` | assertion | gap_closure |  | 10 | **none** |
| `a_control_disable_write_keyed` | assertion | gap_closure |  | 17 | **none** |
| `a_control_enable_write_pends` | assertion | gap_closure |  | 16 | **none** |
| `a_control_flag_bits` | assertion | gap_closure |  | 21 | **none** |
| `a_control_write_keeps_write_key` | assertion | gap_closure |  | 3 | **none** |
| `a_control_write_spends_disable_key` | assertion | gap_closure |  | 15 | **none** |
| `a_cyc_step_clamped_full_width` | assertion | gap_closure |  | 48 | **none** |
| `a_dirty_is_what_was_written` | assertion | gap_closure |  | 117 | **none** |
| `a_disable_honoured_at_saturation` | assertion | gap_closure |  | 1 | **none** |
| `a_disable_key_arms` | assertion | gap_closure |  | 9 | **none** |
| `a_disable_key_falls_known_ways` | assertion | handwritten |  | 2 | **none** |
| `a_disable_key_rises_only_on_key` | assertion | handwritten |  | 12 | **none** |
| `a_disable_key_wins_at_saturation` | assertion | gap_closure |  | 1 | **none** |
| `a_disable_key_write_keeps_control_pending` | assertion | gap_closure |  | 1 | **none** |
| `a_enable_falls_only_on_keyed_disable` | assertion | handwritten |  | 8 | **none** |
| `a_enable_moves_known_ways` | assertion | handwritten |  | 14 | **none** |
| `a_fault_clear_exact` | assertion | handwritten |  | 16 | **none** |
| `a_fault_clear_on_first_byte` | assertion | gap_closure |  | 0 | **none** |
| `a_hiccup_clamped_full_width` | assertion | gap_closure |  | 37 | **none** |
| `a_honoured_disable_keeps_write_key_and_timer` | assertion | gap_closure |  | 2 | **none** |
| `a_honoured_disable_replaces_enable` | assertion | gap_closure |  | 2 | **none** |
| `a_identity_bytes` | assertion | handwritten |  | 29 | **none** |
| `a_key_readbacks` | assertion | gap_closure |  | 16 | **none** |
| `a_live_regs_move_only_on_commit` | assertion | handwritten |  | 11 | **none** |
| `a_mark_follows_time_while_enabled` | assertion | trace_mined |  | 12 |  (reg_file.D009) |
| `a_max_strikes_ceiling` | assertion | handwritten |  | 0 | **none** |
| `a_multibyte_whole_or_nothing` | assertion | handwritten |  | 28 | **none** |
| `a_no_key_no_change` | assertion | handwritten |  | 10 | **none** |
| `a_no_state_survives_transaction` | assertion | handwritten |  | 37 | **none** |
| `a_off_only_registers` | assertion | handwritten |  | 36 | **none** |
| `a_only_written_thresholds_change` | assertion | handwritten |  | 25 | **none** |
| `a_pending_disable_needs_key` | assertion | handwritten |  | 13 | **none** |
| `a_pending_value_needs_pending` | assertion | trace_mined |  | 11 |  (reg_file.D001) |
| `a_rearm_at_saturation_fresh_timer` | assertion | gap_closure |  | 1 | **none** |
| `a_rejected_commit_changes_nothing` | assertion | handwritten |  | 69 | **none** |
| `a_reset_values` | assertion | handwritten |  | 70 | **none** |
| `a_restored_means_enabled` | assertion | trace_mined |  | 10 |  (reg_file.D002) |
| `a_scratch_commits_latest` | assertion | gap_closure |  | 30 | **none** |
| `a_scratch_holds_without_write` | assertion | gap_closure |  | 1 | **none** |
| `a_scratch_keeps_control_pending` | assertion | gap_closure |  | 1 | **none** |
| `a_scratch_survives_key_and_control_writes` | assertion | gap_closure |  | 2 | **none** |
| `a_snapshot_moves_only_on_rd_first` | assertion | handwritten |  | 4 | **none** |
| `a_snapshot_reset` | assertion | gap_closure |  | 3 | **none** |
| `a_snapshot_takes_live_time` | assertion | handwritten |  | 14 | **none** |
| `a_staged_clean_run_change_is_marked` | assertion | trace_mined |  | 5 |  (reg_file.D008) |
| `a_staged_clean_run_moves_only_on_strobe` | assertion | trace_mined |  | 0 |  (reg_file.D006) |
| `a_staged_cyc_step_moves_only_on_strobe` | assertion | trace_mined |  | 0 |  (reg_file.D004) |
| `a_staged_hiccup_change_is_marked` | assertion | trace_mined |  | 5 |  (reg_file.D007) |
| `a_staged_hiccup_moves_only_on_strobe` | assertion | trace_mined |  | 0 |  (reg_file.D005) |
| `a_status_flag_bits` | assertion | gap_closure |  | 19 | **none** |
| `a_switch_beats_armed_disable_key` | assertion | gap_closure |  | 1 | **none** |
| `a_switch_beats_disable_commit` | assertion | gap_closure |  | 2 | **none** |
| `a_switch_beats_pending_control` | assertion | gap_closure |  | 1 | **none** |
| `a_switch_keeps_pending_control` | assertion | gap_closure |  | 1 | **none** |
| `a_switch_keeps_pending_scratch` | assertion | gap_closure |  | 1 | **none** |
| `a_switch_rise_keeps_keys` | assertion | gap_closure |  | 2 | **none** |
| `a_switch_wins` | assertion | handwritten |  | 5 | **none** |
| `a_thresholds_in_safe_range` | assertion | handwritten |  | 110 | **none** |
| `a_time0_first_byte_live` | assertion | gap_closure |  | 6 | **none** |
| `a_time1_first_byte_live` | assertion | gap_closure |  | 5 | **none** |
| `a_time2_first_byte_live` | assertion | gap_closure |  | 3 | **none** |
| `a_trip_run_clamped_full_width` | assertion | gap_closure |  | 102 | **none** |
| `a_trip_ss_clamped_full_width` | assertion | gap_closure |  | 68 | **none** |
| `a_unlock_key_falls_known_ways` | assertion | handwritten |  | 14 | **none** |
| `a_unlock_key_rises_only_on_key` | assertion | handwritten |  | 7 | **none** |
| `a_unlock_survives_other_writes` | assertion | gap_closure |  | 2 | **none** |
| `a_unmapped_reads_zero` | assertion | handwritten |  | 5 | **none** |
| `a_veto_mark_moves_only_on_write` | assertion | handwritten |  | 9 | **none** |
| `a_veto_write_remarks` | assertion | gap_closure |  | 10 | **none** |
| `a_watchdog_always_enables` | assertion | trace_mined |  | 17 |  (reg_file.D003) |
| `a_watchdog_restores` | assertion | handwritten |  | 23 | **none** |
| `a_watchdog_restores_key_armed` | assertion | gap_closure |  | 2 | **none** |
| `a_watchdog_restores_on_abort_clock` | assertion | gap_closure |  | 1 | **none** |
| `a_watchdog_restores_on_enable_commit` | assertion | gap_closure |  | 0 | **none** |
| `a_watchdog_restores_on_write_clock` | assertion | gap_closure |  | 0 | **none** |
| `a_wd_release_keeps_arm_timer` | assertion | gap_closure |  | 1 | **none** |
| `a_wd_release_keeps_pending_state` | assertion | gap_closure |  | 5 | **none** |
| `a_wd_restored_cleared_by_disable_on_expiry_clock` | assertion | gap_closure |  | 1 | **none** |
| `a_wd_restored_falls_only_on_host_disable` | assertion | handwritten |  | 13 | **none** |
| `a_wd_restored_rises_only_on_expiry` | assertion | handwritten |  | 14 | **none** |
| `a_write_key_arms` | assertion | gap_closure |  | 15 | **none** |
| `a_write_key_keeps_arm_timer` | assertion | gap_closure |  | 1 | **none** |
| `a_write_key_wins_at_saturation` | assertion | gap_closure |  | 1 | **none** |
| `a_write_rejected_matches_decision` | assertion | handwritten |  | 165 | **none** |
| `a_write_rejected_only_at_threshold_commit` | assertion | handwritten |  | 16 | **none** |
| `a_wrong_disable_key_disarms` | assertion | gap_closure |  | 7 | **none** |
| `a_wrong_write_key_relocks` | assertion | gap_closure |  | 6 | **none** |
| `c_abort_with_pending` | cover | handwritten | 65 |  | **none** |
| `c_arm_counts_disable_only` | cover | gap_closure | 40598 |  | **none** |
| `c_arm_counts_other_write` | cover | gap_closure | 4652 |  | **none** |
| `c_arm_counts_veto` | cover | gap_closure | 139206 |  | **none** |
| `c_arm_idle_en_pending` | cover | gap_closure | 955848 |  | **none** |
| `c_arm_lapse` | cover | handwritten | 10 |  | **none** |
| `c_arm_lapse_disable_armed` | cover | gap_closure | 2 |  | **none** |
| `c_arm_lapse_en_pending` | cover | gap_closure | 2 |  | **none** |
| `c_arm_lapse_scratch_pending` | cover | gap_closure | 5 |  | **none** |
| `c_bus_err_counted` | cover | handwritten | 65936 |  | **none** |
| `c_bus_err_high_read` | cover | gap_closure | 3200 |  | **none** |
| `c_bus_err_saturated` | cover | handwritten | 4 |  | **none** |
| `c_clean_alone_not_off` | cover | gap_closure | 1 |  | **none** |
| `c_clean_commit_above_max` | cover | gap_closure | 9 |  | **none** |
| `c_clean_commit_accepted` | cover | gap_closure | 174 |  | **none** |
| `c_clean_commit_below_min` | cover | gap_closure | 11 |  | **none** |
| `c_clean_commit_high_mid` | cover | gap_closure | 4 |  | **none** |
| `c_clean_commit_low_mid` | cover | gap_closure | 22 |  | **none** |
| `c_clear_bit_nokey_nonzero` | cover | gap_closure | 5 |  | **none** |
| `c_clear_bit_nokey_veto` | cover | gap_closure | 8 |  | **none** |
| `c_clear_write_with_write_key` | cover | gap_closure | 11 |  | **none** |
| `c_clear_write_write_key_only` | cover | gap_closure | 7 |  | **none** |
| `c_commit` | cover | handwritten | 743 |  | **none** |
| `c_commit_at_saturation` | cover | gap_closure | 1 |  | **none** |
| `c_commit_both_keys` | cover | gap_closure | 1 |  | **none** |
| `c_commit_control_no_scratch` | cover | gap_closure | 102 |  | **none** |
| `c_commit_disable_key_only` | cover | gap_closure | 3 |  | **none** |
| `c_commit_threshold_no_scratch` | cover | gap_closure | 197 |  | **none** |
| `c_control_disable_only` | cover | gap_closure | 42312 |  | **none** |
| `c_control_disable_pending_hi` | cover | gap_closure | 1200 |  | **none** |
| `c_control_enable_pending_lo` | cover | gap_closure | 1600 |  | **none** |
| `c_control_only_commit` | cover | handwritten | 104 |  | **none** |
| `c_control_pending_only` | cover | gap_closure | 3250 |  | **none** |
| `c_control_scratch_only` | cover | gap_closure | 24485 |  | **none** |
| `c_control_unlock_only` | cover | gap_closure | 3424 |  | **none** |
| `c_cyc_step_commit` | cover | gap_closure | 175 |  | **none** |
| `c_cyc_step_over_low_zero` | cover | gap_closure | 1 |  | **none** |
| `c_disable_armed` | cover | handwritten | 121 |  | **none** |
| `c_disable_honoured_at_saturation` | cover | gap_closure | 1 |  | **none** |
| `c_disable_key_at_saturation` | cover | gap_closure | 1 |  | **none** |
| `c_disable_key_under_veto` | cover | gap_closure | 20 |  | **none** |
| `c_disable_key_with_en_pending` | cover | gap_closure | 6 |  | **none** |
| `c_disable_key_write_with_control_pending` | cover | gap_closure | 15 |  | **none** |
| `c_disable_key_written` | cover | gap_closure | 120 |  | **none** |
| `c_disable_without_key` | cover | handwritten | 126 |  | **none** |
| `c_disable_write_keyed_nonzero` | cover | gap_closure | 5 |  | **none** |
| `c_disable_write_keyed_veto` | cover | gap_closure | 14 |  | **none** |
| `c_enable_write_enabled` | cover | gap_closure | 36 |  | **none** |
| `c_enable_write_high_bits` | cover | gap_closure | 4 |  | **none** |
| `c_enable_write_over_disable` | cover | gap_closure | 2 |  | **none** |
| `c_enable_write_spends_key` | cover | gap_closure | 16 |  | **none** |
| `c_enable_write_veto` | cover | gap_closure | 34 |  | **none** |
| `c_enable_write_with_write_key` | cover | gap_closure | 2 |  | **none** |
| `c_fault_clear_first_byte` | cover | gap_closure | 20 |  | **none** |
| `c_fault_cleared` | cover | handwritten | 548 |  | **none** |
| `c_heartbeat_in_veto` | cover | handwritten | 63 |  | **none** |
| `c_hiccup_commit` | cover | gap_closure | 177 |  | **none** |
| `c_hiccup_last_accepted` | cover | gap_closure | 5 |  | **none** |
| `c_hiccup_over_low_small` | cover | gap_closure | 5 |  | **none** |
| `c_honoured_disable_apart_from_end` | cover | gap_closure | 81 |  | **none** |
| `c_honoured_disable_both_keys` | cover | gap_closure | 4 |  | **none** |
| `c_honoured_disable_nonzero_value` | cover | gap_closure | 2 |  | **none** |
| `c_honoured_disable_over_enable` | cover | gap_closure | 4 |  | **none** |
| `c_honoured_disable_under_veto` | cover | gap_closure | 14 |  | **none** |
| `c_host_disable` | cover | handwritten | 63 |  | **none** |
| `c_in_reset` | cover | handwritten | 625 |  | **none** |
| `c_key_disable_addr_unlock_armed` | cover | gap_closure | 8337 |  | **none** |
| `c_key_write_addr_unlock_armed` | cover | gap_closure | 2625 |  | **none** |
| `c_keyed_clean_without_hiccup` | cover | gap_closure | 9 |  | **none** |
| `c_keyed_commit_trip_run_unwritten` | cover | gap_closure | 11 |  | **none** |
| `c_keyed_commit_trip_ss_no_trip_run` | cover | gap_closure | 1 |  | **none** |
| `c_keyed_max_on_without_strikes` | cover | gap_closure | 2 |  | **none** |
| `c_keyless_clean_alone` | cover | gap_closure | 10 |  | **none** |
| `c_keyless_hiccup_alone` | cover | gap_closure | 6 |  | **none** |
| `c_keyless_max_strikes_alone` | cover | gap_closure | 5 |  | **none** |
| `c_keyless_trip_run_alone` | cover | gap_closure | 73 |  | **none** |
| `c_keyless_writeback` | cover | gap_closure | 16 |  | **none** |
| `c_mark_follows_time_while_enabled` | cover | trace_mined | 51 |  |  (reg_file.D009) |
| `c_max_on_at_ceiling` | cover | handwritten | 178 |  | **none** |
| `c_mixed_set_rejected` | cover | handwritten | 48 |  | **none** |
| `c_off_only_accepted_after_refusal` | cover | gap_closure | 6 |  | **none** |
| `c_off_only_writeback_after_refusal` | cover | gap_closure | 2 |  | **none** |
| `c_partial_clean_no_byte_0` | cover | gap_closure | 2 |  | **none** |
| `c_partial_hiccup_no_byte_0` | cover | gap_closure | 2 |  | **none** |
| `c_pending_value_needs_pending` | cover | trace_mined | 734967 |  |  (reg_file.D001) |
| `c_rearm_at_saturation_disable_key` | cover | gap_closure | 1 |  | **none** |
| `c_rearm_at_saturation_write_key` | cover | gap_closure | 1 |  | **none** |
| `c_refused_from_clear_cyc_step` | cover | gap_closure | 1 |  | **none** |
| `c_refused_from_clear_hiccup` | cover | gap_closure | 1 |  | **none** |
| `c_refused_from_clear_max_on` | cover | gap_closure | 1 |  | **none** |
| `c_refused_from_clear_max_strikes` | cover | gap_closure | 2 |  | **none** |
| `c_refused_from_clear_trip_ss` | cover | gap_closure | 1 |  | **none** |
| `c_rejected_no_key` | cover | handwritten | 167 |  | **none** |
| `c_rejected_not_off` | cover | handwritten | 35 |  | **none** |
| `c_rejected_partial` | cover | handwritten | 10 |  | **none** |
| `c_reset_mid_transaction` | cover | gap_closure | 7 |  | **none** |
| `c_reset_with_stale_snapshot` | cover | gap_closure | 24 |  | **none** |
| `c_restored_means_enabled` | cover | trace_mined | 867688 |  |  (reg_file.D002) |
| `c_scratch_committed` | cover | handwritten | 147 |  | **none** |
| `c_scratch_kept_control` | cover | gap_closure | 69 |  | **none** |
| `c_scratch_kept_disable_key` | cover | gap_closure | 77 |  | **none** |
| `c_scratch_kept_write_key` | cover | gap_closure | 37 |  | **none** |
| `c_scratch_rewritten` | cover | gap_closure | 1 |  | **none** |
| `c_scratch_with_disable_pending` | cover | gap_closure | 6 |  | **none** |
| `c_scratch_with_enable_pending` | cover | gap_closure | 14 |  | **none** |
| `c_snapshot` | cover | handwritten | 2452 |  | **none** |
| `c_staged_clean_run_change_is_marked` | cover | trace_mined | 254 |  |  (reg_file.D008) |
| `c_staged_clean_run_moves_only_on_strobe` | cover | trace_mined | 254 |  |  (reg_file.D006) |
| `c_staged_cyc_step_alone` | cover | gap_closure | 8 |  | **none** |
| `c_staged_cyc_step_moves_only_on_strobe` | cover | trace_mined | 104 |  |  (reg_file.D004) |
| `c_staged_hiccup_1_alone` | cover | gap_closure | 3 |  | **none** |
| `c_staged_hiccup_change_is_marked` | cover | trace_mined | 348 |  |  (reg_file.D007) |
| `c_staged_hiccup_moves_only_on_strobe` | cover | trace_mined | 348 |  |  (reg_file.D005) |
| `c_staged_max_on_alone` | cover | gap_closure | 5 |  | **none** |
| `c_staged_trip_ss_alone` | cover | gap_closure | 5 |  | **none** |
| `c_status_addr` | cover | gap_closure | 892952 |  | **none** |
| `c_status_disable_pending` | cover | gap_closure | 1600 |  | **none** |
| `c_status_enable_pending` | cover | gap_closure | 2800 |  | **none** |
| `c_status_unlock_only` | cover | gap_closure | 9504 |  | **none** |
| `c_switch_on_disable_commit` | cover | gap_closure | 2 |  | **none** |
| `c_switch_pending_disable_veto` | cover | gap_closure | 3 |  | **none** |
| `c_switch_pending_enable_veto` | cover | gap_closure | 2 |  | **none** |
| `c_switch_quiet_pending_control` | cover | gap_closure | 5 |  | **none** |
| `c_switch_quiet_pending_disable` | cover | gap_closure | 3 |  | **none** |
| `c_switch_quiet_pending_scratch` | cover | gap_closure | 3 |  | **none** |
| `c_switch_scratch_and_control` | cover | gap_closure | 2 |  | **none** |
| `c_switch_veto_disable_armed` | cover | gap_closure | 1 |  | **none** |
| `c_switch_while_vetoed` | cover | handwritten | 9 |  | **none** |
| `c_switch_with_disable_key` | cover | gap_closure | 2 |  | **none** |
| `c_switch_with_write_key` | cover | gap_closure | 2 |  | **none** |
| `c_threshold_accepted` | cover | handwritten | 229 |  | **none** |
| `c_time0_first_stale` | cover | gap_closure | 10 |  | **none** |
| `c_time1_first_stale` | cover | gap_closure | 2 |  | **none** |
| `c_time2_first_stale` | cover | gap_closure | 3 |  | **none** |
| `c_trip_run_commit` | cover | gap_closure | 218 |  | **none** |
| `c_trip_run_over_low_zero` | cover | gap_closure | 3 |  | **none** |
| `c_trip_ss_commit` | cover | gap_closure | 189 |  | **none** |
| `c_trip_ss_over_low_zero` | cover | gap_closure | 3 |  | **none** |
| `c_unlock_armed` | cover | handwritten | 303 |  | **none** |
| `c_unlock_kept_disable_key_write` | cover | gap_closure | 17 |  | **none** |
| `c_unlock_kept_scratch_write` | cover | gap_closure | 22 |  | **none** |
| `c_unmapped_read` | cover | handwritten | 1169 |  | **none** |
| `c_veto_abort_stale_mark` | cover | gap_closure | 3 |  | **none** |
| `c_veto_write_after_rejected` | cover | gap_closure | 1 |  | **none** |
| `c_veto_write_rejecting` | cover | gap_closure | 1 |  | **none** |
| `c_veto_write_stale_mark` | cover | gap_closure | 3 |  | **none** |
| `c_watchdog_always_enables` | cover | trace_mined | 1 |  |  (reg_file.D003) |
| `c_wd_expired` | cover | handwritten | 19 |  | **none** |
| `c_wd_expired_disable_key_armed` | cover | gap_closure | 1 |  | **none** |
| `c_wd_expired_disable_pending` | cover | gap_closure | 1 |  | **none** |
| `c_wd_expired_enable_pending` | cover | gap_closure | 1 |  | **none** |
| `c_wd_expired_on_abort_clock` | cover | gap_closure | 1 |  | **none** |
| `c_wd_expired_on_disable_commit` | cover | gap_closure | 1 |  | **none** |
| `c_wd_expired_on_enable_commit` | cover | gap_closure | 1 |  | **none** |
| `c_wd_expired_on_write_clock` | cover | gap_closure | 1 |  | **none** |
| `c_wd_expired_write_key_armed` | cover | gap_closure | 1 |  | **none** |
| `c_wd_release_disable_armed` | cover | gap_closure | 1 |  | **none** |
| `c_wd_release_en_pending` | cover | gap_closure | 2 |  | **none** |
| `c_wd_release_scratch_pending` | cover | gap_closure | 1 |  | **none** |
| `c_wd_release_timer_running` | cover | gap_closure | 2 |  | **none** |
| `c_wd_release_unlock_armed` | cover | gap_closure | 1 |  | **none** |
| `c_wd_restored_cleared` | cover | handwritten | 7 |  | **none** |
| `c_write_key_at_saturation` | cover | gap_closure | 1 |  | **none** |
| `c_write_key_rewritten_late` | cover | gap_closure | 4 |  | **none** |
| `c_write_key_with_disable_pending` | cover | gap_closure | 2 |  | **none** |
| `c_write_key_with_en_pending` | cover | gap_closure | 6 |  | **none** |
| `c_write_key_with_scratch_pending` | cover | gap_closure | 33 |  | **none** |
| `c_writeback_running` | cover | handwritten | 25 |  | **none** |
| `c_writeback_with_change` | cover | handwritten | 23 |  | **none** |
| `c_wrong_disable_key_written` | cover | gap_closure | 85 |  | **none** |
| `c_wrong_key_value` | cover | handwritten | 143 |  | **none** |
| `c_wrong_write_key_relock` | cover | gap_closure | 1 |  | **none** |
| `c_wrong_write_key_written` | cover | gap_closure | 58 |  | **none** |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `reg_file.1099.AIM.303` | accepted | **none** |
| `reg_file.1100.AIM.292` | accepted | **none** |
| `reg_file.1101.AIM.324` | accepted | **none** |
| `reg_file.1103.AIM.323` | accepted | **none** |
| `reg_file.745.AIM.226` | accepted | **none** |
