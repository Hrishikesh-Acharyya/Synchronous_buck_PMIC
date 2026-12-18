# Shadow model of `spi_slave` - 2026-12-18 - commit 85fc1d0

Scratch run: `2026-12-18_161739_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 8, 40000 clocks each, 2471943 values compared, 408309 left undefined (None), 59.8 s.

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
| C41 | param:SCK_IDLE_TIMEOUT_CLKS | modelled |
| C42 | param:SCK_IDLE_TIMEOUT_CLKS | modelled |
| C43 | port:sck | modelled |
| C44 | port:sck | not_modelled |
| C45 | port:sdio_out | modelled |
| C46 | port:sdio_oe | modelled |
| C47 | port:addr | modelled |
| C48 | port:wr_en | modelled |
| C49 | port:wr_en | modelled |
| C50 | port:wdata | modelled |
| C51 | port:rdata | modelled |
| C52 | port:rd_first | modelled |
| C53 | port:rd_byte_done | modelled |
| C54 | port:integrity_ok | modelled |
| C55 | port:txn_abort | modelled |

- C1: "SPI slave front end for the PMIC supervisor." - A title; no behaviour of its own.

- C2: "Converts bus transactions into addr / wr_en / wdata / rdata accesses on reg_file." - The model decodes each frame into the reg_file-side outputs addr, wr_en and wdata, and serialises rdata onto sdio_out, as the frame-detail and timing clauses below say.

- C3: "Mode 0 (CPOL = 0, CPHA = 0), MSB first, 4-wire: data arrives on MOSI (port sdio_in) and leaves on MISO (sdio_out, enabled by sdio_oe, which pmic_top gates onto the pin)." - MOSI bits are taken at detected SCK rises and shifted in MSB first; MISO (sdio_out) changes at detected SCK falls, MSB first; sdio_oe is modelled as its own output (C30).

- C4: "Frames are half duplex - the slave never sends while it receives - the framing of the original 3-wire bus, kept so the host protocol did not change when the data line was split." - sdio_oe is 0 through the command byte, the turnaround byte and every write (C30).

- C5: "SCK, CS and MOSI are oversampled in the supervisor clock domain rather than SCK being used as a clock: that keeps the design in one clock domain, keeps SCK off the global clock network, and is what makes digital filtering of SCK possible at all." - The model is stepped on clk only and finds SCK and CS edges by comparing each sample with the one before (C19).

- C6: "Filtering required as a 450 kHz half-bridge large voltage swings sits a few centimetres away for the life of the board." - Rationale; the filtering is in pmic_top, not at these ports.

- C7: "Write frame: [cmd] [data ...] [CRC] Read frame: [cmd] [turnaround] [data ...]" - States CMD, then WR for a write (data and CRC bytes), or TURN then READ for a read.

- C8: "The turnaround BYTE, rather than a single dummy bit, exists because MCU hardware SPI peripherals clock whole 8- or 16-bit frames and cannot generate a lone 9th clock." - Rationale for the turnaround's length, which C7 and C30 already give.

- C9: "On the original shared data line it also gave the master eight clocks to release the line before the slave drove it; with separate MOSI and MISO it is simply the dummy byte a host clocks before read data." - The turnaround byte is eight rises in TURN with sdio_oe 0; its MOSI bits are only counted (and fed to the CRC, which a read never uses).

- C10: "Command byte: bit 7 = R/W (1 = read, 0 = write), bits 6:0 = start address; no other field." - At the command byte's 8th rise rw = byte bit 7 and addr = byte bits 6:0 (C22).

- C11: "The address steps by one per data byte in both directions and wraps 0x7F -> 0x00." - addr + 1 modulo 128 the clk after each wr_en and at each read data byte's 8th rise.

- C12: "No length field: CS ends a frame." - A frame runs from a detected CS fall to a detected CS rise; the model counts bytes without any limit but the saturating byte count.

- C13: "Write: [cmd] [data 0] ... [data N-1] [CRC]; data k goes to addr + k." - Each released data byte comes out on wdata with addr = start + k (C24).

- C14: "CRC byte = CRC-8 over the cmd and data bytes: polynomial 0x07, init 0x00, MSB first, no reflection, no final XOR." - crc_bit(): bitwise MSB-first CRC-8, polynomial 0x07, initial 0.

- C15: "The slave runs the same CRC over every bit from CS falling, CRC byte included, and needs 0." - The remainder is cleared at the CS fall and updated with every MOSI bit taken at a rise (whatever the state but S_DEAD); integrity_ok needs it 0 at the CS rise.

- C16: "Read: [cmd] [turnaround] [data from addr] [addr + 1] ... for as long as the host clocks; no CRC, no length rule." - In READ every 8 rises end a data byte and step addr; a read gets no integrity_ok or txn_abort (C35).

- C17: "Turnaround MOSI is ignored." - The turnaround's MOSI bits change nothing at the ports.

- C18: "No synchroniser inside: in pmic_top each pin passes a 2-flop input_sync and an SPI_FILTER_CLKS (8) input_debounce, so a pin edge reaches sck / cs_n / sdio_in about 10 clks later, equally on all three." - No delay in the model: an edge of sck or cs_n acts at the clk edge that first samples it (C19). The pin-to-port delay is pmic_top's and not visible here.

- C19: "Here a port edge is detected at the first clk edge that sees the new level (compared with the one-clk delayed copy sck_d / cs_n_d)." - sck_d and cs_n_d hold the previous sample; a rise or fall is a difference between the sample and its copy. Their values after a reset are never stated, so on the first clock after a reset both values are tried and outputs that depend on them are None.

- C20: "Every registered output (addr, wr_en, wdata, sdio_out, sdio_oe, integrity_ok, txn_abort) changes AT that clk edge; rd_first and rd_byte_done are combinational, high only in the clk cycle that ends at it." - The registered outputs take their new values in the step of the detecting edge. rd_first and rd_byte_done are high only in the clk cycle before the detecting edge; just after every edge, where they are read, the delayed copy equals the sample and they are 0, so both are returned 0 on every clock out of reset.

- C21: "MOSI is sdio_in sampled at a detected SCK rise; MISO changes only at a detected SCK fall." - The bit shifted in is sdio_in of the step with the rise; sdio_out changes only in steps with a detected fall.

- C22: "Command: at its 8th rise addr <= cmd[6:0]; rw <= cmd[7]." - As C10, in the step of the 8th rise.

- C23: "wr_en: data byte k is held until the NEXT byte (data k+1 or the CRC) completes." - held keeps the last completed write byte; the first data byte only fills it.

- C24: "At that byte's 8th rise wr_en goes high for one clk with wdata = data k and addr = start + k; addr increments on the next clk." - In the step of the 8th rise of the next byte: wr_en 1, wdata = held byte, addr unchanged; in the next step wr_en 0 and addr + 1.

- C25: "So N data bytes give N wr_en pulses, the CRC byte none, all of them BEFORE CS rises and before the frame is judged: the consumer must stage them until integrity_ok / txn_abort." - Follows from C23-C24: the last byte of a write (the CRC) is never released.

- C26: "wdata and addr hold their last value between frames (reset 0x00); cs_fall does not clear addr." - addr and wdata are 0 in reset and change only as C22, C24 and C29 say. After a reset with CS low, or a frame whose readings differ, they are None until the next command byte (addr) or the next wr_en (wdata) sets them in every reading.

- C27: "Read: rd_first is high for one clk at the 7th SCK fall of the turnaround byte, where sdio_out <= rdata[7] (byte at addr) is first loaded." - At a fall in TURN with 7 bits counted the shifter takes rdata and sdio_out = rdata bit 7; rd_first is 0 at every sampling point (C20).

- C28: "At every SCK fall in S_READ with no bits yet in the byte (including the fall after the turnaround's 8th rise) the shifter reloads from rdata and sdio_out <= rdata[7]; at the next seven falls it shifts out bits 6..0." - At a fall in READ with 0 bits counted: shifter = rdata, sdio_out = bit 7; with b bits counted (1..7): sdio_out = shifter bit 7 - b. sdio_out is None from a reset until its first load.

- C29: "At each data byte's 8th rise rd_byte_done is high (addr = that byte) and addr increments, so the next byte is loaded from rdata for addr + 1 at the following fall." - In READ the step of each 8th rise returns addr + 1; rd_byte_done is 0 at every sampling point (C20).

- C30: "sdio_oe: 1 from the clk edge that detects the turnaround's 8th rise (entry to S_READ) until the edge that detects CS rising or that enters S_DEAD; 0 at all other times, including the whole cmd and turnaround bytes and every write." - sdio_oe set in the step of the turnaround's 8th rise, cleared in the step of a CS rise or of entry to S_DEAD, 0 otherwise and in reset; None only while a frame's start was not seen (CS low at the end of a reset).

- C31: "sdio_out is only meaningful while sdio_oe = 1: it is not cleared when a read ends." - sdio_out keeps its last value after a read and is compared on every clock once it has been loaded.

- C32: "End of frame, at the clk edge that detects CS rising: one-clk pulse on integrity_ok OR txn_abort, only when rw = 0 (a write, or a cmd byte that never completed - rw is cleared at CS falling)." - In the step of a detected CS rise with rw 0 exactly one of integrity_ok, txn_abort is 1; both are 0 on every other clock. rw is cleared at the CS fall.

- C33: "integrity_ok needs ALL of: not S_DEAD, bit count 0 (no partial byte), at least 3 whole bytes (cmd + data + CRC; the count saturates at 15), CRC remainder 0." - ok = state not DEAD and bitcnt 0 and bytecnt >= 3 (bytecnt saturating at 15) and crc 0.

- C34: "Otherwise txn_abort." - txn_abort = not ok, for rw 0.

- C35: "A read (cmd bit 7 = 1, completed) gives neither pulse, even if it stopped mid-byte or timed out." - rw 1 at the CS rise: both 0.

- C36: "CS rising mid-byte: the partial byte is dropped, a write gets txn_abort, state returns to S_IDLE, sdio_oe falls." - At a CS rise the state goes to IDLE and sdio_oe to 0 whatever the bit count; a write with bitcnt != 0 gets txn_abort.

- C37: "CS falling starts a new frame from any state (bit/byte count, CRC, rw and held byte cleared)." - At a detected CS fall: state CMD, bitcnt, bytecnt, CRC and rw 0, no held byte. Whether an SCK edge detected at the same clk edge is part of the new frame is not stated, so both readings are kept and outputs that differ are None.

- C38: "SCK idle timeout: idle_counter is held at 0 while cs_n is high and on every detected SCK edge, else counts each clk." - cnt = 0 in a step with cs_n 1 or a detected SCK edge, else cnt + 1.

- C39: "When it equals SCK_IDLE_TIMEOUT_CLKS (100000 = 2 ms at 50 MHz) a one-clk sck_timeout fires (about N + 1 clks after the last SCK edge) and the next clk enters S_DEAD unless idle." - When the count before an edge equals N, the model enters S_DEAD at that edge or at the next one: the contract places sck_timeout only "about" N + 1 clks after the last SCK edge, so both are kept and the clock between them is None where they differ. What an SCK or CS edge detected on the clk the timeout takes effect does is never stated, so every order is kept: the timeout wins and the edge is lost, the edge wins and the frame goes on, or the edge acts in the old state and S_DEAD follows at the same clk; a CS rise there is judged either side of the timeout, or not at all. Outputs that differ between these are None until the frame ends and the next command byte or wr_en sets them again.

- C40: "S_DEAD releases no held byte, drops sdio_oe, stops addr and rd_byte_done, and lasts until CS rises; a timed-out write then gets txn_abort whatever its length and CRC." - In DEAD SCK edges are ignored (no wr_en, no addr step, no MISO change), sdio_oe is 0, and at the CS rise a write gets txn_abort.

- C41: "SCK_IDLE_TIMEOUT_CLKS: SCK silent this long with CS still low means the master died mid-transaction." - N for the idle timeout (C39), taken from the parameters (22 in this build).

- C42: "Without this the slave can sit waiting forever, and on a read it would keep MISO active." - The timeout drops sdio_oe (C40).

- C43: "Already synchronised AND filtered in pmic_top." - The inputs are used as sampled, with no synchroniser or filter in the model.

- C44: "This module never sees a raw pin, and all three lines must use IDENTICAL filter settings - unequal delay between sck and sdio_in (MOSI) shifts the data relative to the clock." - A requirement on pmic_top's filters, not visible at this module's ports.

- C45: "sdio_oe: high exactly while in S_READ; pmic_top drives MISO = sdio_out only then and holds it low at every other time." - As C30; the gating onto the pin is pmic_top's.

- C46: "sdio_oe: 1 exactly from entry to S_READ until CS rises or S_DEAD; 0 otherwise (header Timing notes)" - As C30.

- C47: "cmd[6:0] at the cmd byte's 8th SCK rise, then +1 the clk after each wr_en and at each read byte's 8th rise; wraps 0x7F -> 0x00; held between frames" - As C22, C24, C29 and C26.

- C48: "wr_en: one pulse per DATA byte." - As C23-C25.

- C49: "Never pulses for the command byte or the CRC byte - see BLOCK 5." - No pulse at the command byte; the CRC byte stays held. BLOCK 5 is not in the contract.

- C50: "wdata: the released data byte; valid while wr_en is high, held after" - As C24 and C26.

- C51: "rdata: reg_file's byte at addr; loaded into the shifter at SCK falls in S_TURN (7th) and S_READ (byte boundary)" - As C27 and C28.

- C52: "rd_first: combinational, high for one clk at the turnaround byte's 7th SCK fall, the clk the first read byte is loaded from rdata" - 0 at every sampling point, as C20; None in reset.

- C53: "rd_byte_done: one-clock pulse when a READ data byte has been fully clocked out, on its eighth rising SCK edge, while addr still names that byte" - 0 at every sampling point, as C20; None in reset.

- C54: "integrity_ok: CS rose on a byte boundary, length was legal, CRC checked out" - As C32-C33.

- C55: "txn_abort: write transaction ended any other way" - As C34.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. The model is the contract's machine (delayed copies, command / write / turnaround / read / dead states, bit and byte counts, CRC-8 0x07 over every bit, held write byte, MISO shifter, idle counter), run as a set of candidate states so that the choices the contract leaves open are all kept: the delayed copies' values after a reset, an SCK edge at the same clk edge as a CS edge, whether the idle timeout enters S_DEAD at the edge that sees the count equal N or at the one after, and what an SCK or CS edge on that same clk does (the timeout first, the edge first, or both). An output is returned only where every candidate agrees. A frame whose CS fall was not seen (CS low at the end of a reset) is unknown until CS rises. rd_first and rd_byte_done are high only in the cycle that ends at the detecting edge, so they are 0 where the harness reads them. In reset addr and wdata are 0x00 and sdio_oe 0; the other outputs' reset values are not stated (None).

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
