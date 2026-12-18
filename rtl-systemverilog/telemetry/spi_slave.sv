/*

# Filename:         spi_slave.sv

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

# Global variables: None

*/
`timescale 1ns/1ps
`default_nettype none

module spi_slave
    import pmic_types_pkg::*;
#(
    // SCK_IDLE_TIMEOUT_CLKS: SCK silent this long with CS still low means the master
    //                        died mid-transaction. Without this the slave can sit
    //                        waiting forever, and on a read it would keep MISO active.
    parameter int SCK_IDLE_TIMEOUT_CLKS = ms_to_clks(2)
)(
    input  wire logic       clk,
    input  wire logic       rst_n,

    // ---------------- bus side ----------------
    // Already synchronised AND filtered in pmic_top. This module never sees a raw
    // pin, and all three lines must use IDENTICAL filter settings - unequal delay
    // between sck and sdio_in (MOSI) shifts the data relative to the clock.
    input  wire logic       sck,
    input  wire logic       cs_n,
    input  wire logic       sdio_in,     // MOSI, synchronised and filtered
    // sdio_out: MISO data. sdio_oe: high exactly while in S_READ; pmic_top drives
    //           MISO = sdio_out only then and holds it low at every other time.
    //           The sdio_ names are kept from the original 3-wire bus.
    output logic            sdio_out,
    // sdio_oe: 1 exactly from entry to S_READ until CS rises or S_DEAD;
    //          0 otherwise (header Timing notes)
    output logic            sdio_oe,

    // ---------------- reg_file side ----------------
    // addr: register address. cmd[6:0] at the cmd byte's 8th SCK rise, then
    //       +1 the clk after each wr_en and at each read byte's 8th rise;
    //       wraps 0x7F -> 0x00; held between frames
    output logic [6:0]      addr,
    // wr_en: one pulse per DATA byte. Never pulses for the command byte or the CRC
    //        byte - see BLOCK 5.
    output logic            wr_en,
    // wdata: the released data byte; valid while wr_en is high, held after
    output logic [7:0]      wdata,
    // rdata: reg_file's byte at addr; loaded into the shifter at SCK falls
    //        in S_TURN (7th) and S_READ (byte boundary)
    input  wire logic [7:0] rdata,
    // rd_first: combinational, high for one clk at the turnaround byte's 7th
    //           SCK fall, the clk the first read byte is loaded from rdata
    output logic            rd_first,
    // rd_byte_done: one-clock pulse when a READ data byte has been fully clocked out,
    //               on its eighth rising SCK edge, while addr still names that byte
    output logic            rd_byte_done,
    // integrity_ok: CS rose on a byte boundary, length was legal, CRC checked out
    output logic            integrity_ok,
    // txn_abort: write transaction ended any other way
    output logic            txn_abort
);

// sck_d / cs_n_d: delayed copies, one clk, for edge detection. sck is treated
//                 as ordinary data here.
logic sck_d, cs_n_d;

// One-clock enable pulses derived from them.
logic sck_rise;   // master samples MISO here, so the slave shifts MOSI in here
logic sck_fall;   // slave changes MISO here, so it is stable across the rise
logic cs_fall;    // start of a transaction
logic cs_rise;    // end of a transaction - the only commit/discard decision point
// bit_count: bits received within the present byte, 0..7. Nonzero at cs_rise
//            means the master stopped mid-byte, which invalidates a write.
logic [2:0] bit_count;

// byte_count: bytes completed since cs_fall. Saturates rather than wrapping, so
//             a long transaction cannot roll it back under the length check.
//             Only the first few values are ever tested.
logic [3:0] byte_count;

// byte_done: one-clock pulse on the SCK rise that completes a byte
logic       byte_done;
// rx_byte: the byte completing on this rising edge. rx_shift holds the pre-edge
//          value, so the arriving bit must be appended here rather than read
//          from the register.
logic [7:0] rx_byte;

// ==================================================================
// FSM states
// ==================================================================
// S_IDLE      : CS high, nothing happening
// S_CMD       : receiving the command byte
// S_WRITE     : receiving data bytes, then the CRC byte
// S_TURN      : read turnaround (dummy) byte; MISO held low
// S_READ      : shifting read data out
// S_DEAD      : transaction poisoned by an SCK timeout; wait for CS to rise,
//               commit nothing. An illegal length never reaches S_DEAD - it is
//               judged at cs_rise (BLOCK 9) and produces txn_abort.


// Transaction states. Two bits would hold four, so three are needed for six.
typedef enum logic [2:0] {

  S_IDLE  = 3'b000,    // CS high, nothing happening
  S_CMD   = 3'b001,    // receiving the command byte
  S_WRITE = 3'b010,    // receiving data bytes, then the CRC byte
  S_TURN  = 3'b011,    // read turnaround (dummy) byte; MISO held low
  S_READ  = 3'b100,    // shifting read data out
  S_DEAD  = 3'b101     // poisoned; wait for CS to rise, commit nothing

} spi_states_t;

spi_states_t spi_state,spi_state_next;
 // rw: bit 7 of the command byte, 1 = read. Cleared on cs_fall, so a
 //     transaction whose command byte never completes is a write - see
 //     BLOCK 9 - and is never classified by the previous transaction.
logic rw;
// sck_timeout: one-clock pulse.
logic sck_timeout;
// rx_shift: receive staging register. Seven bits, not eight - rx_byte appends
//           the arriving bit to complete a byte, so an eighth bit here would
//           shift out unused.
logic [6:0] rx_shift;
// crc: running CRC-8 over every received bit. Polynomial 0x07, init 0x00, no
//      final XOR. The host must use the same parameters - a datasheet
//      requirement, since CRC-8 has no universal default.
logic [7:0] crc;
// held_data: one-byte delay line. A completed byte waits here until the NEXT
//            byte completes, which is the only moment it is known not to have
//            been the CRC.
logic [7:0] held_data;
// held_valid: the delay line holds a byte not yet released
logic       held_valid;
/* verilator lint_off UNUSEDSIGNAL */
// tx_shift: transmit shift register, MSB first. Bit 7 is written on load but
//           never read - sdio_out takes rdata[7] on the load and tx_shift[6] on
//           each shift, so the top bit is always one position ahead of what is
//           needed. Kept 8 bits so a load is a plain byte assignment.
logic [7:0] tx_shift;
/* verilator lint_on UNUSEDSIGNAL */

// ==================================================================
// BLOCK 1 - edge detection
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

    /*
    Purpose:
    ---
    Delayed copies of sck and cs_n so the four edges below can be detected
    combinationally. Everything in this module is an enable on the clk domain;
    sck is never used as a clock.
    */

    if(!rst_n) begin
  
      sck_d <= 0;
      cs_n_d <= 1;

    end

    else begin

      sck_d <= sck;
      cs_n_d <= cs_n;

    end

end

always_comb begin

    /*
    Purpose:
    ---
    Produce the one-clock enable pulses the rest of the module runs on.
    */

    sck_fall = sck_d & ~sck;
    sck_rise = ~sck_d & sck;
    cs_fall = cs_n_d & ~cs_n;
    cs_rise = ~cs_n_d & cs_n;

end


// ==================================================================
// BLOCK 2 - transaction FSM
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

    /*
    Purpose:
    ---
    State register. Reset to S_IDLE, which is also where every abandoned transaction
    ends up once CS rises.
    */

    if(!rst_n) begin

      spi_state <= S_IDLE;

    end

    else begin

      spi_state <= spi_state_next;

    end

end

always_comb begin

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

    spi_state_next = spi_state;

    if(cs_fall) begin

      spi_state_next = S_CMD;

    end

    else if (cs_rise) begin

      spi_state_next = S_IDLE;

    end

    else if (sck_timeout && (spi_state != S_IDLE)) begin

      spi_state_next = S_DEAD;

    end

    else begin

      unique case(spi_state)

        S_IDLE  : spi_state_next = S_IDLE;        // only cs_fall leaves
        // The command byte decides the direction of everything that follows.
        S_CMD   : if (byte_done) spi_state_next = rx_byte[7] ? S_TURN : S_WRITE;
        // Data bytes then the CRC byte. The CRC is not distinguished here -
        // delay line is what keeps it from reaching reg_file.
        S_WRITE : spi_state_next = S_WRITE;
        // One full byte, the dummy byte, during which MISO stays low. On the
        // original 3-wire bus it was the master's time to release the shared
        // line; it is kept so the read frame, and the host protocol, are
        // unchanged.
        S_TURN  : if (byte_done) spi_state_next = S_READ;
        S_READ  : spi_state_next = S_READ;
        // Poisoned. Only cs_rise leaves, handled above.
        S_DEAD  : spi_state_next = S_DEAD;
        default : spi_state_next = S_DEAD;

      endcase

    end

end


// ==================================================================
// BLOCK 3 - bit and byte counters
// ==================================================================

always_comb begin

  /*
Purpose:
---
Flag the rising edge that completes a byte. bit_count holds the PRE-edge value,
so the eighth bit of a byte arrives while bit_count reads 7.
*/

  byte_done = sck_rise & (bit_count == 3'd7);

end

always_ff @ (posedge clk or negedge rst_n) begin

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

  if(!rst_n) begin

    bit_count <= 0;
    byte_count <= 0;

  end

  else if (cs_fall) begin

    bit_count <= 0;
    byte_count <= 0;

  end

  else if (sck_rise) begin

    bit_count <= bit_count + 1;
    
    if(byte_done && !(&byte_count)) begin

        byte_count <= byte_count + 1;

    end

  end

end
 
// ==================================================================
// BLOCK 4 - receive shift, command capture and write delay line
// ==================================================================


/*
Purpose:
---
The byte completing on this rising edge. rx_shift holds the pre-edge
bits, so the arriving bit is appended here rather than read from the
register.
*/
always_comb rx_byte = {rx_shift, sdio_in};

always_ff @(posedge clk or negedge rst_n) begin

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
Driving one variable from two always_ff blocks is illegal, and they are mutually
exclusive by state anyway.
*/

    if (!rst_n) begin

        rx_shift   <= 7'h00;
        rw         <= 1'b0;
        addr       <= 7'h00;
        held_data  <= 8'h00;
        held_valid <= 1'b0;
        wr_en      <= 1'b0;
        wdata      <= 8'h00;

    end
    else begin

        wr_en <= 1'b0;                      // one-clock pulse, default low

        // Auto-increment on the clock AFTER the write strobe, so reg_file sees
        // wr_en together with the address the byte belongs to. Incrementing on
        // the same edge that raised wr_en put every write one address high.
        if (wr_en) addr <= addr + 7'd1;

        if (sck_rise) begin

            rx_shift <= {rx_shift[5:0], sdio_in};

        end

        if (cs_fall) begin

            held_valid <= 1'b0;             // nothing carries between transactions
            rw         <= 1'b0;             // direction unknown until the command completes

        end
        else if (byte_done) begin

            // ---- command byte: direction and starting address ----
            if (spi_state == S_CMD) begin

                rw   <= rx_byte[7];
                addr <= rx_byte[6:0];

            end

            // ---- data byte: release the previous one, hold this one ----
            else if (spi_state == S_WRITE) begin

                if (held_valid) begin

                    wdata <= held_data;
                    wr_en <= 1'b1;          // addr advances on the next clock

                end

                held_data  <= rx_byte;
                held_valid <= 1'b1;

            end

            else if (spi_state == S_READ) begin

                addr <= addr + 7'd1;

            end

        end

    end

end

// ==================================================================
// BLOCK 6 - CRC-8
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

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

 if (!rst_n) begin

        crc <= 8'h00;

    end
    else if (cs_fall) begin

        crc <= 8'h00;          // init value, fresh for each transaction

    end
    else if (sck_rise) begin

        if (crc[7] ^ sdio_in) crc <= (crc << 1) ^ 8'h07;
        else                  crc <= (crc << 1);

    end

end


// ==================================================================
// BLOCK 7 - transmit shift
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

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

    if (!rst_n) begin

        tx_shift <= 8'h00;
        sdio_out <= 1'b0;
        sdio_oe  <= 1'b0;
        
    end
    else begin

        // ---- send exactly while spi_state is S_READ ----
        // Registered from the NEXT state, so sdio_oe changes on the same
        // edge as spi_state: MISO starts carrying data on the edge the slave
        // enters S_READ and returns low on the edge it leaves - including
        // the edge that sees CS rise - with no clock of overhang after the
        // transaction ends. The first data bit is already on sdio_out at that
        // edge, loaded on the last falling edge of the turnaround byte.
        // The load below no longer sets it: a set in S_TURN was cleared on
        // the next clock, because the state is still S_TURN until the
        // eighth rising edge, and nothing set it again in S_READ - so no
        // read ever sent its data.
        sdio_oe <= (spi_state_next == S_READ);

        if (sck_fall) begin

            // Last falling edge of the turnaround byte: load the FIRST read byte.
            // MISO is not enabled here - it stays low for the whole turnaround
            // byte; sdio_oe follows once the state reaches S_READ.
            // bit_count is 7 here, the pre-edge value for the turnaround
            // byte's eighth bit.
            if ((spi_state == S_TURN) && (bit_count == 3'd7)) begin

                tx_shift <= rdata;
                sdio_out <= rdata[7];

            end

            else if (spi_state == S_READ) begin

                // Byte boundary: the previous byte's eighth bit was sampled on
                // the rising edge just passed, so addr has already advanced and
                // rdata has settled. Load the next byte.
                if (bit_count == 3'd0) begin

                    tx_shift <= rdata;
                    sdio_out <= rdata[7];

                end

                // Within a byte: shift out the next bit.
                else begin

                    tx_shift <= {tx_shift[6:0], 1'b0};
                    sdio_out <= tx_shift[6];

                end

            end

        end

    end

end

always_comb begin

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

    rd_first = sck_fall && (spi_state == S_TURN) && (bit_count == 3'd7);

end

always_comb begin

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

    rd_byte_done = byte_done && (spi_state == S_READ);

end

// ==================================================================
// BLOCK 8 - SCK idle timeout
// ==================================================================

// idle_counter: clocks since the last SCK edge, while CS is low. Sized for the
//               full timeout so it cannot wrap and re-arm.
logic [$clog2(SCK_IDLE_TIMEOUT_CLKS+1)-1:0] idle_counter;

always_ff @(posedge clk or negedge rst_n) begin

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

    if (!rst_n) begin

      idle_counter <= 0;
      sck_timeout <= 0;

    end

    else begin

      sck_timeout <= 0;

      if(cs_n) begin

        idle_counter <= 0;

      end

      else if (sck_rise || sck_fall) begin

        idle_counter <= 0; //master alive

      end

       else if (idle_counter == SCK_IDLE_TIMEOUT_CLKS[$bits(idle_counter)-1:0]) begin

                sck_timeout  <= 1'b1;
                idle_counter <= '0;

       end

       else begin
    
        idle_counter <= idle_counter + 1;

       end  

    end

end


// ==================================================================
// BLOCK 9 - transaction end
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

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
    a truncated command - a CS blip that passed the filter, or lost SCK edges - is
    always counted as a bus error, whatever the previous transaction was. Without
    the clear, rw held the previous command's direction and the same fault was
    counted or not depending on history.

    On a write, S_DEAD produces txn_abort regardless of length and CRC: a timed-out
    write must never commit, even if the bytes that did arrive happen to satisfy
    the checks. A timed-out read, like any read, produces neither pulse.

    Both pulses land on cs_rise, which is at least one clock after the last wr_en -
    wr_en fires on an sck_rise, and cs_rise cannot coincide with one. This matters
    because reg_file gives integrity_OK priority over wr_en, so a write landing on the
    same edge would be dropped.
    */

    if(!rst_n) begin

      integrity_ok <= 0;
      txn_abort <= 0;

    end

    else begin 


      integrity_ok <= 1'b0;
      txn_abort        <= 1'b0;

        if (cs_rise && !rw) begin

                if ((spi_state != S_DEAD) &&
                    (bit_count == 3'd0)   &&
                    (byte_count >= 4'd3)  &&
                    (crc == 8'h00)) begin

                        integrity_ok <= 1'b1;

                end
                else begin

                    txn_abort        <= 1'b1;

                end
  
      end

    end

end


endmodule

`default_nettype wire

