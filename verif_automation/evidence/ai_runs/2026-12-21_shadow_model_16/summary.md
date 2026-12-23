# Shadow model of `spi_slave` - 2026-12-21 - commit a1ee5bf

Scratch run: `2026-12-21_015740_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 8, 60000 clocks each, 4298691 values compared, 21579 left undefined (None), 115.4 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | not_modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | not_modelled |
| C7 | description | modelled |
| C8 | description | not_modelled |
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
| C50 | param:SCK_IDLE_TIMEOUT_CLKS | modelled |
| C51 | param:SCK_IDLE_TIMEOUT_CLKS | modelled |
| C52 | port:sck | modelled |
| C53 | port:sck | not_modelled |
| C54 | port:sdio_out | modelled |
| C55 | port:sdio_oe | modelled |
| C56 | port:addr | modelled |
| C57 | port:wr_en | modelled |
| C58 | port:wr_en | modelled |
| C59 | port:wdata | modelled |
| C60 | port:rdata | modelled |
| C61 | port:rd_first | modelled |
| C62 | port:rd_byte_done | modelled |
| C63 | port:integrity_ok | modelled |
| C64 | port:txn_abort | modelled |

- C1: "SPI slave front end for the PMIC supervisor." - A title; no behaviour of its own.

- C2: "Converts bus transactions into addr / wr_en / wdata / rdata accesses on reg_file." - Each frame is decoded into addr, wr_en and wdata, and rdata is shifted out on sdio_out, as the frame and timing clauses below say.

- C3: "Mode 0 (CPOL = 0, CPHA = 0), MSB first, 4-wire: data arrives on MOSI (port sdio_in) and leaves on MISO (sdio_out, enabled by sdio_oe, which pmic_top gates onto the pin)." - MOSI bits are taken at detected SCK rises into an MSB-first shift register; sdio_out changes at detected SCK falls, MSB first; sdio_oe is its own output (C30).

- C4: "Frames are half duplex - the slave never sends while it receives - the framing of the original 3-wire bus, kept so the host protocol did not change when the data line was split." - sdio_oe stays 0 through the command byte, the turnaround byte and every write (C30).

- C5: "SCK, CS and MOSI are oversampled in the supervisor clock domain rather than SCK being used as a clock: that keeps the design in one clock domain, keeps SCK off the global clock network, and is what makes digital filtering of SCK possible at all." - The model steps on clk only and finds SCK and CS edges by comparing each sample with a one-clk delayed copy (C19).

- C6: "Filtering required as a 450 kHz half-bridge large voltage swings sits a few centimetres away for the life of the board." - Rationale; the filtering is in pmic_top, not at these ports.

- C7: "Write frame: [cmd] [data ...] [CRC] Read frame: [cmd] [turnaround] [data ...]" - Frame states CMD, then WRITE (data and CRC bytes) for a write, or TURN then READ for a read.

- C8: "The turnaround BYTE, rather than a single dummy bit, exists because MCU hardware SPI peripherals clock whole 8- or 16-bit frames and cannot generate a lone 9th clock." - Rationale for the turnaround's length, which C7 and C30 already give.

- C9: "On the original shared data line it also gave the master eight clocks to release the line before the slave drove it; with separate MOSI and MISO it is simply the dummy byte a host clocks before read data." - The turnaround is eight rises in TURN with sdio_oe 0; its MOSI bits only count (C17).

- C10: "Command byte: bit 7 = R/W (1 = read, 0 = write), bits 6:0 = start address; no other field." - At the command byte's 8th rise rw = bit 7, addr = bits 6:0 (C22).

- C11: "The address steps by one per data byte in both directions and wraps 0x7F -> 0x00." - addr + 1 modulo 128 the clk after each wr_en (C24) and at each read data byte's 8th rise (C29).

- C12: "No length field: CS ends a frame." - A frame runs from a detected CS fall to a detected CS rise, with no byte limit but the saturating byte count (C33).

- C13: "Write: [cmd] [data 0] ... [data N-1] [CRC]; data k goes to addr + k." - Each released byte comes out on wdata with addr = start + k (C24).

- C14: "CRC byte = CRC-8 over the cmd and data bytes: polynomial 0x07, init 0x00, MSB first, no reflection, no final XOR." - crc_bit(): bitwise MSB-first CRC-8, polynomial 0x07, initial 0, no reflection or final XOR.

- C15: "The slave runs the same CRC over every bit from CS falling, CRC byte included, and needs 0." - The remainder is cleared at the CS fall and updated with every MOSI bit taken at a rise in CMD, WRITE, TURN and READ; integrity_ok needs it 0 at the CS rise.

- C16: "Read: [cmd] [turnaround] [data from addr] [addr + 1] ... for as long as the host clocks; no CRC, no length rule." - In READ every 8 rises end a data byte and step addr, with no limit; a read gets no integrity_ok or txn_abort (C35).

- C17: "Turnaround MOSI is ignored." - Turnaround bits change no output.

- C18: "No synchroniser inside: in pmic_top each pin passes a 2-flop input_sync and an SPI_FILTER_CLKS (8) input_debounce, so a pin edge reaches sck / cs_n / sdio_in about 10 clks later, equally on all three." - No delay in the model: an edge of sck or cs_n acts at the clk edge that first samples it (C19); the pin-to-port delay is pmic_top's.

- C19: "Here a port edge is detected at the first clk edge that sees the new level (compared with the one-clk delayed copy sck_d / cs_n_d)." - sck_d and cs_n_d hold the previous sample; an edge is a difference between sample and copy. Their values after a reset are not stated, so both values of each are kept as candidates after every reset; outputs on which the candidates differ (a frame whose CS fall fell in the reset) are None until they agree again.

- C20: "Every registered output (addr, wr_en, wdata, sdio_out, sdio_oe, integrity_ok, txn_abort) changes AT that clk edge; rd_first and rd_byte_done are combinational, high only in the clk cycle that ends at it." - Registered outputs change in the step of the detecting edge. rd_first and rd_byte_done are high only in the cycle ending at the detecting edge; just after every edge, where the harness reads them, the copies equal the samples, so both are returned 0 on every clock out of reset (None in reset).

- C21: "MOSI is sdio_in sampled at a detected SCK rise; MISO changes only at a detected SCK fall." - The bit shifted in is sdio_in of the step with the rise; sdio_out changes only in steps with a detected fall.

- C22: "Command: at its 8th rise addr <= cmd[6:0]; rw <= cmd[7]." - In the step of the 8th rise in CMD: addr = byte bits 6:0, rw = bit 7, state TURN (read) or WRITE.

- C23: "wr_en: data byte k is held until the NEXT byte (data k+1 or the CRC) completes." - held keeps the last completed byte in WRITE; the first data byte only fills it.

- C24: "At that byte's 8th rise wr_en goes high for one clk with wdata = data k and addr = start + k; addr increments on the next clk." - In the step of the next byte's 8th rise: wr_en 1, wdata = held, addr unchanged; in the next step wr_en 0 and addr + 1 (whatever else happens on that clk but a reset).

- C25: "So N data bytes give N wr_en pulses, the CRC byte none, all of them BEFORE CS rises and before the frame is judged: the consumer must stage them until integrity_ok / txn_abort." - Follows from C23-C24: the last byte of a write is never released; a CS rise drops it.

- C26: "wdata and addr hold their last value between frames (reset 0x00); cs_fall does not clear addr." - addr and wdata are 0 in reset and change only as C22, C24 and C29 say; the CS fall leaves them.

- C27: "Read: rd_first is high for one clk at the 7th SCK fall of the turnaround byte, where sdio_out <= rdata[7] (byte at addr) is first loaded." - At that fall the shifter takes rdata and sdio_out = rdata bit 7. Which fall is the turnaround's 7th is open: the fall after its 7th rise, or the 7th fall counted from entry to S_TURN (the first being the fall after the command's 8th rise, so the one after the 6th rise). Both are kept as candidates, so sdio_out is None between the two falls when they give different values. rd_first itself is 0 at every sampling point (C20).

- C28: "At every SCK fall in S_READ with no bits yet in the byte (including the fall after the turnaround's 8th rise) the shifter reloads from rdata and sdio_out <= rdata[7]; at the next seven falls it shifts out bits 6..0." - A fall in READ with 0 bits counted: shifter = rdata, sdio_out = bit 7; with b bits counted (1..7): sdio_out = shifter bit 7 - b.

- C29: "At each data byte's 8th rise rd_byte_done is high (addr = that byte) and addr increments, so the next byte is loaded from rdata for addr + 1 at the following fall." - In READ the step of each 8th rise returns addr + 1 (mod 128); rd_byte_done is 0 at every sampling point (C20).

- C30: "sdio_oe: 1 from the clk edge that detects the turnaround's 8th rise (entry to S_READ) until the edge that detects CS rising or that enters S_DEAD; 0 at all other times, including the whole cmd and turnaround bytes and every write." - sdio_oe set in the step of the turnaround's 8th rise; cleared in the step of a CS rise or of entry to S_DEAD; 0 in reset and otherwise.

- C31: "sdio_out is only meaningful while sdio_oe = 1: it is not cleared when a read ends." - sdio_out keeps its last value after a read and is compared on every clock once loaded; its reset value is not stated, so it is None from a reset until its next load.

- C32: "End of frame, at the clk edge that detects CS rising: one-clk pulse on integrity_ok OR txn_abort, only when rw = 0 (a write, or a cmd byte that never completed - rw is cleared at CS falling)." - In the step of a detected CS rise with rw 0 exactly one of integrity_ok, txn_abort is 1; both 0 on every other clock and in reset. A CS rise in S_IDLE (a frame whose start fell in a reset) is not covered: both are None on that clock.

- C33: "integrity_ok needs ALL of: not S_DEAD, bit count 0 (no partial byte), at least 3 whole bytes (cmd + data + CRC; the count saturates at 15), CRC remainder 0." - ok = state not DEAD and bitcnt 0 and bytecnt >= 3 (saturating at 15) and crc 0.

- C34: "Otherwise txn_abort." - txn_abort = not ok, when rw is 0.

- C35: "A read (cmd bit 7 = 1, completed) gives neither pulse, even if it stopped mid-byte or timed out." - rw 1 at the CS rise: both 0.

- C36: "CS rising mid-byte: the partial byte is dropped, a write gets txn_abort, state returns to S_IDLE, sdio_oe falls." - At a CS rise the state goes to IDLE and sdio_oe to 0 whatever the bit count; a write with bitcnt != 0 gets txn_abort.

- C37: "CS falling starts a new frame from any state (bit/byte count, CRC, rw and held byte cleared)." - At a detected CS fall: state CMD, bit and byte count, CRC, rw 0, no held byte. Whether an SCK edge detected on the same clk is the new frame's first edge is not stated; both are kept (it only happens after a reset with this stimulus).

- C38: "SCK idle timeout: idle_counter is held at 0 while cs_n is high and on every detected SCK edge, else counts each clk." - cnt = 0 in a step with cs_n 1 or a detected SCK edge, else cnt + 1.

- C39: "When it equals SCK_IDLE_TIMEOUT_CLKS (100000 = 2 ms at 50 MHz) a one-clk sck_timeout fires (about N + 1 clks after the last SCK edge) and the next clk enters S_DEAD unless idle." - sck_timeout (internal) is set at the edge where the counter read equals N and no SCK edge is detected (C42-C43); the next edge enters DEAD unless the state is IDLE.

- C40: "S_DEAD releases no held byte, drops sdio_oe, stops addr and rd_byte_done, and lasts until CS rises; a timed-out write then gets txn_abort whatever its length and CRC." - In DEAD SCK edges change no output (no wr_en, no addr step, no MISO change), sdio_oe is 0, and at the CS rise a write gets txn_abort.

- C41: "Let L be the clk edge that detects an SCK edge (idle_counter <= 0); after edge L + k it holds k." - As C38: the counter is 0 after an edge with a detected SCK edge and counts each clk after.

- C42: "At L + N + 1 it reads N." - The timeout test at each edge reads the counter as it was before that edge.

- C43: "An SCK edge detected at that same clk edge wins: the counter restarts, sck_timeout stays 0 and the frame goes on." - sck_timeout is set only when no SCK edge is detected at the edge that reads N.

- C44: "So SCK may be silent for exactly N clks (no SCK edge detected at L + 1 .. L + N) with no effect." - Follows from C41-C43 in the model; the profile drives stalled phases of N - 1, N and N + 1 clks to check it.

- C45: "Otherwise sck_timeout is high in the clk ending at L + N + 2, the edge that enters S_DEAD." - The step at L + N + 2 enters DEAD (sdio_oe 0) unless the state is IDLE or CS rises or falls there.

- C46: "An SCK edge detected at L + N + 2 (silent N + 1 clks) does not undo the timeout, but what that edge does is still decided from the OLD state: a fall in S_READ still loads or shifts sdio_out while sdio_oe drops to 0 on the same edge, so that bit is never driven; the turnaround's 7th fall still loads the shifter and pulses rd_first; a byte- completing rise in S_WRITE still releases the held byte (wr_en with wdata, addr + 1 on the next clk, already in S_DEAD), in S_READ still pulses rd_byte_done and steps addr, in S_CMD still captures rw and addr (a read command completing there then gives neither pulse at CS rising)." - In that step the SCK edge is processed in the old state first (sdio_out load or shift, wr_en and wdata, addr step, rw and addr capture), then the state becomes DEAD and sdio_oe 0; the pending addr + 1 after wr_en is still applied on the next clk.

- C47: "Bit and byte count, CRC and rx_shift update as on any edge; idle_counter restarts at 0." - The edge's count, CRC and shift updates are applied before entering DEAD; the counter restarts at 0.

- C48: "A write is still poisoned and ends in txn_abort at CS rising." - The state is DEAD at the CS rise, so a write gets txn_abort.

- C49: "CS rising detected at L + N + 2 instead beats the timeout: the state goes to S_IDLE, never S_DEAD, and the frame is judged as if no timeout had fired." - A CS rise is handled before the timeout: the state goes to IDLE and the frame is judged on its counts and CRC alone.

- C50: "SCK_IDLE_TIMEOUT_CLKS: SCK silent this long with CS still low means the master died mid-transaction." - N of C39 and C41-C49, from the parameters (22 in this build).

- C51: "Without this the slave can sit waiting forever, and on a read it would keep MISO active." - The timeout drops sdio_oe (C40).

- C52: "Already synchronised AND filtered in pmic_top." - The inputs are used as sampled, with no synchroniser or filter in the model.

- C53: "This module never sees a raw pin, and all three lines must use IDENTICAL filter settings - unequal delay between sck and sdio_in (MOSI) shifts the data relative to the clock." - A requirement on pmic_top's filters, not visible at this module's ports.

- C54: "sdio_oe: high exactly while in S_READ; pmic_top drives MISO = sdio_out only then and holds it low at every other time." - As C30; the gating onto the pin is pmic_top's.

- C55: "sdio_oe: 1 exactly from entry to S_READ until CS rises or S_DEAD; 0 otherwise (header Timing notes)" - As C30.

- C56: "cmd[6:0] at the cmd byte's 8th SCK rise, then +1 the clk after each wr_en and at each read byte's 8th rise; wraps 0x7F -> 0x00; held between frames" - As C22, C24, C29 and C26.

- C57: "wr_en: one pulse per DATA byte." - As C23-C25.

- C58: "Never pulses for the command byte or the CRC byte - see BLOCK 5." - No pulse at the command byte; the CRC byte stays held and is dropped at CS rise. BLOCK 5 is not part of the contract.

- C59: "wdata: the released data byte; valid while wr_en is high, held after" - As C24 and C26.

- C60: "rdata: reg_file's byte at addr; loaded into the shifter at SCK falls in S_TURN (7th) and S_READ (byte boundary)" - As C27 and C28.

- C61: "rd_first: combinational, high for one clk at the turnaround byte's 7th SCK fall, the clk the first read byte is loaded from rdata" - 0 at every sampling point out of reset, as C20; None in reset.

- C62: "rd_byte_done: one-clock pulse when a READ data byte has been fully clocked out, on its eighth rising SCK edge, while addr still names that byte" - 0 at every sampling point out of reset, as C20; None in reset.

- C63: "integrity_ok: CS rose on a byte boundary, length was legal, CRC checked out" - As C32-C33.

- C64: "txn_abort: write transaction ended any other way" - As C34.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone, without the RTL, checker or testbench. The model is the contract's machine (delayed copies of SCK and CS, states IDLE / CMD / WRITE / TURN / READ / DEAD, bit and byte counts, CRC-8 0x07 over every bit since CS fell, the held write byte, the MISO shifter, the idle counter and the one-clk sck_timeout), including the timeout boundary the contract now states. The readings it leaves open are kept as candidate states and an output is returned only where every candidate agrees: the delayed copies' values after a reset, which fall is the turnaround's 7th, an SCK edge on the same clk as a CS edge, and a CS rise in S_IDLE. rd_first and rd_byte_done are high only in the cycle that ends at the detecting edge, so they are 0 where the harness reads them. In reset addr and wdata are 0x00, sdio_oe and the pulses 0; sdio_out's reset value is not stated (None until it is next loaded).

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
