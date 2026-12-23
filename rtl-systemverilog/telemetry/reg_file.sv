/*

# Filename:         reg_file.sv

# File Description: Register map for the PMIC supervisor. Presents a
#                   byte-addressable view of supervisor status to a host, and holds the
#                   writable control bits and protection thresholds..
#
#                   ---- Register map (added). Values at the 50 MHz pmic_types_pkg build ----
#                   Every address not listed reads 0x00 and ignores writes: 0x04-0x0F,
#                   0x17, 0x21-0x3F, 0x42-0x4E, 0x5B-0x7F. R = read only (writes ignored).
#                   Multi-byte values are little endian (byte 0 = bits 7:0); narrow fields
#                   read zero-extended.
#                   Addr       Name           Acc  Reset      Read value
#                   0x00       PMIC_ID        R    -          PMIC_ID parameter (0xB5)
#                   0x01       VERSION        R    -          VERSION_ID parameter (0x01)
#                   0x02       CAPABILITY     R    -          0x3D
#                   0x03       SCRATCH        RW   0x00       last committed SCRATCH write
#                   0x10       STATUS         R    -          {write_rejected, disable_armed,
#                                                             spi_enable, en_switch, latch_state,
#                                                             pgood, sup_state[1:0]}
#                   0x11       FAULT_FLAGS    R    -          {5'b0, cp_state, otp_state, uvlo_state}
#                   0x12       STRIKE_LEVEL   R    -          strike_level (2 bits)
#                   0x13       DUTY_COUNT     R    -          duty_count (CNT_W = 8 bits)
#                   0x14       PREV_PERIOD    R    -          prev_period (8 bits)
#                   0x15       FCOUNT_RUN     R    -          fault_count_run (5 bits)
#                   0x16       FCOUNT_SS      R    -          fault_count_ss (6 bits)
#                   0x18-0x1A  TIME_0..2      R    -          timestamp_ms bytes; the live value
#                                                             while rd_first = 1, else timestamp_snap
#                   0x1B-0x1C  BUS_ERR_L/H    R    0x0000     bus_err_count
#                   0x1D       FAULT_CAUSE    R    -          fault_reg (5 bits)
#                   0x1E-0x20  FTIME_0..2     R    -          fault_time bytes
#                   0x40       DISABLE_KEY    RW*  0          {7'b0, disable_armed}
#                   0x41       CONTROL        RW*  0x01       {4'b0, wd_restored, en_pending,
#                                                             disable_armed, spi_enable}
#                   0x4F       WRITE_KEY      RW*  0          {7'b0, unlock_armed}
#                   0x50       TRIP_RUN       RW   12         trip_run, clamp 1..WINDOW_RUN (16)
#                   0x51       TRIP_SS        RW   28         trip_ss, clamp 1..WINDOW_SS (32)
#                   0x52       MAX_STRIKES    RW   3          max_strikes, clamp 1..3
#                   0x53       MAX_ON         RW   83         max_on_limit, clamp MIN_ON_COUNTS
#                                                             (12)..MAX_ON_COUNTS_DEFAULT (83)
#                   0x54-0x56  HICCUP_0..2    RW#  250000     hiccup_base (20 bits), clamp
#                                                  (0x03D090) 50000..1000000 (1 ms..20 ms)
#                   0x57       CYC_PER_STEP   RW#  16         cycles_per_step, clamp 1..64
#                   0x58-0x5A  CLEAN_RUN_0..2 RW#  450000     clean_run_target (19 bits), clamp
#                                                  (0x06DDD0) 45000..524287 (2^19 - 1)
#                   RW* = read value is state, not the byte written (see below).
#                   RW# = S_OFF-only: changeable only while sup_state == S_OFF.
#                   Reset 1 for spi_enable; 0 for write_rejected, wd_restored, keys.
#                   sup_state encoding (pmic_types_pkg::state_t): S_OFF = 2'b00,
#                   S_SS = 2'b01, S_RUN = 2'b10, S_HICCUP = 2'b11.
#
#                   ---- Access timing (added) ----
#                   Read: rdata is combinational from addr - no strobe, no latency. Reads
#                   have no side effect except: at a clk edge with rd_first = 1,
#                   timestamp_snap <= timestamp_ms; and fault_reg_read_done =
#                   rd_byte_done && (addr == 0x20), combinational (clears the fault record
#                   in fault_cause once its top byte has been read).
#                   Write, step 1 - at a clk edge with wr_en = 1, wdata is staged by addr:
#                   SCRATCH -> scratch_temp; 0x50-0x5A -> a temp byte and its dirty bit;
#                   CONTROL -> en_pending (below). The KEY addresses act at once:
#                   disable_armed / unlock_armed <= (wdata == DISABLE_KEY_ID 0xD1 /
#                   WRITE_ACCESS_KEY_ID 0xA7), so a wrong byte disarms.
#                   CONTROL write uses bit 0 only: 1 = pending enable (no key needed; also
#                   disarms the disable key); 0 = pending disable only if disable_armed,
#                   which it consumes; 0 with no arm is ignored.
#                   Step 2 - at a clk edge with integrity_OK = 1 the staged values commit
#                   (visible from the next cycle). At integrity_OK OR txn_abort every
#                   dirty bit, scratch_pending, en_pending, disable_armed and unlock_armed
#                   is cleared, so a key lives for one frame: unlock_armed must still be 1
#                   when integrity_OK arrives (a frame from 0x4F auto-increments into
#                   0x50), and disable_armed must already be 1 when CONTROL is written
#                   (0x40 then 0x41). arm_timer counts every clk while either key is armed
#                   and disarms both 2^ARM_TIMEOUT_W clks after it started.
#                   Threshold commit (only when the frame wrote a threshold): the whole set
#                   is rejected - nothing changes, write_rejected <= 1 - if unlock_armed is
#                   0 at the commit, or a HICCUP or CLEAN_RUN group was written partly (all
#                   three bytes or none), or sup_state != S_OFF and the RAW staged
#                   CYC_PER_STEP / HICCUP / CLEAN_RUN value differs from the live value
#                   (rewriting the present value is allowed in any state). Otherwise each
#                   written register takes its clamped value and write_rejected <= 0.
#                   Clamps saturate, never reject. A frame with no threshold write leaves
#                   write_rejected unchanged.
#                   spi_enable: takes the pending value at integrity_OK; then the watchdog
#                   (while spi_enable = 0 and timestamp_ms - wd_mark >= 5000 ms, 24-bit
#                   unsigned: spi_enable <= 1, wd_restored <= 1) and last en_switch_rise
#                   (spi_enable <= 1) override. wd_mark follows timestamp_ms every clk
#                   while spi_enable = 1 and at each integrity_OK. A committed disable
#                   clears wd_restored.
#                   bus_err_count: +1 per txn_abort, saturating at 0xFFFF, reset only by
#                   rst_n.

# Global variables: None

*/
`timescale 1ns/1ps
`default_nettype none

module reg_file
    import pmic_types_pkg::*;

#(
    // PMIC_ID: fixed identifier byte; lets the host confirm it is talking to this
    //              device rather than another slave answering on the same select
    parameter logic [7:0] PMIC_ID     = 8'hB5,

    // VERSION_ID: {major[3:0], minor[3:0]} revision of the REGISTER MAP, not the RTL.
    //              Bump it when an address changes meaning, so firmware can refuse a
    //              map it does not understand
    parameter logic [7:0] VERSION_ID     = 8'h01,

    // DISABLE_KEY_ID: magic byte arming a host-commanded disable
    parameter logic [7:0] DISABLE_KEY_ID = 8'hD1,

    // WRITE_ACCESS_KEY_ID: magic byte unlocking the threshold bank
    parameter logic [7:0] WRITE_ACCESS_KEY_ID  = 8'hA7,

    // ARM_TIMEOUT_W: width of the arm expiry counter. At 50 MHz, 16 bits is about
    //                1.3 ms - far longer than any legal transaction, far shorter
    //                than a human notices.
    parameter int ARM_TIMEOUT_W = 16
)
(
    input  wire logic clk,
    input  wire logic rst_n,

    // ---- host access port (transport agnostic) ----

    //addr: 7 bit address
    input wire logic [6:0] addr,
    // wr_en: Indicates write command
    input wire logic wr_en,
    // wdata: host -> supervisor. Data that is to be written into supervisor by MCU
    input wire logic [7:0] wdata,
    // rdata: supervisor -> host. Data that supervisor gives
    output logic [7:0] rdata,
    // rd_first : first data byte of a read  -> triggers snapshot
    input wire logic rd_first,   
    // rd_byte_done : the read data byte at addr has just been clocked out to the host
    input wire logic rd_byte_done,
    // integrity_OK   : write transaction passed length check and CRC
    input wire logic integrity_OK,
    // txn_abort    : transaction ended unvalidated -> discard temporary flop data. 
    input wire logic txn_abort,

    // ---- status in (read path sources) ----
    
    // sup_state: supervisor FSM state. Telemetry, and ALSO the gate on hiccup_base,
    //            cycles_per_step and clean_run_target - those never change
    //            outside S_OFF (writing back their present value is allowed
    //            in any state)
    input state_t sup_state,
    // pgood: read at STATUS (0x10) bit 2
    input wire logic pgood,
    // latch_state: read at STATUS (0x10) bit 3
    input wire logic latch_state,
    // en_switch: read at STATUS (0x10) bit 4
    input wire logic en_switch,
    // en_switch_rise: one-clk pulse; sets spi_enable to 1, overriding all else
    input wire logic en_switch_rise,
    // cp_state: read at FAULT_FLAGS (0x11) bit 2
    input wire logic cp_state,
    // otp_state: read at FAULT_FLAGS (0x11) bit 1
    input wire logic otp_state,
    // uvlo_state: read at FAULT_FLAGS (0x11) bit 0
    input wire logic uvlo_state,
    // strike_level: read at 0x12, zero-extended
    input wire logic [STRIKE_W-1:0] strike_level,
    // duty_count: read at 0x13
    input wire logic [CNT_W-1:0] duty_count,
    // prev_period: read at 0x14
    input wire logic [CNT_W-1:0] prev_period,
    // fault_count_run: read at 0x15, zero-extended
    input wire logic [4:0] fault_count_run,
    // fault_count_ss: read at 0x16, zero-extended
    input wire logic [5:0] fault_count_ss,
    // fault_reg: read at FAULT_CAUSE (0x1D), zero-extended
    input wire logic [FAULT_CAUSE_W-1:0] fault_reg,
    // fault_time: read at 0x1E-0x20, low byte first
    input wire logic [TIMESTAMP_W-1:0] fault_time,
    // timestamp_ms: free-running millisecond counter; timestamp source for the fault log
    input wire logic [TIMESTAMP_W-1:0] timestamp_ms,

    // ---------------- control out ----------------
    // What registers the MCU can write
    output logic                     spi_enable,
    output logic [TRIP_W-1:0]        trip_run,
    output logic [TRIP_W-1:0]        trip_ss,
    output logic [STRIKE_W-1:0]      max_strikes,
    output logic [ON_TIME_W-1:0]     max_on_limit,

    // ---------------- thresholds that change only in S_OFF ----------------
  
     // hiccup_base: strike-level-0 cool-down in clk counts, not milliseconds
    output logic [HICCUP_BASE_W-1:0] hiccup_base,
    // cycles_per_step: switching cycles per soft-start ramp step
    output logic [CYC_STEP_W-1:0]               cycles_per_step,
    // clean_run_target: fault-free switching cycles in S_RUN that clear the
    //                   strike count
    output logic [CLEAN_RUN_W-1:0]   clean_run_target  ,
    //fault_reg_read_done: Indicated that the fault_register was read
    output logic fault_reg_read_done
);

logic write_rejected;   // set when a transaction's threshold writes are refused - all or nothing


// ---- 0x00-0x0F : identity ----
localparam logic [6:0] ADDR_PMIC_ID      = 7'h00;
localparam logic [6:0] ADDR_VERSION      = 7'h01;
localparam logic [6:0] ADDR_CAPABILITY   = 7'h02;
localparam logic [6:0] ADDR_SCRATCH      = 7'h03;

 // ---- 0x10-0x3F : telemetry, read only ----
localparam logic [6:0] ADDR_STATUS       = 7'h10;
localparam logic [6:0] ADDR_FAULT_FLAGS  = 7'h11;
localparam logic [6:0] ADDR_STRIKE_LEVEL = 7'h12;
localparam logic [6:0] ADDR_DUTY_COUNT   = 7'h13;
localparam logic [6:0] ADDR_PREV_PERIOD  = 7'h14;
localparam logic [6:0] ADDR_FCOUNT_RUN   = 7'h15;
localparam logic [6:0] ADDR_FCOUNT_SS    = 7'h16;
localparam logic [6:0] ADDR_TIME_0      = 7'h18;
localparam logic [6:0] ADDR_TIME_1      = 7'h19;
localparam logic [6:0] ADDR_TIME_2      = 7'h1A;
localparam logic [6:0] ADDR_BUS_ERR_L    = 7'h1B;
localparam logic [6:0] ADDR_BUS_ERR_H    = 7'h1C;
// Fault record: cause byte then the episode-start timestamp. Read as one
// four-byte sweep; the clear fires only on leaving the TOP address, so a
// partial read cannot destroy a record the host has not fully received.
localparam logic [6:0] ADDR_FAULT_CAUSE = 7'h1D;
localparam logic [6:0] ADDR_FTIME_0     = 7'h1E;
localparam logic [6:0] ADDR_FTIME_1     = 7'h1F;
localparam logic [6:0] ADDR_FTIME_2     = 7'h20;

// ---- 0x40-0x4F : control ----
// DISABLE_KEY sits directly below CONTROL so auto-increment carries the arm
// and the command inside one transaction, under one CRC.
localparam logic [6:0] ADDR_DISABLE_KEY  = 7'h40;
localparam logic [6:0] ADDR_CONTROL      = 7'h41;
// WRITE_ACCESS_KEY sits at the TOP of the bank for the same reason: the next
// address after it is the first threshold.
localparam logic [6:0] ADDR_WRITE_KEY    = 7'h4F;

  // ---- 0x50-0x6F : thresholds, locked ----
localparam logic [6:0] ADDR_TRIP_RUN     = 7'h50;
localparam logic [6:0] ADDR_TRIP_SS      = 7'h51;
localparam logic [6:0] ADDR_MAX_STRIKES  = 7'h52;
localparam logic [6:0] ADDR_MAX_ON       = 7'h53;
localparam logic [6:0] ADDR_HICCUP_0     = 7'h54;
localparam logic [6:0] ADDR_HICCUP_1     = 7'h55;
localparam logic [6:0] ADDR_HICCUP_2     = 7'h56;
localparam logic [6:0] ADDR_CYC_PER_STEP = 7'h57;
localparam logic [6:0] ADDR_CLEAN_RUN_0  = 7'h58;
localparam logic [6:0] ADDR_CLEAN_RUN_1  = 7'h59;
localparam logic [6:0] ADDR_CLEAN_RUN_2  = 7'h5A;

// CAPABILITY_VAL: which optional blocks were compiled in. Lets one firmware
// image serve several build configurations - the host reads this and knows
// not to bother with addresses whose source does not exist yet.
//   [0] pwm_stats present     [1] RESERVED
//   [2] thresholds writable   [3] Fault Record exists
//   [4] timestamp counter     [5] bus error counter
localparam logic [7:0] CAPABILITY_VAL = 8'b0011_1101;
//WD_TIMEOUT_MS: host silence tolerated before the SPI enable veto is released.
//               Long enough that any sane polling rate never trips it, short
//               enough that an unattended board recovers in a useful time.
//               Firmware requirement: while holding the veto (spi_enable = 0)
//               the host must complete a valid WRITE at least this often -
//               e.g. to SCRATCH. Reads do not count as proof of life. Since
//               SCRATCH commits only on integrity_OK, such a heartbeat proves
//               the whole write path, CRC included, not just that SCK runs.
localparam int WD_TIMEOUT_MS = 5000;


// ==================================================================
// Internal state
// ==================================================================
// scratch_r: read-write byte with no effect on anything. The host writes a
//            pattern and reads it back to prove both bus directions work
//            before trusting any real register. Commits on integrity_OK like
//            every other writable register, so the check exercises the same
//            CRC gate a real write must pass.
logic [7:0] scratch_r;
// scratch_temp: a SCRATCH write lands here first; copied to scratch_r only
//               on integrity_OK
logic [7:0] scratch_temp;
// scratch_pending: scratch_temp holds a write from the current transaction,
//                  cleared at its end whether committed or aborted
logic       scratch_pending;
// disable_armed: a valid DISABLE_KEY has been written; the next CONTROL write
//                clearing bit 0 will be honoured
logic       disable_armed;
// unlock_armed: a valid WRITE_ACCESS_KEY has been written; the threshold bank
//               will accept a commit
logic       unlock_armed;
// arm_timer: counts while either key is armed. An armed operation the host
//            never follows through must lapse rather than sit armed forever -
//            the MCU can be unplugged mid-sequence.
logic [ARM_TIMEOUT_W-1:0] arm_timer;


// Temporary registers: every threshold write lands here first and reaches the live
// register only on integrity_OK. This is what stops a 3-byte hiccup_base from
// spending a cycle half-written, which would be a momentarily nonsense cool-down.

logic [7:0] temp_trip_run, temp_trip_ss, temp_max_strk, temp_max_on;
logic [7:0] temp_hiccup_0, temp_hiccup_1, temp_hiccup_2;
logic [7:0] temp_cyc_step;
logic [7:0] temp_clean_0, temp_clean_1, temp_clean_2;

// temp_dirty: one bit per temp register. Commit disturbs only what the
//               host actually wrote in this transaction - a write touching
//               TRIP_RUN must not also rewrite MAX_STRIKES from a stale temp.
logic [10:0] temp_dirty;

// en_pending / en_pending_val: a CONTROL write records its intent here rather
// than changing spi_enable directly. The change applies only on integrity_OK,
// so a transaction whose CRC fails cannot stop a running converter. The
// thresholds already work this way; spi_enable is the one bit where getting it
// wrong costs the load its power.
logic en_pending;
logic en_pending_val;

// bus_err_count: failed transactions seen on the host bus - CRC mismatch, CS
//                rising off a byte boundary, illegal length, or an SCK timeout
//                poisoning the frame to S_DEAD. A healthy link leaves this at
//                zero; a nonzero value that keeps climbing points at wiring,
//                grounding or an MCU driving the bus wrongly.
logic [15:0] bus_err_count;


// ==================================================================
// Fault cause register read signal generation
// ==================================================================
always_comb begin

/* 
  Purpose: 
           The output signal is used by fault_cause module to clear
           the fault cause register and start logging a new episode.
           It fires on what happened, not on how the address moved: a
           READ data byte has just been clocked out (rd_byte_done) and
           that byte was 0x20, the top of the four-byte record. The whole
           record is therefore delivered before anything is destroyed,
           and a host that stops before 0x20 gets a partial view but
           loses nothing. A read that covers 0x20 clears the record,
           including a one-byte read of 0x20 alone.

           Note (added later): "loses nothing" holds only for what was
           already captured when the 0x1D byte was sent. A cause captured
           after FAULT_CAUSE (0x1D) is shifted out but before the 0x20 byte
           completes is cleared without the host ever seeing it, and a read
           of 0x1E-0x20 or of 0x20 alone clears causes never sent. Known
           limitation, kept as designed (see fault_cause LIMITATIONS).

           A command byte loading the address, or a write releasing a
           byte, moves addr but is not a read, and cannot clear it. The
           earlier form compared the address one clock apart and masked
           writes with !wr_en; that only held while spi_slave stepped
           addr on the same clock as wr_en, which was also what put
           every write one address high.

*/

  fault_reg_read_done = rd_byte_done && (addr == ADDR_FTIME_2);

end

    //timestamp_snap: timestamp_ms frozen at the start of a read transaction
logic [TIMESTAMP_W-1:0] timestamp_snap;

always_ff @ (posedge clk or negedge rst_n) begin

/*
Purpose:
---
Freeze the free-running millisecond counter for the duration of a read, so the
three bytes at 0x18-0x1A come from one coherent value.

Without this the read mux samples the live counter as the pointer reaches each
byte, and a tick landing mid-transaction stitches old and new bytes together.
At a carry boundary that is not a small error: a counter at 0x00FFFF ticking to
0x010000 between byte 0 and byte 1 reconstructs as 0x01FFFF, which is 65
seconds adrift from a 1 ms timebase. A log of mostly-sane timestamps with
occasional impossible ones is worse than one that is uniformly coarse.

rd_first pulses at the start of ANY read transaction, so the freeze happens
before the first byte is loaded regardless of which address the sweep begins
at. The snapshot is therefore as old as the transaction start - tens of
microseconds - which is invisible against a 1 ms tick. Consistency matters here
and freshness does not.

fault_time needs no snapshot: it is already frozen by construction, held until
the host read that destroys it.
*/

    if(!rst_n)        timestamp_snap <= '0;
    else if (rd_first) timestamp_snap <= timestamp_ms;

end


//wd_mark: timestamp_ms at the last proof the host was alive
logic [TIMESTAMP_W-1:0] wd_mark;
//wd_expired: host has been silent past the timeout while holding the veto
logic                   wd_expired;
//wd_restored: the watchdog, not the host, re-enabled the converter
logic                   wd_restored;


always_ff @ (posedge clk or negedge rst_n) begin

/*
Purpose:
---
Hold the reference time the bus-silence watchdog measures against.

Re-marked continuously while spi_enable is high, so the timeout always starts
from the instant the veto is applied rather than from some earlier transaction.
While the veto is held it is re-marked only on integrity_OK: a write with a
valid CRC, whatever it wrote (a rejected threshold write still counts, since
the host proved it is alive). Reads produce no integrity_OK and so never feed
the watchdog - holding the veto requires writing.

*/

    if(!rst_n)             wd_mark <= '0;
    else if (spi_enable)   wd_mark <= timestamp_ms;
    else if (integrity_OK) wd_mark <= timestamp_ms;

end


always_comb begin

/*
Purpose:
---
Flag an expired watchdog. Gated on the veto actually being held, so the counter
is meaningless - and the status bit never set - during normal operation when
spi_enable is already high.

Unsigned subtraction, so a timestamp_ms wrap between the mark and the present
still yields the correct elapsed interval.
*/

    wd_expired = !spi_enable
               && ((timestamp_ms - wd_mark) >= TIMESTAMP_W'(WD_TIMEOUT_MS));

end

always_ff @ (posedge clk or negedge rst_n) begin

/*
Purpose:
---
Count failed host transactions. spi_slave already distinguishes a good write
from a bad one and reduces every failure mode to txn_abort, so nothing new has to
be detected here - this block only keeps the tally.

Saturating, not wrapping. A wrapped counter reading 3 could mean three errors
or sixty-five thousand.

Cleared only by rst_n. The host reads it periodically and takes differences; a
clear-on-read would need its own address edge-detect and buys nothing a
subtraction does not already give.

LIMITATION: txn_abort is raised only for WRITE transactions - spi_slave gates it on
cs_rise && !rw, because a read carries no CRC and has nothing to validate. A
read that times out or ends misaligned is therefore not counted.
*/

    if(!rst_n)                   bus_err_count <= '0;
    else if (txn_abort && !(&bus_err_count)) bus_err_count <= bus_err_count + 1'b1;

end


// ==================================================================
// Clamp functions - the range proved safe at design time
// ==================================================================
// These are the last line of defence. CRC catches corruption on the wire; the
// clamp catches a bug at the source. No host write can place the hardware
// outside these bounds, because out-of-range values SATURATE rather than being
// rejected.
//
// Written with implicit result assignment rather than `return`, because the
// ASIC path goes through sv2v and the stock Yosys frontend rejects `return`
// inside a function.


function automatic logic [TRIP_W-1:0] clamp_trip_run (input logic[7:0] input_trip_run);

  /*
  Purpose:
  ---
  clamp_trip_run: saturate a run-window threshold. The window is WINDOW_RUN
  cycles deep, so a threshold above it could never be reached - that would
  silently disable overcurrent protection in S_RUN.
  */

  if(input_trip_run<8'd1)                 clamp_trip_run = TRIP_W'(1);
  else if (input_trip_run>8'(WINDOW_RUN)) clamp_trip_run = TRIP_W'(WINDOW_RUN);
  else                                    clamp_trip_run = input_trip_run[TRIP_W-1:0];

endfunction


function automatic logic [TRIP_W-1:0] clamp_trip_ss (input logic [7:0] input_trip_ss);

    /*
    Purpose:
    ---
    clamp_trip_ss: the same for the deeper soft-start window
    */

    if      (input_trip_ss<8'd1)           clamp_trip_ss = TRIP_W'(1);
    else if (input_trip_ss>8'(WINDOW_SS)) clamp_trip_ss = TRIP_W'(WINDOW_SS);
    else                                   clamp_trip_ss = input_trip_ss[TRIP_W-1:0];

endfunction


function automatic logic [STRIKE_W-1:0] clamp_max_strikes (input logic [7:0] input_max_strikes);

    /*
    Purpose:
    ---
    clamp_max_strikes: DOWNWARD ONLY. STRIKE_W and HICCUP_TIMER_W are both sized
    from MAX_STRIKES_DEFAULT, so raising it past the default would overflow
    strike_level and under-size the cool-down counter.
    */

    if      (input_max_strikes < 8'd1)                    clamp_max_strikes = STRIKE_W'(1);
    else if (input_max_strikes > 8'(MAX_STRIKES_DEFAULT)) clamp_max_strikes = STRIKE_W'(MAX_STRIKES_DEFAULT);
    else                                                   clamp_max_strikes = input_max_strikes[STRIKE_W-1:0];

endfunction


function automatic logic [ON_TIME_W-1:0] clamp_max_on (input logic [7:0] input_max_on);

    /*
    Purpose:
    ---
    clamp_max_on: DOWNWARD ONLY. Writing a duty ceiling above the compile-time
    default would stop the LM5106 bootstrap capacitor recharging during low-side
    conduction, collapsing high-side gate drive and destroying the FET. A single
    register write must never be able to do that.

    WHEN IT TAKES EFFECT. max_on_limit changes on the commit, but soft_start
    copies it into the gate ceiling only while ramping. Written in S_OFF or
    S_SS it governs the present ramp; written in S_RUN it reaches the gate at
    the next soft start (a hiccup retry or any restart), and until then the
    gate keeps the ceiling the last ramp reached - which passed this same
    clamp, so it is never above the safe maximum. The deferral is deliberate:
    the duty ceiling only ever moves through a ramp, never under a loop that
    is regulating. The MAX_ON readback is therefore the limit the next ramp
    will use; in S_RUN it can differ from the ceiling on the gate.
    */

    if     (input_max_on > 8'(MAX_ON_COUNTS_DEFAULT)) clamp_max_on = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);
    else if(input_max_on< 8'(MIN_ON_COUNTS))          clamp_max_on = ON_TIME_W'(MIN_ON_COUNTS);
    else                                              clamp_max_on = input_max_on[ON_TIME_W-1:0];

endfunction


function automatic logic [CYC_STEP_W-1:0] clamp_cyc_step (input logic [7:0] input_cyc_step);

    /*
    Purpose:
    ---
    clamp_cyc_step: ramp rate. Zero would make the step condition never match.
    */

    // Note: zero would not hang. cycles_per_step - 1'b1 wraps to 127 in
    // soft_start's 7-bit compare, giving a 128-cycle step; this clamp
    // still keeps zero out.

    if      (input_cyc_step < 8'd1)                       clamp_cyc_step = CYC_STEP_W'(1);
    else if (input_cyc_step > 8'(CYCLES_PER_STEP_MAX))    clamp_cyc_step = CYC_STEP_W'(CYCLES_PER_STEP_MAX);
    else                                                  clamp_cyc_step = input_cyc_step[CYC_STEP_W-1:0];

endfunction


function automatic logic [HICCUP_BASE_W-1:0] clamp_hiccup (input [23:0] input_hiccup);

    /*
    Purpose:
    ---
    clamp_hiccup: cool-down base in clk counts. The upper bound is what
    HICCUP_TIMER_W was sized for; exceeding it would overflow the cool-down
    counter and end the interval early.
    */

    if      (input_hiccup < 24'(HICCUP_BASE_MIN_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS);
    else if (input_hiccup > 24'(HICCUP_BASE_MAX_CLKS)) clamp_hiccup = HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS);
    else                                               clamp_hiccup = input_hiccup[HICCUP_BASE_W-1:0];

endfunction


function automatic logic [CLEAN_RUN_W-1:0] clamp_clean_run (input logic [23:0] raw);

    /*
    Purpose:
    ---
    clamp_clean_run: fault-free cycles that clear the strike count. Bounded above
    by the counter width in strike_counter.
    */

    if      (raw < 24'(CLEAN_RUN_MIN_CYCLES))  clamp_clean_run = CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES);
    else if (raw > 24'((2**CLEAN_RUN_W)-1))    clamp_clean_run = CLEAN_RUN_W'((2**CLEAN_RUN_W)-1);
    else                                       clamp_clean_run = raw[CLEAN_RUN_W-1:0];

endfunction


// ==================================================================
// read multiplexer
// ==================================================================
always_comb begin

  /*
  Purpose:
  ---
  Present the addressed byte combinationally. Holds no state: a wide mux routing
  existing signals. Default assignment before the case prevents latches on
  unimplemented addresses, which return 0x00 by contract.
  */

  rdata = 8'h00;

  case(addr) 

    //identity
    ADDR_PMIC_ID    :  rdata = PMIC_ID;
    ADDR_VERSION    :  rdata = VERSION_ID;
    ADDR_CAPABILITY :  rdata = CAPABILITY_VAL;
    ADDR_SCRATCH    :  rdata = scratch_r;

    //telemetry

    // STATUS packs the whole machine state into one byte, so a host that
    // polls one address learns everything it needs about its own last
    // command as well as the converter.
    ADDR_STATUS     : rdata = {write_rejected,           // [7]
                                       disable_armed,    // [6]
                                       spi_enable,       // [5]
                                       en_switch,        // [4]
                                       latch_state,      // [3]
                                       pgood,            // [2]
                                       sup_state};       // [1:0]

    ADDR_FAULT_FLAGS  :  rdata   = {5'b0, cp_state, otp_state, uvlo_state};
    ADDR_STRIKE_LEVEL :  rdata   = 8'(strike_level);
    ADDR_DUTY_COUNT   :  rdata   = (duty_count);
    ADDR_PREV_PERIOD  :  rdata   = (prev_period);
    ADDR_FCOUNT_RUN   :  rdata   = 8'(fault_count_run);
    ADDR_FCOUNT_SS    :  rdata   = 8'(fault_count_ss);
    ADDR_TIME_0       :  rdata   = rd_first ? timestamp_ms[7:0]  : timestamp_snap[7:0];
    ADDR_TIME_1       :  rdata   = rd_first ? timestamp_ms[15:8] : timestamp_snap[15:8];
    ADDR_TIME_2       :  rdata   = rd_first ? 8'(timestamp_ms[TIMESTAMP_W-1:16])                                 : 8'(timestamp_snap[TIMESTAMP_W-1:16]);
    ADDR_BUS_ERR_L    :  rdata   = (bus_err_count[7:0]);
    ADDR_BUS_ERR_H    :  rdata   = (bus_err_count[15:8]);
    ADDR_FAULT_CAUSE  :  rdata   = 8'(fault_reg);
    ADDR_FTIME_0      :  rdata   = fault_time[7:0];
    ADDR_FTIME_1      :  rdata   = fault_time[15:8];
    ADDR_FTIME_2      :  rdata   = 8'(fault_time[TIMESTAMP_W-1:16]);

    // ---- control readback ----
    // CONTROL reports REALITY, not intent: bit 0 is the live enable state.
    // An armed-but-not-executed disable shows separately in bit 1, so
    // firmware can tell "armed" from "disabled".

    ADDR_CONTROL : rdata = {4'b0, wd_restored, en_pending, disable_armed, spi_enable};
    ADDR_WRITE_KEY    : rdata = {7'b0, unlock_armed};
    ADDR_DISABLE_KEY :  rdata = {7'b0, disable_armed};


    // ---- threshold readback: the committed values, post-clamp. All act at
    // once except MAX_ON written in S_RUN, which reaches the gate at the next
    // soft start (see clamp_max_on) ----

    ADDR_TRIP_RUN     : rdata = 8'(trip_run);
    ADDR_TRIP_SS      : rdata = 8'(trip_ss);
    ADDR_MAX_STRIKES  : rdata = 8'(max_strikes);
    ADDR_MAX_ON       : rdata = 8'(max_on_limit);
    ADDR_HICCUP_0     : rdata = hiccup_base[7:0];
    ADDR_HICCUP_1     : rdata = hiccup_base[15:8];
    ADDR_HICCUP_2     : rdata = 8'(hiccup_base[HICCUP_BASE_W-1:16]);
    ADDR_CYC_PER_STEP : rdata = 8'(cycles_per_step);
    ADDR_CLEAN_RUN_0  : rdata = clean_run_target[7:0];
    ADDR_CLEAN_RUN_1  : rdata = clean_run_target[15:8];
    ADDR_CLEAN_RUN_2  : rdata = 8'(clean_run_target[CLEAN_RUN_W-1:16]);

    default: rdata = 8'h00;


  endcase

end


// ==================================================================
// write temp accumulation
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  Accept threshold writes into temp storage only. NOTHING here reaches a live
  register; BLOCK 4 does that on integrity_OK.

  Writes are accepted regardless of unlock state. The unlock is checked at commit,
  not here, so the gating lives in exactly one place - and so a host that writes
  the threshold before the key still fails cleanly rather than half-succeeding.

  The dirty bits are cleared on BOTH transaction boundaries: discarded on txn_abort,
  consumed on integrity_OK. Either way no temp survives into the next
  transaction, so a value written in one transaction cannot be committed by a
  later unrelated one.
  */

  if(!rst_n) begin

    temp_dirty    <= '0;
    temp_trip_run <= '0;
    temp_trip_ss  <= '0;
    temp_max_strk <= '0;
    temp_max_on   <= '0;
    temp_hiccup_0 <= '0;
    temp_hiccup_1 <= '0;
    temp_hiccup_2 <= '0;
    temp_cyc_step <= '0;
    temp_clean_0  <= '0;
    temp_clean_1  <= '0;
    temp_clean_2  <= '0;

  end

  else if (txn_abort || integrity_OK) begin

    temp_dirty <= 0;

  end

  else if (wr_en) begin

      case(addr) 

        ADDR_TRIP_RUN: begin

          temp_trip_run <= wdata;
          temp_dirty[0] <= 1'b1;

        end

        ADDR_TRIP_SS: begin

          temp_trip_ss <= wdata;
          temp_dirty[1] <= 1'b1;

        end

        ADDR_MAX_STRIKES: begin

          temp_max_strk <= wdata;
          temp_dirty[2] <= 1'b1;

        end

        ADDR_MAX_ON: begin

          temp_max_on <= wdata;
          temp_dirty[3] <= 1'b1;

        end

        ADDR_HICCUP_0: begin

          temp_hiccup_0 <= wdata;
          temp_dirty[4] <= 1'b1;

        end

        ADDR_HICCUP_1: begin

          temp_hiccup_1 <= wdata;
          temp_dirty[5] <= 1'b1;

        end

        ADDR_HICCUP_2: begin

          temp_hiccup_2 <= wdata;
          temp_dirty[6] <= 1'b1;

        end

        ADDR_CYC_PER_STEP: begin

          temp_cyc_step <= wdata;
          temp_dirty[7] <= 1'b1;

        end

        ADDR_CLEAN_RUN_0: begin

          temp_clean_0 <= wdata;
          temp_dirty[8] <= 1'b1;

        end

        ADDR_CLEAN_RUN_1: begin

          temp_clean_1 <= wdata;
          temp_dirty[9] <= 1'b1;

        end

        ADDR_CLEAN_RUN_2: begin

          temp_clean_2 <= wdata;
          temp_dirty[10] <= 1'b1;

        end

        default: ;
      endcase

  end


end


// Multi-byte temps reassembled. Little endian: byte 0 is the low byte.
logic [23:0] temp_hiccup_full, temp_clean_full;
always_comb temp_hiccup_full = {temp_hiccup_2, temp_hiccup_1, temp_hiccup_0};
always_comb temp_clean_full  = {temp_clean_2,  temp_clean_1,  temp_clean_0};

// Strict multi-byte rule: all three bytes must have been written in this
// transaction, or none of them commits. A partial write is a firmware bug, and
// mixing a new low byte with an old high byte is exactly the nonsense value
// temp flop use exists to prevent.
logic hiccup_all, hiccup_any, clean_all, clean_any;
always_comb hiccup_all = &temp_dirty[6:4];
always_comb hiccup_any = |temp_dirty[6:4];
always_comb clean_all  = &temp_dirty[10:8];
always_comb clean_any  = |temp_dirty[10:8];

// off_ok: the three registers compared against FREE-RUNNING counters change
//         only in S_OFF, when neither counter is live. A live change
//         landing below the current count would expire that counter instantly.
logic off_ok;
always_comb off_ok = (sup_state == S_OFF);

// off_change: this transaction would CHANGE an S_OFF-only register - its
//             staged raw value differs from the live one. Writing back the
//             present value is not a change, so firmware can rewrite the
//             whole bank in any state.
logic off_change;
always_comb begin

/*
Purpose:
---
Tell a change to an S_OFF-only register from a write-back of its present
value. The key lives for one transaction and addresses only increment, so
reaching any threshold means writing every register below it; firmware does
that as a read-modify-write of the bank. Without this test a running
converter would refuse the whole frame for passing through hiccup_base,
cycles_per_step and clean_run_target with their own values, leaving only the
four live thresholds below 0x54 writable.

The comparison is RAW (pre-clamp) staged value against the live register.
Readback is post-clamp, so a value read back equals the live one exactly and
a read-modify-write passes. A raw value that would only clamp TO the live
value is still a change and is refused outside S_OFF: the rule stays "write
back exactly what you read", with no clamp arithmetic in the decision.
For a partly written multi-byte register the comparison reads stale temp
bytes, but the partial rule below rejects that transaction regardless.
*/

    off_change = (temp_dirty[7] && (temp_cyc_step    != 8'(cycles_per_step)))
              || (hiccup_any    && (temp_hiccup_full != 24'(hiccup_base)))
              || (clean_any     && (temp_clean_full  != 24'(clean_run_target)));

end

// threshold_reject: some threshold write in this transaction cannot be
//                   honoured - no key, a change to an S_OFF-only register
//                   outside S_OFF, or a partial multi-byte write. Any one
//                   of them rejects every threshold write in the transaction.
logic threshold_reject;
always_comb begin

/*
Purpose:
---
Decide, before anything commits, whether the transaction's threshold writes
can be honoured as a whole. Evaluated only where temp_dirty is non-zero; a
transaction that wrote no threshold is never a rejection. The partial
multi-byte rule holds in every state, whatever the value.
*/

    threshold_reject = !unlock_armed
                     || (off_change && !off_ok)
                     || (hiccup_any && !hiccup_all)
                     || (clean_any  && !clean_all);

end

// ==================================================================
// commit and clamp
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  Move validated temp values into the live threshold registers, clamping on the
  way IN rather than on the way out. Clamping on write means the register always
  holds a legal value, so a host readback shows what is actually in effect.

  Gating is decided once, in threshold_reject: no key, a change to an
  S_OFF-only register outside S_OFF, or a partial multi-byte write rejects every
  threshold write in the transaction. An accepted write-back of an S_OFF-only
  register commits its clamped value, which is the value it already holds. All or nothing, the strict multi-byte rule extended to the
  whole transaction, so the converter never runs a half-applied configuration.
  (hiccup_base, cycles_per_step and clean_run_target are S_OFF-only because they
  are compared against free-running counters; trip_run, trip_ss, max_strikes and
  max_on_limit are compared against bounded accumulators that re-reference every
  switching cycle, so a mid-run change to them is safe.)

  write_rejected is set by a rejected commit and cleared by an accepted one; a
  transaction that wrote no threshold leaves it alone, so a control-only write
  cannot clear a rejection the host has not read yet. It is reported in STATUS
  bit 7; the host reads sup_state in the same byte to tell a locked bank from a
  running converter.
  */

  if(!rst_n) begin

      trip_run         <= TRIP_W'(TRIP_RUN_DEFAULT);
      trip_ss          <= TRIP_W'(TRIP_SS_DEFAULT);
      max_strikes      <= STRIKE_W'(MAX_STRIKES_DEFAULT);
      max_on_limit     <= ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);
      hiccup_base      <= HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS);
      cycles_per_step  <= CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT);
      clean_run_target <= CLEAN_RUN_W'(CLEAN_RUN_CYCLES);
      write_rejected   <= 1'b0;

  end

  // A transaction that wrote no threshold at all is not a rejection - the flag
  // is left alone so a control-only write does not clear a genuine rejection
  // the host has not read yet.
  else if (integrity_OK && |temp_dirty) begin

      // All or nothing: one refused write rejects the whole set, so the
      // converter never runs a half-applied configuration.
      if (threshold_reject) begin

          write_rejected <= 1'b1;

      end

      else begin

          write_rejected <= 1'b0;

          if (temp_dirty[0]) trip_run         <= clamp_trip_run   (temp_trip_run);
          if (temp_dirty[1]) trip_ss          <= clamp_trip_ss    (temp_trip_ss);
          if (temp_dirty[2]) max_strikes      <= clamp_max_strikes(temp_max_strk);
          if (temp_dirty[3]) max_on_limit     <= clamp_max_on     (temp_max_on);
          if (temp_dirty[7]) cycles_per_step  <= clamp_cyc_step   (temp_cyc_step);
          if (hiccup_any)    hiccup_base      <= clamp_hiccup     (temp_hiccup_full);
          if (clean_any)     clean_run_target <= clamp_clean_run  (temp_clean_full);

      end

  end

end


  


// ==================================================================
// control register, keys and arm expiry
// ==================================================================
always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  Hold the control bits and manage the two key-protected operations. The enable path
  is asymmetric: enabling takes one write, disabling needs a key first, because a
  spurious enable only removes a veto while a spurious disable stops a working
  supply. en_switch_rise is
  applied last so the physical switch wins any same-cycle collision.
  SCRATCH is staged like CONTROL: held in scratch_temp and committed only
  on integrity_OK, so a bad-CRC write leaves it unchanged.
  */

  if(!rst_n) begin

    arm_timer      <=  '0;
    spi_enable     <= 1'b1;
    scratch_r      <= 8'h00;
    scratch_temp    <= 8'h00;
    scratch_pending <= 1'b0;
    disable_armed  <= 1'b0;
    unlock_armed   <= 1'b0;
    en_pending     <= 1'b0;
    en_pending_val <= 1'b0;
    wd_restored    <= 1'b0;

  end

  else begin

      if(disable_armed || unlock_armed) begin

        arm_timer <= arm_timer + 1;

        if(&arm_timer) begin

            disable_armed <= 0;
            unlock_armed  <= 0;

        end

      end

      else begin

          arm_timer <= '0;

      end
  
   

    if(wr_en) begin

      case(addr)

        ADDR_SCRATCH : begin

          scratch_temp    <= wdata;
          scratch_pending <= 1'b1;     // committed on integrity_OK, dropped on txn_abort

        end
        ADDR_DISABLE_KEY : disable_armed <= (wdata == DISABLE_KEY_ID);
        ADDR_WRITE_KEY : unlock_armed <= (wdata == WRITE_ACCESS_KEY_ID);

        ADDR_CONTROL: begin

          if(wdata[0]) begin

            en_pending     <= 1'b1;
            en_pending_val <= 1'b1;   // enable: no key needed, but still deferred
            disable_armed <= 0;

          end

          else if (disable_armed) begin

            en_pending     <= 1'b1;
            en_pending_val <= 1'b0;   // disable: armed, so honoured at commit
            disable_armed <= 1'b0;

          end
          // A disable attempt with no arm is silently ignored here;

        end

        default: ;
      endcase

    end

    // Apply a pending enable change only on a validated transaction, then clear
    // all pending state. On txn_abort, the pending change is discarded with it.
    if (integrity_OK) begin

        if (en_pending)      spi_enable <= en_pending_val;
        if (scratch_pending) scratch_r  <= scratch_temp;

    end
    if (txn_abort || integrity_OK) begin

        disable_armed  <= 1'b0;
        unlock_armed   <= 1'b0;
        en_pending     <= 1'b0;
        en_pending_val <= 1'b0;
        scratch_pending <= 1'b0;

    end

    // Bus-silence watchdog. A host that commands a disable and then dies, hangs or
    // is unplugged would otherwise hold the converter off until someone physically
    // toggles the enable switch. Releasing the veto is the point - a status bit
    // nobody is listening to is no recovery at all - but the release is recorded so
    // a board that came back on its own can say why.
    if (wd_expired) begin

        spi_enable  <= 1'b1;
        wd_restored <= 1'b1;

    end

    // A fresh host-commanded disable clears the flag: the veto now belongs to a
    // host that is demonstrably alive.
    if (integrity_OK && en_pending && !en_pending_val) wd_restored <= 1'b0;
    if(en_switch_rise) spi_enable <= 1'b1;

  end

   end

endmodule

`default_nettype wire

