# spi_slave

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_16 (64 clauses); 1 mine_traces runs (8 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| spi_slave.R001 | none | active | SPI slave front end for the PMIC supervisor. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| spi_slave.R002 | assertion | active | Converts bus transactions into addr / wr_en / wdata / rdata accesses on reg_file. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R003 | assertion | active | Mode 0 (CPOL = 0, CPHA = 0), MSB first, 4-wire: data arrives on MOSI (port sdio_in) and... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R004 | assertion | active | Frames are half duplex - the slave never sends while it receives - the framing of the o... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R005 | assertion | active | SCK, CS and MOSI are oversampled in the supervisor clock domain rather than SCK being u... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R006 | none | active | Filtering required as a 450 kHz half-bridge large voltage swings sits a few centimetres... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| spi_slave.R007 | assertion | active | Write frame: [cmd] [data ...] [CRC] Read frame: [cmd] [turnaround] [data ...] | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R008 | none | active | The turnaround BYTE, rather than a single dummy bit, exists because MCU hardware SPI pe... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| spi_slave.R009 | assertion | active | On the original shared data line it also gave the master eight clocks to release the li... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R010 | assertion | active | Command byte: bit 7 = R/W (1 = read, 0 = write), bits 6:0 = start address; no other field. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R011 | assertion | active | The address steps by one per data byte in both directions and wraps 0x7F -> 0x00. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R012 | assertion | active | No length field: CS ends a frame. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R013 | assertion | active | Write: [cmd] [data 0] ... [data N-1] [CRC]; data k goes to addr + k. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R014 | assertion | active | CRC byte = CRC-8 over the cmd and data bytes: polynomial 0x07, init 0x00, MSB first, no... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R015 | assertion | active | The slave runs the same CRC over every bit from CS falling, CRC byte included, and need... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R016 | assertion | active | Read: [cmd] [turnaround] [data from addr] [addr + 1] ... for as long as the host clocks... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R017 | assertion | active | Turnaround MOSI is ignored. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R018 | assertion | active | No synchroniser inside: in pmic_top each pin passes a 2-flop input_sync and an SPI_FILT... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R019 | assertion | active | Here a port edge is detected at the first clk edge that sees the new level (compared wi... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R020 | assertion | active | Every registered output (addr, wr_en, wdata, sdio_out, sdio_oe, integrity_ok, txn_abort... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R021 | assertion | active | MOSI is sdio_in sampled at a detected SCK rise; MISO changes only at a detected SCK fall. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R022 | assertion | active | Command: at its 8th rise addr <= cmd[6:0]; rw <= cmd[7]. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R023 | assertion | active | wr_en: data byte k is held until the NEXT byte (data k+1 or the CRC) completes. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R024 | assertion | active | At that byte's 8th rise wr_en goes high for one clk with wdata = data k and addr = star... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R025 | assertion | active | So N data bytes give N wr_en pulses, the CRC byte none, all of them BEFORE CS rises and... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R026 | assertion | active | wdata and addr hold their last value between frames (reset 0x00); cs_fall does not clea... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R027 | assertion | active | Read: rd_first is high for one clk at the 7th SCK fall of the turnaround byte, where sd... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R028 | assertion | active | At every SCK fall in S_READ with no bits yet in the byte (including the fall after the ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R029 | assertion | active | At each data byte's 8th rise rd_byte_done is high (addr = that byte) and addr increment... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R030 | assertion | active | sdio_oe: 1 from the clk edge that detects the turnaround's 8th rise (entry to S_READ) u... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R031 | assertion | active | sdio_out is only meaningful while sdio_oe = 1: it is not cleared when a read ends. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R032 | assertion | active | End of frame, at the clk edge that detects CS rising: one-clk pulse on integrity_ok OR ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R033 | assertion | active | integrity_ok needs ALL of: not S_DEAD, bit count 0 (no partial byte), at least 3 whole ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R034 | assertion | active | Otherwise txn_abort. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R035 | assertion | active | A read (cmd bit 7 = 1, completed) gives neither pulse, even if it stopped mid-byte or t... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R036 | assertion | active | CS rising mid-byte: the partial byte is dropped, a write gets txn_abort, state returns ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R037 | assertion | active | CS falling starts a new frame from any state (bit/byte count, CRC, rw and held byte cle... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R038 | assertion | active | SCK idle timeout: idle_counter is held at 0 while cs_n is high and on every detected SC... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R039 | assertion | active | When it equals SCK_IDLE_TIMEOUT_CLKS (100000 = 2 ms at 50 MHz) a one-clk sck_timeout fi... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R040 | assertion | active | S_DEAD releases no held byte, drops sdio_oe, stops addr and rd_byte_done, and lasts unt... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R041 | assertion | active | Let L be the clk edge that detects an SCK edge (idle_counter <= 0); after edge L + k it... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R042 | assertion | active | At L + N + 1 it reads N. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R043 | assertion | active | An SCK edge detected at that same clk edge wins: the counter restarts, sck_timeout stay... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R044 | assertion | active | So SCK may be silent for exactly N clks (no SCK edge detected at L + 1 .. L + N) with n... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R045 | assertion | active | Otherwise sck_timeout is high in the clk ending at L + N + 2, the edge that enters S_DEAD. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R046 | assertion | active | An SCK edge detected at L + N + 2 (silent N + 1 clks) does not undo the timeout, but wh... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R047 | assertion | active | Bit and byte count, CRC and rx_shift update as on any edge; idle_counter restarts at 0. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R048 | assertion | active | A write is still poisoned and ends in txn_abort at CS rising. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R049 | assertion | active | CS rising detected at L + N + 2 instead beats the timeout: the state goes to S_IDLE, ne... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R050 | assertion | active | SCK_IDLE_TIMEOUT_CLKS: SCK silent this long with CS still low means the master died mid... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R051 | assertion | active | Without this the slave can sit waiting forever, and on a read it would keep MISO active. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R052 | assertion | active | Already synchronised AND filtered in pmic_top. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R053 | cross_module | active | This module never sees a raw pin, and all three lines must use IDENTICAL filter setting... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| spi_slave.R054 | assertion | active | sdio_oe: high exactly while in S_READ; pmic_top drives MISO = sdio_out only then and ho... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R055 | assertion | active | sdio_oe: 1 exactly from entry to S_READ until CS rises or S_DEAD; 0 otherwise (header T... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R056 | assertion | active | cmd[6:0] at the cmd byte's 8th SCK rise, then +1 the clk after each wr_en and at each r... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R057 | assertion | active | wr_en: one pulse per DATA byte. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R058 | assertion | active | Never pulses for the command byte or the CRC byte - see BLOCK 5. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R059 | assertion | active | wdata: the released data byte; valid while wr_en is high, held after | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R060 | assertion | active | rdata: reg_file's byte at addr; loaded into the shifter at SCK falls in S_TURN (7th) an... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R061 | assertion | active | rd_first: combinational, high for one clk at the turnaround byte's 7th SCK fall, the cl... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R062 | assertion | active | rd_byte_done: one-clock pulse when a READ data byte has been fully clocked out, on its ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R063 | assertion | active | integrity_ok: CS rose on a byte boundary, length was legal, CRC checked out | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.R064 | assertion | active | txn_abort: write transaction ended any other way | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| spi_slave.D001 | assertion | active | The SCK idle counter restarts at 0 when it reaches the timeout, so it never exceeds SCK... | 0 (1) | 0/0 (1/1) | 0 (4) | 0/0 (3/1) | 0 (0) | - (100%) | - (-) |
| spi_slave.D002 | assertion | active | sck_d is sck one clock late, the copy every detected SCK rise and fall is compared agai... | 0 (1) | 0/0 (1/1) | 0 (3) | 0/0 (8/4) | 0 (0) | - (100%) | - (-) |
| spi_slave.D003 | assertion | active | cs_n_d is cs_n one clock late, the copy every detected CS rise and fall is compared aga... | 0 (1) | 0/0 (1/1) | 0 (3) | 0/0 (10/3) | 0 (0) | - (100%) | - (-) |
| spi_slave.D004 | assertion | active | The SCK idle counter only holds, counts up by one or clears to 0, so the timeout fires ... | 0 (1) | 0/0 (1/1) | 0 (3) | 0/0 (4/1) | 0 (0) | - (100%) | - (-) |
| spi_slave.D005 | assertion | active | With SCK low and not falling on this clock there was no rise on the clock before, so no... | 0 (1) | 0/0 (1/1) | 0 (4) | 0/0 (7/1) | 0 (0) | - (100%) | - (-) |
| spi_slave.D006 | assertion | active | While the slave is deselected the idle counter is held at 0, so a frame's silence is me... | 0 (1) | 0/0 (1/1) | 0 (4) | 0/0 (18/10) | 0 (0) | - (100%) | - (-) |
| spi_slave.D007 | assertion | active | Every detected SCK edge proves the master alive and restarts the idle counter at 0. | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (26/24) | 0 (0) | - (100%) | - (-) |
| spi_slave.D008 | assertion | active | A write strobe comes only on the clock after a byte's 8th SCK rise - the rise that comp... | 0 (1) | 0/0 (1/1) | 0 (5) | 0/0 (18/12) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### spi_slave.R001

`description` - informative, verify by none (shadow not_modelled: A title; no behaviour of its own.)

> SPI slave front end for the PMIC supervisor.

Aliases: `shadow:2026-12-21_shadow_model_16:C1`, `shadow:2026-12-18_shadow_model_8:C1`, `shadow:2026-12-18_shadow_model_10:C1`, `shadow:2026-12-18_shadow_model_12:C1`

### spi_slave.R002

`description` - functional, verify by assertion (shadow status modelled)

> Converts bus transactions into addr / wr_en / wdata / rdata accesses on reg_file.

Aliases: `shadow:2026-12-21_shadow_model_16:C2`, `shadow:2026-12-18_shadow_model_8:C2`, `shadow:2026-12-18_shadow_model_10:C2`, `shadow:2026-12-18_shadow_model_12:C2`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R003

`description` - functional, verify by assertion (shadow status modelled)

> Mode 0 (CPOL = 0, CPHA = 0), MSB first, 4-wire: data arrives on MOSI (port sdio_in) and leaves on MISO (sdio_out, enabled by sdio_oe, which pmic_top gates onto the pin).

Aliases: `shadow:2026-12-21_shadow_model_16:C3`, `shadow:2026-12-18_shadow_model_8:C3`, `shadow:2026-12-18_shadow_model_10:C3`, `shadow:2026-12-18_shadow_model_12:C3`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R004

`description` - functional, verify by assertion (shadow status modelled)

> Frames are half duplex - the slave never sends while it receives - the framing of the original 3-wire bus, kept so the host protocol did not change when the data line was split.

Aliases: `shadow:2026-12-21_shadow_model_16:C4`, `shadow:2026-12-18_shadow_model_8:C4`, `shadow:2026-12-18_shadow_model_10:C4`, `shadow:2026-12-18_shadow_model_12:C4`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R005

`description` - functional, verify by assertion (shadow status modelled)

> SCK, CS and MOSI are oversampled in the supervisor clock domain rather than SCK being used as a clock: that keeps the design in one clock domain, keeps SCK off the global clock network, and is what makes digital filtering of SCK possible at all.

Aliases: `shadow:2026-12-21_shadow_model_16:C5`, `shadow:2026-12-18_shadow_model_8:C5`, `shadow:2026-12-18_shadow_model_10:C5`, `shadow:2026-12-18_shadow_model_12:C5`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R006

`description` - informative, verify by none (shadow not_modelled: Rationale; the filtering is in pmic_top, not at these ports.)

> Filtering required as a 450 kHz half-bridge large voltage swings sits a few centimetres away for the life of the board.

Aliases: `shadow:2026-12-21_shadow_model_16:C6`, `shadow:2026-12-18_shadow_model_8:C6`, `shadow:2026-12-18_shadow_model_10:C6`, `shadow:2026-12-18_shadow_model_12:C6`

### spi_slave.R007

`description` - functional, verify by assertion (shadow status modelled)

> Write frame: [cmd] [data ...] [CRC] Read frame: [cmd] [turnaround] [data ...]

Aliases: `shadow:2026-12-21_shadow_model_16:C7`, `shadow:2026-12-18_shadow_model_8:C7`, `shadow:2026-12-18_shadow_model_10:C7`, `shadow:2026-12-18_shadow_model_12:C7`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R008

`description` - informative, verify by none (shadow not_modelled: Rationale for the turnaround's length, which C7 and C30 already give.)

> The turnaround BYTE, rather than a single dummy bit, exists because MCU hardware SPI peripherals clock whole 8- or 16-bit frames and cannot generate a lone 9th clock.

Aliases: `shadow:2026-12-21_shadow_model_16:C8`, `shadow:2026-12-18_shadow_model_8:C8`, `shadow:2026-12-18_shadow_model_10:C8`, `shadow:2026-12-18_shadow_model_12:C8`

### spi_slave.R009

`description` - functional, verify by assertion (shadow status modelled)

> On the original shared data line it also gave the master eight clocks to release the line before the slave drove it; with separate MOSI and MISO it is simply the dummy byte a host clocks before read data.

Aliases: `shadow:2026-12-21_shadow_model_16:C9`, `shadow:2026-12-18_shadow_model_8:C9`, `shadow:2026-12-18_shadow_model_10:C9`, `shadow:2026-12-18_shadow_model_12:C9`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R010

`description` - functional, verify by assertion (shadow status modelled)

> Command byte: bit 7 = R/W (1 = read, 0 = write), bits 6:0 = start address; no other field.

Aliases: `shadow:2026-12-21_shadow_model_16:C10`, `shadow:2026-12-18_shadow_model_10:C10`, `shadow:2026-12-18_shadow_model_12:C10`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R011

`description` - functional, verify by assertion (shadow status modelled)

> The address steps by one per data byte in both directions and wraps 0x7F -> 0x00.

Aliases: `shadow:2026-12-21_shadow_model_16:C11`, `shadow:2026-12-18_shadow_model_10:C11`, `shadow:2026-12-18_shadow_model_12:C11`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R012

`description` - functional, verify by assertion (shadow status modelled)

> No length field: CS ends a frame.

Aliases: `shadow:2026-12-21_shadow_model_16:C12`, `shadow:2026-12-18_shadow_model_10:C12`, `shadow:2026-12-18_shadow_model_12:C12`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R013

`description` - functional, verify by assertion (shadow status modelled)

> Write: [cmd] [data 0] ... [data N-1] [CRC]; data k goes to addr + k.

Aliases: `shadow:2026-12-21_shadow_model_16:C13`, `shadow:2026-12-18_shadow_model_10:C13`, `shadow:2026-12-18_shadow_model_12:C13`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R014

`description` - functional, verify by assertion (shadow status modelled)

> CRC byte = CRC-8 over the cmd and data bytes: polynomial 0x07, init 0x00, MSB first, no reflection, no final XOR.

Aliases: `shadow:2026-12-21_shadow_model_16:C14`, `shadow:2026-12-18_shadow_model_10:C14`, `shadow:2026-12-18_shadow_model_12:C14`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R015

`description` - functional, verify by assertion (shadow status modelled)

> The slave runs the same CRC over every bit from CS falling, CRC byte included, and needs 0.

Aliases: `shadow:2026-12-21_shadow_model_16:C15`, `shadow:2026-12-18_shadow_model_10:C15`, `shadow:2026-12-18_shadow_model_12:C15`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R016

`description` - functional, verify by assertion (shadow status modelled)

> Read: [cmd] [turnaround] [data from addr] [addr + 1] ... for as long as the host clocks; no CRC, no length rule.

Aliases: `shadow:2026-12-21_shadow_model_16:C16`, `shadow:2026-12-18_shadow_model_10:C16`, `shadow:2026-12-18_shadow_model_12:C16`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R017

`description` - functional, verify by assertion (shadow status modelled)

> Turnaround MOSI is ignored.

Aliases: `shadow:2026-12-21_shadow_model_16:C17`, `shadow:2026-12-18_shadow_model_10:C17`, `shadow:2026-12-18_shadow_model_12:C17`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R018

`description` - functional, verify by assertion (shadow status modelled)

> No synchroniser inside: in pmic_top each pin passes a 2-flop input_sync and an SPI_FILTER_CLKS (8) input_debounce, so a pin edge reaches sck / cs_n / sdio_in about 10 clks later, equally on all three.

Aliases: `shadow:2026-12-21_shadow_model_16:C18`, `shadow:2026-12-18_shadow_model_10:C18`, `shadow:2026-12-18_shadow_model_12:C18`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R019

`description` - functional, verify by assertion (shadow status modelled)

> Here a port edge is detected at the first clk edge that sees the new level (compared with the one-clk delayed copy sck_d / cs_n_d).

Aliases: `shadow:2026-12-21_shadow_model_16:C19`, `shadow:2026-12-18_shadow_model_10:C19`, `shadow:2026-12-18_shadow_model_12:C19`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R020

`description` - functional, verify by assertion (shadow status modelled)

> Every registered output (addr, wr_en, wdata, sdio_out, sdio_oe, integrity_ok, txn_abort) changes AT that clk edge; rd_first and rd_byte_done are combinational, high only in the clk cycle that ends at it.

Aliases: `shadow:2026-12-21_shadow_model_16:C20`, `shadow:2026-12-18_shadow_model_10:C20`, `shadow:2026-12-18_shadow_model_12:C20`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R021

`description` - functional, verify by assertion (shadow status modelled)

> MOSI is sdio_in sampled at a detected SCK rise; MISO changes only at a detected SCK fall.

Aliases: `shadow:2026-12-21_shadow_model_16:C21`, `shadow:2026-12-18_shadow_model_10:C21`, `shadow:2026-12-18_shadow_model_12:C21`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R022

`description` - functional, verify by assertion (shadow status modelled)

> Command: at its 8th rise addr <= cmd[6:0]; rw <= cmd[7].

Aliases: `shadow:2026-12-21_shadow_model_16:C22`, `shadow:2026-12-18_shadow_model_10:C22`, `shadow:2026-12-18_shadow_model_12:C22`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R023

`description` - functional, verify by assertion (shadow status modelled)

> wr_en: data byte k is held until the NEXT byte (data k+1 or the CRC) completes.

Aliases: `shadow:2026-12-21_shadow_model_16:C23`, `shadow:2026-12-18_shadow_model_10:C23`, `shadow:2026-12-18_shadow_model_12:C23`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R024

`description` - functional, verify by assertion (shadow status modelled)

> At that byte's 8th rise wr_en goes high for one clk with wdata = data k and addr = start + k; addr increments on the next clk.

Aliases: `shadow:2026-12-21_shadow_model_16:C24`, `shadow:2026-12-18_shadow_model_10:C24`, `shadow:2026-12-18_shadow_model_12:C24`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R025

`description` - functional, verify by assertion (shadow status modelled)

> So N data bytes give N wr_en pulses, the CRC byte none, all of them BEFORE CS rises and before the frame is judged: the consumer must stage them until integrity_ok / txn_abort.

Aliases: `shadow:2026-12-21_shadow_model_16:C25`, `shadow:2026-12-18_shadow_model_10:C25`, `shadow:2026-12-18_shadow_model_12:C25`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R026

`description` - functional, verify by assertion (shadow status modelled)

> wdata and addr hold their last value between frames (reset 0x00); cs_fall does not clear addr.

Aliases: `shadow:2026-12-21_shadow_model_16:C26`, `shadow:2026-12-18_shadow_model_10:C26`, `shadow:2026-12-18_shadow_model_12:C26`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R027

`description` - functional, verify by assertion (shadow status modelled)

> Read: rd_first is high for one clk at the 7th SCK fall of the turnaround byte, where sdio_out <= rdata[7] (byte at addr) is first loaded.

Aliases: `shadow:2026-12-21_shadow_model_16:C27`, `shadow:2026-12-18_shadow_model_10:C27`, `shadow:2026-12-18_shadow_model_12:C27`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R028

`description` - functional, verify by assertion (shadow status modelled)

> At every SCK fall in S_READ with no bits yet in the byte (including the fall after the turnaround's 8th rise) the shifter reloads from rdata and sdio_out <= rdata[7]; at the next seven falls it shifts out bits 6..0.

Aliases: `shadow:2026-12-21_shadow_model_16:C28`, `shadow:2026-12-18_shadow_model_10:C28`, `shadow:2026-12-18_shadow_model_12:C28`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R029

`description` - functional, verify by assertion (shadow status modelled)

> At each data byte's 8th rise rd_byte_done is high (addr = that byte) and addr increments, so the next byte is loaded from rdata for addr + 1 at the following fall.

Aliases: `shadow:2026-12-21_shadow_model_16:C29`, `shadow:2026-12-18_shadow_model_10:C29`, `shadow:2026-12-18_shadow_model_12:C29`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R030

`description` - functional, verify by assertion (shadow status modelled)

> sdio_oe: 1 from the clk edge that detects the turnaround's 8th rise (entry to S_READ) until the edge that detects CS rising or that enters S_DEAD; 0 at all other times, including the whole cmd and turnaround bytes and every write.

Aliases: `shadow:2026-12-21_shadow_model_16:C30`, `shadow:2026-12-18_shadow_model_10:C30`, `shadow:2026-12-18_shadow_model_12:C30`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R031

`description` - functional, verify by assertion (shadow status modelled)

> sdio_out is only meaningful while sdio_oe = 1: it is not cleared when a read ends.

Aliases: `shadow:2026-12-21_shadow_model_16:C31`, `shadow:2026-12-18_shadow_model_10:C31`, `shadow:2026-12-18_shadow_model_12:C31`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R032

`description` - functional, verify by assertion (shadow status modelled)

> End of frame, at the clk edge that detects CS rising: one-clk pulse on integrity_ok OR txn_abort, only when rw = 0 (a write, or a cmd byte that never completed - rw is cleared at CS falling).

Aliases: `shadow:2026-12-21_shadow_model_16:C32`, `shadow:2026-12-18_shadow_model_10:C32`, `shadow:2026-12-18_shadow_model_12:C32`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R033

`description` - functional, verify by assertion (shadow status modelled)

> integrity_ok needs ALL of: not S_DEAD, bit count 0 (no partial byte), at least 3 whole bytes (cmd + data + CRC; the count saturates at 15), CRC remainder 0.

Aliases: `shadow:2026-12-21_shadow_model_16:C33`, `shadow:2026-12-18_shadow_model_10:C33`, `shadow:2026-12-18_shadow_model_12:C33`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R034

`description` - functional, verify by assertion (shadow status modelled)

> Otherwise txn_abort.

Aliases: `shadow:2026-12-21_shadow_model_16:C34`, `shadow:2026-12-18_shadow_model_10:C34`, `shadow:2026-12-18_shadow_model_12:C34`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R035

`description` - functional, verify by assertion (shadow status modelled)

> A read (cmd bit 7 = 1, completed) gives neither pulse, even if it stopped mid-byte or timed out.

Aliases: `shadow:2026-12-21_shadow_model_16:C35`, `shadow:2026-12-18_shadow_model_10:C35`, `shadow:2026-12-18_shadow_model_12:C35`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R036

`description` - functional, verify by assertion (shadow status modelled)

> CS rising mid-byte: the partial byte is dropped, a write gets txn_abort, state returns to S_IDLE, sdio_oe falls.

Aliases: `shadow:2026-12-21_shadow_model_16:C36`, `shadow:2026-12-18_shadow_model_10:C36`, `shadow:2026-12-18_shadow_model_12:C36`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R037

`description` - functional, verify by assertion (shadow status modelled)

> CS falling starts a new frame from any state (bit/byte count, CRC, rw and held byte cleared).

Aliases: `shadow:2026-12-21_shadow_model_16:C37`, `shadow:2026-12-18_shadow_model_10:C37`, `shadow:2026-12-18_shadow_model_12:C37`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R038

`description` - functional, verify by assertion (shadow status modelled)

> SCK idle timeout: idle_counter is held at 0 while cs_n is high and on every detected SCK edge, else counts each clk.

Aliases: `shadow:2026-12-21_shadow_model_16:C38`, `shadow:2026-12-18_shadow_model_10:C38`, `shadow:2026-12-18_shadow_model_12:C38`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R039

`description` - functional, verify by assertion (shadow status modelled)

> When it equals SCK_IDLE_TIMEOUT_CLKS (100000 = 2 ms at 50 MHz) a one-clk sck_timeout fires (about N + 1 clks after the last SCK edge) and the next clk enters S_DEAD unless idle.

Aliases: `shadow:2026-12-21_shadow_model_16:C39`, `shadow:2026-12-18_shadow_model_10:C39`, `shadow:2026-12-18_shadow_model_12:C39`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R040

`description` - functional, verify by assertion (shadow status modelled)

> S_DEAD releases no held byte, drops sdio_oe, stops addr and rd_byte_done, and lasts until CS rises; a timed-out write then gets txn_abort whatever its length and CRC.

Aliases: `shadow:2026-12-21_shadow_model_16:C40`, `shadow:2026-12-18_shadow_model_10:C40`, `shadow:2026-12-18_shadow_model_12:C40`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R041

`description` - functional, verify by assertion (shadow status modelled)

> Let L be the clk edge that detects an SCK edge (idle_counter <= 0); after edge L + k it holds k.

Aliases: `shadow:2026-12-21_shadow_model_16:C41`, `shadow:2026-12-18_shadow_model_12:C41`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R042

`description` - functional, verify by assertion (shadow status modelled)

> At L + N + 1 it reads N.

Aliases: `shadow:2026-12-21_shadow_model_16:C42`, `shadow:2026-12-18_shadow_model_12:C42`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R043

`description` - functional, verify by assertion (shadow status modelled)

> An SCK edge detected at that same clk edge wins: the counter restarts, sck_timeout stays 0 and the frame goes on.

Aliases: `shadow:2026-12-21_shadow_model_16:C43`, `shadow:2026-12-18_shadow_model_12:C43`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R044

`description` - functional, verify by assertion (shadow status modelled)

> So SCK may be silent for exactly N clks (no SCK edge detected at L + 1 .. L + N) with no effect.

Aliases: `shadow:2026-12-21_shadow_model_16:C44`, `shadow:2026-12-18_shadow_model_12:C44`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R045

`description` - functional, verify by assertion (shadow status modelled)

> Otherwise sck_timeout is high in the clk ending at L + N + 2, the edge that enters S_DEAD.

Aliases: `shadow:2026-12-21_shadow_model_16:C45`, `shadow:2026-12-18_shadow_model_12:C45`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R046

`description` - functional, verify by assertion (shadow status modelled)

> An SCK edge detected at L + N + 2 (silent N + 1 clks) does not undo the timeout, but what that edge does is still decided from the OLD state: a fall in S_READ still loads or shifts sdio_out while sdio_oe drops to 0 on the same edge, so that bit is never driven; the turnaround's 7th fall still loads the shifter and pulses rd_first; a byte- completing rise in S_WRITE still releases the held byte (wr_en with wdata, addr + 1 on the next clk, already in S_DEAD), in S_READ still pulses rd_byte_done and steps addr, in S_CMD still captures rw and addr (a read command completing there then gives neither pulse at CS rising).

Aliases: `shadow:2026-12-21_shadow_model_16:C46`, `shadow:2026-12-18_shadow_model_12:C46`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R047

`description` - functional, verify by assertion (shadow status modelled)

> Bit and byte count, CRC and rx_shift update as on any edge; idle_counter restarts at 0.

Aliases: `shadow:2026-12-21_shadow_model_16:C47`, `shadow:2026-12-18_shadow_model_12:C47`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R048

`description` - functional, verify by assertion (shadow status modelled)

> A write is still poisoned and ends in txn_abort at CS rising.

Aliases: `shadow:2026-12-21_shadow_model_16:C48`, `shadow:2026-12-18_shadow_model_12:C48`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R049

`description` - functional, verify by assertion (shadow status modelled)

> CS rising detected at L + N + 2 instead beats the timeout: the state goes to S_IDLE, never S_DEAD, and the frame is judged as if no timeout had fired.

Aliases: `shadow:2026-12-21_shadow_model_16:C49`, `shadow:2026-12-18_shadow_model_12:C49`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R050

`param:SCK_IDLE_TIMEOUT_CLKS` - parameter, verify by assertion (shadow status modelled)

> SCK_IDLE_TIMEOUT_CLKS: SCK silent this long with CS still low means the master died mid-transaction.

Aliases: `shadow:2026-12-21_shadow_model_16:C50`, `shadow:2026-12-18_shadow_model_8:C10`, `shadow:2026-12-18_shadow_model_10:C41`, `shadow:2026-12-18_shadow_model_12:C50`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R051

`param:SCK_IDLE_TIMEOUT_CLKS` - parameter, verify by assertion (shadow status modelled)

> Without this the slave can sit waiting forever, and on a read it would keep MISO active.

Aliases: `shadow:2026-12-21_shadow_model_16:C51`, `shadow:2026-12-18_shadow_model_8:C11`, `shadow:2026-12-18_shadow_model_10:C42`, `shadow:2026-12-18_shadow_model_12:C51`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R052

`port:sck` - interface, verify by assertion (shadow status modelled)

> Already synchronised AND filtered in pmic_top.

Aliases: `shadow:2026-12-21_shadow_model_16:C52`, `shadow:2026-12-18_shadow_model_8:C12`, `shadow:2026-12-18_shadow_model_10:C43`, `shadow:2026-12-18_shadow_model_12:C52`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R053

`port:sck` - interface, verify by cross_module (shadow not_modelled: A requirement on pmic_top's filters, not visible at this module's ports.)

> This module never sees a raw pin, and all three lines must use IDENTICAL filter settings - unequal delay between sck and sdio_in (MOSI) shifts the data relative to the clock.

Aliases: `shadow:2026-12-21_shadow_model_16:C53`, `shadow:2026-12-18_shadow_model_8:C13`, `shadow:2026-12-18_shadow_model_10:C44`, `shadow:2026-12-18_shadow_model_12:C53`

### spi_slave.R054

`port:sdio_out` - interface, verify by assertion (shadow status modelled)

> sdio_oe: high exactly while in S_READ; pmic_top drives MISO = sdio_out only then and holds it low at every other time.

Aliases: `shadow:2026-12-21_shadow_model_16:C54`, `shadow:2026-12-18_shadow_model_8:C15`, `shadow:2026-12-18_shadow_model_10:C45`, `shadow:2026-12-18_shadow_model_12:C54`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R055

`port:sdio_oe` - interface, verify by assertion (shadow status modelled)

> sdio_oe: 1 exactly from entry to S_READ until CS rises or S_DEAD; 0 otherwise (header Timing notes)

Aliases: `shadow:2026-12-21_shadow_model_16:C55`, `shadow:2026-12-18_shadow_model_10:C46`, `shadow:2026-12-18_shadow_model_12:C55`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R056

`port:addr` - interface, verify by assertion (shadow status modelled)

> cmd[6:0] at the cmd byte's 8th SCK rise, then +1 the clk after each wr_en and at each read byte's 8th rise; wraps 0x7F -> 0x00; held between frames

Aliases: `shadow:2026-12-21_shadow_model_16:C56`, `shadow:2026-12-18_shadow_model_10:C47`, `shadow:2026-12-18_shadow_model_12:C56`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R057

`port:wr_en` - interface, verify by assertion (shadow status modelled)

> wr_en: one pulse per DATA byte.

Aliases: `shadow:2026-12-21_shadow_model_16:C57`, `shadow:2026-12-18_shadow_model_8:C16`, `shadow:2026-12-18_shadow_model_10:C48`, `shadow:2026-12-18_shadow_model_12:C57`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R058

`port:wr_en` - interface, verify by assertion (shadow status modelled)

> Never pulses for the command byte or the CRC byte - see BLOCK 5.

Aliases: `shadow:2026-12-21_shadow_model_16:C58`, `shadow:2026-12-18_shadow_model_8:C17`, `shadow:2026-12-18_shadow_model_10:C49`, `shadow:2026-12-18_shadow_model_12:C58`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R059

`port:wdata` - interface, verify by assertion (shadow status modelled)

> wdata: the released data byte; valid while wr_en is high, held after

Aliases: `shadow:2026-12-21_shadow_model_16:C59`, `shadow:2026-12-18_shadow_model_10:C50`, `shadow:2026-12-18_shadow_model_12:C59`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R060

`port:rdata` - interface, verify by assertion (shadow status modelled)

> rdata: reg_file's byte at addr; loaded into the shifter at SCK falls in S_TURN (7th) and S_READ (byte boundary)

Aliases: `shadow:2026-12-21_shadow_model_16:C60`, `shadow:2026-12-18_shadow_model_10:C51`, `shadow:2026-12-18_shadow_model_12:C60`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R061

`port:rd_first` - interface, verify by assertion (shadow status modelled)

> rd_first: combinational, high for one clk at the turnaround byte's 7th SCK fall, the clk the first read byte is loaded from rdata

Aliases: `shadow:2026-12-21_shadow_model_16:C61`, `shadow:2026-12-18_shadow_model_10:C52`, `shadow:2026-12-18_shadow_model_12:C61`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R062

`port:rd_byte_done` - interface, verify by assertion (shadow status modelled)

> rd_byte_done: one-clock pulse when a READ data byte has been fully clocked out, on its eighth rising SCK edge, while addr still names that byte

Aliases: `shadow:2026-12-21_shadow_model_16:C62`, `shadow:2026-12-18_shadow_model_8:C18`, `shadow:2026-12-18_shadow_model_10:C53`, `shadow:2026-12-18_shadow_model_12:C62`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R063

`port:integrity_ok` - interface, verify by assertion (shadow status modelled)

> integrity_ok: CS rose on a byte boundary, length was legal, CRC checked out

Aliases: `shadow:2026-12-21_shadow_model_16:C63`, `shadow:2026-12-18_shadow_model_8:C19`, `shadow:2026-12-18_shadow_model_10:C54`, `shadow:2026-12-18_shadow_model_12:C63`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.R064

`port:txn_abort` - interface, verify by assertion (shadow status modelled)

> txn_abort: write transaction ended any other way

Aliases: `shadow:2026-12-21_shadow_model_16:C64`, `shadow:2026-12-18_shadow_model_8:C20`, `shadow:2026-12-18_shadow_model_10:C55`, `shadow:2026-12-18_shadow_model_12:C64`
Shadow model: 2026-12-21_shadow_model_16 - modelled; contract at a1ee5bf; 8 seeds x 60000 clocks, 4298691 values compared; 0 divergences

### spi_slave.D001

`mined:2026-12-23_mine_traces_2:M2` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The SCK idle counter restarts at 0 when it reaches the timeout, so it never exceeds SCK_IDLE_TIMEOUT_CLKS - the boundary the timeout fires at.

Aliases: `mined:2026-12-23_mine_traces_2:M2`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_idle_counter_never_past_timeout`
Covers: `spi_slave_sva:c_idle_counter_never_past_timeout` 766
Tests: suite:host_if; through kills: 3 cocotb tests

### spi_slave.D002

`mined:2026-12-23_mine_traces_2:M24` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> sck_d is sck one clock late, the copy every detected SCK rise and fall is compared against.

Aliases: `mined:2026-12-23_mine_traces_2:M24`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_sck_d_is_last_sck`
Covers: `spi_slave_sva:c_sck_d_is_last_sck` 601928
Tests: suite:host_if; through kills: 2 cocotb tests

### spi_slave.D003

`mined:2026-12-23_mine_traces_2:M25` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> cs_n_d is cs_n one clock late, the copy every detected CS rise and fall is compared against.

Aliases: `mined:2026-12-23_mine_traces_2:M25`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_cs_n_d_is_last_cs_n`
Covers: `spi_slave_sva:c_cs_n_d_is_last_cs_n` 138308
Tests: suite:host_if; through kills: 2 cocotb tests

### spi_slave.D004

`mined:2026-12-23_mine_traces_2:M315` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The SCK idle counter only holds, counts up by one or clears to 0, so the timeout fires a fixed number of silent clocks after the last edge.

Aliases: `mined:2026-12-23_mine_traces_2:M315`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_idle_counter_steps`
Covers: `spi_slave_sva:c_idle_counter_steps` 16472920
Tests: suite:host_if; through kills: 2 cocotb tests

### spi_slave.D005

`mined:2026-12-23_mine_traces_2:M321` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> With SCK low and not falling on this clock there was no rise on the clock before, so no write strobe is due.

Aliases: `mined:2026-12-23_mine_traces_2:M321`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_no_strobe_with_sck_quiet_low`
Covers: `spi_slave_sva:c_no_strobe_with_sck_quiet_low` 10023782
Tests: suite:host_if; through kills: 3 cocotb tests

### spi_slave.D006

`mined:2026-12-23_mine_traces_2:M402` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> While the slave is deselected the idle counter is held at 0, so a frame's silence is measured from its own start.

Aliases: `mined:2026-12-23_mine_traces_2:M402`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_idle_counter_zero_after_cs_high`
Covers: `spi_slave_sva:c_idle_counter_zero_after_cs_high` 1175914
Tests: suite:host_if; through kills: 3 cocotb tests

### spi_slave.D007

`mined:2026-12-23_mine_traces_2:M403` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> Every detected SCK edge proves the master alive and restarts the idle counter at 0.

Aliases: `mined:2026-12-23_mine_traces_2:M403`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_sck_edge_clears_idle_counter`
Covers: `spi_slave_sva:c_sck_edge_clears_idle_counter` 601900
Tests: suite:host_if; through kills: 1 cocotb tests

### spi_slave.D008

`mined:2026-12-23_mine_traces_2:M421` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> A write strobe comes only on the clock after a byte's 8th SCK rise - the rise that completes the next byte releases the held one.

Aliases: `mined:2026-12-23_mine_traces_2:M421`
Assertions (imported, unconfirmed unless marked): `spi_slave_sva:a_strobe_follows_byte_done`
Covers: `spi_slave_sva:c_strobe_follows_byte_done` 12896
Tests: suite:host_if; through kills: 4 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_addr_holds_otherwise` | assertion | handwritten |  | 40 | **none** |
| `a_addr_loads_from_command` | assertion | handwritten |  | 16 | **none** |
| `a_addr_steps_after_read_byte` | assertion | handwritten |  | 31 | **none** |
| `a_addr_steps_after_strobe` | assertion | handwritten |  | 11 | **none** |
| `a_cmd_entered_only_on_cs_fall` | assertion | handwritten |  | 13 | **none** |
| `a_cs_fall_enters_cmd` | assertion | handwritten |  | 14 | **none** |
| `a_cs_moves_with_sck_low` | assertion | handwritten |  | 0 | **none** |
| `a_cs_n_d_is_last_cs_n` | assertion | trace_mined |  | 10 |  (spi_slave.D003) |
| `a_cs_rise_enters_idle` | assertion | handwritten |  | 15 | **none** |
| `a_dead_entered_at_boundary` | assertion | handwritten |  | 19 | **none** |
| `a_end_pulses_exclusive` | assertion | handwritten |  | 0 | **none** |
| `a_end_pulses_follow_cs_rise` | assertion | handwritten |  | 22 | **none** |
| `a_idle_counter_never_past_timeout` | assertion | trace_mined |  | 3 |  (spi_slave.D001) |
| `a_idle_counter_steps` | assertion | trace_mined |  | 4 |  (spi_slave.D004) |
| `a_idle_counter_zero_after_cs_high` | assertion | trace_mined |  | 18 |  (spi_slave.D006) |
| `a_idle_entered_only_on_cs_rise` | assertion | handwritten |  | 9 | **none** |
| `a_input_regs_reset_values` | assertion | gap_closure |  | 12 | **none** |
| `a_miso_changes_on_sck_fall` | assertion | handwritten |  | 14 | **none** |
| `a_miso_enable_tracks_read` | assertion | handwritten |  | 20 | **none** |
| `a_miso_still_outside_read` | assertion | gap_closure |  | 28 | **none** |
| `a_no_commit_unframed` | assertion | handwritten |  | 12 | **none** |
| `a_no_strobe_with_sck_quiet_low` | assertion | trace_mined |  | 7 |  (spi_slave.D005) |
| `a_outputs_idle_in_reset` | assertion | handwritten |  | 14 | **none** |
| `a_rd_byte_done_exact` | assertion | handwritten |  | 28 | **none** |
| `a_rd_first_on_last_turn_fall` | assertion | handwritten |  | 30 | **none** |
| `a_rd_first_once` | assertion | handwritten |  | 24 | **none** |
| `a_read_entry` | assertion | handwritten |  | 23 | **none** |
| `a_read_never_resolved` | assertion | handwritten |  | 60 | **none** |
| `a_read_phase_after_rd_first` | assertion | handwritten |  | 23 | **none** |
| `a_sck_d_is_last_sck` | assertion | trace_mined |  | 8 |  (spi_slave.D002) |
| `a_sck_edge_clears_idle_counter` | assertion | trace_mined |  | 26 |  (spi_slave.D007) |
| `a_silence_forces_dead` | assertion | handwritten |  | 21 | **none** |
| `a_state_legal` | assertion | handwritten |  | 0 | **none** |
| `a_strobe_count_excludes_crc` | assertion | handwritten |  | 50 | **none** |
| `a_strobe_follows_byte_done` | assertion | trace_mined |  | 18 |  (spi_slave.D008) |
| `a_strobe_not_with_end_pulse` | assertion | handwritten |  | 4 | **none** |
| `a_strobe_one_clock` | assertion | handwritten |  | 5 | **none** |
| `a_strobe_only_from_write` | assertion | handwritten |  | 5 | **none** |
| `a_truncated_command_aborts` | assertion | handwritten |  | 25 | **none** |
| `a_turn_entry` | assertion | handwritten |  | 20 | **none** |
| `a_write_always_resolved` | assertion | handwritten |  | 9 | **none** |
| `a_write_entry` | assertion | handwritten |  | 41 | **none** |
| `c_abort_after_timeout` | cover | handwritten | 39 |  | **none** |
| `c_abort_framed` | cover | handwritten | 51 |  | **none** |
| `c_abort_mid_byte` | cover | handwritten | 32 |  | **none** |
| `c_abort_short` | cover | handwritten | 65816 |  | **none** |
| `c_addr_load` | cover | handwritten | 3335 |  | **none** |
| `c_addr_wrap` | cover | handwritten | 81 |  | **none** |
| `c_burst_read` | cover | handwritten | 15522 |  | **none** |
| `c_closed_before_command_after_read` | cover | handwritten | 65291 |  | **none** |
| `c_closed_before_command_after_write` | cover | handwritten | 5 |  | **none** |
| `c_committed` | cover | handwritten | 743 |  | **none** |
| `c_cs_fall` | cover | handwritten | 69162 |  | **none** |
| `c_cs_n_d_is_last_cs_n` | cover | trace_mined | 138308 |  |  (spi_slave.D003) |
| `c_cs_rise` | cover | handwritten | 69148 |  | **none** |
| `c_enter_read` | cover | handwritten | 2449 |  | **none** |
| `c_enter_turn` | cover | handwritten | 2468 |  | **none** |
| `c_enter_write` | cover | handwritten | 867 |  | **none** |
| `c_idle_counter_never_past_timeout` | cover | trace_mined | 766 |  |  (spi_slave.D001) |
| `c_idle_counter_steps` | cover | trace_mined | 16472920 |  |  (spi_slave.D004) |
| `c_idle_counter_zero_after_cs_high` | cover | trace_mined | 1175914 |  |  (spi_slave.D006) |
| `c_in_reset` | cover | handwritten | 625 |  | **none** |
| `c_miso_bit_launched` | cover | handwritten | 146181 |  | **none** |
| `c_miso_driven` | cover | handwritten | 7358768 |  | **none** |
| `c_miso_quiet_antecedent` | cover | gap_closure | 9642728 |  | **none** |
| `c_miso_quiet_dead` | cover | gap_closure | 104094 |  | **none** |
| `c_miso_quiet_turn` | cover | gap_closure | 1012986 |  | **none** |
| `c_no_strobe_with_sck_quiet_low` | cover | trace_mined | 10023782 |  |  (spi_slave.D005) |
| `c_rd_byte_done` | cover | handwritten | 17960 |  | **none** |
| `c_rd_first` | cover | handwritten | 2452 |  | **none** |
| `c_read_closed_mid_byte` | cover | handwritten | 22 |  | **none** |
| `c_read_dead_before_command` | cover | handwritten | 2 |  | **none** |
| `c_reset_after_cs_low` | cover | gap_closure | 16 |  | **none** |
| `c_reset_after_idle_count` | cover | gap_closure | 16 |  | **none** |
| `c_reset_after_sck_high` | cover | gap_closure | 8 |  | **none** |
| `c_sck_d_is_last_sck` | cover | trace_mined | 601928 |  |  (spi_slave.D002) |
| `c_sck_edge_clears_idle_counter` | cover | trace_mined | 601900 |  |  (spi_slave.D007) |
| `c_second_strobe` | cover | handwritten | 12069 |  | **none** |
| `c_strobe` | cover | handwritten | 12896 |  | **none** |
| `c_strobe_follows_byte_done` | cover | trace_mined | 12896 |  |  (spi_slave.D008) |
| `c_timeout_in_cmd` | cover | handwritten | 7 |  | **none** |
| `c_timeout_in_read` | cover | handwritten | 6 |  | **none** |
| `c_timeout_in_write` | cover | handwritten | 33 |  | **none** |
| `c_write_closed` | cover | handwritten | 825 |  | **none** |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `spi_slave.715.AIM.18` | accepted | **none** |
