# Shadow model of `spi_slave` - 2026-12-18 - commit 2765ce3

Scratch run: `2026-12-18_150354_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 20000 clocks each, 110242 values compared, 609902 left undefined (None), 25.4 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | not_modelled |
| C2 | description | left_undefined |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | description | not_modelled |
| C7 | description | modelled |
| C8 | description | not_modelled |
| C9 | description | modelled |
| C10 | param:SCK_IDLE_TIMEOUT_CLKS | modelled |
| C11 | param:SCK_IDLE_TIMEOUT_CLKS | modelled |
| C12 | port:sck | modelled |
| C13 | port:sck | not_modelled |
| C14 | port:sdio_out | left_undefined |
| C15 | port:sdio_out | modelled |
| C16 | port:wr_en | modelled |
| C17 | port:wr_en | modelled |
| C18 | port:rd_byte_done | modelled |
| C19 | port:integrity_ok | left_undefined |
| C20 | port:txn_abort | left_undefined |

- C1: "SPI slave front end for the PMIC supervisor." - A title; no behaviour of its own.

- C2: "Converts bus transactions into addr / wr_en / wdata / rdata accesses on reg_file." - The command byte's layout (read/write bit, address bits) is never stated, so addr and wdata are None on every clock.

- C3: "Mode 0 (CPOL = 0, CPHA = 0), MSB first, 4-wire: data arrives on MOSI (port sdio_in) and leaves on MISO (sdio_out, enabled by sdio_oe, which pmic_top gates onto the pin)." - A bit is taken on each rising SCK edge seen with CS low (sck sampled 1 after 0); the model counts these rises per frame to place the byte boundaries. sdio_out is None on every clock: which byte and which clock it changes on are never stated.

- C4: "Frames are half duplex - the slave never sends while it receives - the framing of the original 3-wire bus, kept so the host protocol did not change when the data line was split." - sdio_oe is 0 in a frame begun from idle until the 16th rising SCK edge: whatever the command, the slave is receiving during the command byte and, on a read, the turnaround byte.

- C5: "SCK, CS and MOSI are oversampled in the supervisor clock domain rather than SCK being used as a clock: that keeps the design in one clock domain, keeps SCK off the global clock network, and is what makes digital filtering of SCK possible at all." - Edges are found by comparing each sampled sck with the one before; the clocks between an edge and the outputs it moves are never stated, so the model allows LATENCY (3) clocks after an SCK edge and IDLE_MARGIN (8) after CS rises before it predicts.

- C6: "Filtering required as a 450 kHz half-bridge large voltage swings sits a few centimetres away for the life of the board." - Rationale; the filter is in pmic_top.

- C7: "Write frame: [cmd] [data ...] [CRC] Read frame: [cmd] [turnaround] [data ...]" - Rises 1-8 are the command byte; on a read rises 9-16 are the turnaround and read data bytes end on rises 24, 32, ...; on a write data bytes end on rises 16, 24, ... and the last byte is the CRC. Used for the windows of sdio_oe, wr_en and rd_byte_done.

- C8: "The turnaround BYTE, rather than a single dummy bit, exists because MCU hardware SPI peripherals clock whole 8- or 16-bit frames and cannot generate a lone 9th clock." - Rationale for the turnaround byte's length, which the frame layout already gives.

- C9: "On the original shared data line it also gave the master eight clocks to release the line before the slave drove it; with separate MOSI and MISO it is simply the dummy byte a host clocks before read data." - The slave does not drive during the turnaround: sdio_oe 0 before the 16th rise, as in the half-duplex clause.

- C10: "SCK_IDLE_TIMEOUT_CLKS: SCK silent this long with CS still low means the master died mid-transaction." - Clocks since the last SCK edge (or since CS fell) are counted while CS is low; once they reach SCK_IDLE_TIMEOUT_CLKS + LATENCY the transaction is over. What the slave does at a later SCK edge with CS still low is never stated, so the frame is unknown (all None) from that edge until CS has been high for IDLE_MARGIN clocks.

- C11: "Without this the slave can sit waiting forever, and on a read it would keep MISO active." - After the timeout (silence of SCK_IDLE_TIMEOUT_CLKS + LATENCY clocks with CS low) sdio_oe is 0 until the next SCK edge, read or write.

- C12: "Already synchronised AND filtered in pmic_top." - The inputs are used as sampled, with no synchroniser in the model.

- C13: "This module never sees a raw pin, and all three lines must use IDENTICAL filter settings - unequal delay between sck and sdio_in (MOSI) shifts the data relative to the clock." - A requirement on pmic_top's filters, not visible at this module's ports.

- C14: "sdio_out: MISO data." - None on every clock: the byte read and the clock each bit appears on are never stated.

- C15: "sdio_oe: high exactly while in S_READ; pmic_top drives MISO = sdio_out only then and holds it low at every other time." - sdio_oe is 0 when CS has been high for IDLE_MARGIN clocks (no frame, so not in S_READ), 0 before the 16th rise of a frame begun from idle, and 0 after the idle timeout; None elsewhere, because whether a frame is a read depends on the unstated command layout.

- C16: "wr_en: one pulse per DATA byte." - No data byte is complete before the 16th rise, so wr_en is 0 before it in a frame begun from idle, and 0 once CS has been high for IDLE_MARGIN clocks; None from the 16th rise to the end of the frame, since which frames are writes and when the pulse falls are never stated.

- C17: "Never pulses for the command byte or the CRC byte - see BLOCK 5." - wr_en is 0 throughout the command byte (before the 16th rise). The CRC byte is known only when CS rises, so the pulses around it are None; BLOCK 5 is not in the contract.

- C18: "rd_byte_done: one-clock pulse when a READ data byte has been fully clocked out, on its eighth rising SCK edge, while addr still names that byte" - Read data bytes end on rises 24, 32, ...; rd_byte_done is 0 in a frame begun from idle except within LATENCY clocks after such a rise (None there, since read or write is unknown), and 0 once CS has been high for IDLE_MARGIN clocks.

- C19: "integrity_ok: CS rose on a byte boundary, length was legal, CRC checked out" - None on every clock: the CRC polynomial, the legal lengths, and whether this is a pulse or a level are never stated.

- C20: "txn_abort: write transaction ended any other way" - None on every clock: whether a frame is a write depends on the unstated command layout, and whether this is a pulse or a level is never stated.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. The contract does not give the command byte's layout, the CRC, rd_first's meaning or any latency, so the model predicts only command-independent zeros: sdio_oe, wr_en and rd_byte_done are 0 after CS has been high for 8 clocks; in a frame begun from idle sdio_oe and wr_en are 0 before the 16th rising SCK edge and rd_byte_done is 0 except within 3 clocks after rises 24, 32, ...; sdio_oe is 0 after SCK has been silent for SCK_IDLE_TIMEOUT_CLKS + 3 clocks with CS low. Every other output, every output in reset, and every output of a frame not begun from idle or restarted after the timeout, is None.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
