/*

# Filename:         spi_slave.v

# File Description: SPI slave front end for the PMIC supervisor. Converts
#                   bus transactions into addr / wr_en / wdata / rdata accesses on
#                   reg_file.
#
#                   Mode 0 (CPOL = 0, CPHA = 0), MSB first, 4-wire: data arrives on
#                   MOSI (port sdio_in) and leaves on MISO (sdio_out, enabled by
#                   sdio_oe, which pmic_top gates onto the pin). Frames are half
#                   duplex - the slave never sends while it receives - the framing of
#                   the original 3-wire bus, kept so the host protocol did not change
#                   when the data line was split. SCK, CS and MOSI are oversampled in
#                   the supervisor clock domain rather than SCK being used as a clock: that keeps
#                   the design in one clock domain, keeps SCK off the global clock
#                   network, and is what makes digital filtering of SCK possible at
#                   all. Filtering required as a 450 kHz half-bridge large voltage swings
#                   sits a few centimetres away for the life of the board.
#
#                   Write frame:  [cmd] [data ...] [CRC]
#                   Read frame:   [cmd] [turnaround] [data ...]
#
#                   The turnaround BYTE, rather than a single dummy bit, exists
#                   because MCU hardware SPI peripherals clock whole 8- or 16-bit
#                   frames and cannot generate a lone 9th clock. On the original
#                   shared data line it also gave the master eight clocks to release
#                   the line before the slave drove it; with separate MOSI and MISO
#                   it is simply the dummy byte a host clocks before read data.
#
#                   ---- Frame detail (added; every byte MSB first) ----
#                   Command byte: bit 7 = R/W (1 = read, 0 = write), bits 6:0 = start
#                   address; no other field. The address steps by one per data byte in
#                   both directions and wraps 0x7F -> 0x00. No length field: CS ends a frame.
#                   Write: [cmd] [data 0] ... [data N-1] [CRC]; data k goes to addr + k.
#                   CRC byte = CRC-8 over the cmd and data bytes: polynomial 0x07, init
#                   0x00, MSB first, no reflection, no final XOR. The slave runs the same
#                   CRC over every bit from CS falling, CRC byte included, and needs 0.
#                   Read: [cmd] [turnaround] [data from addr] [addr + 1] ... for as long
#                   as the host clocks; no CRC, no length rule. Turnaround MOSI is ignored.
#
#                   ---- Timing (added), in clk cycles of this module ----
#                   No synchroniser inside: in pmic_top each pin passes a 2-flop
#                   input_sync and an SPI_FILTER_CLKS (8) input_debounce, so a pin edge
#                   reaches sck / cs_n / sdio_in about 10 clks later, equally on all three.
#                   Here a port edge is detected at the first clk edge that sees the new
#                   level (compared with the one-clk delayed copy sck_d / cs_n_d). Every
#                   registered output (addr, wr_en, wdata, sdio_out, sdio_oe,
#                   integrity_ok, txn_abort) changes AT that clk edge; rd_first and
#                   rd_byte_done are combinational, high only in the clk cycle that ends
#                   at it. MOSI is sdio_in sampled at a detected SCK rise; MISO changes
#                   only at a detected SCK fall.
#                   Command: at its 8th rise addr <= cmd[6:0]; rw <= cmd[7].
#                   wr_en: data byte k is held until the NEXT byte (data k+1 or the CRC)
#                   completes. At that byte's 8th rise wr_en goes high for one clk with
#                   wdata = data k and addr = start + k; addr increments on the next clk.
#                   So N data bytes give N wr_en pulses, the CRC byte none, all of them
#                   BEFORE CS rises and before the frame is judged: the consumer must
#                   stage them until integrity_ok / txn_abort. wdata and addr hold their
#                   last value between frames (reset 0x00); cs_fall does not clear addr.
#                   Read: rd_first is high for one clk at the 7th SCK fall of the
#                   turnaround byte, where sdio_out <= rdata[7] (byte at addr) is first
#                   loaded. At every SCK fall in S_READ with no bits yet in the byte
#                   (including the fall after the turnaround's 8th rise) the shifter
#                   reloads from rdata and sdio_out <= rdata[7]; at the next seven falls
#                   it shifts out bits 6..0. At each data byte's 8th rise rd_byte_done is
#                   high (addr = that byte) and addr increments, so the next byte is
#                   loaded from rdata for addr + 1 at the following fall.
#                   sdio_oe: 1 from the clk edge that detects the turnaround's 8th rise
#                   (entry to S_READ) until the edge that detects CS rising or that
#                   enters S_DEAD; 0 at all other times, including the whole cmd and
#                   turnaround bytes and every write. sdio_out is only meaningful while
#                   sdio_oe = 1: it is not cleared when a read ends.
#                   End of frame, at the clk edge that detects CS rising: one-clk pulse
#                   on integrity_ok OR txn_abort, only when rw = 0 (a write, or a cmd
#                   byte that never completed - rw is cleared at CS falling). integrity_ok
#                   needs ALL of: not S_DEAD, bit count 0 (no partial byte), at least 3
#                   whole bytes (cmd + data + CRC; the count saturates at 15), CRC
#                   remainder 0. Otherwise txn_abort. A read (cmd bit 7 = 1, completed)
#                   gives neither pulse, even if it stopped mid-byte or timed out.
#                   CS rising mid-byte: the partial byte is dropped, a write gets
#                   txn_abort, state returns to S_IDLE, sdio_oe falls. CS falling starts
#                   a new frame from any state (bit/byte count, CRC, rw and held byte
#                   cleared).
#                   SCK idle timeout: idle_counter is held at 0 while cs_n is high and
#                   on every detected SCK edge, else counts each clk. When it equals
#                   SCK_IDLE_TIMEOUT_CLKS (100000 = 2 ms at 50 MHz) a one-clk
#                   sck_timeout fires (about N + 1 clks after the last SCK edge) and the
#                   next clk enters S_DEAD unless idle. S_DEAD releases no held byte,
#                   drops sdio_oe, stops addr and rd_byte_done, and lasts until CS rises;
#                   a timed-out write then gets txn_abort whatever its length and CRC.
#                   Timeout boundary (added), N = SCK_IDLE_TIMEOUT_CLKS. Let L be the clk edge
#                   that detects an SCK edge (idle_counter <= 0); after edge L + k it holds k.
#                   At L + N + 1 it reads N. An SCK edge detected at that same clk edge wins:
#                   the counter restarts, sck_timeout stays 0 and the frame goes on. So SCK may
#                   be silent for exactly N clks (no SCK edge detected at L + 1 .. L + N) with
#                   no effect. Otherwise sck_timeout is high in the clk ending at L + N + 2,
#                   the edge that enters S_DEAD. An SCK edge detected at L + N + 2 (silent
#                   N + 1 clks) does not undo the timeout, but what that edge does is still
#                   decided from the OLD state: a fall in S_READ still loads or shifts sdio_out
#                   while sdio_oe drops to 0 on the same edge, so that bit is never driven; the
#                   turnaround's 7th fall still loads the shifter and pulses rd_first; a byte-
#                   completing rise in S_WRITE still releases the held byte (wr_en with wdata,
#                   addr + 1 on the next clk, already in S_DEAD), in S_READ still pulses
#                   rd_byte_done and steps addr, in S_CMD still captures rw and addr (a read
#                   command completing there then gives neither pulse at CS rising). Bit and
#                   byte count, CRC and rx_shift update as on any edge; idle_counter restarts
#                   at 0. A write is still poisoned and ends in txn_abort at CS rising. CS
#                   rising detected at L + N + 2 instead beats the timeout: the state goes to
#                   S_IDLE, never S_DEAD, and the frame is judged as if no timeout had fired.

#                   Verilog-2005, converted from rtl-systemverilog/telemetry/spi_slave.sv by sv2v,
#                   with the comments restored by hand from the source.

# Global variables: None

*/
`timescale 1ns/1ps
`default_nettype none
module spi_slave (
	clk,
	rst_n,
	sck,
	cs_n,
	sdio_in,
	sdio_out,
	sdio_oe,
	addr,
	wr_en,
	wdata,
	rdata,
	rd_first,
	rd_byte_done,
	integrity_ok,
	txn_abort
);
	// _sv2v_0: added by the conversion. An always_comb block runs once at
	// time zero; always @(*) does not, so each converted block reads this
	// constant-zero register to be evaluated at start-up in simulation.
	// Never assigned after time zero; synthesis removes it.
	reg _sv2v_0;
	// Package constants used here, inlined by the conversion from
	// pmic_types_pkg.sv. Each is evaluated at elaboration; none is hardware.
	// CLK_HZ: supervisor clock, from the external oscillator
	localparam signed [31:0] pmic_types_pkg_CLK_HZ = 50000000;
	// ms_to_clks: milliseconds -> clk counts
	function automatic signed [31:0] pmic_types_pkg_ms_to_clks;
		input reg signed [31:0] ms;
		pmic_types_pkg_ms_to_clks = 50000 * ms;
	endfunction
	// SCK_IDLE_TIMEOUT_CLKS: SCK silent this long with CS still low means the master
	//                        died mid-transaction. Without this the slave can sit
	//                        waiting forever, and on a read it would keep MISO active.
	parameter signed [31:0] SCK_IDLE_TIMEOUT_CLKS = pmic_types_pkg_ms_to_clks(2);
	input wire clk;
	input wire rst_n;
	// ---------------- bus side ----------------
	// Already synchronised AND filtered in pmic_top. This module never sees a raw
	// pin, and all three lines must use IDENTICAL filter settings - unequal delay
	// between sck and sdio_in (MOSI) shifts the data relative to the clock.
	input wire sck;
	input wire cs_n;
	input wire sdio_in;  // MOSI, synchronised and filtered
	// sdio_out: MISO data. sdio_oe: high exactly while in S_READ; pmic_top drives
	//           MISO = sdio_out only then and holds it low at every other time.
	//           The sdio_ names are kept from the original 3-wire bus.
	output reg sdio_out;
	// sdio_oe: 1 exactly from entry to S_READ until CS rises or S_DEAD;
	//          0 otherwise (header Timing notes)
	output reg sdio_oe;
	// ---------------- reg_file side ----------------
	// addr: register address. cmd[6:0] at the cmd byte's 8th SCK rise, then
	//       +1 the clk after each wr_en and at each read byte's 8th rise;
	//       wraps 0x7F -> 0x00; held between frames
	output reg [6:0] addr;
	// wr_en: one pulse per DATA byte. Never pulses for the command byte or the CRC
	//        byte - see BLOCK 5.
	output reg wr_en;
	// wdata: the released data byte; valid while wr_en is high, held after
	output reg [7:0] wdata;
	// rdata: reg_file's byte at addr; loaded into the shifter at SCK falls
	//        in S_TURN (7th) and S_READ (byte boundary)
	input wire [7:0] rdata;
	// rd_first: combinational, high for one clk at the turnaround byte's 7th
	//           SCK fall, the clk the first read byte is loaded from rdata
	output reg rd_first;
	// rd_byte_done: one-clock pulse when a READ data byte has been fully clocked out,
	//               on its eighth rising SCK edge, while addr still names that byte
	output reg rd_byte_done;
	// integrity_ok: CS rose on a byte boundary, length was legal, CRC checked out
	output reg integrity_ok;
	// txn_abort: write transaction ended any other way
	output reg txn_abort;
	// sck_d / cs_n_d: delayed copies, one clk, for edge detection. sck is treated
	//                 as ordinary data here.
	reg sck_d;
	reg cs_n_d;
	// One-clock enable pulses derived from them.
	reg sck_rise;  // master samples MISO here, so the slave shifts MOSI in here
	reg sck_fall;  // slave changes MISO here, so it is stable across the rise
	reg cs_fall;  // start of a transaction
	reg cs_rise;  // end of a transaction - the only commit/discard decision point
	// bit_count: bits received within the present byte, 0..7. Nonzero at cs_rise
	//            means the master stopped mid-byte, which invalidates a write.
	reg [2:0] bit_count;
	// byte_count: bytes completed since cs_fall. Saturates rather than wrapping, so
	//             a long transaction cannot roll it back under the length check.
	//             Only the first few values are ever tested.
	reg [3:0] byte_count;
	// byte_done: one-clock pulse on the SCK rise that completes a byte
	reg byte_done;
	// rx_byte: the byte completing on this rising edge. rx_shift holds the pre-edge
	//          value, so the arriving bit must be appended here rather than read
	//          from the register.
	reg [7:0] rx_byte;
	// Transaction state, the enum spi_states_t in the source. The conversion
	// replaces the names with their values; each use below carries the name.
	// Three bits, because two would hold four states and there are six:
	//   3'b000 S_IDLE   CS high, nothing happening
	//   3'b001 S_CMD    receiving the command byte
	//   3'b010 S_WRITE  receiving data bytes, then the CRC byte
	//   3'b011 S_TURN   read turnaround (dummy) byte; MISO held low
	//   3'b100 S_READ   shifting read data out
	//   3'b101 S_DEAD   poisoned (timeout or illegal state); wait for CS to rise,
	//                   commit nothing
	reg [2:0] spi_state;
	reg [2:0] spi_state_next;
	// rw: bit 7 of the command byte, 1 = read. Cleared on cs_fall, so a
	//     transaction whose command byte never completes is a write and is
	//     never classified by the previous transaction.
	reg rw;
	// sck_timeout: one-clock pulse.
	reg sck_timeout;
	// rx_shift: receive staging register. Seven bits, not eight - rx_byte appends
	//           the arriving bit to complete a byte, so an eighth bit here would
	//           shift out unused.
	reg [6:0] rx_shift;
	// crc: running CRC-8 over every received bit. Polynomial 0x07, init 0x00, no
	//      final XOR. The host must use the same parameters - a datasheet
	//      requirement, since CRC-8 has no universal default.
	reg [7:0] crc;
	// held_data: one-byte delay line. A completed byte waits here until the NEXT
	//            byte completes, which is the only moment it is known not to have
	//            been the CRC.
	reg [7:0] held_data;
	// held_valid: the delay line holds a byte not yet released
	reg held_valid;
	// tx_shift: transmit shift register, MSB first. Bit 7 is written on load but
	//           never read - sdio_out takes rdata[7] on the load and tx_shift[6] on
	//           each shift, so the top bit is always one position ahead of what is
	//           needed. Kept 8 bits so a load is a plain byte assignment.
	reg [7:0] tx_shift;
	/*
	Purpose:
	---
	Delayed copies of sck and cs_n so the four edges below can be detected
	combinationally. Everything in this module is an enable on the clk domain;
	sck is never used as a clock.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n) begin
			sck_d <= 0;
			cs_n_d <= 1;
		end
		else begin
			sck_d <= sck;
			cs_n_d <= cs_n;
		end
	/*
	Purpose:
	---
	Produce the one-clock enable pulses the rest of the module runs on.
	*/
	always @(*) begin
		if (_sv2v_0)
			;
		sck_fall = sck_d & ~sck;
		sck_rise = ~sck_d & sck;
		cs_fall = cs_n_d & ~cs_n;
		cs_rise = ~cs_n_d & cs_n;
	end
	/*
	Purpose:
	---
	State register. Reset to S_IDLE, which is also where every abandoned transaction
	ends up once CS rises.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n)
			spi_state <= 3'b000;  // S_IDLE
		else
			spi_state <= spi_state_next;
	/*
	Purpose:
	---
	Next-state logic.

	Two conditions are checked ahead of the case and override every state. cs_fall
	restarts the transaction from anywhere, so a master that abandons one and asserts
	CS again needs no timeout to recover. cs_rise returns to idle from anywhere, since a transaction cannot
	outlive its chip select.

	sck_timeout poisons the transaction to S_DEAD rather than returning to idle.
	S_DEAD holds until CS actually rises, so MISO stays low
	and BLOCK 9 sees a state it can refuse to commit. Dropping straight to S_IDLE
	would leave the FSM ready to misread the next edges of a transaction that is still
	physically in progress.

	rx_byte[7] is used rather than the latched rw: on the byte_done clock rw still
	holds its pre-edge value, because it is being assigned on that same edge in
	BLOCK 4.
	*/
	always @(*) begin
		if (_sv2v_0)
			;
		spi_state_next = spi_state;
		if (cs_fall)
			spi_state_next = 3'b001;  // S_CMD
		else if (cs_rise)
			spi_state_next = 3'b000;  // S_IDLE
		else if (sck_timeout && (spi_state != 3'b000))  // not S_IDLE
			spi_state_next = 3'b101;  // S_DEAD
		else
			// (* full_case, parallel_case *) is how the conversion renders the source's
			// unique case: the simulator's overlap check is gone, and synthesis is told
			// the items are complete and mutually exclusive. Both hold here - every
			// encoding has its own item and the default covers the unused ones.
			(* full_case, parallel_case *)
			case (spi_state)
				3'b000: spi_state_next = 3'b000;  // S_IDLE: holds
				3'b001:  // S_CMD
					if (byte_done)
						spi_state_next = (rx_byte[7] ? 3'b011 : 3'b010);  // a read: S_TURN; a write: S_WRITE
				3'b010: spi_state_next = 3'b010;  // S_WRITE: holds
				3'b011:  // S_TURN
					if (byte_done)
						spi_state_next = 3'b100;  // S_READ
				3'b100: spi_state_next = 3'b100;  // S_READ: holds
				3'b101: spi_state_next = 3'b101;  // S_DEAD: holds
				default: spi_state_next = 3'b101;  // S_DEAD
			endcase
	end
	/*
	Purpose:
	---
	Flag the rising edge that completes a byte. bit_count holds the PRE-edge value,
	so the eighth bit of a byte arrives while bit_count reads 7.
	*/
	always @(*) begin
		if (_sv2v_0)
			;
		byte_done = sck_rise & (bit_count == 3'd7);
	end
	/*
	Purpose:
	---
	Count bits within a byte and bytes within a transaction.

	cs_fall clears both, so a master that abandons a transaction and asserts CS again
	starts from a clean count with no timeout needed.

	bit_count wraps naturally at 8 because it is three bits wide - no comparison and
	no reset term is needed on the count itself.

	byte_count saturates instead of wrapping. The length check at cs_rise only asks
	whether at least three bytes arrived, so counting past the saturation point is
	wasted, and a wrap could make a very long transaction look too short.

	Nothing here is gated on the FSM state: bits and bytes are counted identically
	whether the transaction turns out to be a read or a write, and the FSM in BLOCK 2
	is driven BY these counters rather than the other way round.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n) begin
			bit_count <= 0;
			byte_count <= 0;
		end
		else if (cs_fall) begin
			bit_count <= 0;
			byte_count <= 0;
		end
		else if (sck_rise) begin
			bit_count <= bit_count + 1;
			if (byte_done && !(&byte_count))
				byte_count <= byte_count + 1;
		end
	/*
	Purpose:
	---
	The byte completing on this rising edge. rx_shift holds the pre-edge
	bits, so the arriving bit is appended here rather than read from the
	register.
	*/
	always @(*) begin
		if (_sv2v_0)
			;
		rx_byte = {rx_shift, sdio_in};
	end
	/*
	Purpose:
	---
	Shift MOSI in on each rising SCK edge, capture the command byte, and release data
	bytes to reg_file one byte late.

	Sampling on the RISING edge is Mode 0: the master changes MOSI on falling edges,
	so by the rising edge the bit has had half a period to settle.

	rx_shift is NOT cleared between bytes. Each byte pushes the previous one out and
	only the eight most recent bits are ever read.

	The DELAY LINE exists because a write frame carries no length field, so a
	completed byte cannot be classified until the next one arrives. Each finished byte
	goes into held_data, and the byte already held is released as wr_en only when the
	FOLLOWING byte completes. At cs_rise whatever is still held is the CRC, and it is
	discarded by doing nothing with it.

	The command capture and the delay line share this block because both drive addr -
	one loads it from the command byte, the other increments it per released byte.
	Driving one variable from two always blocks is illegal, and they are mutually
	exclusive by state anyway.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n) begin
			rx_shift <= 7'h00;
			rw <= 1'b0;
			addr <= 7'h00;
			held_data <= 8'h00;
			held_valid <= 1'b0;
			wr_en <= 1'b0;
			wdata <= 8'h00;
		end
		else begin
			wr_en <= 1'b0;
			if (wr_en)
				addr <= addr + 7'd1;
			if (sck_rise)
				rx_shift <= {rx_shift[5:0], sdio_in};
			if (cs_fall) begin
				held_valid <= 1'b0;
				rw <= 1'b0;  // direction unknown until the command completes
			end
			else if (byte_done) begin
				if (spi_state == 3'b001) begin  // S_CMD
					rw <= rx_byte[7];
					addr <= rx_byte[6:0];
				end
				else if (spi_state == 3'b010) begin  // S_WRITE
					if (held_valid) begin
						wdata <= held_data;
						wr_en <= 1'b1;
					end
					held_data <= rx_byte;
					held_valid <= 1'b1;
				end
				else if (spi_state == 3'b100)  // S_READ
					addr <= addr + 7'd1;
			end
		end
	/*
	Purpose:
	---
	Update a CRC-8 over every bit received while CS is low.

	No byte awareness is needed, and none of the block is gated on the FSM state.
	Running a CRC over a message followed by its own CRC leaves the register at zero,
	so the check in BLOCK 9 is simply crc == 0. That property is why the CRC byte
	does not have to be separated out here - it is just eight more bits.

	The shift is the standard bitwise form: XOR the incoming bit with the MSB, shift
	left, and XOR in the polynomial if that top bit was set. One XOR tree and eight
	flops.

	Reads also update the CRC. The result is simply ignored, because a read has
	nothing to commit and the host is free to stop mid-byte.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n)
			crc <= 8'h00;
		else if (cs_fall)
			crc <= 8'h00;
		else if (sck_rise) begin
			if (crc[7] ^ sdio_in)
				crc <= (crc << 1) ^ 8'h07;
			else
				crc <= crc << 1;
		end
	/*
	Purpose:
	---
	Load rdata into tx_shift and shift it out MSB first on FALLING SCK edges, so each
	bit is stable across the rising edge where the master samples it - half a bit
	period of setup, 500 ns at 1 MHz.

	With CPHA = 0 there is no clock edge available
	to launch the first bit of a byte: the first edge of the byte is a sampling edge,
	not a shifting one. The first byte is therefore loaded on the LAST FALLING EDGE OF
	THE TURNAROUND BYTE, before any of its own clocks arrive. Every byte after it is
	loaded on the falling edge that follows its predecessor's eighth rising edge,
	which exists and is free.

	sdio_oe is asserted only in S_READ. During S_CMD, S_TURN, S_WRITE, S_DEAD and
	S_IDLE MISO is held low, so nothing is sent while the master is still sending:
	not during the command byte, not during the turnaround byte.

	rd_first pulses on the load of the first read byte. reg_file uses it to snapshot
	multi-byte values so a burst read cannot tear.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n) begin
			tx_shift <= 8'h00;
			sdio_out <= 1'b0;
			sdio_oe <= 1'b0;
		end
		else begin
			sdio_oe <= spi_state_next == 3'b100;  // S_READ
			if (sck_fall) begin
				if ((spi_state == 3'b011) && (bit_count == 3'd7)) begin  // S_TURN
					tx_shift <= rdata;
					sdio_out <= rdata[7];
				end
				else if (spi_state == 3'b100) begin  // S_READ
					if (bit_count == 3'd0) begin
						tx_shift <= rdata;
						sdio_out <= rdata[7];
					end
					else begin
						tx_shift <= {tx_shift[6:0], 1'b0};
						sdio_out <= tx_shift[6];
					end
				end
			end
		end
	/*
	Purpose:
	---
	Flag the load of the first read byte, COMBINATIONALLY rather than as a
	registered pulse.

	reg_file uses this to snapshot the free-running millisecond counter. A
	registered pulse arrives one clk after the load, so the first byte would be
	served from the PREVIOUS transaction's snapshot while the rest came from this
	one - stale by however long it had been since the last read. Asserting on the
	same edge as the load lets reg_file present the live value for that byte and
	the frozen copy for the rest, which are then the same value.
	*/
	always @(*) begin
		if (_sv2v_0)
			;
		rd_first = (sck_fall && (spi_state == 3'b011)) && (bit_count == 3'd7);  // S_TURN
	end
	/*
	Purpose:
	---
	Flag the completion of each READ data byte: its eighth rising SCK edge, which
	is where the master samples the last bit. addr still names the byte that has
	just gone out on this clock and advances on the edge that ends it, so a
	consumer can tell exactly which address the host has finished reading.

	This is the only event that means "the host has read this byte". An address
	change alone does not: addr also moves when a command byte loads it and when a
	write releases a data byte, and reg_file must not mistake either for a read.
	*/
	always @(*) begin
		if (_sv2v_0)
			;
		rd_byte_done = byte_done && (spi_state == 3'b100);  // S_READ
	end
	// idle_counter: clocks since the last SCK edge, while CS is low. Sized for the
	//               full timeout so it cannot wrap and re-arm.
	reg [$clog2(SCK_IDLE_TIMEOUT_CLKS + 1) - 1:0] idle_counter;
	/*
	Purpose:
	---
	Count clocks since the last SCK edge while CS is low, and poison the transaction
	on expiry.

	This covers the one case CS framing cannot: a master that asserts CS, sends part
	of a transaction, then stops clocking WITHOUT releasing CS. Power loss, a reset
	mid-burst, a yanked header. The board is detachable, so this is routine rather
	than exotic.

	Without it the slave sits waiting forever, and on a read it would keep MISO
	active indefinitely, sending stale data to a master that may no longer be
	there.

	The counter is held at zero whenever CS is high, so it measures silence WITHIN a
	transaction, not idle bus time. Either SCK edge resets it: a master clocking at
	any rate above roughly 4 kHz never trips it.

	sck_timeout is a one-clock pulse. BLOCK 2 consumes it and moves to S_DEAD, which
	is what actually returns MISO low and refuses the commit.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n) begin
			idle_counter <= 0;
			sck_timeout <= 0;
		end
		else begin
			sck_timeout <= 0;
			if (cs_n)
				idle_counter <= 0;
			else if (sck_rise || sck_fall)
				idle_counter <= 0;
			else if (idle_counter == SCK_IDLE_TIMEOUT_CLKS[$clog2(SCK_IDLE_TIMEOUT_CLKS + 1) - 1:0]) begin
				sck_timeout <= 1'b1;
				idle_counter <= 1'sb0;
			end
			else
				idle_counter <= idle_counter + 1;
		end
	/*
	Purpose:
	---
	Decide, at cs_rise, whether a write transaction committed or was discarded.

	integrity_ok requires ALL of:
	  - the transaction was a write (rw low)
	  - CS rose on a byte boundary (bit_count == 0), so no byte was left partial
	  - at least three bytes arrived: command, one data byte, CRC
	  - crc == 0, which is the CRC-8 property that a message followed by its own
	    CRC divides to zero

	Anything else on a write pulses txn_abort instead, and reg_file discards its
	temporary registers.

	Reads produce NEITHER pulse. There is nothing to commit and nothing to discard,
	and a host is free to stop a read mid-byte.

	A transaction whose command byte never completed counts as a write, and so
	pulses txn_abort (it is shorter than three bytes): rw is cleared on cs_fall, so
	a truncated command is always counted as a bus error, whatever the previous
	transaction was.

	On a write, S_DEAD produces txn_abort regardless of length and CRC: a timed-out
	write must never commit, even if the bytes that did arrive happen to satisfy
	the checks. A timed-out read, like any read, produces neither pulse.

	Both pulses land on cs_rise, which is at least one clock after the last wr_en -
	wr_en fires on an sck_rise, and cs_rise cannot coincide with one. This matters
	because reg_file gives integrity_OK priority over wr_en, so a write landing on the
	same edge would be dropped.
	*/
	always @(posedge clk or negedge rst_n)
		if (!rst_n) begin
			integrity_ok <= 0;
			txn_abort <= 0;
		end
		else begin
			integrity_ok <= 1'b0;
			txn_abort <= 1'b0;
			if (cs_rise && !rw) begin
				if ((((spi_state != 3'b101) && (bit_count == 3'd0)) && (byte_count >= 4'd3)) && (crc == 8'h00))  // S_DEAD
					integrity_ok <= 1'b1;
				else
					txn_abort <= 1'b1;
			end
		end
	initial _sv2v_0 = 0;
endmodule
`default_nettype wire
