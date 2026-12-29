/*

# Filename:         reg_file_sva.sv

# File Description: Concurrent assertion checker for reg_file. Attached with
#                   bind so the RTL carries no assertion constructs and the
#                   sv2v / Yosys ASIC path never sees them.
#
#                   SCOPE. This file owns the rules that hold cycle by cycle:
#                   reset values, the commit discipline (no live register moves
#                   except on integrity_OK, no pending state survives a
#                   transaction), the threshold gates and their all-or-nothing
#                   rule, the safe range of every threshold, the keys, the
#                   ways spi_enable may move, the bus-silence watchdog, the
#                   fixed and unmapped read values, the timestamp snapshot,
#                   the fault-record clear pulse and the bus-error counter.
#                   The value claims go to the cocotb scoreboard instead: that
#                   a committed threshold equals the written value clamped,
#                   that every mapped address reads its documented source
#                   (STATUS packing included), and that a timestamp burst is
#                   coherent. Those are M claims - the expected value depends
#                   on the writes the testbench chose.
#
#                   INTERNALS. Read through dut_ ports connected in
#                   bind_sva.sv: the pending state (temp_dirty, the staged raw
#                   values of the three S_OFF-only registers, en_pending,
#                   en_pending_val, scratch_pending), the keys and arm timer,
#                   the watchdog mark and flag, write_rejected, scratch_r,
#                   bus_err_count and timestamp_snap. All are declared and
#                   described in reg_file's "Internal state" section, so they
#                   are contract rather than implementation detail.
#
#                   INDEPENDENCE. threshold_reject and off_change are NOT read
#                   from the DUT. The S_OFF gate, the all-three-bytes rule and
#                   the key gate are each checked directly from sup_state,
#                   temp_dirty, the live registers and unlock_armed; only the
#                   cross-register all-or-nothing claim needs a rejection
#                   decision, and chk_reject rebuilds it from the contract's
#                   three conditions, with chk_off_change comparing the staged
#                   raw values against the live registers itself.
#
#                   COPIED CONSTANTS. The register addresses, CAPABILITY_VAL
#                   and WD_TIMEOUT_MS are localparams inside reg_file, not
#                   parameters, so they are copied here from its header. A
#                   mismatch makes the read or watchdog properties fire, so it
#                   cannot hide.

# Global variables: None

*/

`default_nettype none

module reg_file_sva
    import pmic_types_pkg::*;
#(
    // PMIC_ID / VERSION_ID: passed through from the bound instance - the fixed
    //                       identity bytes the read port must return
    parameter logic [7:0] PMIC_ID             = 8'hB5,
    parameter logic [7:0] VERSION_ID          = 8'h01,
    // DISABLE_KEY_ID / WRITE_ACCESS_KEY_ID: the magic bytes that arm the two keys
    parameter logic [7:0] DISABLE_KEY_ID      = 8'hD1,
    parameter logic [7:0] WRITE_ACCESS_KEY_ID = 8'hA7,
    // ARM_TIMEOUT_W: width of reg_file's arm expiry counter
    parameter int         ARM_TIMEOUT_W       = 16
)(
    input  wire logic                     clk,
    input  wire logic                     rst_n,

    // ---- host access port ----
    input  wire logic [6:0]               addr,
    input  wire logic                     wr_en,
    input  wire logic [7:0]               wdata,
    input  wire logic [7:0]               rdata,
    input  wire logic                     rd_first,
    input  wire logic                     rd_byte_done,
    input  wire logic                     integrity_OK,
    input  wire logic                     txn_abort,

    // ---- status in ----
    input  state_t                        sup_state,
    input  wire logic                     en_switch_rise,
    input  wire logic [TIMESTAMP_W-1:0]   timestamp_ms,

    // ---- control out ----
    input  wire logic                     spi_enable,
    input  wire logic [TRIP_W-1:0]        trip_run,
    input  wire logic [TRIP_W-1:0]        trip_ss,
    input  wire logic [STRIKE_W-1:0]      max_strikes,
    input  wire logic [ON_TIME_W-1:0]     max_on_limit,
    input  wire logic [HICCUP_BASE_W-1:0] hiccup_base,
    input  wire logic [CYC_STEP_W-1:0]    cycles_per_step,
    input  wire logic [CLEAN_RUN_W-1:0]   clean_run_target,
    input  wire logic                     fault_reg_read_done,

    // ---- DUT internals, connected explicitly in bind_sva.sv ----
    input  wire logic [7:0]               dut_scratch_r,
    input  wire logic [10:0]              dut_temp_dirty,
    input  wire logic [7:0]               dut_temp_cyc_step,
    input  wire logic [23:0]              dut_temp_hiccup_full,
    input  wire logic [23:0]              dut_temp_clean_full,
    input  wire logic                     dut_en_pending,
    input  wire logic                     dut_en_pending_val,
    input  wire logic                     dut_scratch_pending,
    input  wire logic                     dut_disable_armed,
    input  wire logic                     dut_unlock_armed,
    input  wire logic [ARM_TIMEOUT_W-1:0] dut_arm_timer,
    input  wire logic [TIMESTAMP_W-1:0]   dut_wd_mark,
    input  wire logic                     dut_wd_restored,
    input  wire logic                     dut_write_rejected,
    input  wire logic [15:0]              dut_bus_err_count,
    input  wire logic [TIMESTAMP_W-1:0]   dut_timestamp_snap
);

// ADDR_*: reg_file's register map, copied from its header
localparam logic [6:0] ADDR_PMIC_ID     = 7'h00;
localparam logic [6:0] ADDR_VERSION     = 7'h01;
localparam logic [6:0] ADDR_CAPABILITY  = 7'h02;
localparam logic [6:0] ADDR_FTIME_2     = 7'h20;
localparam logic [6:0] ADDR_DISABLE_KEY = 7'h40;
localparam logic [6:0] ADDR_CONTROL     = 7'h41;
localparam logic [6:0] ADDR_WRITE_KEY   = 7'h4F;

// CAPABILITY_VAL: the build-configuration byte at 0x02, copied from reg_file
localparam logic [7:0] CAPABILITY_VAL = 8'b0011_1101;

// WD_TIMEOUT_MS: host silence tolerated while the veto is held, copied from reg_file
localparam int WD_TIMEOUT_MS = 5000;

// chk_off_ok: the converter is in S_OFF, the only state in which hiccup_base,
//             cycles_per_step and clean_run_target may change
logic chk_off_ok;

// chk_off_change: the transaction would change an S_OFF-only register - a
//                 written register whose staged raw value differs from its
//                 live one. A write-back of the present value is not a change.
logic chk_off_change;

// chk_off_written: the transaction wrote some byte of an S_OFF-only register
logic chk_off_written;

// chk_hiccup_any / chk_hiccup_all: some / all three hiccup_base bytes written
//                                  in this transaction
logic chk_hiccup_any, chk_hiccup_all;

// chk_clean_any / chk_clean_all: the same for clean_run_target
logic chk_clean_any, chk_clean_all;

// chk_reject: the contract's rejection rule - no key, a change to an
//             S_OFF-only register outside S_OFF, or a partial multi-byte
//             write. Rebuilt here, never read from the DUT.
logic chk_reject;

// chk_wd_expired: the veto is held and the host has not completed a valid
//                 write for WD_TIMEOUT_MS. Unsigned subtraction, so a
//                 timestamp_ms wrap still gives the right interval.
logic chk_wd_expired;

// chk_addr_mapped: addr names a register in reg_file's map; everything else
//                  must read 0x00
logic chk_addr_mapped;

assign chk_off_ok     = (sup_state == S_OFF);
assign chk_hiccup_any = |dut_temp_dirty[6:4];
assign chk_hiccup_all = &dut_temp_dirty[6:4];
assign chk_clean_any  = |dut_temp_dirty[10:8];
assign chk_clean_all  = &dut_temp_dirty[10:8];
assign chk_off_change  = (dut_temp_dirty[7] && (dut_temp_cyc_step    != 8'(cycles_per_step)))
                       || (chk_hiccup_any    && (dut_temp_hiccup_full != 24'(hiccup_base)))
                       || (chk_clean_any     && (dut_temp_clean_full  != 24'(clean_run_target)));
assign chk_off_written = dut_temp_dirty[7] || chk_hiccup_any || chk_clean_any;
assign chk_reject     = !dut_unlock_armed
                      || (chk_off_change && !chk_off_ok)
                      || (chk_hiccup_any && !chk_hiccup_all)
                      || (chk_clean_any  && !chk_clean_all);
assign chk_wd_expired = !spi_enable
                      && ((timestamp_ms - dut_wd_mark) >= TIMESTAMP_W'(WD_TIMEOUT_MS));

always_comb begin

  /*
  Purpose:
  ---
  Decode whether addr names a mapped register, from the map in reg_file's
  header. 0x17 and every gap between banks are deliberately absent.
  */

  case (addr)
    7'h00, 7'h01, 7'h02, 7'h03,
    7'h10, 7'h11, 7'h12, 7'h13, 7'h14, 7'h15, 7'h16,
    7'h18, 7'h19, 7'h1A, 7'h1B, 7'h1C, 7'h1D, 7'h1E, 7'h1F, 7'h20,
    7'h40, 7'h41, 7'h4F,
    7'h50, 7'h51, 7'h52, 7'h53, 7'h54, 7'h55, 7'h56, 7'h57,
    7'h58, 7'h59, 7'h5A          : chk_addr_mapped = 1'b1;
    default                      : chk_addr_mapped = 1'b0;
  endcase

end


/*
Purpose: PAC(Property, Assertion, Cover) Group 1 (contract A1):
         Every register at its reset value while rst_n is low: thresholds at
         their package defaults, spi_enable high, SCRATCH zero, both keys
         disarmed, no rejection, no bus errors, no watchdog flag, no pending
         state. No disable iff - reset is the condition under test.

         Limitation: only a reset an edge samples is checked. After a reset
         pulse that falls wholly between two edges the registers read their
         reset values on the next edge, but rst_n reads high there, so a
         register left off the asynchronous reset is not seen here. Group 61 in
         the RESET-PULSE GAPS section at the end of this file checks the reset
         values on the first edge after any reset, sampled or not.
*/

property p_reset_values;

  @(posedge clk)
    (!rst_n) |-> ((trip_run         == TRIP_W'(TRIP_RUN_DEFAULT))
               && (trip_ss          == TRIP_W'(TRIP_SS_DEFAULT))
               && (max_strikes      == STRIKE_W'(MAX_STRIKES_DEFAULT))
               && (max_on_limit     == ON_TIME_W'(MAX_ON_COUNTS_DEFAULT))
               && (hiccup_base      == HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS))
               && (cycles_per_step  == CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT))
               && (clean_run_target == CLEAN_RUN_W'(CLEAN_RUN_CYCLES))
               && spi_enable
               && (dut_scratch_r == 8'h00)
               && !dut_disable_armed && !dut_unlock_armed
               && !dut_write_rejected && !dut_wd_restored
               && (dut_bus_err_count == 16'h0000)
               && (dut_temp_dirty == '0) && !dut_en_pending && !dut_scratch_pending);

endproperty

a_reset_values: assert property (p_reset_values)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_reset_values: trip_run=%0d trip_ss=%0d strikes=%0d max_on=%0d en=%0b scratch=%0h armed=%0b/%0b rej=%0b err=%0d dirty=%0h",
      trip_run, trip_ss, max_strikes, max_on_limit, spi_enable, dut_scratch_r,
      dut_disable_armed, dut_unlock_armed, dut_write_rejected, dut_bus_err_count, dut_temp_dirty));

  end

c_in_reset: cover property (@(posedge clk) (!rst_n));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2 (contract B1, B3):
         The commit discipline.
           - No host-writable live register (the seven thresholds, SCRATCH)
             changes except on the clock after integrity_OK.
           - No pending state survives a transaction boundary: after
             integrity_OK or txn_abort there are no dirty temps, no pending
             CONTROL or SCRATCH write, and both keys are disarmed.
         Considered and subsumed: contract B4 ("txn_abort changes no live
         register") follows from the first property, since integrity_OK and
         txn_abort never share a clock.

         Limitation: p_live_regs_move_only_on_commit is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 18 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_live_regs_move_only_on_commit;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !integrity_OK)
        |=> $stable({trip_run, trip_ss, max_strikes, max_on_limit,
                     hiccup_base, cycles_per_step, clean_run_target, dut_scratch_r});

endproperty

a_live_regs_move_only_on_commit: assert property (p_live_regs_move_only_on_commit)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_live_regs_move_only_on_commit: a live register changed with no integrity_OK (trip_run %0d->%0d, scratch %0h->%0h)",
      $past(trip_run), trip_run, $past(dut_scratch_r), dut_scratch_r));

  end

property p_no_state_survives_transaction;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (integrity_OK || txn_abort))
        |=> ((dut_temp_dirty == '0) && !dut_en_pending && !dut_en_pending_val
             && !dut_scratch_pending && !dut_disable_armed && !dut_unlock_armed);

endproperty

a_no_state_survives_transaction: assert property (p_no_state_survives_transaction)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_no_state_survives_transaction: after the end pulse dirty=%0h en_pending=%0b scratch_pending=%0b armed=%0b/%0b",
      dut_temp_dirty, dut_en_pending, dut_scratch_pending, dut_disable_armed, dut_unlock_armed));

  end

c_commit:                cover property (@(posedge clk) disable iff (!rst_n) integrity_OK);
c_abort_with_pending:    cover property (@(posedge clk) disable iff (!rst_n)
                             txn_abort && ((|dut_temp_dirty) || dut_en_pending || dut_scratch_pending
                                           || dut_disable_armed || dut_unlock_armed));
c_scratch_committed:     cover property (@(posedge clk) disable iff (!rst_n)
                             integrity_OK && dut_scratch_pending);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3 (contract C1):
         Every live threshold is always inside the range proved safe at design
         time. The safety claim of the module: no sequence of host writes can
         place the hardware outside these bounds - max_on_limit above its
         default would starve the LM5106 bootstrap and destroy the FET.
         clean_run_target's upper bound is its full width, so only its lower
         bound is checked.
*/

// max_strikes' ceiling is checked separately, in g_strike_ceiling: while
// STRIKE_W holds exactly MAX_STRIKES_DEFAULT, the width alone enforces it and a
// "<=" here would be a constant comparison (CMPCONST).
property p_thresholds_in_safe_range;

  @(posedge clk) disable iff (!rst_n)
    (trip_run         >= TRIP_W'(1))                           && (trip_run        <= TRIP_W'(WINDOW_RUN))
 && (trip_ss          >= TRIP_W'(1))                           && (trip_ss         <= TRIP_W'(WINDOW_SS))
 && (max_strikes      >= STRIKE_W'(1))
 && (max_on_limit     >= ON_TIME_W'(MIN_ON_COUNTS))            && (max_on_limit    <= ON_TIME_W'(MAX_ON_COUNTS_DEFAULT))
 && (cycles_per_step  >= CYC_STEP_W'(1))                       && (cycles_per_step <= CYC_STEP_W'(CYCLES_PER_STEP_MAX))
 && (hiccup_base      >= HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS)) && (hiccup_base     <= HICCUP_BASE_W'(HICCUP_BASE_MAX_CLKS))
 && (clean_run_target >= CLEAN_RUN_W'(CLEAN_RUN_MIN_CYCLES));

endproperty

a_thresholds_in_safe_range: assert property (p_thresholds_in_safe_range)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_thresholds_in_safe_range: trip_run=%0d trip_ss=%0d strikes=%0d max_on=%0d cyc=%0d hiccup=%0d clean=%0d",
      trip_run, trip_ss, max_strikes, max_on_limit, cycles_per_step, hiccup_base, clean_run_target));

  end

// g_strike_ceiling: max_strikes' upper bound, elaborated only while the
// register is wide enough to exceed it. With MAX_STRIKES_DEFAULT = 3 and
// STRIKE_W = 2 the width itself is the bound and nothing is generated.
generate if (((2 ** STRIKE_W) - 1) > MAX_STRIKES_DEFAULT) begin : g_strike_ceiling

  a_max_strikes_ceiling: assert property (
    @(posedge clk) disable iff (!rst_n)
      max_strikes <= STRIKE_W'(MAX_STRIKES_DEFAULT))
    else begin

      sva_pkg::note_failure($sformatf(
        "a_max_strikes_ceiling: max_strikes=%0d above the default %0d",
        max_strikes, MAX_STRIKES_DEFAULT));

    end

end endgenerate

c_max_on_at_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
                         integrity_OK && dut_temp_dirty[3] && !chk_reject);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4 (contract C2-C4, C6, C7):
         The threshold commit gates, each checked on its own.
           - No key, no change: a commit without unlock_armed moves nothing.
           - S_OFF only: hiccup_base, cycles_per_step and clean_run_target
             never change at a commit outside S_OFF. Writing back their
             present value is allowed in any state; it commits nothing new.
           - All three bytes: hiccup_base and clean_run_target never change
             unless all three of their bytes were written.
           - Only what was written: a threshold whose temp was not dirty is
             untouched by a commit.
           - All or nothing: a commit the contract rejects moves no threshold
             at all, even ones that would have been legal on their own.
           - write_rejected changes only at a commit that wrote a threshold,
             and then equals the contract's rejection decision.
         That every accepted threshold DID take its clamped value is an M
         claim for the scoreboard.

         Limitation: p_no_key_no_change, p_off_only_registers,
         p_multibyte_whole_or_nothing, p_only_written_thresholds_change,
         p_rejected_commit_changes_nothing,
         p_write_rejected_only_at_threshold_commit,
         p_write_rejected_matches_decision are two-edge properties guarded only
         by $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers they read to their reset values with neither
         edge sampling rst_n low, so they fire on correct hardware there. They
         stay as written; group 19 in the RESET-PULSE GAPS section at the end
         of this file restates them so they hold across such a pulse.
*/

property p_no_key_no_change;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && !dut_unlock_armed)
        |=> $stable({trip_run, trip_ss, max_strikes, max_on_limit,
                     hiccup_base, cycles_per_step, clean_run_target});

endproperty

a_no_key_no_change: assert property (p_no_key_no_change)
  else begin

    sva_pkg::note_failure("a_no_key_no_change: a threshold changed at a commit without the write key");

  end

property p_off_only_registers;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && !chk_off_ok)
        |=> $stable({hiccup_base, cycles_per_step, clean_run_target});

endproperty

a_off_only_registers: assert property (p_off_only_registers)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_off_only_registers: an S_OFF-only threshold changed in state %0d", $past(sup_state)));

  end

property p_multibyte_whole_or_nothing;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK)
        |=> (($past(chk_hiccup_all) || $stable(hiccup_base))
          && ($past(chk_clean_all)  || $stable(clean_run_target)));

endproperty

a_multibyte_whole_or_nothing: assert property (p_multibyte_whole_or_nothing)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_multibyte_whole_or_nothing: a multi-byte threshold changed from a partial write (dirty=%0h)",
      $past(dut_temp_dirty)));

  end

property p_only_written_thresholds_change;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK)
        |=> (($past(dut_temp_dirty[0]) || $stable(trip_run))
          && ($past(dut_temp_dirty[1]) || $stable(trip_ss))
          && ($past(dut_temp_dirty[2]) || $stable(max_strikes))
          && ($past(dut_temp_dirty[3]) || $stable(max_on_limit))
          && ($past(dut_temp_dirty[7]) || $stable(cycles_per_step))
          && ($past(chk_hiccup_any)    || $stable(hiccup_base))
          && ($past(chk_clean_any)     || $stable(clean_run_target)));

endproperty

a_only_written_thresholds_change: assert property (p_only_written_thresholds_change)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_only_written_thresholds_change: an unwritten threshold changed at a commit (dirty=%0h)",
      $past(dut_temp_dirty)));

  end

property p_rejected_commit_changes_nothing;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && (|dut_temp_dirty) && chk_reject)
        |=> $stable({trip_run, trip_ss, max_strikes, max_on_limit,
                     hiccup_base, cycles_per_step, clean_run_target});

endproperty

a_rejected_commit_changes_nothing: assert property (p_rejected_commit_changes_nothing)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_rejected_commit_changes_nothing: a rejected commit changed a threshold (dirty=%0h key=%0b state=%0d)",
      $past(dut_temp_dirty), $past(dut_unlock_armed), $past(sup_state)));

  end

property p_write_rejected_only_at_threshold_commit;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !(integrity_OK && (|dut_temp_dirty)))
        |=> $stable(dut_write_rejected);

endproperty

a_write_rejected_only_at_threshold_commit: assert property (p_write_rejected_only_at_threshold_commit)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_rejected_only_at_threshold_commit: write_rejected went %0b -> %0b outside a threshold commit",
      $past(dut_write_rejected), dut_write_rejected));

  end

property p_write_rejected_matches_decision;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && (|dut_temp_dirty))
        |=> (dut_write_rejected == $past(chk_reject));

endproperty

a_write_rejected_matches_decision: assert property (p_write_rejected_matches_decision)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_rejected_matches_decision: write_rejected=%0b, contract says %0b (dirty=%0h key=%0b state=%0d)",
      dut_write_rejected, $past(chk_reject), $past(dut_temp_dirty), $past(dut_unlock_armed), $past(sup_state)));

  end

c_threshold_accepted:   cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && (|dut_temp_dirty) && !chk_reject);
c_rejected_no_key:      cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && (|dut_temp_dirty) && !dut_unlock_armed);
c_rejected_not_off:     cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && dut_unlock_armed && !chk_off_ok
                            && chk_off_change);
c_writeback_running:    cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && !chk_off_ok && chk_off_written && !chk_reject);
c_writeback_with_change: cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && !chk_off_ok && chk_off_written && !chk_reject
                            && (|dut_temp_dirty[3:0]));
c_rejected_partial:     cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && dut_unlock_armed && chk_off_ok
                            && ((chk_hiccup_any && !chk_hiccup_all) || (chk_clean_any && !chk_clean_all)));
c_mixed_set_rejected:   cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && chk_reject && dut_unlock_armed && (|dut_temp_dirty[3:0]));
c_control_only_commit:  cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && !(|dut_temp_dirty) && dut_en_pending);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 5 (contract D1-D4, B2):
         Keys and the enable path.
           - disable_armed rises only on DISABLE_KEY_ID written to 0x40, and
             unlock_armed only on WRITE_ACCESS_KEY_ID written to 0x4F.
           - Each key falls only at a transaction end, at arm-timer expiry, or
             on a write to its own address (or CONTROL, for disable_armed).
           - A saturated arm timer disarms both keys on the next clock.
           - spi_enable moves in exactly three ways after reset: a commit with
             a pending CONTROL write, the watchdog, the physical switch.
           - It falls only on a commit of a pending DISABLE, and a pending
             disable is recorded only from a CONTROL write made while
             disable_armed was set - so no host disable without the key.
           - The physical switch wins: en_switch_rise forces spi_enable high
             on the next clock.

         Limitation: p_disable_key_falls_known_ways,
         p_unlock_key_falls_known_ways, p_enable_moves_known_ways are two-edge
         properties guarded only by $past(rst_n). A reset pulse that falls
         wholly between the two edges returns the registers they read to their
         reset values with neither edge sampling rst_n low, so they fire on
         correct hardware there. They stay as written; group 20 in the
         RESET-PULSE GAPS section at the end of this file restates them so they
         hold across such a pulse.
*/

property p_disable_key_rises_only_on_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $rose(dut_disable_armed))
        |-> $past(wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID));

endproperty

a_disable_key_rises_only_on_key: assert property (p_disable_key_rises_only_on_key)
  else begin

    sva_pkg::note_failure("a_disable_key_rises_only_on_key: disable_armed set without the disable key");

  end

property p_unlock_key_rises_only_on_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $rose(dut_unlock_armed))
        |-> $past(wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID));

endproperty

a_unlock_key_rises_only_on_key: assert property (p_unlock_key_rises_only_on_key)
  else begin

    sva_pkg::note_failure("a_unlock_key_rises_only_on_key: unlock_armed set without the write key");

  end

property p_disable_key_falls_known_ways;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $fell(dut_disable_armed))
        |-> $past(integrity_OK || txn_abort || (&dut_arm_timer)
                  || (wr_en && ((addr == ADDR_CONTROL) || (addr == ADDR_DISABLE_KEY))));

endproperty

a_disable_key_falls_known_ways: assert property (p_disable_key_falls_known_ways)
  else begin

    sva_pkg::note_failure("a_disable_key_falls_known_ways: disable_armed cleared by something outside the contract");

  end

property p_unlock_key_falls_known_ways;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $fell(dut_unlock_armed))
        |-> $past(integrity_OK || txn_abort || (&dut_arm_timer)
                  || (wr_en && (addr == ADDR_WRITE_KEY)));

endproperty

a_unlock_key_falls_known_ways: assert property (p_unlock_key_falls_known_ways)
  else begin

    sva_pkg::note_failure("a_unlock_key_falls_known_ways: unlock_armed cleared by something outside the contract");

  end

property p_arm_timer_lapses_keys;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_disable_armed || dut_unlock_armed) && (&dut_arm_timer) && !wr_en)
        |=> (!dut_disable_armed && !dut_unlock_armed);

endproperty

a_arm_timer_lapses_keys: assert property (p_arm_timer_lapses_keys)
  else begin

    sva_pkg::note_failure("a_arm_timer_lapses_keys: a key stayed armed past the arm timeout");

  end

property p_enable_moves_known_ways;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !(integrity_OK && dut_en_pending) && !chk_wd_expired && !en_switch_rise)
        |=> $stable(spi_enable);

endproperty

a_enable_moves_known_ways: assert property (p_enable_moves_known_ways)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_enable_moves_known_ways: spi_enable went %0b -> %0b with no commit, watchdog or switch",
      $past(spi_enable), spi_enable));

  end

property p_enable_falls_only_on_keyed_disable;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $fell(spi_enable))
        |-> $past(integrity_OK && dut_en_pending && !dut_en_pending_val);

endproperty

a_enable_falls_only_on_keyed_disable: assert property (p_enable_falls_only_on_keyed_disable)
  else begin

    sva_pkg::note_failure("a_enable_falls_only_on_keyed_disable: spi_enable fell without a committed disable");

  end

property p_pending_disable_needs_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && dut_en_pending && !dut_en_pending_val
                  && !$past(dut_en_pending && !dut_en_pending_val))
        |-> $past(wr_en && (addr == ADDR_CONTROL) && !wdata[0] && dut_disable_armed);

endproperty

a_pending_disable_needs_key: assert property (p_pending_disable_needs_key)
  else begin

    sva_pkg::note_failure("a_pending_disable_needs_key: a disable was recorded without disable_armed");

  end

property p_switch_wins;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && en_switch_rise) |=> spi_enable;

endproperty

a_switch_wins: assert property (p_switch_wins)
  else begin

    sva_pkg::note_failure("a_switch_wins: spi_enable low on the clock after en_switch_rise");

  end

c_disable_armed:        cover property (@(posedge clk) disable iff (!rst_n) $rose(dut_disable_armed));
c_unlock_armed:         cover property (@(posedge clk) disable iff (!rst_n) $rose(dut_unlock_armed));
c_host_disable:         cover property (@(posedge clk) disable iff (!rst_n) $fell(spi_enable));
c_disable_without_key:  cover property (@(posedge clk) disable iff (!rst_n)
                            wr_en && (addr == ADDR_CONTROL) && !wdata[0] && !dut_disable_armed);
c_wrong_key_value:      cover property (@(posedge clk) disable iff (!rst_n)
                            wr_en && (((addr == ADDR_DISABLE_KEY) && (wdata != DISABLE_KEY_ID))
                                   || ((addr == ADDR_WRITE_KEY)   && (wdata != WRITE_ACCESS_KEY_ID))));
c_arm_lapse:            cover property (@(posedge clk) disable iff (!rst_n)
                            (dut_disable_armed || dut_unlock_armed) && (&dut_arm_timer));
c_switch_while_vetoed:  cover property (@(posedge clk) disable iff (!rst_n)
                            en_switch_rise && !spi_enable);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 6 (contract E2-E4):
         The bus-silence watchdog.
           - Once the veto has been held for WD_TIMEOUT_MS with no valid write,
             the next clock has spi_enable high and wd_restored set (unless a
             commit lands on that same clock).
           - wd_restored rises only from the watchdog, and falls only on a
             committed host disable.
           - While the veto is held, the watchdog mark moves only on
             integrity_OK: reads do not prove the host is alive, writes do.
         Considered and subsumed: contract E1 (wd_expired only while the veto
         is held) is the definition of chk_wd_expired.

         Limitation: p_watchdog_restores,
         p_wd_restored_falls_only_on_host_disable,
         p_veto_mark_moves_only_on_write are two-edge properties guarded only
         by $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers they read to their reset values with neither
         edge sampling rst_n low, so they fire on correct hardware there. They
         stay as written; group 21 in the RESET-PULSE GAPS section at the end
         of this file restates them so they hold across such a pulse.
*/

property p_watchdog_restores;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK)
        |=> (spi_enable && dut_wd_restored);

endproperty

a_watchdog_restores: assert property (p_watchdog_restores)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores: veto expired but en=%0b restored=%0b", spi_enable, dut_wd_restored));

  end

property p_wd_restored_rises_only_on_expiry;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $rose(dut_wd_restored)) |-> $past(chk_wd_expired);

endproperty

a_wd_restored_rises_only_on_expiry: assert property (p_wd_restored_rises_only_on_expiry)
  else begin

    sva_pkg::note_failure("a_wd_restored_rises_only_on_expiry: wd_restored set without the watchdog expiring");

  end

property p_wd_restored_falls_only_on_host_disable;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $fell(dut_wd_restored))
        |-> $past(integrity_OK && dut_en_pending && !dut_en_pending_val);

endproperty

a_wd_restored_falls_only_on_host_disable: assert property (p_wd_restored_falls_only_on_host_disable)
  else begin

    sva_pkg::note_failure("a_wd_restored_falls_only_on_host_disable: wd_restored cleared without a host disable");

  end

property p_veto_mark_moves_only_on_write;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !spi_enable && !integrity_OK) |=> $stable(dut_wd_mark);

endproperty

a_veto_mark_moves_only_on_write: assert property (p_veto_mark_moves_only_on_write)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_veto_mark_moves_only_on_write: wd_mark moved %0d -> %0d while the veto was held, with no write",
      $past(dut_wd_mark), dut_wd_mark));

  end

c_wd_expired:          cover property (@(posedge clk) disable iff (!rst_n) chk_wd_expired);
c_wd_restored_cleared: cover property (@(posedge clk) disable iff (!rst_n) $fell(dut_wd_restored));
c_heartbeat_in_veto:   cover property (@(posedge clk) disable iff (!rst_n) integrity_OK && !spi_enable);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (contract F1, F2, F4, F6):
         The read port.
           - Unmapped addresses read 0x00.
           - PMIC_ID, VERSION and CAPABILITY read their fixed values.
           - The timestamp snapshot moves only on rd_first, and then takes the
             live counter.
           - fault_reg_read_done pulses exactly on the read of 0x20, the top
             of the fault record, and never otherwise.
         Every other mapped address, the STATUS packing and the coherence of
         a timestamp burst are M claims for the scoreboard.

         Limitation: p_snapshot_moves_only_on_rd_first,
         p_snapshot_takes_live_time are two-edge properties guarded only by
         $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers they read to their reset values with neither
         edge sampling rst_n low, so they fire on correct hardware there. They
         stay as written; group 22 in the RESET-PULSE GAPS section at the end
         of this file restates them so they hold across such a pulse.
*/

property p_unmapped_reads_zero;

  @(posedge clk) disable iff (!rst_n)
    !chk_addr_mapped |-> (rdata == 8'h00);

endproperty

a_unmapped_reads_zero: assert property (p_unmapped_reads_zero)
  else begin

    sva_pkg::note_failure($sformatf("a_unmapped_reads_zero: addr %0h read %0h", addr, rdata));

  end

property p_identity_bytes;

  @(posedge clk) disable iff (!rst_n)
    ((addr != ADDR_PMIC_ID)    || (rdata == PMIC_ID))
 && ((addr != ADDR_VERSION)    || (rdata == VERSION_ID))
 && ((addr != ADDR_CAPABILITY) || (rdata == CAPABILITY_VAL));

endproperty

a_identity_bytes: assert property (p_identity_bytes)
  else begin

    sva_pkg::note_failure($sformatf("a_identity_bytes: addr %0h read %0h", addr, rdata));

  end

property p_snapshot_moves_only_on_rd_first;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !rd_first) |=> $stable(dut_timestamp_snap);

endproperty

a_snapshot_moves_only_on_rd_first: assert property (p_snapshot_moves_only_on_rd_first)
  else begin

    sva_pkg::note_failure("a_snapshot_moves_only_on_rd_first: timestamp_snap changed without rd_first");

  end

property p_snapshot_takes_live_time;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && rd_first) |=> (dut_timestamp_snap == $past(timestamp_ms));

endproperty

a_snapshot_takes_live_time: assert property (p_snapshot_takes_live_time)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_snapshot_takes_live_time: snapshot %0d, counter was %0d", dut_timestamp_snap, $past(timestamp_ms)));

  end

property p_fault_clear_exact;

  @(posedge clk) disable iff (!rst_n)
    (fault_reg_read_done == (rd_byte_done && (addr == ADDR_FTIME_2)));

endproperty

a_fault_clear_exact: assert property (p_fault_clear_exact)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_fault_clear_exact: fault_reg_read_done=%0b with rd_byte_done=%0b addr=%0h",
      fault_reg_read_done, rd_byte_done, addr));

  end

c_unmapped_read:   cover property (@(posedge clk) disable iff (!rst_n) rd_byte_done && !chk_addr_mapped);
c_snapshot:        cover property (@(posedge clk) disable iff (!rst_n) rd_first);
c_fault_cleared:   cover property (@(posedge clk) disable iff (!rst_n) fault_reg_read_done);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 8 (contract G1):
         The bus-error counter.
           - It moves only on txn_abort.
           - Each txn_abort adds exactly one.
           - It holds at 0xFFFF rather than wrapping.

         Limitation: p_bus_err_moves_only_on_abort, p_bus_err_counts_one,
         p_bus_err_saturates are two-edge properties guarded only by
         $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers they read to their reset values with neither
         edge sampling rst_n low, so they fire on correct hardware there. They
         stay as written; group 23 in the RESET-PULSE GAPS section at the end
         of this file restates them so they hold across such a pulse.
*/

property p_bus_err_moves_only_on_abort;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !txn_abort) |=> $stable(dut_bus_err_count);

endproperty

a_bus_err_moves_only_on_abort: assert property (p_bus_err_moves_only_on_abort)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_bus_err_moves_only_on_abort: count went %0d -> %0d with no txn_abort",
      $past(dut_bus_err_count), dut_bus_err_count));

  end

property p_bus_err_counts_one;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && txn_abort && (dut_bus_err_count != 16'hFFFF))
        |=> (dut_bus_err_count == ($past(dut_bus_err_count) + 16'd1));

endproperty

a_bus_err_counts_one: assert property (p_bus_err_counts_one)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_bus_err_counts_one: count went %0d -> %0d on one txn_abort",
      $past(dut_bus_err_count), dut_bus_err_count));

  end

property p_bus_err_saturates;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && txn_abort && (dut_bus_err_count == 16'hFFFF))
        |=> (dut_bus_err_count == 16'hFFFF);

endproperty

a_bus_err_saturates: assert property (p_bus_err_saturates)
  else begin

    sva_pkg::note_failure($sformatf("a_bus_err_saturates: count wrapped to %0d", dut_bus_err_count));

  end

c_bus_err_counted:   cover property (@(posedge clk) disable iff (!rst_n) txn_abort);
c_bus_err_saturated: cover property (@(posedge clk) disable iff (!rst_n)
                         txn_abort && (dut_bus_err_count == 16'hFFFF));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions

// ADDR_*: more of reg_file's register map, copied from its header
localparam logic [6:0] ADDR_STATUS    = 7'h10;
localparam logic [6:0] ADDR_TIME_0    = 7'h18;
localparam logic [6:0] ADDR_TIME_1    = 7'h19;
localparam logic [6:0] ADDR_BUS_ERR_L = 7'h1B;
localparam logic [6:0] ADDR_BUS_ERR_H = 7'h1C;

// chk_in_first_byte: a read data byte has begun (rd_first seen) and its
//                    rd_byte_done has not come yet
logic chk_in_first_byte;

always_ff @(posedge clk) begin

  /*
  Purpose:
  ---
  Track whether the read byte now being clocked out is the first of its
  transaction: set by rd_first, cleared by the byte's own rd_byte_done.
  */

  if (!rst_n) begin

    chk_in_first_byte <= 1'b0;

  end else if (rd_byte_done) begin

    chk_in_first_byte <= 1'b0;

  end else if (rd_first) begin

    chk_in_first_byte <= 1'b1;

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 1a (gap group 1, STATUS):
         The flag bits of STATUS, read bit by bit at every clock the host
         address is 0x10. The read mux is a function of addr alone, so the
         address also passes 0x10 during a long write (the 7-bit address wraps
         past 0x7F); there a write key or a pending CONTROL change can be
         present, which no read transaction ever shows.
           - bit 7 is write_rejected
           - bit 6 is disable_armed and only that: the threshold unlock key
             must not show there
           - bit 5 is the live spi_enable, never a pending CONTROL write
         The remaining bits (the status inputs, sup_state) are the scoreboard's.
*/

property p_status_flag_bits;

  @(posedge clk) disable iff (!rst_n)
    (addr == ADDR_STATUS)
        |-> ((rdata[7] == dut_write_rejected)
          && (rdata[6] == dut_disable_armed)
          && (rdata[5] == spi_enable));

endproperty

a_status_flag_bits: assert property (p_status_flag_bits)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_status_flag_bits: STATUS read %0h with rejected=%0b disable_armed=%0b unlock_armed=%0b spi_enable=%0b en_pending=%0b/%0b",
      rdata, dut_write_rejected, dut_disable_armed, dut_unlock_armed, spi_enable,
      dut_en_pending, dut_en_pending_val));

  end

c_status_addr:             cover property (@(posedge clk) disable iff (!rst_n) (addr == ADDR_STATUS));
c_status_unlock_only:      cover property (@(posedge clk) disable iff (!rst_n)
                               (addr == ADDR_STATUS) && dut_unlock_armed && !dut_disable_armed);
c_status_disable_pending:  cover property (@(posedge clk) disable iff (!rst_n)
                               (addr == ADDR_STATUS) && dut_en_pending && !dut_en_pending_val && spi_enable);
c_status_enable_pending:   cover property (@(posedge clk) disable iff (!rst_n)
                               (addr == ADDR_STATUS) && dut_en_pending && dut_en_pending_val && !spi_enable);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1b (gap group 1, TIME):
         The first byte of a timestamp read is the LIVE counter, not the
         snapshot: the snapshot is only taken on the clock after rd_first, so
         on rd_first itself TIME_0 reads timestamp_ms[7:0] and TIME_1 reads
         timestamp_ms[15:8]. The covers need the live byte and the old
         snapshot to differ, or a read of the snapshot could not be told from
         the right one.
*/

property p_time0_first_byte_live;

  @(posedge clk) disable iff (!rst_n)
    (rd_first && (addr == ADDR_TIME_0)) |-> (rdata == timestamp_ms[7:0]);

endproperty

a_time0_first_byte_live: assert property (p_time0_first_byte_live)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_time0_first_byte_live: first TIME_0 byte %0h, live counter byte %0h, snapshot byte %0h",
      rdata, timestamp_ms[7:0], dut_timestamp_snap[7:0]));

  end

property p_time1_first_byte_live;

  @(posedge clk) disable iff (!rst_n)
    (rd_first && (addr == ADDR_TIME_1)) |-> (rdata == timestamp_ms[15:8]);

endproperty

a_time1_first_byte_live: assert property (p_time1_first_byte_live)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_time1_first_byte_live: first TIME_1 byte %0h, live counter byte %0h, snapshot byte %0h",
      rdata, timestamp_ms[15:8], dut_timestamp_snap[15:8]));

  end

c_time0_first_stale:  cover property (@(posedge clk) disable iff (!rst_n)
                          rd_first && (addr == ADDR_TIME_0)
                          && (timestamp_ms[7:0] != dut_timestamp_snap[7:0])
                          && (timestamp_ms[7:0] != timestamp_ms[15:8])
                          && (timestamp_ms[7:0] != {timestamp_ms[8], timestamp_ms[7:1]}));
c_time1_first_stale:  cover property (@(posedge clk) disable iff (!rst_n)
                          rd_first && (addr == ADDR_TIME_1)
                          && (timestamp_ms[15:8] != dut_timestamp_snap[15:8]));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1c (gap group 1, bus errors):
         The bus-error counter reads back whole: 0x1B is the low byte and 0x1C
         the high byte, at every clock the address names them. The cover needs
         a high byte above zero, i.e. a count above 255.
*/

property p_bus_err_bytes_read_back;

  @(posedge clk) disable iff (!rst_n)
    ((addr != ADDR_BUS_ERR_L) || (rdata == dut_bus_err_count[7:0]))
 && ((addr != ADDR_BUS_ERR_H) || (rdata == dut_bus_err_count[15:8]));

endproperty

a_bus_err_bytes_read_back: assert property (p_bus_err_bytes_read_back)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_bus_err_bytes_read_back: addr %0h read %0h, counter %0h", addr, rdata, dut_bus_err_count));

  end

c_bus_err_high_read: cover property (@(posedge clk) disable iff (!rst_n)
                         (addr == ADDR_BUS_ERR_H) && (dut_bus_err_count[15:8] != 8'h00));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1d (gap group 1, fault record):
         When 0x20 is the FIRST byte of its read transaction (a read of 0x20
         alone, or the start of a longer burst) its byte-done still pulses
         fault_reg_read_done. a_fault_clear_exact already states the equality
         on every clock; this group names the first-byte case, with a cover
         that is only hit when it is driven.
*/

property p_fault_clear_on_first_byte;

  @(posedge clk) disable iff (!rst_n)
    (rd_byte_done && (addr == ADDR_FTIME_2) && (chk_in_first_byte || rd_first))
        |-> fault_reg_read_done;

endproperty

a_fault_clear_on_first_byte: assert property (p_fault_clear_on_first_byte)
  else begin

    sva_pkg::note_failure("a_fault_clear_on_first_byte: 0x20 read as the first byte did not pulse fault_reg_read_done");

  end

c_fault_clear_first_byte: cover property (@(posedge clk) disable iff (!rst_n)
                              rd_byte_done && (addr == ADDR_FTIME_2) && (chk_in_first_byte || rd_first));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (second pass: TIME_2 first byte, CONTROL bits)

// ADDR_*: the third timestamp byte, one above TIME_1
localparam logic [6:0] ADDR_TIME_2 = 7'h1A;

/*
Purpose: PAC(Property, Assertion, Cover) Group 1e (gap group 1, TIME_2 first byte):
         The first byte of a read that starts at TIME_2 is the LIVE top byte of
         the counter, timestamp_ms[23:16], as group 1b states for TIME_0 and
         TIME_1. The cover needs the live top byte to differ from the old
         snapshot's and from the live middle byte, or a bypass that is missing,
         reads the snapshot, or reads the middle byte could not be told apart.
*/

property p_time2_first_byte_live;

  @(posedge clk) disable iff (!rst_n)
    (rd_first && (addr == ADDR_TIME_2)) |-> (rdata == timestamp_ms[23:16]);

endproperty

a_time2_first_byte_live: assert property (p_time2_first_byte_live)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_time2_first_byte_live: first TIME_2 byte %0h, live counter byte %0h, snapshot byte %0h",
      rdata, timestamp_ms[23:16], dut_timestamp_snap[23:16]));

  end

c_time2_first_stale:  cover property (@(posedge clk) disable iff (!rst_n)
                          rd_first && (addr == ADDR_TIME_2)
                          && (timestamp_ms[23:16] != dut_timestamp_snap[23:16])
                          && (timestamp_ms[23:16] != timestamp_ms[15:8]));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1f (gap group 1, CONTROL):
         The CONTROL readback, bit by bit at every clock the address is 0x41:
         bit 3 is wd_restored, bit 2 the pending CONTROL write en_pending,
         bit 1 disable_armed, bit 0 the live spi_enable. The address passes 0x41
         with a key armed or a change pending only in a write (right after the
         disable key is taken, or after a wrap of the 7-bit address), never in
         a read. The covers need each of bits 2 and 1 high without the other,
         or a swap of the two could not be told from the right order.
*/

property p_control_flag_bits;

  @(posedge clk) disable iff (!rst_n)
    (addr == ADDR_CONTROL)
        |-> (rdata[3:0] == {dut_wd_restored, dut_en_pending, dut_disable_armed, spi_enable});

endproperty

a_control_flag_bits: assert property (p_control_flag_bits)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_flag_bits: CONTROL read %0h with wd_restored=%0b disable_armed=%0b en_pending=%0b spi_enable=%0b",
      rdata, dut_wd_restored, dut_disable_armed, dut_en_pending, spi_enable));

  end

c_control_disable_only: cover property (@(posedge clk) disable iff (!rst_n)
                            (addr == ADDR_CONTROL) && dut_disable_armed && !dut_en_pending);
c_control_pending_only: cover property (@(posedge clk) disable iff (!rst_n)
                            (addr == ADDR_CONTROL) && dut_en_pending && !dut_disable_armed);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (third pass: key readbacks, CONTROL with the other flag set)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1g (gap group 1, key registers):
         The two key registers read back {7'b0, armed} at every clock the
         address names them: 0x40 shows disable_armed alone, 0x4F shows
         unlock_armed alone. Neither key survives into a read transaction, so
         the flags are non-zero only while a long write passes the address;
         the covers need the write key armed at both addresses, so a swap of
         the two flags, a missing 0x4F case or a mix of the two keys shows.
         (disable_armed cannot be armed while the address is 0x4F or 0x40: the
         write to CONTROL, which lies between, always releases it.)
*/

property p_key_readbacks;

  @(posedge clk) disable iff (!rst_n)
    ((addr != ADDR_DISABLE_KEY) || (rdata == {7'b0, dut_disable_armed}))
 && ((addr != ADDR_WRITE_KEY)   || (rdata == {7'b0, dut_unlock_armed}));

endproperty

a_key_readbacks: assert property (p_key_readbacks)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_key_readbacks: addr %0h read %0h with disable_armed=%0b unlock_armed=%0b",
      addr, rdata, dut_disable_armed, dut_unlock_armed));

  end

c_key_disable_addr_unlock_armed: cover property (@(posedge clk) disable iff (!rst_n)
                                   (addr == ADDR_DISABLE_KEY) && dut_unlock_armed && !dut_disable_armed);
c_key_write_addr_unlock_armed:   cover property (@(posedge clk) disable iff (!rst_n)
                                   (addr == ADDR_WRITE_KEY) && dut_unlock_armed);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1h (gap group 1, CONTROL, other flags):
         a_control_flag_bits already compares all four bits; this group names
         the situations where the wrong source for a bit differs from the
         right one, and has the covers that are only hit when they are driven:
           - the write key armed and the disable key not (bit 1 must not
             follow unlock_armed)
           - a SCRATCH write pending and no CONTROL change (bit 2 must not
             follow scratch_pending)
           - a disable pending while spi_enable is still high (bit 0 must be
             the live level, not the pending value)
           - an enable pending while spi_enable is still low (the same, the
             other way round)
*/

property p_control_bits_by_source;

  @(posedge clk) disable iff (!rst_n)
    (addr == ADDR_CONTROL)
        |-> ((rdata[1] == dut_disable_armed)
          && (rdata[2] == dut_en_pending)
          && (rdata[0] == spi_enable));

endproperty

a_control_bits_by_source: assert property (p_control_bits_by_source)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_bits_by_source: CONTROL read %0h with disable_armed=%0b unlock_armed=%0b en_pending=%0b/%0b scratch_pending=%0b spi_enable=%0b",
      rdata, dut_disable_armed, dut_unlock_armed, dut_en_pending, dut_en_pending_val,
      dut_scratch_pending, spi_enable));

  end

c_control_unlock_only:         cover property (@(posedge clk) disable iff (!rst_n)
                                 (addr == ADDR_CONTROL) && dut_unlock_armed && !dut_disable_armed);
c_control_scratch_only:        cover property (@(posedge clk) disable iff (!rst_n)
                                 (addr == ADDR_CONTROL) && dut_scratch_pending && !dut_en_pending);
c_control_disable_pending_hi:  cover property (@(posedge clk) disable iff (!rst_n)
                                 (addr == ADDR_CONTROL) && dut_en_pending && !dut_en_pending_val && spi_enable);
c_control_enable_pending_lo:   cover property (@(posedge clk) disable iff (!rst_n)
                                 (addr == ADDR_CONTROL) && dut_en_pending && dut_en_pending_val && !spi_enable);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 2 of the reg_file gap decisions

/*
Purpose: PAC(Property, Assertion, Cover) Group 2a (gap group 2, reset):
         The timestamp snapshot is zero while rst_n is low. a_reset_values
         lists every other register but not this one, so a snapshot that is
         not cleared by reset, or is set to all ones, was never seen. The
         covers need a reset that arrives with a non-zero snapshot, and a
         reset that arrives in the middle of a transaction (dirty bits, a key
         armed, a CONTROL or SCRATCH change pending), which only the stimulus
         of the closure tests produces. a_reset_values then sees every one of
         those registers on the clock after rst_n falls.

         Limitation: as group 1's, only a reset an edge samples is checked;
         group 61 in the RESET-PULSE GAPS section at the end of this file
         checks the snapshot on the first edge after any reset, sampled or not.
*/

property p_snapshot_reset;

  @(posedge clk)
    (!rst_n) |-> (dut_timestamp_snap == '0);

endproperty

a_snapshot_reset: assert property (p_snapshot_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_snapshot_reset: timestamp_snap = %0h while rst_n is low, expected 0", dut_timestamp_snap));

  end

c_reset_with_stale_snapshot: cover property (@(posedge clk)
                               $past(rst_n) && !rst_n && ($past(dut_timestamp_snap) != '0));
c_reset_mid_transaction:     cover property (@(posedge clk)
                               $past(rst_n) && !rst_n
                               && (($past(dut_temp_dirty) != '0) || $past(dut_unlock_armed)
                                   || $past(dut_en_pending) || $past(dut_scratch_pending)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 2 of the reg_file gap decisions (watchdog: expiry on a write clock, expiry with an enable pending, proof of life)

/*
Purpose: PAC(Property, Assertion, Cover) Group 2b (gap group 2, expiry on the
         clock of a valid write):
         a_watchdog_restores leaves out the clock on which integrity_OK is
         high. The silence rule has no exception for it: a write that
         completes on the very clock the veto runs out was not proof of life in
         time, because the expiry is decided on the mark the veto had before
         that write. With no CONTROL change pending (a pending one commits on
         the same clock and may move spi_enable itself), the next clock has
         spi_enable high and wd_restored set. The cover needs exactly that
         clock, driven by moving timestamp_ms on the clock integrity_OK is up.

         Limitation: p_watchdog_restores_on_write_clock is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 24 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_watchdog_restores_on_write_clock;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && integrity_OK && !dut_en_pending)
        |=> (spi_enable && dut_wd_restored);

endproperty

a_watchdog_restores_on_write_clock: assert property (p_watchdog_restores_on_write_clock)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_on_write_clock: veto expired on the clock of a valid write but en=%0b restored=%0b",
      spi_enable, dut_wd_restored));

  end

c_wd_expired_on_write_clock: cover property (@(posedge clk) disable iff (!rst_n)
                               chk_wd_expired && integrity_OK && !dut_en_pending);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2c (gap group 2, expiry with a
         CONTROL change pending):
         a_watchdog_restores already holds on every clock where the veto has
         expired and no commit lands, whatever is pending; no new property is
         needed. This group is the cover that shows the case was driven: a
         host enable recorded (en_pending, enable value) and not yet
         committed, while the veto runs out. A watchdog that waits for the
         pending enable to commit fails a_watchdog_restores on that clock.
         No assertion, so this group has no PAC cover of its own to pair.
*/

c_wd_expired_enable_pending: cover property (@(posedge clk) disable iff (!rst_n)
                               chk_wd_expired && !integrity_OK && dut_en_pending && dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2d (gap group 2, proof of life):
         While the veto is held every valid write re-marks the watchdog: on
         the clock after integrity_OK the mark is the timestamp the write
         completed at. Nothing else about the write matters - not a threshold
         rejection still flagged in write_rejected from an earlier write, and
         not a rejection of the threshold bytes of this very transaction. An
         expiring write is left out (its clock is group 2b's). The old rule
         only said the mark must not move without a write; this one says it
         must move with one. The covers need the mark to be stale (different
         from the live counter), or a mark that was not moved could not be
         told from one that was.

         Limitation: p_veto_write_remarks is a two-edge property guarded only
         by $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers it reads to their reset values with neither edge
         sampling rst_n low, so it fires on correct hardware there. It stays as
         written; group 25 in the RESET-PULSE GAPS section at the end of this
         file restates it so it holds across such a pulse.
*/

property p_veto_write_remarks;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !spi_enable && integrity_OK && !chk_wd_expired)
        |=> (dut_wd_mark == $past(timestamp_ms));

endproperty

a_veto_write_remarks: assert property (p_veto_write_remarks)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_veto_write_remarks: valid write under the veto, wd_mark=%0d, counter was %0d",
      dut_wd_mark, $past(timestamp_ms)));

  end

c_veto_write_stale_mark:     cover property (@(posedge clk) disable iff (!rst_n)
                               !spi_enable && integrity_OK && !chk_wd_expired
                               && (dut_wd_mark != timestamp_ms));
c_veto_write_after_rejected: cover property (@(posedge clk) disable iff (!rst_n)
                               !spi_enable && integrity_OK && !chk_wd_expired
                               && (dut_wd_mark != timestamp_ms) && dut_write_rejected && !(|dut_temp_dirty));
c_veto_write_rejecting:      cover property (@(posedge clk) disable iff (!rst_n)
                               !spi_enable && integrity_OK && !chk_wd_expired
                               && (dut_wd_mark != timestamp_ms) && (|dut_temp_dirty) && chk_reject);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2e (gap group 2, aborts are not
         proof of life):
         a_veto_mark_moves_only_on_write already holds the mark still on every
         clock without integrity_OK; no new property is needed. This group is
         the cover that shows an abort was driven while the mark was stale, so
         that a mark taken from the aborted write would show as a move. No
         assertion, so no PAC cover to pair.
*/

c_veto_abort_stale_mark: cover property (@(posedge clk) disable iff (!rst_n)
                           !spi_enable && txn_abort && (dut_wd_mark != timestamp_ms));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 2 of the reg_file gap decisions (watchdog: expiry with a key armed, on the clock of an abort, on the clock of an enable commit, with a disable pending)

/*
Purpose: PAC(Property, Assertion, Cover) Group 2f (gap group 2, expiry with a
         key armed):
         The silence rule has no exception for an armed key: once the veto has
         run out, the next clock has spi_enable high and wd_restored set
         whether the host disable key, the threshold write key or neither is
         armed. a_watchdog_restores holds this on every clock; this group
         names the two cases and has the covers that are only hit when they
         are driven (a key taken in a frame that is still waiting for its
         CRC while the counter moves past the timeout). A watchdog that waits
         for a key to disarm leaves spi_enable low and fails here.

         Limitation: p_watchdog_restores_key_armed is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 26 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_watchdog_restores_key_armed;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK && (dut_disable_armed || dut_unlock_armed))
        |=> (spi_enable && dut_wd_restored);

endproperty

a_watchdog_restores_key_armed: assert property (p_watchdog_restores_key_armed)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_key_armed: veto expired with a key armed (%0b/%0b) but en=%0b restored=%0b",
      dut_disable_armed, dut_unlock_armed, spi_enable, dut_wd_restored));

  end

c_wd_expired_disable_key_armed: cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_wd_expired && !integrity_OK && dut_disable_armed);
c_wd_expired_write_key_armed:   cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_wd_expired && !integrity_OK && dut_unlock_armed);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2g (gap group 2, expiry on the
         clock a bad-CRC write aborts):
         An abort is not proof of life and not a reason to wait: when the veto
         runs out on the clock txn_abort is up, the next clock still has
         spi_enable high and wd_restored set. The cover needs exactly that
         clock, driven by moving timestamp_ms on the clock the abort is up.

         Limitation: p_watchdog_restores_on_abort_clock is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 27 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_watchdog_restores_on_abort_clock;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && txn_abort)
        |=> (spi_enable && dut_wd_restored);

endproperty

a_watchdog_restores_on_abort_clock: assert property (p_watchdog_restores_on_abort_clock)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_on_abort_clock: veto expired on the clock of an abort but en=%0b restored=%0b",
      spi_enable, dut_wd_restored));

  end

c_wd_expired_on_abort_clock: cover property (@(posedge clk) disable iff (!rst_n)
                               chk_wd_expired && txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2h (gap group 2, expiry on the
         clock a CONTROL enable commits):
         The watchdog's release wins over the commit of a pending enable on
         the same clock: the veto ran out against the mark it had before the
         write, so wd_restored is set, and spi_enable is high either way. A
         commit that takes priority over the release leaves wd_restored low,
         and with spi_enable already high nothing releases it afterwards.
         (A pending disable on that clock is not stated here: the contract
         leaves open which of the two wins.) The cover needs exactly that
         clock.

         Limitation: p_watchdog_restores_on_enable_commit is a two-edge
         property guarded only by $past(rst_n). A reset pulse that falls wholly
         between the two edges returns the registers it reads to their reset
         values with neither edge sampling rst_n low, so it fires on correct
         hardware there. It stays as written; group 28 in the RESET-PULSE GAPS
         section at the end of this file restates it so it holds across such a
         pulse.
*/

property p_watchdog_restores_on_enable_commit;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && integrity_OK && dut_en_pending && dut_en_pending_val)
        |=> (spi_enable && dut_wd_restored);

endproperty

a_watchdog_restores_on_enable_commit: assert property (p_watchdog_restores_on_enable_commit)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_on_enable_commit: veto expired on the clock an enable committed but en=%0b restored=%0b",
      spi_enable, dut_wd_restored));

  end

c_wd_expired_on_enable_commit: cover property (@(posedge clk) disable iff (!rst_n)
                                 chk_wd_expired && integrity_OK && dut_en_pending && dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2i (gap group 2, expiry with a
         disable pending):
         a_watchdog_restores already holds on every clock where the veto has
         expired and no commit lands, whatever is pending; no new property is
         needed. This group is the cover that shows the case was driven: a
         host disable recorded (en_pending, disable value) and not yet
         committed while the veto runs out. A watchdog that waits for a
         pending CONTROL change, of either value, fails a_watchdog_restores
         on that clock. No assertion, so no PAC cover to pair.
*/

c_wd_expired_disable_pending: cover property (@(posedge clk) disable iff (!rst_n)
                                chk_wd_expired && !integrity_OK && dut_en_pending && !dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 2 of the reg_file gap decisions (watchdog release leaves the transaction's pending state and the arm timer alone)

/*
Purpose: PAC(Property, Assertion, Cover) Group 2j (gap group 2, the release
         touches nothing else):
         The watchdog's release takes the veto off (spi_enable, wd_restored)
         and nothing more. On a clock where it fires and the host does nothing
         else - no write strobe, no valid-write or abort pulse, no arm-timer
         saturation - the transaction in progress is untouched on the next
         clock: a pending CONTROL change (and its value), a pending SCRATCH
         write, the host disable key and the threshold write key all keep the
         level they had. A release that also discards one of them loses the
         write the host is in the middle of; for a pending enable that loss
         cannot be seen at the end of the frame (spi_enable is already high),
         so only this check sees it. One cover per kind of state, each needing
         that state present on the expiry clock.

         Limitation: p_wd_release_keeps_pending_state is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 29 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_wd_release_keeps_pending_state;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                  && !(&dut_arm_timer))
        |=> ((dut_en_pending    == $past(dut_en_pending))
          && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val)))
          && (dut_scratch_pending == $past(dut_scratch_pending))
          && (dut_disable_armed   == $past(dut_disable_armed))
          && (dut_unlock_armed    == $past(dut_unlock_armed)));

endproperty

a_wd_release_keeps_pending_state: assert property (p_wd_release_keeps_pending_state)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_wd_release_keeps_pending_state: watchdog release changed pending state (en_pending %0b->%0b, scratch_pending %0b->%0b, armed %0b/%0b -> %0b/%0b)",
      $past(dut_en_pending), dut_en_pending, $past(dut_scratch_pending), dut_scratch_pending,
      $past(dut_disable_armed), $past(dut_unlock_armed), dut_disable_armed, dut_unlock_armed));

  end

c_wd_release_en_pending:      cover property (@(posedge clk) disable iff (!rst_n)
                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                                && !(&dut_arm_timer) && dut_en_pending);
c_wd_release_scratch_pending: cover property (@(posedge clk) disable iff (!rst_n)
                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                                && !(&dut_arm_timer) && dut_scratch_pending);
c_wd_release_disable_armed:   cover property (@(posedge clk) disable iff (!rst_n)
                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                                && !(&dut_arm_timer) && dut_disable_armed);
c_wd_release_unlock_armed:    cover property (@(posedge clk) disable iff (!rst_n)
                                chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                                && !(&dut_arm_timer) && dut_unlock_armed);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2k (gap group 2, the release
         does not restart the arm timer):
         While a key is armed the shared arm timer has been counting since the
         key was taken; the watchdog's release is no reason to start it over.
         On a clock where the release fires with a key armed, the timer
         running (non-zero), no write strobe, no end pulse and no saturation,
         the timer is still non-zero on the next clock (it counts on or holds;
         only a restart takes it back to zero). A restart would let a key
         outlive its timeout, which nothing else sees within the testbench's
         runtime.

         Limitation: p_wd_release_keeps_arm_timer is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 30 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_wd_release_keeps_arm_timer;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                  && (dut_disable_armed || dut_unlock_armed)
                  && (dut_arm_timer != '0) && !(&dut_arm_timer))
        |=> (dut_arm_timer != '0);

endproperty

a_wd_release_keeps_arm_timer: assert property (p_wd_release_keeps_arm_timer)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_wd_release_keeps_arm_timer: arm timer went from %0d to %0d at the watchdog release",
      $past(dut_arm_timer), dut_arm_timer));

  end

c_wd_release_timer_running: cover property (@(posedge clk) disable iff (!rst_n)
                              chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                              && (dut_disable_armed || dut_unlock_armed)
                              && (dut_arm_timer != '0) && !(&dut_arm_timer));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 2 of the reg_file gap decisions (watchdog expiry on the clock a host disable commits)

/*
Purpose: PAC(Property, Assertion, Cover) Group 2l (gap group 2, expiry on the
         clock a host disable commits):
         wd_restored falls on every committed host disable (a_wd_restored_falls_only_on_host_disable
         states the other direction). When the veto runs out on the very clock
         a keyed disable commits, the host's disable is the later event and
         has the last word on the flag: the next clock has wd_restored low,
         not left set by the release. The flag is the only thing stated here,
         because the contract leaves open which of the two moves spi_enable.
         The cover needs exactly that clock, driven by moving timestamp_ms on
         the clock integrity_OK is up with a disable pending.
*/

property p_wd_restored_cleared_by_disable_on_expiry_clock;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && integrity_OK && dut_en_pending && !dut_en_pending_val)
        |=> !dut_wd_restored;

endproperty

a_wd_restored_cleared_by_disable_on_expiry_clock: assert property (p_wd_restored_cleared_by_disable_on_expiry_clock)
  else begin

    sva_pkg::note_failure("a_wd_restored_cleared_by_disable_on_expiry_clock: wd_restored still set after a host disable committed on the clock the veto expired");

  end

c_wd_expired_on_disable_commit: cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_wd_expired && integrity_OK && dut_en_pending && !dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1, 2 of the reg_file gap decisions

// CHK_CLEAN_MIN / CHK_CLEAN_MAX: the clamp range of clean_run_target - the
//                                 safe minimum and the largest value the
//                                 counter width carries - at the staged
//                                 value's 24-bit width
localparam logic [23:0] CHK_CLEAN_MIN = 24'(CLEAN_RUN_MIN_CYCLES);
localparam logic [23:0] CHK_CLEAN_MAX = 24'((2 ** CLEAN_RUN_W) - 1);

// chk_clean_clamped: the staged raw clean-run value saturated to the range
//                    [CHK_CLEAN_MIN, CHK_CLEAN_MAX], never rejected
logic [23:0] chk_clean_clamped;

assign chk_clean_clamped = (dut_temp_clean_full < CHK_CLEAN_MIN) ? CHK_CLEAN_MIN
                         : (dut_temp_clean_full > CHK_CLEAN_MAX) ? CHK_CLEAN_MAX
                         : dut_temp_clean_full;

/*
Purpose: PAC(Property, Assertion, Cover) Group 1i (gap group 1, clean-run clamp):
         An accepted commit of clean_run_target takes the staged raw value
         saturated to its range: a raw value below the minimum (zero
         included) reads back as the minimum, one above the counter maximum
         as the counter maximum, and every value between is taken as written,
         above the default as well as below it. The antecedent is the
         contract's own accept decision (key held, S_OFF rule met, all three
         bytes written), so a rejected or partial write is not judged here.
         The covers need each region on its own, or a clamp that fails in one
         region could not be told from one that does not.

         Limitation: p_clean_run_clamped is a two-edge property guarded only by
         $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers it reads to their reset values with neither edge
         sampling rst_n low, so it fires on correct hardware there. It stays as
         written; group 31 in the RESET-PULSE GAPS section at the end of this
         file restates it so it holds across such a pulse.
*/

property p_clean_run_clamped;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && chk_clean_all && !chk_reject)
        |=> (24'(clean_run_target) == $past(chk_clean_clamped));

endproperty

a_clean_run_clamped: assert property (p_clean_run_clamped)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_clean_run_clamped: clean_run_target=%0d, staged raw %0d clamps to %0d",
      clean_run_target, $past(dut_temp_clean_full), $past(chk_clean_clamped)));

  end

c_clean_commit_accepted:  cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && chk_clean_all && !chk_reject);
c_clean_commit_below_min: cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && chk_clean_all && !chk_reject
                            && (dut_temp_clean_full < CHK_CLEAN_MIN));
c_clean_commit_low_mid:   cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && chk_clean_all && !chk_reject
                            && (dut_temp_clean_full > CHK_CLEAN_MIN)
                            && (dut_temp_clean_full < 24'(CLEAN_RUN_CYCLES)));
c_clean_commit_high_mid:  cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && chk_clean_all && !chk_reject
                            && (dut_temp_clean_full > 24'(CLEAN_RUN_CYCLES))
                            && (dut_temp_clean_full < CHK_CLEAN_MAX));
c_clean_commit_above_max: cover property (@(posedge clk) disable iff (!rst_n)
                            integrity_OK && chk_clean_all && !chk_reject
                            && (dut_temp_clean_full > CHK_CLEAN_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// chk_staged: bit n is set once byte 0x50 + n of the threshold bank has been
//             written in this transaction, cleared by the end of it. Rebuilt
//             from the write strobe and the address alone: the order of the
//             bits is the bank's address order, one bit per byte.
logic [10:0] chk_staged;

always_ff @(posedge clk) begin

  /*
  Purpose:
  ---
  Track which threshold-bank bytes (0x50-0x5A) the host has written in the
  transaction in progress. A write strobe sets the bit of its own address
  only; the end of the transaction (integrity_OK or txn_abort) clears all
  of them, and wins over a write strobe on the same clock.
  */

  if (!rst_n) begin

    chk_staged <= '0;

  end else if (integrity_OK || txn_abort) begin

    chk_staged <= '0;

  end else if (wr_en) begin

    for (int i = 0; i < 11; i++) begin

      if (addr == (7'h50 + 7'(i))) chk_staged[i] <= 1'b1;

    end

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 2a (gap group 2, staging per register):
         The dirty bits of the threshold bank are exactly the bytes the host
         wrote: one bit per address 0x50-0x5A, set by a write strobe at that
         address and by nothing else, cleared at the end of every transaction
         even when a write strobe lands on that same clock. No temp may look
         written because a neighbour was (TRIP_SS marking TRIP_RUN, MAX_ON
         marking MAX_STRIKES, HICCUP_1 marking HICCUP_0, CYC_PER_STEP marking
         HICCUP_2), and none may stay marked into the next transaction.
         The existing rules read the dirty bits as the DUT holds them, so a
         bit set by the wrong write cannot fail them; this one compares with
         what was written. A write that reaches one register alone (keyless,
         as a key cannot be carried past 0x50) shows the stray bit at once.
         The covers need each of those single-register writes pending at the
         end of the transaction. A write strobe on the end clock is covered
         by the same assertion if the stimulus ever produces one; it has no
         cover of its own because the bus may never line one up.

         Limitation: p_dirty_is_what_was_written reads chk_staged, which has
         only a clocked reset: a reset pulse that falls wholly between two
         edges clears the DUT's dirty bits but not chk_staged, so it fires on
         correct hardware there. It stays as written; group 32 in the
         RESET-PULSE GAPS section at the end of this file restates it so it
         holds across such a pulse.
*/

property p_dirty_is_what_was_written;

  @(posedge clk) disable iff (!rst_n)
    (dut_temp_dirty == chk_staged);

endproperty

a_dirty_is_what_was_written: assert property (p_dirty_is_what_was_written)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_dirty_is_what_was_written: dirty bits %0b, bytes written %0b", dut_temp_dirty, chk_staged));

  end

c_staged_trip_ss_alone:     cover property (@(posedge clk) disable iff (!rst_n)
                              (integrity_OK || txn_abort) && (chk_staged == 11'b000_0000_0010));
c_staged_max_on_alone:      cover property (@(posedge clk) disable iff (!rst_n)
                              (integrity_OK || txn_abort) && (chk_staged == 11'b000_0000_1000));
c_staged_hiccup_1_alone:    cover property (@(posedge clk) disable iff (!rst_n)
                              (integrity_OK || txn_abort) && (chk_staged == 11'b000_0010_0000));
c_staged_cyc_step_alone:    cover property (@(posedge clk) disable iff (!rst_n)
                              (integrity_OK || txn_abort) && (chk_staged == 11'b000_1000_0000));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (threshold key and partial rule, register by register)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1j (gap group 1, key and partial
         rule per register): no new assertion. The rules that see these faults
         are already above - a_no_key_no_change and
         a_write_rejected_matches_decision for the key (a write key waived for
         one register, a write-back, or the disable key taken for it; a
         rejection forced by the disable key), a_rejected_commit_changes_nothing
         and a_write_rejected_matches_decision for the partial rule when byte 0
         was not written, and a_off_only_registers for the S_OFF gate seen on
         clean_run_target alone. What was missing was a transaction that
         reaches them, and these covers state that each one is now driven:
           - one threshold alone, keyless, at every register that can be
             written alone, and the S_OFF-only registers written back keyless
           - the host-disable key armed at a threshold commit, without and
             with the write key
           - hiccup_base or clean_run_target partly written without byte 0
           - clean_run_target written without hiccup_base, changed outside
             S_OFF, and hiccup_base last in a frame, accepted
*/

c_keyless_trip_run_alone:    cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && (dut_temp_dirty == 11'b000_0000_0001));
c_keyless_max_strikes_alone: cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && (dut_temp_dirty == 11'b000_0000_0100));
c_keyless_hiccup_alone:      cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && (dut_temp_dirty == 11'b000_0111_0000));
c_keyless_clean_alone:       cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && (dut_temp_dirty == 11'b111_0000_0000));
c_keyless_writeback:         cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && !dut_unlock_armed && chk_off_written
                               && !chk_off_change && (dut_temp_dirty[3:0] == 4'b0000));
c_commit_disable_key_only:   cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && dut_disable_armed && !dut_unlock_armed
                               && (|dut_temp_dirty));
c_commit_both_keys:          cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && dut_disable_armed && dut_unlock_armed
                               && (|dut_temp_dirty) && !chk_reject);
c_partial_hiccup_no_byte_0:  cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && dut_unlock_armed && chk_off_ok
                               && !dut_temp_dirty[4] && (dut_temp_dirty[5] || dut_temp_dirty[6]));
c_partial_clean_no_byte_0:   cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && dut_unlock_armed && chk_off_ok
                               && !dut_temp_dirty[8] && (dut_temp_dirty[9] || dut_temp_dirty[10]));
c_clean_alone_not_off:       cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && dut_unlock_armed && !chk_off_ok && chk_clean_all
                               && !chk_hiccup_any && !dut_temp_dirty[7] && chk_off_change);
c_hiccup_last_accepted:      cover property (@(posedge clk) disable iff (!rst_n)
                               integrity_OK && dut_unlock_armed && chk_hiccup_all
                               && !chk_clean_any && !dut_temp_dirty[7] && !chk_reject);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (a refusal flagged from a clear flag, a keyed commit that leaves a stale temp alone)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1k (gap group 1, "a threshold was
         written" per register): no new assertion. a_write_rejected_matches_decision
         already demands write_rejected == the contract's decision at every
         commit that has a dirty bit, and a_only_written_thresholds_change
         already demands that an unwritten threshold stays put. What was
         missing was a refusal that has to RAISE write_rejected (it was already
         high from the previous refusal, so a register whose write is not
         counted as a write looked right), and a keyed commit that leaves a
         register unwritten while its staged temp holds an old, different
         value. These covers state that each is now driven:
           - write_rejected low, then a keyless transaction that wrote only
             trip_ss, only max_strikes, only max_on, only hiccup_base or only
             cycles_per_step
           - a keyed commit that wrote max_on without max_strikes, and one
             that wrote clean_run_target without hiccup_base
*/

c_refused_from_clear_trip_ss:     cover property (@(posedge clk) disable iff (!rst_n)
                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
                                    && (dut_temp_dirty == 11'b000_0000_0010));
c_refused_from_clear_max_strikes: cover property (@(posedge clk) disable iff (!rst_n)
                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
                                    && (dut_temp_dirty == 11'b000_0000_0100));
c_refused_from_clear_max_on:      cover property (@(posedge clk) disable iff (!rst_n)
                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
                                    && (dut_temp_dirty == 11'b000_0000_1000));
c_refused_from_clear_hiccup:      cover property (@(posedge clk) disable iff (!rst_n)
                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
                                    && (dut_temp_dirty == 11'b000_0111_0000));
c_refused_from_clear_cyc_step:    cover property (@(posedge clk) disable iff (!rst_n)
                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
                                    && (dut_temp_dirty == 11'b000_1000_0000));
c_keyed_max_on_without_strikes:   cover property (@(posedge clk) disable iff (!rst_n)
                                    integrity_OK && dut_unlock_armed && !chk_reject
                                    && dut_temp_dirty[3] && !dut_temp_dirty[2]);
c_keyed_clean_without_hiccup:     cover property (@(posedge clk) disable iff (!rst_n)
                                    integrity_OK && dut_unlock_armed && !chk_reject
                                    && chk_clean_all && !chk_hiccup_any);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (arm timer: counts while a key is armed, only then, and its lapse touches only the keys)

// chk_arm_armed: either key is armed - the timer's only reason to run
logic chk_arm_armed;

// chk_arm_key_write: a write strobe to one of the three addresses that may
//                    arm, re-arm or consume a key. The timer may legally
//                    restart there; on any other write it must not.
logic chk_arm_key_write;

assign chk_arm_armed     = dut_disable_armed || dut_unlock_armed;
assign chk_arm_key_write = wr_en && ((addr == ADDR_DISABLE_KEY) || (addr == ADDR_CONTROL)
                                  || (addr == ADDR_WRITE_KEY));

/*
Purpose: PAC(Property, Assertion, Cover) Group 1m (gap group 1, the timer runs
         while a key is armed):
         With either key armed on two clocks running, no end pulse, no write
         strobe to a key address and the timer short of saturation, the timer
         is exactly one higher on the next clock. So it counts whatever the
         state of spi_enable (a key armed under the bus-silence veto must still
         lapse), counts with the host disable key armed alone, and is not
         restarted by a write strobe to any other address (bus activity must
         not keep a key alive). Each cover needs one of those situations.

         Limitation: p_arm_timer_counts_while_armed is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 33 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_arm_timer_counts_while_armed;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_arm_armed && $past(chk_arm_armed) && !(&dut_arm_timer)
                  && !chk_arm_key_write && !integrity_OK && !txn_abort)
        |=> (dut_arm_timer == ($past(dut_arm_timer) + ARM_TIMEOUT_W'(1)));

endproperty

a_arm_timer_counts_while_armed: assert property (p_arm_timer_counts_while_armed)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_arm_timer_counts_while_armed: arm timer went %0d -> %0d with a key armed (disable=%0b unlock=%0b spi_enable=%0b wr_en=%0b)",
      $past(dut_arm_timer), dut_arm_timer, dut_disable_armed, dut_unlock_armed, spi_enable, wr_en));

  end

c_arm_counts_veto:         cover property (@(posedge clk) disable iff (!rst_n)
                             chk_arm_armed && $past(chk_arm_armed) && !(&dut_arm_timer)
                             && !chk_arm_key_write && !integrity_OK && !txn_abort && !spi_enable);
c_arm_counts_disable_only: cover property (@(posedge clk) disable iff (!rst_n)
                             dut_disable_armed && !dut_unlock_armed && $past(chk_arm_armed)
                             && !(&dut_arm_timer) && !chk_arm_key_write && !integrity_OK && !txn_abort);
c_arm_counts_other_write:  cover property (@(posedge clk) disable iff (!rst_n)
                             dut_unlock_armed && $past(chk_arm_armed) && !(&dut_arm_timer)
                             && wr_en && !chk_arm_key_write && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1n (gap group 1, the timer is
         idle with nothing armed):
         With no key armed on two clocks running, no end pulse and no write
         strobe to a key address, the timer does not go up on the next clock.
         A pending CONTROL change or SCRATCH write is not a key, and must not
         start it. The cover needs a CONTROL change pending with nothing armed.
*/

property p_arm_timer_idle_without_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !chk_arm_armed && !$past(chk_arm_armed)
                  && !chk_arm_key_write && !integrity_OK && !txn_abort)
        |=> (dut_arm_timer <= $past(dut_arm_timer));

endproperty

a_arm_timer_idle_without_key: assert property (p_arm_timer_idle_without_key)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_arm_timer_idle_without_key: arm timer went %0d -> %0d with no key armed (en_pending=%0b scratch_pending=%0b)",
      $past(dut_arm_timer), dut_arm_timer, dut_en_pending, dut_scratch_pending));

  end

c_arm_idle_en_pending: cover property (@(posedge clk) disable iff (!rst_n)
                         !chk_arm_armed && $past(!chk_arm_armed) && dut_en_pending
                         && !chk_arm_key_write && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1o (gap group 1, a lapse takes
         the keys and nothing else):
         On a clock with a key armed, the timer saturated, no write strobe and
         no end pulse, the next clock has BOTH keys disarmed (the host disable
         key as well as the threshold key), and a pending CONTROL change (with
         its value) and a pending SCRATCH write are exactly as they were: the
         expiry of a key is no reason to drop the write the host is in the
         middle of. The covers need a lapse with the host disable key armed,
         with a CONTROL change pending and with a SCRATCH write pending.

         Limitation: p_arm_lapse_takes_only_keys is a two-edge property guarded
         only by $past(rst_n). A reset pulse that falls wholly between the two
         edges returns the registers it reads to their reset values with
         neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 34 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_arm_lapse_takes_only_keys;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_arm_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort)
        |=> (!dut_disable_armed && !dut_unlock_armed
             && (dut_en_pending == $past(dut_en_pending))
             && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val)))
             && (dut_scratch_pending == $past(dut_scratch_pending)));

endproperty

a_arm_lapse_takes_only_keys: assert property (p_arm_lapse_takes_only_keys)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_arm_lapse_takes_only_keys: after a lapse armed=%0b/%0b (was %0b/%0b) en_pending %0b->%0b scratch_pending %0b->%0b",
      dut_disable_armed, dut_unlock_armed, $past(dut_disable_armed), $past(dut_unlock_armed),
      $past(dut_en_pending), dut_en_pending, $past(dut_scratch_pending), dut_scratch_pending));

  end

c_arm_lapse_disable_armed:   cover property (@(posedge clk) disable iff (!rst_n)
                               dut_disable_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort);
c_arm_lapse_en_pending:      cover property (@(posedge clk) disable iff (!rst_n)
                               chk_arm_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort
                               && dut_en_pending);
c_arm_lapse_scratch_pending: cover property (@(posedge clk) disable iff (!rst_n)
                               chk_arm_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort
                               && dut_scratch_pending);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (key arming and SCRATCH / CONTROL sequencing inside one transaction)

// ADDR_SCRATCH: the read/write byte with no side effect, copied from reg_file's map
localparam logic [6:0] ADDR_SCRATCH = 7'h03;

// chk_scr_seen / chk_scr_val: a SCRATCH write strobe has been taken in this
//                             transaction, and the value of the latest one
logic       chk_scr_seen;
logic [7:0] chk_scr_val;

always_ff @(posedge clk) begin

  /*
  Purpose:
  ---
  Remember the value of the latest SCRATCH write strobe of the transaction
  under way. Cleared by reset and by the end pulses, so it is the value the
  commit must take.
  */

  if (!rst_n || integrity_OK || txn_abort) begin

    chk_scr_seen <= 1'b0;
    chk_scr_val  <= 8'h00;

  end else if (wr_en && (addr == ADDR_SCRATCH)) begin

    chk_scr_seen <= 1'b1;
    chk_scr_val  <= wdata;

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 1p (gap group 1, the host disable
         key is taken whenever it is written):
         A write strobe of DISABLE_KEY_ID to 0x40, with no end pulse and the arm
         timer short of saturation, leaves disable_armed set on the next clock -
         whatever else the transaction already holds. The covers need the key
         written while the host veto is held (spi_enable low) and while a CONTROL
         change is already pending in the same transaction; a key that is refused
         in either state is missed only there. (A wrong key value arming, or the
         key being matched on a nibble, is already seen by
         a_disable_key_rises_only_on_key once such a value is driven.)

         Limitation: p_disable_key_arms is a two-edge property guarded only by
         $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers it reads to their reset values with neither edge
         sampling rst_n low, so it fires on correct hardware there. It stays as
         written; group 35 in the RESET-PULSE GAPS section at the end of this
         file restates it so it holds across such a pulse.
*/

property p_disable_key_arms;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
        |=> dut_disable_armed;

endproperty

a_disable_key_arms: assert property (p_disable_key_arms)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_disable_key_arms: the disable key was written and disable_armed is %0b (spi_enable=%0b en_pending=%0b)",
      dut_disable_armed, $past(spi_enable), $past(dut_en_pending)));

  end

c_disable_key_written:         cover property (@(posedge clk) disable iff (!rst_n)
                                 wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer));
c_disable_key_under_veto:      cover property (@(posedge clk) disable iff (!rst_n)
                                 wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer) && !spi_enable);
c_disable_key_with_en_pending: cover property (@(posedge clk) disable iff (!rst_n)
                                 wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer) && dut_en_pending);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1q (gap group 1, an armed write
         key survives unrelated writes):
         With the threshold write key armed, a write strobe to the host disable
         key (0x40) or to SCRATCH (0x03), with no end pulse and the arm timer
         short of saturation, leaves unlock_armed set on the next clock. Only a
         write to 0x4F, an end pulse or the timer may take it. The covers need
         each of the two writes with the key armed, which a burst reaches by
         letting the 7-bit address wrap past 0x7F.

         Limitation: p_unlock_survives_other_writes is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 36 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_unlock_survives_other_writes;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && dut_unlock_armed && wr_en
                  && ((addr == ADDR_DISABLE_KEY) || (addr == ADDR_SCRATCH))
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
        |=> dut_unlock_armed;

endproperty

a_unlock_survives_other_writes: assert property (p_unlock_survives_other_writes)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_unlock_survives_other_writes: unlock_armed dropped by a write to %0h", $past(addr)));

  end

c_unlock_kept_disable_key_write: cover property (@(posedge clk) disable iff (!rst_n)
                                   dut_unlock_armed && wr_en && (addr == ADDR_DISABLE_KEY)
                                   && !integrity_OK && !txn_abort && !(&dut_arm_timer));
c_unlock_kept_scratch_write:     cover property (@(posedge clk) disable iff (!rst_n)
                                   dut_unlock_armed && wr_en && (addr == ADDR_SCRATCH)
                                   && !integrity_OK && !txn_abort && !(&dut_arm_timer));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1r (gap group 1, a SCRATCH write
         leaves a pending CONTROL change alone):
         With a CONTROL change pending, a write strobe to SCRATCH with no end
         pulse leaves the change pending, with the same value (enable or
         disable), on the next clock. The covers need one of each value. (A
         SCRATCH write cannot meet an armed host disable key: CONTROL always
         lies between the key and any later address of the burst.)

         Limitation: p_scratch_keeps_control_pending is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 37 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_scratch_keeps_control_pending;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_SCRATCH) && dut_en_pending
                  && !integrity_OK && !txn_abort)
        |=> (dut_en_pending && (dut_en_pending_val == $past(dut_en_pending_val)));

endproperty

a_scratch_keeps_control_pending: assert property (p_scratch_keeps_control_pending)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_keeps_control_pending: after a SCRATCH write en_pending=%0b/%0b, was %0b",
      dut_en_pending, dut_en_pending_val, $past(dut_en_pending_val)));

  end

c_scratch_with_enable_pending:  cover property (@(posedge clk) disable iff (!rst_n)
                                  wr_en && (addr == ADDR_SCRATCH) && dut_en_pending && dut_en_pending_val
                                  && !integrity_OK && !txn_abort);
c_scratch_with_disable_pending: cover property (@(posedge clk) disable iff (!rst_n)
                                  wr_en && (addr == ADDR_SCRATCH) && dut_en_pending && !dut_en_pending_val
                                  && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1s (gap group 1, several SCRATCH
         writes in one transaction):
         At a commit, SCRATCH takes the value of the LATEST SCRATCH write strobe
         of the transaction, not the first. (A SCRATCH strobe on the very clock
         of the commit is left out: whether it lands is the end-of-transaction
         corner the stall tests drive.) The cover needs a second SCRATCH write
         of a different value in a transaction.

         Limitation: p_scratch_commits_latest is a two-edge property guarded
         only by $past(rst_n). A reset pulse that falls wholly between the two
         edges returns the registers it reads to their reset values with
         neither edge sampling rst_n low, so it fires on correct hardware
         there. p_scratch_commits_latest also reads chk_scr_seen / chk_scr_val,
         which have only a clocked reset and keep the state of a transaction
         such a pulse ended. It stays as written; group 38 in the RESET-PULSE
         GAPS section at the end of this file restates it so it holds across
         such a pulse.
*/

property p_scratch_commits_latest;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH)))
        |=> (dut_scratch_r == $past(chk_scr_val));

endproperty

a_scratch_commits_latest: assert property (p_scratch_commits_latest)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_commits_latest: SCRATCH committed %0h, the latest write was %0h",
      dut_scratch_r, $past(chk_scr_val)));

  end

c_scratch_rewritten: cover property (@(posedge clk) disable iff (!rst_n)
                       wr_en && (addr == ADDR_SCRATCH) && chk_scr_seen && (wdata != chk_scr_val)
                       && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (key writes seen at the clock after them: the disable key beside a pending CONTROL change, wrong key values, the arm timer under a key write, a key written on the clock the timer saturates)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1t (gap group 1, a write to the
         host disable key leaves a pending CONTROL change alone):
         With a CONTROL change pending, a write strobe to 0x40 with no end pulse
         leaves the change pending, with the same value, on the next clock. The
         address 0x40 is reached after a CONTROL write only by a burst that
         wraps past 0x7F. The cover needs a write to 0x40 with a change pending.

         Limitation: p_disable_key_write_keeps_control_pending is a two-edge
         property guarded only by $past(rst_n). A reset pulse that falls wholly
         between the two edges returns the registers it reads to their reset
         values with neither edge sampling rst_n low, so it fires on correct
         hardware there. It stays as written; group 39 in the RESET-PULSE GAPS
         section at the end of this file restates it so it holds across such a
         pulse.
*/

property p_disable_key_write_keeps_control_pending;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && dut_en_pending
                  && !integrity_OK && !txn_abort)
        |=> (dut_en_pending && (dut_en_pending_val == $past(dut_en_pending_val)));

endproperty

a_disable_key_write_keeps_control_pending: assert property (p_disable_key_write_keeps_control_pending)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_disable_key_write_keeps_control_pending: after a write to 0x40 en_pending=%0b/%0b, was %0b",
      dut_en_pending, dut_en_pending_val, $past(dut_en_pending_val)));

  end

c_disable_key_write_with_control_pending: cover property (@(posedge clk) disable iff (!rst_n)
                                            wr_en && (addr == ADDR_DISABLE_KEY) && dut_en_pending
                                            && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1u (gap group 1, any value but
         the disable key leaves it disarmed):
         A write strobe to 0x40 of any value other than DISABLE_KEY_ID, with no
         end pulse, has disable_armed low on the next clock. Seen on the very
         next clock, so a key matched on one nibble, or without bit 7, shows
         at once (the near misses 0xD0..0xDF, 0x01, 0x51 and so on), whatever
         the burst does afterwards. The cover needs a wrong value written.
*/

property p_wrong_disable_key_disarms;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata != DISABLE_KEY_ID)
                  && !integrity_OK && !txn_abort)
        |=> !dut_disable_armed;

endproperty

a_wrong_disable_key_disarms: assert property (p_wrong_disable_key_disarms)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_wrong_disable_key_disarms: disable_armed=%0b after a write of %0h to 0x40", dut_disable_armed, $past(wdata)));

  end

c_wrong_disable_key_written: cover property (@(posedge clk) disable iff (!rst_n)
                               wr_en && (addr == ADDR_DISABLE_KEY) && (wdata != DISABLE_KEY_ID)
                               && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1v (gap group 1, any value but
         the write key relocks the threshold bank):
         A write strobe to 0x4F of any value other than WRITE_ACCESS_KEY_ID,
         with no end pulse, has unlock_armed low on the next clock - also when
         the key was armed before, which is the relock. The covers need a wrong
         value written, and one written with the key armed.
*/

property p_wrong_write_key_relocks;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata != WRITE_ACCESS_KEY_ID)
                  && !integrity_OK && !txn_abort)
        |=> !dut_unlock_armed;

endproperty

a_wrong_write_key_relocks: assert property (p_wrong_write_key_relocks)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_wrong_write_key_relocks: unlock_armed=%0b after a write of %0h to 0x4F", dut_unlock_armed, $past(wdata)));

  end

c_wrong_write_key_written: cover property (@(posedge clk) disable iff (!rst_n)
                             wr_en && (addr == ADDR_WRITE_KEY) && (wdata != WRITE_ACCESS_KEY_ID)
                             && !integrity_OK && !txn_abort);
c_wrong_write_key_relock:  cover property (@(posedge clk) disable iff (!rst_n)
                             wr_en && (addr == ADDR_WRITE_KEY) && (wdata != WRITE_ACCESS_KEY_ID)
                             && dut_unlock_armed && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1w (gap group 1, a write of the
         write key does not restart the shared arm timer):
         With a key already armed, a write strobe of WRITE_ACCESS_KEY_ID to
         0x4F, the timer past 2 and short of saturation and no end pulse, the
         timer is not lower on the next clock (it is only ever counting up
         while a key is armed). A restart to zero shows as a drop. The cover
         needs the key written a second time well into a transaction, which a
         burst reaches by wrapping the address.

         Limitation: p_write_key_keeps_arm_timer is a two-edge property guarded
         only by $past(rst_n). A reset pulse that falls wholly between the two
         edges returns the registers it reads to their reset values with
         neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 40 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_write_key_keeps_arm_timer;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                  && chk_arm_armed && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
                  && !integrity_OK && !txn_abort)
        |=> (dut_arm_timer >= $past(dut_arm_timer));

endproperty

a_write_key_keeps_arm_timer: assert property (p_write_key_keeps_arm_timer)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_key_keeps_arm_timer: arm timer fell %0d -> %0d on a write of the write key", $past(dut_arm_timer), dut_arm_timer));

  end

c_write_key_rewritten_late: cover property (@(posedge clk) disable iff (!rst_n)
                              wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                              && chk_arm_armed && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
                              && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1x (gap group 1, the host disable
         key written on the clock the arm timer saturates):
         A write strobe of DISABLE_KEY_ID to 0x40 on a clock with a key armed
         and the timer saturated, with no end pulse, has disable_armed set on
         the next clock: the write wins over the expiry. The cover needs the
         strobe on exactly that clock, which the test reaches by pacing SCK.

         Limitation: p_disable_key_wins_at_saturation is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 41 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_disable_key_wins_at_saturation;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                  && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort)
        |=> dut_disable_armed;

endproperty

a_disable_key_wins_at_saturation: assert property (p_disable_key_wins_at_saturation)
  else begin

    sva_pkg::note_failure("a_disable_key_wins_at_saturation: the disable key written on the saturating clock was lost to the expiry");

  end

c_disable_key_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
                               wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                               && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1y (gap group 1, the write key
         written on the clock the arm timer saturates):
         The same for WRITE_ACCESS_KEY_ID written to 0x4F: unlock_armed is set
         on the next clock, the write wins over the expiry.

         Limitation: p_write_key_wins_at_saturation is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 42 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_write_key_wins_at_saturation;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                  && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort)
        |=> dut_unlock_armed;

endproperty

a_write_key_wins_at_saturation: assert property (p_write_key_wins_at_saturation)
  else begin

    sva_pkg::note_failure("a_write_key_wins_at_saturation: the write key written on the saturating clock was lost to the expiry");

  end

c_write_key_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
                             wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                             && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (CONTROL write rules, the write key taken beside a pending change, SCRATCH kept through key and CONTROL writes)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1aa (gap group 1, a CONTROL write
         with bit 0 set is an enable request, always):
         A write strobe to CONTROL with bit 0 set, no end pulse, leaves a CONTROL
         change pending with the value "enable" on the next clock - whether the
         converter is enabled or held off, whether a disable was already pending
         (the later enable wins, the first intent does not stand) and whatever
         the other bits are. The covers need each of those four situations.

         Limitation: p_control_enable_write_pends is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 43 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_control_enable_write_pends;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && wdata[0]
                  && !integrity_OK && !txn_abort)
        |=> (dut_en_pending && dut_en_pending_val);

endproperty

a_control_enable_write_pends: assert property (p_control_enable_write_pends)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_enable_write_pends: CONTROL = %0h written, en_pending=%0b/%0b (was %0b/%0b, spi_enable=%0b)",
      $past(wdata), dut_en_pending, dut_en_pending_val,
      $past(dut_en_pending), $past(dut_en_pending_val), $past(spi_enable)));

  end

c_enable_write_enabled:   cover property (@(posedge clk) disable iff (!rst_n)
                            wr_en && (addr == ADDR_CONTROL) && wdata[0] && spi_enable
                            && !dut_en_pending && !integrity_OK && !txn_abort);
c_enable_write_veto:      cover property (@(posedge clk) disable iff (!rst_n)
                            wr_en && (addr == ADDR_CONTROL) && wdata[0] && !spi_enable
                            && !integrity_OK && !txn_abort);
c_enable_write_over_disable: cover property (@(posedge clk) disable iff (!rst_n)
                            wr_en && (addr == ADDR_CONTROL) && wdata[0]
                            && dut_en_pending && !dut_en_pending_val
                            && !integrity_OK && !txn_abort);
c_enable_write_high_bits: cover property (@(posedge clk) disable iff (!rst_n)
                            wr_en && (addr == ADDR_CONTROL) && wdata[0] && (wdata[7:1] != 7'h00)
                            && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ab (gap group 1, a CONTROL write
         with bit 0 clear is a disable request only under the disable key):
           - with the host disable key armed, the next clock has a CONTROL change
             pending with the value "disable", whatever the other bits are (a
             value such as 0x02 is not an enable)
           - with the key not armed, the pending change and its value are
             exactly as they were: the write is ignored
         The covers need a non-zero value with bit 0 clear in each case.

         Limitation: p_control_disable_write_keyed,
         p_control_clear_bit_ignored_without_key are two-edge properties
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers they read to their reset values
         with neither edge sampling rst_n low, so they fire on correct hardware
         there. They stay as written; group 44 in the RESET-PULSE GAPS section
         at the end of this file restates them so they hold across such a
         pulse.
*/

property p_control_disable_write_keyed;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0] && dut_disable_armed
                  && !integrity_OK && !txn_abort)
        |=> (dut_en_pending && !dut_en_pending_val);

endproperty

a_control_disable_write_keyed: assert property (p_control_disable_write_keyed)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_disable_write_keyed: CONTROL = %0h written under the disable key, en_pending=%0b/%0b",
      $past(wdata), dut_en_pending, dut_en_pending_val));

  end

property p_control_clear_bit_ignored_without_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0] && !dut_disable_armed
                  && !integrity_OK && !txn_abort)
        |=> ((dut_en_pending == $past(dut_en_pending))
          && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val))));

endproperty

a_control_clear_bit_ignored_without_key: assert property (p_control_clear_bit_ignored_without_key)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_clear_bit_ignored_without_key: CONTROL = %0h written with no key, en_pending %0b/%0b -> %0b/%0b",
      $past(wdata), $past(dut_en_pending), $past(dut_en_pending_val), dut_en_pending, dut_en_pending_val));

  end

c_disable_write_keyed_nonzero:  cover property (@(posedge clk) disable iff (!rst_n)
                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0] && (wdata != 8'h00)
                                  && dut_disable_armed && !integrity_OK && !txn_abort);
c_disable_write_keyed_veto:     cover property (@(posedge clk) disable iff (!rst_n)
                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                                  && dut_disable_armed && !spi_enable && !integrity_OK && !txn_abort);
c_clear_bit_nokey_nonzero:      cover property (@(posedge clk) disable iff (!rst_n)
                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0] && (wdata != 8'h00)
                                  && !dut_disable_armed && !integrity_OK && !txn_abort);
c_clear_bit_nokey_veto:         cover property (@(posedge clk) disable iff (!rst_n)
                                  wr_en && (addr == ADDR_CONTROL) && !wdata[0] && !spi_enable
                                  && !dut_disable_armed && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ac (gap group 1, a CONTROL write
         spends the host disable key and only that key):
           - any write strobe to CONTROL, enable or disable, leaves the host
             disable key disarmed on the next clock
           - with the threshold write key armed and the timer short of
             saturation, the same write leaves the write key armed
         The covers need the disable key spent by an enable write, and the write
         key held through an enable write and through a disable write.

         Limitation: p_control_write_keeps_write_key is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 45 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_control_write_spends_disable_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !integrity_OK && !txn_abort)
        |=> !dut_disable_armed;

endproperty

a_control_write_spends_disable_key: assert property (p_control_write_spends_disable_key)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_write_spends_disable_key: disable_armed=%0b after CONTROL = %0h", dut_disable_armed, $past(wdata)));

  end

property p_control_write_keeps_write_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && dut_unlock_armed
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
        |=> dut_unlock_armed;

endproperty

a_control_write_keeps_write_key: assert property (p_control_write_keeps_write_key)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_write_keeps_write_key: unlock_armed dropped by CONTROL = %0h", $past(wdata)));

  end

c_enable_write_spends_key:     cover property (@(posedge clk) disable iff (!rst_n)
                                 wr_en && (addr == ADDR_CONTROL) && wdata[0] && dut_disable_armed
                                 && !integrity_OK && !txn_abort);
c_enable_write_with_write_key: cover property (@(posedge clk) disable iff (!rst_n)
                                 wr_en && (addr == ADDR_CONTROL) && wdata[0] && dut_unlock_armed
                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer));
c_clear_write_with_write_key:  cover property (@(posedge clk) disable iff (!rst_n)
                                 wr_en && (addr == ADDR_CONTROL) && !wdata[0] && dut_unlock_armed
                                 && !integrity_OK && !txn_abort && !(&dut_arm_timer));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ad (gap group 1, the write key is
         taken whatever the transaction already holds):
         A write strobe of WRITE_ACCESS_KEY_ID to 0x4F, no end pulse and the
         timer short of saturation, leaves unlock_armed set on the next clock -
         also with a CONTROL change already pending and with a SCRATCH write
         already staged. The covers need those two situations.

         Limitation: p_write_key_arms is a two-edge property guarded only by
         $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers it reads to their reset values with neither edge
         sampling rst_n low, so it fires on correct hardware there. It stays as
         written; group 46 in the RESET-PULSE GAPS section at the end of this
         file restates it so it holds across such a pulse.
*/

property p_write_key_arms;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
        |=> dut_unlock_armed;

endproperty

a_write_key_arms: assert property (p_write_key_arms)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_key_arms: the write key was written and unlock_armed is %0b (en_pending=%0b scratch_pending=%0b)",
      dut_unlock_armed, $past(dut_en_pending), $past(dut_scratch_pending)));

  end

c_write_key_with_en_pending:      cover property (@(posedge clk) disable iff (!rst_n)
                                    wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                                    && dut_en_pending && !integrity_OK && !txn_abort && !(&dut_arm_timer));
c_write_key_with_disable_pending: cover property (@(posedge clk) disable iff (!rst_n)
                                    wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                                    && dut_en_pending && !dut_en_pending_val
                                    && !integrity_OK && !txn_abort && !(&dut_arm_timer));
c_write_key_with_scratch_pending: cover property (@(posedge clk) disable iff (!rst_n)
                                    wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                                    && dut_scratch_pending && !integrity_OK && !txn_abort && !(&dut_arm_timer));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ae (gap group 1, a staged SCRATCH
         write survives a key or CONTROL write):
         With a SCRATCH write staged, a write strobe to CONTROL, to the write key
         (0x4F) or to the host disable key (0x40), with no end pulse, leaves it
         staged on the next clock: only the end of the transaction takes it.
         The covers need each of the three writes with SCRATCH staged.

         Limitation: p_scratch_survives_key_and_control_writes is a two-edge
         property guarded only by $past(rst_n). A reset pulse that falls wholly
         between the two edges returns the registers it reads to their reset
         values with neither edge sampling rst_n low, so it fires on correct
         hardware there. It stays as written; group 47 in the RESET-PULSE GAPS
         section at the end of this file restates it so it holds across such a
         pulse.
*/

property p_scratch_survives_key_and_control_writes;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && dut_scratch_pending
                  && ((addr == ADDR_CONTROL) || (addr == ADDR_WRITE_KEY) || (addr == ADDR_DISABLE_KEY))
                  && !integrity_OK && !txn_abort)
        |=> dut_scratch_pending;

endproperty

a_scratch_survives_key_and_control_writes: assert property (p_scratch_survives_key_and_control_writes)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_survives_key_and_control_writes: the staged SCRATCH write was dropped by a write to %0h", $past(addr)));

  end

c_scratch_kept_control:     cover property (@(posedge clk) disable iff (!rst_n)
                              wr_en && (addr == ADDR_CONTROL) && dut_scratch_pending
                              && !integrity_OK && !txn_abort);
c_scratch_kept_write_key:   cover property (@(posedge clk) disable iff (!rst_n)
                              wr_en && (addr == ADDR_WRITE_KEY) && dut_scratch_pending
                              && !integrity_OK && !txn_abort);
c_scratch_kept_disable_key: cover property (@(posedge clk) disable iff (!rst_n)
                              wr_en && (addr == ADDR_DISABLE_KEY) && dut_scratch_pending
                              && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (the armed CONTROL disable: both keys armed, the saturating clock, a pending enable, each way a disable could be refused)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1af (gap group 1, an honoured
         CONTROL disable spends the host disable key and leaves the write key and
         the shared arm timer alone):
         A write strobe to CONTROL with bit 0 clear, with BOTH keys armed, the
         timer past 2 and short of saturation and no end pulse, leaves on the
         next clock: a CONTROL disable pending, the host disable key spent, the
         write key still armed, and the arm timer not lower than it was (a
         restart to zero shows as a drop). The cover needs the write on a
         clock where both keys are armed, away from the end of the transaction.

         Limitation: p_honoured_disable_keeps_write_key_and_timer is a two-edge
         property guarded only by $past(rst_n). A reset pulse that falls wholly
         between the two edges returns the registers it reads to their reset
         values with neither edge sampling rst_n low, so it fires on correct
         hardware there. It stays as written; group 48 in the RESET-PULSE GAPS
         section at the end of this file restates it so it holds across such a
         pulse.
*/

property p_honoured_disable_keeps_write_key_and_timer;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                  && dut_disable_armed && dut_unlock_armed
                  && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
                  && !integrity_OK && !txn_abort)
        |=> (dut_en_pending && !dut_en_pending_val
             && !dut_disable_armed && dut_unlock_armed
             && (dut_arm_timer >= $past(dut_arm_timer)));

endproperty

a_honoured_disable_keeps_write_key_and_timer: assert property (p_honoured_disable_keeps_write_key_and_timer)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_honoured_disable_keeps_write_key_and_timer: after a keyed CONTROL disable armed=%0b/%0b pending=%0b/%0b timer %0d -> %0d",
      dut_disable_armed, dut_unlock_armed, dut_en_pending, dut_en_pending_val,
      $past(dut_arm_timer), dut_arm_timer));

  end

c_honoured_disable_both_keys: cover property (@(posedge clk) disable iff (!rst_n)
                                wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                                && dut_disable_armed && dut_unlock_armed
                                && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
                                && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ag (gap group 1, an armed CONTROL
         disable written on the clock the arm timer saturates is honoured):
         A write strobe to CONTROL with bit 0 clear, the host disable key armed
         and the timer saturated on that clock, with no end pulse, leaves a
         CONTROL disable pending on the next clock, and the key spent: the arming
         was valid when the write was seen, so the expiry must not take the
         write with it. The cover needs the strobe on exactly that clock, which
         the test reaches by pacing SCK.

         Limitation: p_disable_honoured_at_saturation is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 49 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_disable_honoured_at_saturation;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                  && dut_disable_armed && (&dut_arm_timer)
                  && !integrity_OK && !txn_abort)
        |=> (dut_en_pending && !dut_en_pending_val && !dut_disable_armed);

endproperty

a_disable_honoured_at_saturation: assert property (p_disable_honoured_at_saturation)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_disable_honoured_at_saturation: keyed CONTROL disable on the saturating clock left en_pending=%0b/%0b armed=%0b",
      dut_en_pending, dut_en_pending_val, dut_disable_armed));

  end

c_disable_honoured_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
                                    wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                                    && dut_disable_armed && (&dut_arm_timer)
                                    && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ah (gap group 1, an armed CONTROL
         disable replaces a pending enable):
         A write strobe to CONTROL with bit 0 clear under the host disable key,
         with an ENABLE already pending in the transaction and no end pulse,
         leaves a DISABLE pending on the next clock: the later intent wins, the
         pending value is rewritten and not left at "enable". The covers name
         each situation in which a disable might wrongly be refused or half
         applied - an enable already pending, the converter held off, a value
         other than 0x00 with bit 0 clear, and a write key armed WITHOUT the
         host disable key (which must not be honoured) - and the clean-of-end
         case, where the CONTROL write is followed by one more clock of the
         transaction, so the spent key is seen apart from the commit.

         Limitation: p_honoured_disable_replaces_enable is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 50 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_honoured_disable_replaces_enable;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                  && dut_disable_armed && dut_en_pending && dut_en_pending_val
                  && !integrity_OK && !txn_abort)
        |=> (dut_en_pending && !dut_en_pending_val);

endproperty

a_honoured_disable_replaces_enable: assert property (p_honoured_disable_replaces_enable)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_honoured_disable_replaces_enable: a pending enable stayed after a keyed CONTROL disable (en_pending=%0b/%0b)",
      dut_en_pending, dut_en_pending_val));

  end

c_honoured_disable_over_enable:    cover property (@(posedge clk) disable iff (!rst_n)
                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                                     && dut_disable_armed && dut_en_pending && dut_en_pending_val
                                     && !integrity_OK && !txn_abort);
c_honoured_disable_under_veto:     cover property (@(posedge clk) disable iff (!rst_n)
                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                                     && dut_disable_armed && !spi_enable
                                     && !integrity_OK && !txn_abort);
c_honoured_disable_nonzero_value:  cover property (@(posedge clk) disable iff (!rst_n)
                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0] && (wdata != 8'h00)
                                     && dut_disable_armed && spi_enable
                                     && !integrity_OK && !txn_abort);
c_clear_write_write_key_only:      cover property (@(posedge clk) disable iff (!rst_n)
                                     wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                                     && dut_unlock_armed && !dut_disable_armed
                                     && !integrity_OK && !txn_abort);
c_honoured_disable_apart_from_end: cover property (@(posedge clk) disable iff (!rst_n)
                                     (wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                                      && dut_disable_armed && !integrity_OK && !txn_abort)
                                     ##1 (!integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (SCRATCH is moved only by a SCRATCH write: a commit with no SCRATCH write in the transaction leaves it alone)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ai (gap group 1, a commit takes
         SCRATCH only when SCRATCH was written):
         On a commit with no SCRATCH write strobe in the transaction (none
         before it, none on the commit clock itself), SCRATCH is the same on the
         next clock - whatever else the transaction commits (a CONTROL change,
         thresholds, or nothing). The register that stages a SCRATCH write keeps
         its last value after the transaction, including one that was aborted,
         so a commit that loads it without a pending write puts a stale value
         into SCRATCH. The covers need a commit with a CONTROL change and one
         with an accepted threshold set, each with no SCRATCH write in the
         transaction; the test puts an aborted SCRATCH value of a different
         value in the staging register before them.

         Limitation: p_scratch_holds_without_write is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. p_scratch_holds_without_write also reads chk_scr_seen /
         chk_scr_val, which have only a clocked reset and keep the state of a
         transaction such a pulse ended. It stays as written; group 51 in the
         RESET-PULSE GAPS section at the end of this file restates it so it
         holds across such a pulse.
*/

property p_scratch_holds_without_write;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && !chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH)))
        |=> $stable(dut_scratch_r);

endproperty

a_scratch_holds_without_write: assert property (p_scratch_holds_without_write)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_holds_without_write: SCRATCH moved %0h -> %0h at a commit with no SCRATCH write (en_pending=%0b dirty=%0h)",
      $past(dut_scratch_r), dut_scratch_r, $past(dut_en_pending), $past(dut_temp_dirty)));

  end

c_commit_control_no_scratch:   cover property (@(posedge clk) disable iff (!rst_n)
                                 integrity_OK && !chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH))
                                 && dut_en_pending);
c_commit_threshold_no_scratch: cover property (@(posedge clk) disable iff (!rst_n)
                                 integrity_OK && !chk_scr_seen && !(wr_en && (addr == ADDR_SCRATCH))
                                 && (|dut_temp_dirty) && !chk_reject);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 2 of the reg_file gap decisions (the physical enable switch beside an armed key, a pending CONTROL change and a host disable commit)

// chk_switch_quiet: the switch rises on a clock where nothing else the checker
//                   knows could move a key: no end pulse, no write strobe, no
//                   arm-timer lapse and no watchdog release
logic chk_switch_quiet;

assign chk_switch_quiet = en_switch_rise && !integrity_OK && !txn_abort && !wr_en
                        && !(&dut_arm_timer) && !chk_wd_expired;

/*
Purpose: PAC(Property, Assertion, Cover) Group 2a (gap group 2, the switch press
         beside other transaction state):
         The physical enable switch restores spi_enable and nothing else of the
         transaction in flight.
           - Pressed while a key is armed (the host disable key, the write key)
             it leaves both keys as they were on the next clock: the host that
             armed them still has them until the transaction ends.
           - Pressed while a CONTROL change is pending and the host veto is
             held, spi_enable is high on the next clock - the pending change
             does not hold it back.
           - Pressed on the clock a pending host disable commits, it beats the
             disable: spi_enable is high on the next clock.
         The second and third are cases of a_switch_wins, stated apart so the
         covers can name the situation. The covers need the press on each of
         these clocks: with the disable key armed, with the write key armed,
         with the veto held and a CONTROL change pending (an enable and a
         disable), and on the commit clock of a disable.

         Limitation: p_switch_rise_keeps_keys is a two-edge property guarded
         only by $past(rst_n). A reset pulse that falls wholly between the two
         edges returns the registers it reads to their reset values with
         neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 52 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

property p_switch_rise_keeps_keys;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_switch_quiet)
        |=> $stable({dut_disable_armed, dut_unlock_armed});

endproperty

a_switch_rise_keeps_keys: assert property (p_switch_rise_keeps_keys)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_switch_rise_keeps_keys: a switch press moved the keys, disable_armed %0b->%0b unlock_armed %0b->%0b",
      $past(dut_disable_armed), dut_disable_armed, $past(dut_unlock_armed), dut_unlock_armed));

  end

property p_switch_beats_pending_control;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && en_switch_rise && dut_en_pending && !spi_enable)
        |=> spi_enable;

endproperty

a_switch_beats_pending_control: assert property (p_switch_beats_pending_control)
  else begin

    sva_pkg::note_failure("a_switch_beats_pending_control: spi_enable low after a switch press with a CONTROL change pending");

  end

property p_switch_beats_disable_commit;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && en_switch_rise && integrity_OK && dut_en_pending && !dut_en_pending_val)
        |=> spi_enable;

endproperty

a_switch_beats_disable_commit: assert property (p_switch_beats_disable_commit)
  else begin

    sva_pkg::note_failure("a_switch_beats_disable_commit: a host disable that committed on the clock of a switch press won");

  end

c_switch_with_disable_key:      cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_switch_quiet && dut_disable_armed);
c_switch_with_write_key:        cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_switch_quiet && dut_unlock_armed);
c_switch_pending_enable_veto:   cover property (@(posedge clk) disable iff (!rst_n)
                                  en_switch_rise && dut_en_pending && dut_en_pending_val && !spi_enable);
c_switch_pending_disable_veto:  cover property (@(posedge clk) disable iff (!rst_n)
                                  en_switch_rise && dut_en_pending && !dut_en_pending_val && !spi_enable);
c_switch_on_disable_commit:     cover property (@(posedge clk) disable iff (!rst_n)
                                  en_switch_rise && integrity_OK && dut_en_pending && !dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (the switch press restoring spi_enable beside a pending CONTROL change, a pending SCRATCH write, an armed host disable key and a committing host disable)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1g (gap group 1, the switch press
         beside pending transaction state):
         The press restores spi_enable and touches nothing else.
           - While the host holds the veto and the host disable key is armed,
             the press still has spi_enable high on the next clock.
           - On a press clock with nothing else moving (chk_switch_quiet), a
             pending CONTROL change is still pending on the next clock: it is
             left to commit, not cancelled.
           - On the same kind of clock, a pending SCRATCH write is still
             pending on the next clock: the press does not discard it.
         The covers need each situation, and the pending CONTROL change and the
         pending SCRATCH write together with the veto held.

         Limitation: p_switch_keeps_pending_control,
         p_switch_keeps_pending_scratch are two-edge properties guarded only by
         $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers they read to their reset values with neither
         edge sampling rst_n low, so they fire on correct hardware there. They
         stay as written; group 53 in the RESET-PULSE GAPS section at the end
         of this file restates them so they hold across such a pulse.
*/

property p_switch_beats_armed_disable_key;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && en_switch_rise && dut_disable_armed && !spi_enable)
        |=> spi_enable;

endproperty

a_switch_beats_armed_disable_key: assert property (p_switch_beats_armed_disable_key)
  else begin

    sva_pkg::note_failure("a_switch_beats_armed_disable_key: spi_enable low after a switch press with the host disable key armed");

  end

property p_switch_keeps_pending_control;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_switch_quiet && dut_en_pending)
        |=> dut_en_pending;

endproperty

a_switch_keeps_pending_control: assert property (p_switch_keeps_pending_control)
  else begin

    sva_pkg::note_failure("a_switch_keeps_pending_control: a switch press cancelled a pending CONTROL change");

  end

property p_switch_keeps_pending_scratch;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_switch_quiet && dut_scratch_pending)
        |=> dut_scratch_pending;

endproperty

a_switch_keeps_pending_scratch: assert property (p_switch_keeps_pending_scratch)
  else begin

    sva_pkg::note_failure("a_switch_keeps_pending_scratch: a switch press discarded a pending SCRATCH write");

  end

c_switch_veto_disable_armed:    cover property (@(posedge clk) disable iff (!rst_n)
                                  en_switch_rise && dut_disable_armed && !spi_enable);
c_switch_quiet_pending_control: cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_switch_quiet && dut_en_pending);
c_switch_quiet_pending_disable: cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_switch_quiet && dut_en_pending && !dut_en_pending_val && !spi_enable);
c_switch_quiet_pending_scratch: cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_switch_quiet && dut_scratch_pending);
c_switch_scratch_and_control:   cover property (@(posedge clk) disable iff (!rst_n)
                                  chk_switch_quiet && dut_scratch_pending && dut_en_pending && !spi_enable);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (keyed commits that leave trip_run unwritten, and an S_OFF-only acceptance after a refusal)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1aj (gap group 1, a keyed commit
         that does not write trip_run, and an accepted commit of S_OFF-only
         registers alone): no new assertion. a_only_written_thresholds_change
         already demands that trip_run stays put at a commit whose trip_run
         temp is not dirty, and a_write_rejected_matches_decision already
         demands that write_rejected falls at every accepted commit with a
         dirty bit. What was missing was a transaction that reaches them:
         every keyed frame so far ran upward from the write key at 0x4F and
         so always wrote trip_run (0x50), a live threshold. The closure tests
         start the frame above trip_run and let the 7-bit address wrap round
         to the write key, so the key is the last byte. These covers state
         that each situation is now driven:
           - an accepted keyed commit with trip_run unwritten, and one that
             wrote trip_ss without trip_run (the test puts a stale, different
             trip_run value in the staging temp first, with a refused write)
           - write_rejected high from a refusal, then an accepted commit that
             wrote only S_OFF-only registers, in S_OFF (a change) and outside
             S_OFF (a write-back of the live values)
*/

c_keyed_commit_trip_run_unwritten:   cover property (@(posedge clk) disable iff (!rst_n)
                                       integrity_OK && dut_unlock_armed && !chk_reject
                                       && !dut_temp_dirty[0] && (|dut_temp_dirty));
c_keyed_commit_trip_ss_no_trip_run:  cover property (@(posedge clk) disable iff (!rst_n)
                                       integrity_OK && dut_unlock_armed && !chk_reject
                                       && dut_temp_dirty[1] && !dut_temp_dirty[0]);
c_off_only_accepted_after_refusal:   cover property (@(posedge clk) disable iff (!rst_n)
                                       integrity_OK && dut_write_rejected && !chk_reject && chk_off_ok
                                       && chk_off_written && (dut_temp_dirty[3:0] == 4'b0000));
c_off_only_writeback_after_refusal:  cover property (@(posedge clk) disable iff (!rst_n)
                                       integrity_OK && dut_write_rejected && !chk_reject && !chk_off_ok
                                       && chk_off_written && (dut_temp_dirty[3:0] == 4'b0000));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (reg_file.802.AIM.444: a threshold commit on the clock the arm timer saturates)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1ak (gap group 1, the write key is
         still good on the clock the arm timer saturates):
         The arm timer lapses the keys on the clock AFTER it saturates, so a
         commit that lands ON the saturating clock, with the write key armed,
         at least one threshold written and no refusal by the contract's other
         rules (chk_reject, which already holds the key condition), is
         accepted: write_rejected is low on the next clock. A key that is
         treated as lapsed one clock early refuses the commit and leaves
         write_rejected high. The cover needs a commit on exactly that clock,
         which the closure test reaches by pacing SCK.
*/

property p_commit_at_saturation_accepted;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && dut_unlock_armed && (&dut_arm_timer)
                  && (|dut_temp_dirty) && !chk_reject)
        |=> !dut_write_rejected;

endproperty

a_commit_at_saturation_accepted: assert property (p_commit_at_saturation_accepted)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_commit_at_saturation_accepted: a keyed commit on the saturating clock was refused (write_rejected=%0b, dirty=%0h)",
      dut_write_rejected, $past(dut_temp_dirty)));

  end

c_commit_at_saturation: cover property (@(posedge clk) disable iff (!rst_n)
                          integrity_OK && dut_unlock_armed && (&dut_arm_timer)
                          && (|dut_temp_dirty) && !chk_reject);

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (clamps of trip_run, trip_ss, cycles_per_step, hiccup_base judged on the whole written value, not on its low bits)

// chk_raw_trip_run / chk_raw_trip_ss: the last byte the host wrote to 0x50 /
//                                     0x51 in the transaction in progress.
//                                     The staged byte is not a checker port,
//                                     so it is rebuilt from the write strobe.
logic [7:0] chk_raw_trip_run, chk_raw_trip_ss;

always_ff @(posedge clk) begin

  /*
  Purpose:
  ---
  Remember the raw byte written to TRIP_RUN (0x50) and TRIP_SS (0x51). Only
  read while the matching dirty bit is set, so its value outside a
  transaction does not matter. A write on the clock a transaction ends is not
  taken, as for chk_staged.
  */

  if (!rst_n) begin

    chk_raw_trip_run <= 8'h00;
    chk_raw_trip_ss  <= 8'h00;

  end else if (!(integrity_OK || txn_abort) && wr_en) begin

    if (addr == 7'h50) chk_raw_trip_run <= wdata;
    if (addr == 7'h51) chk_raw_trip_ss  <= wdata;

  end

end

// chk_*_clamped: the raw staged value saturated to the register's safe range,
//                judged on its full width
logic [31:0] chk_trip_run_clamped, chk_trip_ss_clamped, chk_cyc_clamped, chk_hiccup_clamped;

assign chk_trip_run_clamped = (32'(chk_raw_trip_run) < 32'd1)            ? 32'd1
                            : (32'(chk_raw_trip_run) > 32'(WINDOW_RUN))  ? 32'(WINDOW_RUN)
                            : 32'(chk_raw_trip_run);
assign chk_trip_ss_clamped  = (32'(chk_raw_trip_ss) < 32'd1)             ? 32'd1
                            : (32'(chk_raw_trip_ss) > 32'(WINDOW_SS))    ? 32'(WINDOW_SS)
                            : 32'(chk_raw_trip_ss);
assign chk_cyc_clamped      = (32'(dut_temp_cyc_step) < 32'd1)                       ? 32'd1
                            : (32'(dut_temp_cyc_step) > 32'(CYCLES_PER_STEP_MAX))    ? 32'(CYCLES_PER_STEP_MAX)
                            : 32'(dut_temp_cyc_step);
assign chk_hiccup_clamped   = (dut_temp_hiccup_full[23:0] < 24'(HICCUP_BASE_MIN_CLKS)) ? 32'(HICCUP_BASE_MIN_CLKS)
                            : (dut_temp_hiccup_full[23:0] > 24'(HICCUP_BASE_MAX_CLKS)) ? 32'(HICCUP_BASE_MAX_CLKS)
                            : 32'(dut_temp_hiccup_full[23:0]);

/*
Purpose: PAC(Property, Assertion, Cover) Group 1m (gap group 1, clamps of the
         narrow thresholds judged on the whole written value):
         An accepted commit of trip_run, trip_ss, cycles_per_step or
         hiccup_base takes the staged raw value saturated to the register's
         range, judged on every bit of the raw value: an over-range value
         saturates to the MAXIMUM even when its low bits (the ones that fit the
         register) are zero or small, and is never taken for a zero or
         below-minimum write. The antecedent is the contract's own accept
         decision (chk_reject low, the register written, all three hiccup bytes
         written). The covers need an over-range raw value whose truncated
         low bits are below the minimum, so a clamp that only looks at the
         truncated bits goes the wrong way.

         Limitation: p_trip_run_clamped_full_width,
         p_trip_ss_clamped_full_width, p_cyc_step_clamped_full_width,
         p_hiccup_clamped_full_width are two-edge properties guarded only by
         $past(rst_n). A reset pulse that falls wholly between the two edges
         returns the registers they read to their reset values with neither
         edge sampling rst_n low, so they fire on correct hardware there. They
         stay as written; group 54 in the RESET-PULSE GAPS section at the end
         of this file restates them so they hold across such a pulse.
*/

property p_trip_run_clamped_full_width;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && dut_temp_dirty[0] && !chk_reject)
        |=> (32'(trip_run) == $past(chk_trip_run_clamped));

endproperty

a_trip_run_clamped_full_width: assert property (p_trip_run_clamped_full_width)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_trip_run_clamped_full_width: trip_run=%0d, raw %0d clamps to %0d",
      trip_run, $past(chk_raw_trip_run), $past(chk_trip_run_clamped)));

  end

property p_trip_ss_clamped_full_width;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && dut_temp_dirty[1] && !chk_reject)
        |=> (32'(trip_ss) == $past(chk_trip_ss_clamped));

endproperty

a_trip_ss_clamped_full_width: assert property (p_trip_ss_clamped_full_width)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_trip_ss_clamped_full_width: trip_ss=%0d, raw %0d clamps to %0d",
      trip_ss, $past(chk_raw_trip_ss), $past(chk_trip_ss_clamped)));

  end

property p_cyc_step_clamped_full_width;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && dut_temp_dirty[7] && !chk_reject)
        |=> (32'(cycles_per_step) == $past(chk_cyc_clamped));

endproperty

a_cyc_step_clamped_full_width: assert property (p_cyc_step_clamped_full_width)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_cyc_step_clamped_full_width: cycles_per_step=%0d, raw %0d clamps to %0d",
      cycles_per_step, $past(dut_temp_cyc_step), $past(chk_cyc_clamped)));

  end

property p_hiccup_clamped_full_width;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && chk_hiccup_all && !chk_reject)
        |=> (32'(hiccup_base) == $past(chk_hiccup_clamped));

endproperty

a_hiccup_clamped_full_width: assert property (p_hiccup_clamped_full_width)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_hiccup_clamped_full_width: hiccup_base=%0d, raw %0d clamps to %0d",
      hiccup_base, $past(dut_temp_hiccup_full), $past(chk_hiccup_clamped)));

  end

c_trip_run_commit:       cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && dut_temp_dirty[0] && !chk_reject);
c_trip_run_over_low_zero: cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && dut_temp_dirty[0] && !chk_reject
                           && (32'(chk_raw_trip_run) > 32'(WINDOW_RUN))
                           && (TRIP_W'(chk_raw_trip_run) == '0));
c_trip_ss_commit:        cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && dut_temp_dirty[1] && !chk_reject);
c_trip_ss_over_low_zero: cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && dut_temp_dirty[1] && !chk_reject
                           && (32'(chk_raw_trip_ss) > 32'(WINDOW_SS))
                           && (TRIP_W'(chk_raw_trip_ss) == '0));
c_cyc_step_commit:       cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && dut_temp_dirty[7] && !chk_reject);
c_cyc_step_over_low_zero: cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && dut_temp_dirty[7] && !chk_reject
                           && (32'(dut_temp_cyc_step) > 32'(CYCLES_PER_STEP_MAX))
                           && (CYC_STEP_W'(dut_temp_cyc_step) == '0));
c_hiccup_commit:         cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && chk_hiccup_all && !chk_reject);
c_hiccup_over_low_small: cover property (@(posedge clk) disable iff (!rst_n)
                           integrity_OK && chk_hiccup_all && !chk_reject
                           && (dut_temp_hiccup_full[23:0] > 24'(HICCUP_BASE_MAX_CLKS))
                           && (HICCUP_BASE_W'(dut_temp_hiccup_full) < HICCUP_BASE_W'(HICCUP_BASE_MIN_CLKS)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

// Gap closure: groups 1 of the reg_file gap decisions (reg_file.922.AIM.520: the arm timer wraps, so a key re-armed on the saturating clock starts a fresh timeout)

/*
Purpose: PAC(Property, Assertion, Cover) Group 1z (gap group 1, a key re-armed
         on the clock the arm timer saturates gets a fresh timer):
         A write strobe of DISABLE_KEY_ID to 0x40 or of WRITE_ACCESS_KEY_ID to
         0x4F on a clock with a key armed and the timer at all ones, with no
         end pulse, leaves the timer short of all ones on the next clock. The
         timer wraps (or restarts) there; a timer that holds at all ones would
         show the re-armed key as already expired and lapse it one clock later.
         Existing group 1x/1y only look at the key on the very next clock, where
         the key still stands either way. The covers need each key written on
         the saturating clock.
*/

property p_rearm_at_saturation_fresh_timer;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && chk_arm_armed && (&dut_arm_timer)
                  && (((addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID))
                   || ((addr == ADDR_WRITE_KEY)   && (wdata == WRITE_ACCESS_KEY_ID)))
                  && !integrity_OK && !txn_abort)
        |=> !(&dut_arm_timer);

endproperty

a_rearm_at_saturation_fresh_timer: assert property (p_rearm_at_saturation_fresh_timer)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_rearm_at_saturation_fresh_timer: key re-armed on the saturating clock but the arm timer is still %0h (armed=%0b/%0b)",
      dut_arm_timer, dut_disable_armed, dut_unlock_armed));

  end

c_rearm_at_saturation_disable_key: cover property (@(posedge clk) disable iff (!rst_n)
                                     wr_en && chk_arm_armed && (&dut_arm_timer)
                                     && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                                     && !integrity_OK && !txn_abort);
c_rearm_at_saturation_write_key:   cover property (@(posedge clk) disable iff (!rst_n)
                                     wr_en && chk_arm_armed && (&dut_arm_timer)
                                     && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                                     && !integrity_OK && !txn_abort);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M178, M182, M346, M529, M540, M542, M571, M572, M976
         (judged intended) of the reg_file trace-mining run
         2026-12-23_123417_mine_traces (make mine), by the mine_traces task,
         passed by its gate: lint clean, the module's testbench passing on the
         real RTL, every cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (trace-mined candidate M178 of
         run 2026-12-23_123417_mine_traces):
         A pending enable or disable value exists only with its pending flag: a
         CONTROL write sets en_pending and en_pending_val on the same edge, and
         every frame end clears both, so en_pending_val is never high alone.
*/

// mined: implies `en_pending_val -> en_pending`, support 158828 (antecedent
// held on testbench 1654, shadow 61233, shadow_r2 95841, testbench_s2 100
// clocks)

property p_pending_value_needs_pending;

  @(posedge clk) disable iff (!rst_n)
    dut_en_pending_val |-> dut_en_pending;

endproperty

a_pending_value_needs_pending: assert property (p_pending_value_needs_pending)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pending_value_needs_pending: en_pending_val high with no change pending"));

  end

c_pending_value_needs_pending: cover property (@(posedge clk) disable iff (!rst_n)
  dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M182
         of run 2026-12-23_123417_mine_traces):
         CONTROL bit 3 says the watchdog re-enabled the converter: wd_restored
         rises only with spi_enable on an expiry, and the committed disable
         that takes spi_enable down clears it on the same edge, so wd_restored
         is never high while spi_enable is low.
*/

// mined: implies `wd_restored -> spi_enable`, support 88097 (antecedent held
// on testbench 78879, shadow 5389, shadow_r2 3829, testbench_s2 0 clocks)

property p_restored_means_enabled;

  @(posedge clk) disable iff (!rst_n)
    dut_wd_restored |-> spi_enable;

endproperty

a_restored_means_enabled: assert property (p_restored_means_enabled)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_restored_means_enabled: wd_restored high while the host veto holds spi_enable low"));

  end

c_restored_means_enabled: cover property (@(posedge clk) disable iff (!rst_n)
  dut_wd_restored);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M346
         of run 2026-12-23_123417_mine_traces):
         Whenever the bus-silence watchdog expires the converter is re-enabled
         on the next clock, whatever else happens on that clock - a committed
         keyed disable included, which the watchdog overrides by the header's
         order of precedence (pending value, then watchdog, then switch).
*/

// mined: next `wd_expired |=> spi_enable`, support 11 (antecedent held on
// testbench 7, shadow 2, shadow_r2 2, testbench_s2 0 clocks)

property p_watchdog_always_enables;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && chk_wd_expired |=> spi_enable;

endproperty

a_watchdog_always_enables: assert property (p_watchdog_always_enables)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_watchdog_always_enables: the watchdog expired and spi_enable is still low on the next clock"));

  end

c_watchdog_always_enables: cover property (@(posedge clk) disable iff (!rst_n)
  chk_wd_expired && integrity_OK && dut_en_pending && !dut_en_pending_val);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 12 (trace-mined candidate M529
         of run 2026-12-23_123417_mine_traces):
         The staged CYC_PER_STEP byte is written only by a data strobe: with
         wr_en low it holds on the next clock, so what commits is what the host
         wrote.

         Limitation: p_staged_cyc_step_moves_only_on_strobe is a two-edge
         property guarded only by $past(rst_n). A reset pulse that falls wholly
         between the two edges returns the registers it reads to their reset
         values with neither edge sampling rst_n low, so it fires on correct
         hardware there. It stays as written; group 55 in the RESET-PULSE GAPS
         section at the end of this file restates it so it holds across such a
         pulse.
*/

// mined: changes_only_when `temp_cyc_step changes only on the clock after
// wr_en`, support 891 (tested on testbench 1011189, shadow 159879, shadow_r2
// 255776, testbench_s2 316694 clocks)

property p_staged_cyc_step_moves_only_on_strobe;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en |=> $stable(dut_temp_cyc_step);

endproperty

a_staged_cyc_step_moves_only_on_strobe: assert property (p_staged_cyc_step_moves_only_on_strobe)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_cyc_step_moves_only_on_strobe: temp_cyc_step changed with no data strobe on the clock before"));

  end

c_staged_cyc_step_moves_only_on_strobe: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_cyc_step));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M540
         of run 2026-12-23_123417_mine_traces):
         The three staged HICCUP bytes are written only by data strobes: with
         wr_en low they hold on the next clock, so the commit clamps what the
         host wrote.

         Limitation: p_staged_hiccup_moves_only_on_strobe is a two-edge
         property guarded only by $past(rst_n). A reset pulse that falls wholly
         between the two edges returns the registers it reads to their reset
         values with neither edge sampling rst_n low, so it fires on correct
         hardware there. It stays as written; group 56 in the RESET-PULSE GAPS
         section at the end of this file restates it so it holds across such a
         pulse.
*/

// mined: changes_only_when `temp_hiccup_full changes only on the clock after
// wr_en`, support 1033 (tested on testbench 1011189, shadow 159879, shadow_r2
// 255776, testbench_s2 316694 clocks)

property p_staged_hiccup_moves_only_on_strobe;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en |=> $stable(dut_temp_hiccup_full);

endproperty

a_staged_hiccup_moves_only_on_strobe: assert property (p_staged_hiccup_moves_only_on_strobe)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_hiccup_moves_only_on_strobe: the staged HICCUP bytes changed with no data strobe on the clock before"));

  end

c_staged_hiccup_moves_only_on_strobe: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_hiccup_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14 (trace-mined candidate M542
         of run 2026-12-23_123417_mine_traces):
         The three staged CLEAN_RUN bytes are written only by data strobes:
         with wr_en low they hold on the next clock, so the commit clamps what
         the host wrote.

         Limitation: p_staged_clean_run_moves_only_on_strobe is a two-edge
         property guarded only by $past(rst_n). A reset pulse that falls wholly
         between the two edges returns the registers it reads to their reset
         values with neither edge sampling rst_n low, so it fires on correct
         hardware there. It stays as written; group 57 in the RESET-PULSE GAPS
         section at the end of this file restates it so it holds across such a
         pulse.
*/

// mined: changes_only_when `temp_clean_full changes only on the clock after
// wr_en`, support 1002 (tested on testbench 1011189, shadow 159879, shadow_r2
// 255776, testbench_s2 316694 clocks)

property p_staged_clean_run_moves_only_on_strobe;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en |=> $stable(dut_temp_clean_full);

endproperty

a_staged_clean_run_moves_only_on_strobe: assert property (p_staged_clean_run_moves_only_on_strobe)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_clean_run_moves_only_on_strobe: the staged CLEAN_RUN bytes changed with no data strobe on the clock before"));

  end

c_staged_clean_run_moves_only_on_strobe: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_clean_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15 (trace-mined candidate M571
         of run 2026-12-23_123417_mine_traces):
         A change of the staged HICCUP bytes always comes with a HICCUP dirty
         bit, set by the same strobe, so the all-three-bytes rule and the
         commit see every staged byte.

         Limitation: p_staged_hiccup_change_is_marked is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 58 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

// mined: changes_with `temp_hiccup_full changes only on a clock where
// hiccup_any`, support 1033 (tested on testbench 1011189, shadow 159879,
// shadow_r2 255776, testbench_s2 316694 clocks); restated: restated:
// hiccup_any as (|(dut_temp_dirty[6:4])) (hiccup_any defined by its RTL
// expression, confirmed on every trace)

property p_staged_hiccup_change_is_marked;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $changed(dut_temp_hiccup_full)) |-> (|(dut_temp_dirty[6:4]));

endproperty

a_staged_hiccup_change_is_marked: assert property (p_staged_hiccup_change_is_marked)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_hiccup_change_is_marked: the staged HICCUP bytes changed with no HICCUP dirty bit set"));

  end

c_staged_hiccup_change_is_marked: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_hiccup_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16 (trace-mined candidate M572
         of run 2026-12-23_123417_mine_traces):
         A change of the staged CLEAN_RUN bytes always comes with a CLEAN_RUN
         dirty bit, set by the same strobe, so the all-three-bytes rule and the
         commit see every staged byte.

         Limitation: p_staged_clean_run_change_is_marked is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 59 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

// mined: changes_with `temp_clean_full changes only on a clock where
// clean_any`, support 1002 (tested on testbench 1011189, shadow 159879,
// shadow_r2 255776, testbench_s2 316694 clocks); restated: restated: clean_any
// as (|(dut_temp_dirty[10:8])) (clean_any defined by its RTL expression,
// confirmed on every trace)

property p_staged_clean_run_change_is_marked;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && $changed(dut_temp_clean_full)) |-> (|(dut_temp_dirty[10:8]));

endproperty

a_staged_clean_run_change_is_marked: assert property (p_staged_clean_run_change_is_marked)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_clean_run_change_is_marked: the staged CLEAN_RUN bytes changed with no CLEAN_RUN dirty bit set"));

  end

c_staged_clean_run_change_is_marked: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && $changed(dut_temp_clean_full));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 17 (trace-mined candidate M976
         of run 2026-12-23_123417_mine_traces):
         While the converter is enabled the watchdog mark follows the
         millisecond counter on every clock, so a veto's 5000 ms timeout is
         measured from the moment the veto is applied.

         Limitation: p_mark_follows_time_while_enabled is a two-edge property
         guarded only by $past(rst_n). A reset pulse that falls wholly between
         the two edges returns the registers it reads to their reset values
         with neither edge sampling rst_n low, so it fires on correct hardware
         there. It stays as written; group 60 in the RESET-PULSE GAPS section
         at the end of this file restates it so it holds across such a pulse.
*/

// mined: cond_load `spi_enable |=> wd_mark == $past(timestamp_ms)`, support
// 1529968 (tested on testbench 799029, shadow 159713, shadow_r2 254533,
// testbench_s2 316693 clocks)

property p_mark_follows_time_while_enabled;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && spi_enable |=> (dut_wd_mark == $past(timestamp_ms));

endproperty

a_mark_follows_time_while_enabled: assert property (p_mark_follows_time_while_enabled)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_mark_follows_time_while_enabled: wd_mark did not take timestamp_ms while spi_enable was high"));

  end

c_mark_follows_time_while_enabled: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && spi_enable && $changed(timestamp_ms));

/*
////////////////////////////////////////////////////////////////////////////////
*/



/*
////////////////////////////////////////////////////////////////////////////////

Section: RESET-PULSE GAPS
         Owner decision: two-edge checks, models and reset values that hold
         across a reset pulse that starts and ends between two clock edges.
         The DUT sees such a pulse - every register resets asynchronously:
         the thresholds to their package defaults, spi_enable high, wd_restored
         low, the keys, the pending CONTROL and SCRATCH changes, the staging
         bank, the arm timer, the snapshot, the watchdog mark, SCRATCH and the
         bus-error count to zero - but neither edge does, so $past(rst_n) and
         disable iff miss it. Every two-edge property whose consequent a reset
         value can break then fires on correct hardware; the groups below
         restate each of them with the consequent gated on out_of_reset (for
         a |=> property), or with out_of_reset added to the antecedent (for a
         |-> property that reaches one edge back), their own guards kept.
         Three checker models, chk_staged and chk_scr_seen / chk_scr_val,
         have only a clocked reset and keep their state across a pulse the DUT
         restarts on; their groups below read copies with an asynchronous
         reset. Group 1 and group 2a (the snapshot) check the reset values only
         while an edge samples rst_n low; the last group below checks them on
         the first edge after any reset, sampled or not.

         Safe as written, and why: the one-edge claims (groups 3, 7's read
         mux, 1a to 1c, 1e to 1h, 9, 10); the claims a reset value satisfies
         (no stray state after a transaction, keys that only fall or are
         cleared, spi_enable high after a switch rise or a watchdog expiry,
         wd_restored low after a host disable, an idle arm timer, a rejection
         that is not raised, a timer short of saturation); the claims whose
         antecedent a reset value makes false (a key, wd_restored or the
         pending disable rising, spi_enable falling - none can on the edge
         after a pulse); group 1d, whose consequent the DUT drives from the
         same terms as its antecedent, so the stale chk_in_first_byte it
         reads cannot make it fail; and chk_raw_trip_run / chk_raw_trip_ss,
         read only while the dirty bit that the same write strobe sets is
         high. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// out_of_reset: low from an asynchronous reset until the first clock edge with
//               rst_n high. Entering edge k it reads 1 only if no reset was
//               seen since edge k-1, and rst_n was high at edge k-1, so it
//               gates every claim that reaches one edge back or forward -
//               $past(rst_n) and disable iff see only the edges, and miss a
//               reset pulse that falls between two.
// chk_staged_ar: chk_staged again, with an asynchronous reset
// chk_scr_seen_ar / chk_scr_val_ar: chk_scr_seen / chk_scr_val again, with
//               an asynchronous reset
logic        out_of_reset;
logic [10:0] chk_staged_ar;
logic        chk_scr_seen_ar;
logic [7:0]  chk_scr_val_ar;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  The checker's own reset tracker, and copies of the chk_staged and
  chk_scr_seen / chk_scr_val models that step exactly as theirs do but are
  cleared asynchronously, so a reset pulse between two edges clears them as
  it clears the DUT's staging bank and pending SCRATCH write.
  */

  if (!rst_n) begin

    out_of_reset    <= 1'b0;
    chk_staged_ar   <= '0;
    chk_scr_seen_ar <= 1'b0;
    chk_scr_val_ar  <= 8'h00;

  end

  else begin

    out_of_reset <= 1'b1;

    if (integrity_OK || txn_abort) begin

      chk_staged_ar   <= '0;
      chk_scr_seen_ar <= 1'b0;
      chk_scr_val_ar  <= 8'h00;

    end

    else if (wr_en) begin

      for (int i = 0; i < 11; i++) begin

        if (addr == (7'h50 + 7'(i))) chk_staged_ar[i] <= 1'b1;

      end

      if (addr == ADDR_SCRATCH) begin

        chk_scr_seen_ar <= 1'b1;
        chk_scr_val_ar  <= wdata;

      end

    end

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 18:
         GROUP 2, ACROSS A RESET PULSE. Group 2's claim
         p_live_regs_move_only_on_commit restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_commit of group 2 with out_of_reset high.
*/

property p_live_regs_move_only_on_commit_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !integrity_OK)
      |=> (out_of_reset -> ($stable({trip_run, trip_ss, max_strikes, max_on_limit,
                       hiccup_base, cycles_per_step, clean_run_target, dut_scratch_r})));

endproperty

a_live_regs_move_only_on_commit_across_reset: assert property (p_live_regs_move_only_on_commit_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_live_regs_move_only_on_commit_across_reset: a live register changed with no integrity_OK (trip_run %0d->%0d, scratch %0h->%0h)",
      $past(trip_run), trip_run, $past(dut_scratch_r), dut_scratch_r));

  end

c_commit_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (integrity_OK));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 19:
         GROUP 4, ACROSS A RESET PULSE. Group 4's claims p_no_key_no_change,
         p_off_only_registers, p_multibyte_whole_or_nothing,
         p_only_written_thresholds_change, p_rejected_commit_changes_nothing,
         p_write_rejected_only_at_threshold_commit,
         p_write_rejected_matches_decision restated so they hold across a reset
         pulse that falls wholly between two edges, which returns the registers
         they read to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_threshold_accepted of group 4 with out_of_reset high.
*/

property p_no_key_no_change_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && !dut_unlock_armed)
      |=> (out_of_reset -> ($stable({trip_run, trip_ss, max_strikes, max_on_limit,
                       hiccup_base, cycles_per_step, clean_run_target})));

endproperty

a_no_key_no_change_across_reset: assert property (p_no_key_no_change_across_reset)
  else begin

    sva_pkg::note_failure("a_no_key_no_change_across_reset: a threshold changed at a commit without the write key");

  end

property p_off_only_registers_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && !chk_off_ok)
      |=> (out_of_reset -> ($stable({hiccup_base, cycles_per_step, clean_run_target})));

endproperty

a_off_only_registers_across_reset: assert property (p_off_only_registers_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_off_only_registers_across_reset: an S_OFF-only threshold changed in state %0d", $past(sup_state)));

  end

property p_multibyte_whole_or_nothing_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK)
      |=> (out_of_reset -> ((($past(chk_hiccup_all) || $stable(hiccup_base))
            && ($past(chk_clean_all)  || $stable(clean_run_target)))));

endproperty

a_multibyte_whole_or_nothing_across_reset: assert property (p_multibyte_whole_or_nothing_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_multibyte_whole_or_nothing_across_reset: a multi-byte threshold changed from a partial write (dirty=%0h)",
      $past(dut_temp_dirty)));

  end

property p_only_written_thresholds_change_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK)
      |=> (out_of_reset -> ((($past(dut_temp_dirty[0]) || $stable(trip_run))
            && ($past(dut_temp_dirty[1]) || $stable(trip_ss))
            && ($past(dut_temp_dirty[2]) || $stable(max_strikes))
            && ($past(dut_temp_dirty[3]) || $stable(max_on_limit))
            && ($past(dut_temp_dirty[7]) || $stable(cycles_per_step))
            && ($past(chk_hiccup_any)    || $stable(hiccup_base))
            && ($past(chk_clean_any)     || $stable(clean_run_target)))));

endproperty

a_only_written_thresholds_change_across_reset: assert property (p_only_written_thresholds_change_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_only_written_thresholds_change_across_reset: an unwritten threshold changed at a commit (dirty=%0h)",
      $past(dut_temp_dirty)));

  end

property p_rejected_commit_changes_nothing_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && (|dut_temp_dirty) && chk_reject)
      |=> (out_of_reset -> ($stable({trip_run, trip_ss, max_strikes, max_on_limit,
                       hiccup_base, cycles_per_step, clean_run_target})));

endproperty

a_rejected_commit_changes_nothing_across_reset: assert property (p_rejected_commit_changes_nothing_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_rejected_commit_changes_nothing_across_reset: a rejected commit changed a threshold (dirty=%0h key=%0b state=%0d)",
      $past(dut_temp_dirty), $past(dut_unlock_armed), $past(sup_state)));

  end

property p_write_rejected_only_at_threshold_commit_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !(integrity_OK && (|dut_temp_dirty)))
      |=> (out_of_reset -> ($stable(dut_write_rejected)));

endproperty

a_write_rejected_only_at_threshold_commit_across_reset: assert property (p_write_rejected_only_at_threshold_commit_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_rejected_only_at_threshold_commit_across_reset: write_rejected went %0b -> %0b outside a threshold commit",
      $past(dut_write_rejected), dut_write_rejected));

  end

property p_write_rejected_matches_decision_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && (|dut_temp_dirty))
      |=> (out_of_reset -> ((dut_write_rejected == $past(chk_reject))));

endproperty

a_write_rejected_matches_decision_across_reset: assert property (p_write_rejected_matches_decision_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_rejected_matches_decision_across_reset: write_rejected=%0b, contract says %0b (dirty=%0h key=%0b state=%0d)",
      dut_write_rejected, $past(chk_reject), $past(dut_temp_dirty), $past(dut_unlock_armed), $past(sup_state)));

  end

c_threshold_accepted_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (integrity_OK && (|dut_temp_dirty) && !chk_reject));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 20:
         GROUP 5, ACROSS A RESET PULSE. Group 5's claims
         p_disable_key_falls_known_ways, p_unlock_key_falls_known_ways,
         p_enable_moves_known_ways restated so they hold across a reset pulse
         that falls wholly between two edges, which returns the registers they
         read to their reset values with neither edge sampling rst_n low. Each
         |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Each |->
         claim that reaches one edge back has out_of_reset added to its
         antecedent, so the edge after such a pulse is not judged against the
         edge before it. Cover: c_disable_armed of group 5 with out_of_reset
         high.
*/

property p_disable_key_falls_known_ways_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && (($past(rst_n) && $fell(dut_disable_armed))))
      |-> $past(integrity_OK || txn_abort || (&dut_arm_timer)
                    || (wr_en && ((addr == ADDR_CONTROL) || (addr == ADDR_DISABLE_KEY))));

endproperty

a_disable_key_falls_known_ways_across_reset: assert property (p_disable_key_falls_known_ways_across_reset)
  else begin

    sva_pkg::note_failure("a_disable_key_falls_known_ways_across_reset: disable_armed cleared by something outside the contract");

  end

property p_unlock_key_falls_known_ways_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && (($past(rst_n) && $fell(dut_unlock_armed))))
      |-> $past(integrity_OK || txn_abort || (&dut_arm_timer)
                    || (wr_en && (addr == ADDR_WRITE_KEY)));

endproperty

a_unlock_key_falls_known_ways_across_reset: assert property (p_unlock_key_falls_known_ways_across_reset)
  else begin

    sva_pkg::note_failure("a_unlock_key_falls_known_ways_across_reset: unlock_armed cleared by something outside the contract");

  end

property p_enable_moves_known_ways_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !(integrity_OK && dut_en_pending) && !chk_wd_expired && !en_switch_rise)
      |=> (out_of_reset -> ($stable(spi_enable)));

endproperty

a_enable_moves_known_ways_across_reset: assert property (p_enable_moves_known_ways_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_enable_moves_known_ways_across_reset: spi_enable went %0b -> %0b with no commit, watchdog or switch",
      $past(spi_enable), spi_enable));

  end

c_disable_armed_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ($rose(dut_disable_armed)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 21:
         GROUP 6, ACROSS A RESET PULSE. Group 6's claims p_watchdog_restores,
         p_wd_restored_falls_only_on_host_disable,
         p_veto_mark_moves_only_on_write restated so they hold across a reset
         pulse that falls wholly between two edges, which returns the registers
         they read to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Each |->
         claim that reaches one edge back has out_of_reset added to its
         antecedent, so the edge after such a pulse is not judged against the
         edge before it. Cover: c_wd_expired of group 6 with out_of_reset high.
*/

property p_watchdog_restores_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK)
      |=> (out_of_reset -> ((spi_enable && dut_wd_restored)));

endproperty

a_watchdog_restores_across_reset: assert property (p_watchdog_restores_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_across_reset: veto expired but en=%0b restored=%0b", spi_enable, dut_wd_restored));

  end

property p_wd_restored_falls_only_on_host_disable_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && (($past(rst_n) && $fell(dut_wd_restored))))
      |-> $past(integrity_OK && dut_en_pending && !dut_en_pending_val);

endproperty

a_wd_restored_falls_only_on_host_disable_across_reset: assert property (p_wd_restored_falls_only_on_host_disable_across_reset)
  else begin

    sva_pkg::note_failure("a_wd_restored_falls_only_on_host_disable_across_reset: wd_restored cleared without a host disable");

  end

property p_veto_mark_moves_only_on_write_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !spi_enable && !integrity_OK)
      |=> (out_of_reset -> ($stable(dut_wd_mark)));

endproperty

a_veto_mark_moves_only_on_write_across_reset: assert property (p_veto_mark_moves_only_on_write_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_veto_mark_moves_only_on_write_across_reset: wd_mark moved %0d -> %0d while the veto was held, with no write",
      $past(dut_wd_mark), dut_wd_mark));

  end

c_wd_expired_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_wd_expired));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 22:
         GROUP 7, ACROSS A RESET PULSE. Group 7's claims
         p_snapshot_moves_only_on_rd_first, p_snapshot_takes_live_time restated
         so they hold across a reset pulse that falls wholly between two edges,
         which returns the registers they read to their reset values with
         neither edge sampling rst_n low. Each |=> claim keeps its antecedent
         and has its consequent gated on out_of_reset, which reads 0 on the
         edge after such a pulse. Cover: c_unmapped_read of group 7 with
         out_of_reset high.
*/

property p_snapshot_moves_only_on_rd_first_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !rd_first)
      |=> (out_of_reset -> ($stable(dut_timestamp_snap)));

endproperty

a_snapshot_moves_only_on_rd_first_across_reset: assert property (p_snapshot_moves_only_on_rd_first_across_reset)
  else begin

    sva_pkg::note_failure("a_snapshot_moves_only_on_rd_first_across_reset: timestamp_snap changed without rd_first");

  end

property p_snapshot_takes_live_time_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && rd_first)
      |=> (out_of_reset -> ((dut_timestamp_snap == $past(timestamp_ms))));

endproperty

a_snapshot_takes_live_time_across_reset: assert property (p_snapshot_takes_live_time_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_snapshot_takes_live_time_across_reset: snapshot %0d, counter was %0d", dut_timestamp_snap, $past(timestamp_ms)));

  end

c_unmapped_read_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (rd_byte_done && !chk_addr_mapped));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 23:
         GROUP 8, ACROSS A RESET PULSE. Group 8's claims
         p_bus_err_moves_only_on_abort, p_bus_err_counts_one,
         p_bus_err_saturates restated so they hold across a reset pulse that
         falls wholly between two edges, which returns the registers they read
         to their reset values with neither edge sampling rst_n low. Each |=>
         claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_bus_err_counted of group 8 with out_of_reset high.
*/

property p_bus_err_moves_only_on_abort_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !txn_abort)
      |=> (out_of_reset -> ($stable(dut_bus_err_count)));

endproperty

a_bus_err_moves_only_on_abort_across_reset: assert property (p_bus_err_moves_only_on_abort_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_bus_err_moves_only_on_abort_across_reset: count went %0d -> %0d with no txn_abort",
      $past(dut_bus_err_count), dut_bus_err_count));

  end

property p_bus_err_counts_one_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && txn_abort && (dut_bus_err_count != 16'hFFFF))
      |=> (out_of_reset -> ((dut_bus_err_count == ($past(dut_bus_err_count) + 16'd1))));

endproperty

a_bus_err_counts_one_across_reset: assert property (p_bus_err_counts_one_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_bus_err_counts_one_across_reset: count went %0d -> %0d on one txn_abort",
      $past(dut_bus_err_count), dut_bus_err_count));

  end

property p_bus_err_saturates_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && txn_abort && (dut_bus_err_count == 16'hFFFF))
      |=> (out_of_reset -> ((dut_bus_err_count == 16'hFFFF)));

endproperty

a_bus_err_saturates_across_reset: assert property (p_bus_err_saturates_across_reset)
  else begin

    sva_pkg::note_failure($sformatf("a_bus_err_saturates_across_reset: count wrapped to %0d", dut_bus_err_count));

  end

c_bus_err_counted_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 24:
         GROUP 2B, ACROSS A RESET PULSE. Group 2b's claim
         p_watchdog_restores_on_write_clock restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_wd_expired_on_write_clock of group 2b with out_of_reset high.
*/

property p_watchdog_restores_on_write_clock_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && integrity_OK && !dut_en_pending)
      |=> (out_of_reset -> ((spi_enable && dut_wd_restored)));

endproperty

a_watchdog_restores_on_write_clock_across_reset: assert property (p_watchdog_restores_on_write_clock_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_on_write_clock_across_reset: veto expired on the clock of a valid write but en=%0b restored=%0b",
      spi_enable, dut_wd_restored));

  end

c_wd_expired_on_write_clock_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_wd_expired && integrity_OK && !dut_en_pending));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 25:
         GROUP 2D, ACROSS A RESET PULSE. Group 2d's claim p_veto_write_remarks
         restated so it holds across a reset pulse that falls wholly between
         two edges, which returns the registers it reads to their reset values
         with neither edge sampling rst_n low. Each |=> claim keeps its
         antecedent and has its consequent gated on out_of_reset, which reads 0
         on the edge after such a pulse. Cover: c_veto_write_stale_mark of
         group 2d with out_of_reset high.
*/

property p_veto_write_remarks_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && !spi_enable && integrity_OK && !chk_wd_expired)
      |=> (out_of_reset -> ((dut_wd_mark == $past(timestamp_ms))));

endproperty

a_veto_write_remarks_across_reset: assert property (p_veto_write_remarks_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_veto_write_remarks_across_reset: valid write under the veto, wd_mark=%0d, counter was %0d",
      dut_wd_mark, $past(timestamp_ms)));

  end

c_veto_write_stale_mark_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (!spi_enable && integrity_OK && !chk_wd_expired &&
    (dut_wd_mark != timestamp_ms)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 26:
         GROUP 2F, ACROSS A RESET PULSE. Group 2f's claim
         p_watchdog_restores_key_armed restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_wd_expired_disable_key_armed of group 2f with out_of_reset high.
*/

property p_watchdog_restores_key_armed_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK && (dut_disable_armed || dut_unlock_armed))
      |=> (out_of_reset -> ((spi_enable && dut_wd_restored)));

endproperty

a_watchdog_restores_key_armed_across_reset: assert property (p_watchdog_restores_key_armed_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_key_armed_across_reset: veto expired with a key armed (%0b/%0b) but en=%0b restored=%0b",
      dut_disable_armed, dut_unlock_armed, spi_enable, dut_wd_restored));

  end

c_wd_expired_disable_key_armed_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_wd_expired && !integrity_OK && dut_disable_armed));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 27:
         GROUP 2G, ACROSS A RESET PULSE. Group 2g's claim
         p_watchdog_restores_on_abort_clock restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_wd_expired_on_abort_clock of group 2g with out_of_reset high.
*/

property p_watchdog_restores_on_abort_clock_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && txn_abort)
      |=> (out_of_reset -> ((spi_enable && dut_wd_restored)));

endproperty

a_watchdog_restores_on_abort_clock_across_reset: assert property (p_watchdog_restores_on_abort_clock_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_on_abort_clock_across_reset: veto expired on the clock of an abort but en=%0b restored=%0b",
      spi_enable, dut_wd_restored));

  end

c_wd_expired_on_abort_clock_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_wd_expired && txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 28:
         GROUP 2H, ACROSS A RESET PULSE. Group 2h's claim
         p_watchdog_restores_on_enable_commit restated so it holds across a
         reset pulse that falls wholly between two edges, which returns the
         registers it reads to their reset values with neither edge sampling
         rst_n low. Each |=> claim keeps its antecedent and has its consequent
         gated on out_of_reset, which reads 0 on the edge after such a pulse.
         Cover: c_wd_expired_on_enable_commit of group 2h with out_of_reset
         high.
*/

property p_watchdog_restores_on_enable_commit_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && integrity_OK && dut_en_pending && dut_en_pending_val)
      |=> (out_of_reset -> ((spi_enable && dut_wd_restored)));

endproperty

a_watchdog_restores_on_enable_commit_across_reset: assert property (p_watchdog_restores_on_enable_commit_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_watchdog_restores_on_enable_commit_across_reset: veto expired on the clock an enable committed but en=%0b restored=%0b",
      spi_enable, dut_wd_restored));

  end

c_wd_expired_on_enable_commit_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_wd_expired && integrity_OK && dut_en_pending &&
    dut_en_pending_val));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 29:
         GROUP 2J, ACROSS A RESET PULSE. Group 2j's claim
         p_wd_release_keeps_pending_state restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_wd_release_en_pending of group 2j with out_of_reset high.
*/

property p_wd_release_keeps_pending_state_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                  && !(&dut_arm_timer))
      |=> (out_of_reset -> (((dut_en_pending    == $past(dut_en_pending))
            && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val)))
            && (dut_scratch_pending == $past(dut_scratch_pending))
            && (dut_disable_armed   == $past(dut_disable_armed))
            && (dut_unlock_armed    == $past(dut_unlock_armed)))));

endproperty

a_wd_release_keeps_pending_state_across_reset: assert property (p_wd_release_keeps_pending_state_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_wd_release_keeps_pending_state_across_reset: watchdog release changed pending state (en_pending %0b->%0b, scratch_pending %0b->%0b, armed %0b/%0b -> %0b/%0b)",
      $past(dut_en_pending), dut_en_pending, $past(dut_scratch_pending), dut_scratch_pending,
      $past(dut_disable_armed), $past(dut_unlock_armed), dut_disable_armed, dut_unlock_armed));

  end

c_wd_release_en_pending_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
    && !(&dut_arm_timer) && dut_en_pending));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 30:
         GROUP 2K, ACROSS A RESET PULSE. Group 2k's claim
         p_wd_release_keeps_arm_timer restated so it holds across a reset pulse
         that falls wholly between two edges, which returns the registers it
         reads to their reset values with neither edge sampling rst_n low. Each
         |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_wd_release_timer_running of group 2k with out_of_reset high.
*/

property p_wd_release_keeps_arm_timer_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
                  && (dut_disable_armed || dut_unlock_armed)
                  && (dut_arm_timer != '0) && !(&dut_arm_timer))
      |=> (out_of_reset -> ((dut_arm_timer != '0)));

endproperty

a_wd_release_keeps_arm_timer_across_reset: assert property (p_wd_release_keeps_arm_timer_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_wd_release_keeps_arm_timer_across_reset: arm timer went from %0d to %0d at the watchdog release",
      $past(dut_arm_timer), dut_arm_timer));

  end

c_wd_release_timer_running_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_wd_expired && !integrity_OK && !txn_abort && !wr_en
    && (dut_disable_armed || dut_unlock_armed) && (dut_arm_timer != '0) &&
    !(&dut_arm_timer)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 31:
         GROUP 1I, ACROSS A RESET PULSE. Group 1i's claim p_clean_run_clamped
         restated so it holds across a reset pulse that falls wholly between
         two edges, which returns the registers it reads to their reset values
         with neither edge sampling rst_n low. Each |=> claim keeps its
         antecedent and has its consequent gated on out_of_reset, which reads 0
         on the edge after such a pulse. Cover: c_clean_commit_accepted of
         group 1i with out_of_reset high.
*/

property p_clean_run_clamped_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && chk_clean_all && !chk_reject)
      |=> (out_of_reset -> ((24'(clean_run_target) == $past(chk_clean_clamped))));

endproperty

a_clean_run_clamped_across_reset: assert property (p_clean_run_clamped_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_clean_run_clamped_across_reset: clean_run_target=%0d, staged raw %0d clamps to %0d",
      clean_run_target, $past(dut_temp_clean_full), $past(chk_clean_clamped)));

  end

c_clean_commit_accepted_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (integrity_OK && chk_clean_all && !chk_reject));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 32:
         GROUP 2A, ACROSS A RESET PULSE. Group 2a's claim
         p_dirty_is_what_was_written restated so it holds across a reset pulse
         that falls wholly between two edges, which returns the registers it
         reads to their reset values with neither edge sampling rst_n low. The
         plain invariant needs no gate: the model it reads now resets as the
         DUT does, so both read zero on the edge after a pulse.
         p_dirty_is_what_was_written reads the asynchronously reset model above
         (chk_staged_ar) in place of the clocked one, which keeps its state
         across a pulse the DUT restarts on. Cover: c_staged_trip_ss_alone of
         group 2a with out_of_reset high.
*/

property p_dirty_is_what_was_written_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (dut_temp_dirty == chk_staged_ar);

endproperty

a_dirty_is_what_was_written_across_reset: assert property (p_dirty_is_what_was_written_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_dirty_is_what_was_written_across_reset: dirty bits %0b, bytes written %0b", dut_temp_dirty, chk_staged_ar));

  end

c_staged_trip_ss_alone_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ((integrity_OK || txn_abort) && (chk_staged ==
    11'b000_0000_0010)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 33:
         GROUP 1M, ACROSS A RESET PULSE. Group 1m's claim
         p_arm_timer_counts_while_armed restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_arm_counts_veto of group 1m with out_of_reset high.
*/

property p_arm_timer_counts_while_armed_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_arm_armed && $past(chk_arm_armed) && !(&dut_arm_timer)
                  && !chk_arm_key_write && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_arm_timer == ($past(dut_arm_timer) + ARM_TIMEOUT_W'(1)))));

endproperty

a_arm_timer_counts_while_armed_across_reset: assert property (p_arm_timer_counts_while_armed_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_arm_timer_counts_while_armed_across_reset: arm timer went %0d -> %0d with a key armed (disable=%0b unlock=%0b spi_enable=%0b wr_en=%0b)",
      $past(dut_arm_timer), dut_arm_timer, dut_disable_armed, dut_unlock_armed, spi_enable, wr_en));

  end

c_arm_counts_veto_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_arm_armed && $past(chk_arm_armed) &&
    !(&dut_arm_timer) && !chk_arm_key_write && !integrity_OK && !txn_abort &&
    !spi_enable));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 34:
         GROUP 1O, ACROSS A RESET PULSE. Group 1o's claim
         p_arm_lapse_takes_only_keys restated so it holds across a reset pulse
         that falls wholly between two edges, which returns the registers it
         reads to their reset values with neither edge sampling rst_n low. Each
         |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_arm_lapse_disable_armed of group 1o with out_of_reset high.
*/

property p_arm_lapse_takes_only_keys_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_arm_armed && (&dut_arm_timer) && !wr_en && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((!dut_disable_armed && !dut_unlock_armed
               && (dut_en_pending == $past(dut_en_pending))
               && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val)))
               && (dut_scratch_pending == $past(dut_scratch_pending)))));

endproperty

a_arm_lapse_takes_only_keys_across_reset: assert property (p_arm_lapse_takes_only_keys_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_arm_lapse_takes_only_keys_across_reset: after a lapse armed=%0b/%0b (was %0b/%0b) en_pending %0b->%0b scratch_pending %0b->%0b",
      dut_disable_armed, dut_unlock_armed, $past(dut_disable_armed), $past(dut_unlock_armed),
      $past(dut_en_pending), dut_en_pending, $past(dut_scratch_pending), dut_scratch_pending));

  end

c_arm_lapse_disable_armed_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (dut_disable_armed && (&dut_arm_timer) && !wr_en &&
    !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 35:
         GROUP 1P, ACROSS A RESET PULSE. Group 1p's claim p_disable_key_arms
         restated so it holds across a reset pulse that falls wholly between
         two edges, which returns the registers it reads to their reset values
         with neither edge sampling rst_n low. Each |=> claim keeps its
         antecedent and has its consequent gated on out_of_reset, which reads 0
         on the edge after such a pulse. Cover: c_disable_key_written of group
         1p with out_of_reset high.
*/

property p_disable_key_arms_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
      |=> (out_of_reset -> (dut_disable_armed));

endproperty

a_disable_key_arms_across_reset: assert property (p_disable_key_arms_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_disable_key_arms_across_reset: the disable key was written and disable_armed is %0b (spi_enable=%0b en_pending=%0b)",
      dut_disable_armed, $past(spi_enable), $past(dut_en_pending)));

  end

c_disable_key_written_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_DISABLE_KEY) && (wdata ==
    DISABLE_KEY_ID) && !integrity_OK && !txn_abort && !(&dut_arm_timer)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 36:
         GROUP 1Q, ACROSS A RESET PULSE. Group 1q's claim
         p_unlock_survives_other_writes restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_unlock_kept_disable_key_write of group 1q with out_of_reset high.
*/

property p_unlock_survives_other_writes_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && dut_unlock_armed && wr_en
                  && ((addr == ADDR_DISABLE_KEY) || (addr == ADDR_SCRATCH))
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
      |=> (out_of_reset -> (dut_unlock_armed));

endproperty

a_unlock_survives_other_writes_across_reset: assert property (p_unlock_survives_other_writes_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_unlock_survives_other_writes_across_reset: unlock_armed dropped by a write to %0h", $past(addr)));

  end

c_unlock_kept_disable_key_write_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (dut_unlock_armed && wr_en && (addr == ADDR_DISABLE_KEY)
    && !integrity_OK && !txn_abort && !(&dut_arm_timer)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 37:
         GROUP 1R, ACROSS A RESET PULSE. Group 1r's claim
         p_scratch_keeps_control_pending restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_scratch_with_enable_pending of group 1r with out_of_reset high.
*/

property p_scratch_keeps_control_pending_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_SCRATCH) && dut_en_pending
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_en_pending && (dut_en_pending_val == $past(dut_en_pending_val)))));

endproperty

a_scratch_keeps_control_pending_across_reset: assert property (p_scratch_keeps_control_pending_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_keeps_control_pending_across_reset: after a SCRATCH write en_pending=%0b/%0b, was %0b",
      dut_en_pending, dut_en_pending_val, $past(dut_en_pending_val)));

  end

c_scratch_with_enable_pending_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_SCRATCH) && dut_en_pending &&
    dut_en_pending_val && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 38:
         GROUP 1S, ACROSS A RESET PULSE. Group 1s's claim
         p_scratch_commits_latest restated so it holds across a reset pulse
         that falls wholly between two edges, which returns the registers it
         reads to their reset values with neither edge sampling rst_n low. Each
         |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse.
         p_scratch_commits_latest reads the asynchronously reset models above
         (chk_scr_seen_ar, chk_scr_val_ar) in place of the clocked ones, which
         keep their state across a pulse the DUT restarts on. Cover:
         c_scratch_rewritten of group 1s with out_of_reset high.
*/

property p_scratch_commits_latest_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && chk_scr_seen_ar && !(wr_en && (addr == ADDR_SCRATCH)))
      |=> (out_of_reset -> ((dut_scratch_r == $past(chk_scr_val_ar))));

endproperty

a_scratch_commits_latest_across_reset: assert property (p_scratch_commits_latest_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_commits_latest_across_reset: SCRATCH committed %0h, the latest write was %0h",
      dut_scratch_r, $past(chk_scr_val_ar)));

  end

c_scratch_rewritten_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_SCRATCH) && chk_scr_seen && (wdata
    != chk_scr_val) && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 39:
         GROUP 1T, ACROSS A RESET PULSE. Group 1t's claim
         p_disable_key_write_keeps_control_pending restated so it holds across
         a reset pulse that falls wholly between two edges, which returns the
         registers it reads to their reset values with neither edge sampling
         rst_n low. Each |=> claim keeps its antecedent and has its consequent
         gated on out_of_reset, which reads 0 on the edge after such a pulse.
         Cover: c_disable_key_write_with_control_pending of group 1t with
         out_of_reset high.
*/

property p_disable_key_write_keeps_control_pending_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && dut_en_pending
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_en_pending && (dut_en_pending_val == $past(dut_en_pending_val)))));

endproperty

a_disable_key_write_keeps_control_pending_across_reset: assert property (p_disable_key_write_keeps_control_pending_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_disable_key_write_keeps_control_pending_across_reset: after a write to 0x40 en_pending=%0b/%0b, was %0b",
      dut_en_pending, dut_en_pending_val, $past(dut_en_pending_val)));

  end

c_disable_key_write_with_control_pending_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_DISABLE_KEY) && dut_en_pending &&
    !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 40:
         GROUP 1W, ACROSS A RESET PULSE. Group 1w's claim
         p_write_key_keeps_arm_timer restated so it holds across a reset pulse
         that falls wholly between two edges, which returns the registers it
         reads to their reset values with neither edge sampling rst_n low. Each
         |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_write_key_rewritten_late of group 1w with out_of_reset high.
*/

property p_write_key_keeps_arm_timer_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                  && chk_arm_armed && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_arm_timer >= $past(dut_arm_timer))));

endproperty

a_write_key_keeps_arm_timer_across_reset: assert property (p_write_key_keeps_arm_timer_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_key_keeps_arm_timer_across_reset: arm timer fell %0d -> %0d on a write of the write key", $past(dut_arm_timer), dut_arm_timer));

  end

c_write_key_rewritten_late_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_WRITE_KEY) && (wdata ==
    WRITE_ACCESS_KEY_ID) && chk_arm_armed && (dut_arm_timer >
    ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer) && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 41:
         GROUP 1X, ACROSS A RESET PULSE. Group 1x's claim
         p_disable_key_wins_at_saturation restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_disable_key_at_saturation of group 1x with out_of_reset high.
*/

property p_disable_key_wins_at_saturation_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_DISABLE_KEY) && (wdata == DISABLE_KEY_ID)
                  && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> (dut_disable_armed));

endproperty

a_disable_key_wins_at_saturation_across_reset: assert property (p_disable_key_wins_at_saturation_across_reset)
  else begin

    sva_pkg::note_failure("a_disable_key_wins_at_saturation_across_reset: the disable key written on the saturating clock was lost to the expiry");

  end

c_disable_key_at_saturation_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_DISABLE_KEY) && (wdata ==
    DISABLE_KEY_ID) && chk_arm_armed && (&dut_arm_timer) && !integrity_OK &&
    !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 42:
         GROUP 1Y, ACROSS A RESET PULSE. Group 1y's claim
         p_write_key_wins_at_saturation restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_write_key_at_saturation of group 1y with out_of_reset high.
*/

property p_write_key_wins_at_saturation_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                  && chk_arm_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> (dut_unlock_armed));

endproperty

a_write_key_wins_at_saturation_across_reset: assert property (p_write_key_wins_at_saturation_across_reset)
  else begin

    sva_pkg::note_failure("a_write_key_wins_at_saturation_across_reset: the write key written on the saturating clock was lost to the expiry");

  end

c_write_key_at_saturation_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_WRITE_KEY) && (wdata ==
    WRITE_ACCESS_KEY_ID) && chk_arm_armed && (&dut_arm_timer) && !integrity_OK
    && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 43:
         GROUP 1AA, ACROSS A RESET PULSE. Group 1aa's claim
         p_control_enable_write_pends restated so it holds across a reset pulse
         that falls wholly between two edges, which returns the registers it
         reads to their reset values with neither edge sampling rst_n low. Each
         |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_enable_write_enabled of group 1aa with out_of_reset high.
*/

property p_control_enable_write_pends_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && wdata[0]
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_en_pending && dut_en_pending_val)));

endproperty

a_control_enable_write_pends_across_reset: assert property (p_control_enable_write_pends_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_enable_write_pends_across_reset: CONTROL = %0h written, en_pending=%0b/%0b (was %0b/%0b, spi_enable=%0b)",
      $past(wdata), dut_en_pending, dut_en_pending_val,
      $past(dut_en_pending), $past(dut_en_pending_val), $past(spi_enable)));

  end

c_enable_write_enabled_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_CONTROL) && wdata[0] && spi_enable
    && !dut_en_pending && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 44:
         GROUP 1AB, ACROSS A RESET PULSE. Group 1ab's claims
         p_control_disable_write_keyed, p_control_clear_bit_ignored_without_key
         restated so they hold across a reset pulse that falls wholly between
         two edges, which returns the registers they read to their reset values
         with neither edge sampling rst_n low. Each |=> claim keeps its
         antecedent and has its consequent gated on out_of_reset, which reads 0
         on the edge after such a pulse. Cover: c_disable_write_keyed_nonzero
         of group 1ab with out_of_reset high.
*/

property p_control_disable_write_keyed_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0] && dut_disable_armed
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_en_pending && !dut_en_pending_val)));

endproperty

a_control_disable_write_keyed_across_reset: assert property (p_control_disable_write_keyed_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_disable_write_keyed_across_reset: CONTROL = %0h written under the disable key, en_pending=%0b/%0b",
      $past(wdata), dut_en_pending, dut_en_pending_val));

  end

property p_control_clear_bit_ignored_without_key_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0] && !dut_disable_armed
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> (((dut_en_pending == $past(dut_en_pending))
            && (!$past(dut_en_pending) || (dut_en_pending_val == $past(dut_en_pending_val))))));

endproperty

a_control_clear_bit_ignored_without_key_across_reset: assert property (p_control_clear_bit_ignored_without_key_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_clear_bit_ignored_without_key_across_reset: CONTROL = %0h written with no key, en_pending %0b/%0b -> %0b/%0b",
      $past(wdata), $past(dut_en_pending), $past(dut_en_pending_val), dut_en_pending, dut_en_pending_val));

  end

c_disable_write_keyed_nonzero_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_CONTROL) && !wdata[0] && (wdata !=
    8'h00) && dut_disable_armed && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 45:
         GROUP 1AC, ACROSS A RESET PULSE. Group 1ac's claim
         p_control_write_keeps_write_key restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_enable_write_spends_key of group 1ac with out_of_reset high.
*/

property p_control_write_keeps_write_key_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && dut_unlock_armed
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
      |=> (out_of_reset -> (dut_unlock_armed));

endproperty

a_control_write_keeps_write_key_across_reset: assert property (p_control_write_keeps_write_key_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_control_write_keeps_write_key_across_reset: unlock_armed dropped by CONTROL = %0h", $past(wdata)));

  end

c_enable_write_spends_key_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_CONTROL) && wdata[0] &&
    dut_disable_armed && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 46:
         GROUP 1AD, ACROSS A RESET PULSE. Group 1ad's claim p_write_key_arms
         restated so it holds across a reset pulse that falls wholly between
         two edges, which returns the registers it reads to their reset values
         with neither edge sampling rst_n low. Each |=> claim keeps its
         antecedent and has its consequent gated on out_of_reset, which reads 0
         on the edge after such a pulse. Cover: c_write_key_with_en_pending of
         group 1ad with out_of_reset high.
*/

property p_write_key_arms_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_WRITE_KEY) && (wdata == WRITE_ACCESS_KEY_ID)
                  && !integrity_OK && !txn_abort && !(&dut_arm_timer))
      |=> (out_of_reset -> (dut_unlock_armed));

endproperty

a_write_key_arms_across_reset: assert property (p_write_key_arms_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_write_key_arms_across_reset: the write key was written and unlock_armed is %0b (en_pending=%0b scratch_pending=%0b)",
      dut_unlock_armed, $past(dut_en_pending), $past(dut_scratch_pending)));

  end

c_write_key_with_en_pending_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_WRITE_KEY) && (wdata ==
    WRITE_ACCESS_KEY_ID) && dut_en_pending && !integrity_OK && !txn_abort &&
    !(&dut_arm_timer)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 47:
         GROUP 1AE, ACROSS A RESET PULSE. Group 1ae's claim
         p_scratch_survives_key_and_control_writes restated so it holds across
         a reset pulse that falls wholly between two edges, which returns the
         registers it reads to their reset values with neither edge sampling
         rst_n low. Each |=> claim keeps its antecedent and has its consequent
         gated on out_of_reset, which reads 0 on the edge after such a pulse.
         Cover: c_scratch_kept_control of group 1ae with out_of_reset high.
*/

property p_scratch_survives_key_and_control_writes_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && dut_scratch_pending
                  && ((addr == ADDR_CONTROL) || (addr == ADDR_WRITE_KEY) || (addr == ADDR_DISABLE_KEY))
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> (dut_scratch_pending));

endproperty

a_scratch_survives_key_and_control_writes_across_reset: assert property (p_scratch_survives_key_and_control_writes_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_survives_key_and_control_writes_across_reset: the staged SCRATCH write was dropped by a write to %0h", $past(addr)));

  end

c_scratch_kept_control_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_CONTROL) && dut_scratch_pending &&
    !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 48:
         GROUP 1AF, ACROSS A RESET PULSE. Group 1af's claim
         p_honoured_disable_keeps_write_key_and_timer restated so it holds
         across a reset pulse that falls wholly between two edges, which
         returns the registers it reads to their reset values with neither edge
         sampling rst_n low. Each |=> claim keeps its antecedent and has its
         consequent gated on out_of_reset, which reads 0 on the edge after such
         a pulse. Cover: c_honoured_disable_both_keys of group 1af with
         out_of_reset high.
*/

property p_honoured_disable_keeps_write_key_and_timer_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                  && dut_disable_armed && dut_unlock_armed
                  && (dut_arm_timer > ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer)
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_en_pending && !dut_en_pending_val
               && !dut_disable_armed && dut_unlock_armed
               && (dut_arm_timer >= $past(dut_arm_timer)))));

endproperty

a_honoured_disable_keeps_write_key_and_timer_across_reset: assert property (p_honoured_disable_keeps_write_key_and_timer_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_honoured_disable_keeps_write_key_and_timer_across_reset: after a keyed CONTROL disable armed=%0b/%0b pending=%0b/%0b timer %0d -> %0d",
      dut_disable_armed, dut_unlock_armed, dut_en_pending, dut_en_pending_val,
      $past(dut_arm_timer), dut_arm_timer));

  end

c_honoured_disable_both_keys_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_CONTROL) && !wdata[0] &&
    dut_disable_armed && dut_unlock_armed && (dut_arm_timer >
    ARM_TIMEOUT_W'(2)) && !(&dut_arm_timer) && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 49:
         GROUP 1AG, ACROSS A RESET PULSE. Group 1ag's claim
         p_disable_honoured_at_saturation restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_disable_honoured_at_saturation of group 1ag with out_of_reset high.
*/

property p_disable_honoured_at_saturation_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                  && dut_disable_armed && (&dut_arm_timer)
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_en_pending && !dut_en_pending_val && !dut_disable_armed)));

endproperty

a_disable_honoured_at_saturation_across_reset: assert property (p_disable_honoured_at_saturation_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_disable_honoured_at_saturation_across_reset: keyed CONTROL disable on the saturating clock left en_pending=%0b/%0b armed=%0b",
      dut_en_pending, dut_en_pending_val, dut_disable_armed));

  end

c_disable_honoured_at_saturation_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_CONTROL) && !wdata[0] &&
    dut_disable_armed && (&dut_arm_timer) && !integrity_OK && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 50:
         GROUP 1AH, ACROSS A RESET PULSE. Group 1ah's claim
         p_honoured_disable_replaces_enable restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_honoured_disable_over_enable of group 1ah with out_of_reset high.
*/

property p_honoured_disable_replaces_enable_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && wr_en && (addr == ADDR_CONTROL) && !wdata[0]
                  && dut_disable_armed && dut_en_pending && dut_en_pending_val
                  && !integrity_OK && !txn_abort)
      |=> (out_of_reset -> ((dut_en_pending && !dut_en_pending_val)));

endproperty

a_honoured_disable_replaces_enable_across_reset: assert property (p_honoured_disable_replaces_enable_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_honoured_disable_replaces_enable_across_reset: a pending enable stayed after a keyed CONTROL disable (en_pending=%0b/%0b)",
      dut_en_pending, dut_en_pending_val));

  end

c_honoured_disable_over_enable_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (wr_en && (addr == ADDR_CONTROL) && !wdata[0] &&
    dut_disable_armed && dut_en_pending && dut_en_pending_val && !integrity_OK
    && !txn_abort));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 51:
         GROUP 1AI, ACROSS A RESET PULSE. Group 1ai's claim
         p_scratch_holds_without_write restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse.
         p_scratch_holds_without_write reads the asynchronously reset models
         above (chk_scr_seen_ar, chk_scr_val_ar) in place of the clocked ones,
         which keep their state across a pulse the DUT restarts on. Cover:
         c_commit_control_no_scratch of group 1ai with out_of_reset high.
*/

property p_scratch_holds_without_write_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && !chk_scr_seen_ar && !(wr_en && (addr == ADDR_SCRATCH)))
      |=> (out_of_reset -> ($stable(dut_scratch_r)));

endproperty

a_scratch_holds_without_write_across_reset: assert property (p_scratch_holds_without_write_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_scratch_holds_without_write_across_reset: SCRATCH moved %0h -> %0h at a commit with no SCRATCH write (en_pending=%0b dirty=%0h)",
      $past(dut_scratch_r), dut_scratch_r, $past(dut_en_pending), $past(dut_temp_dirty)));

  end

c_commit_control_no_scratch_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (integrity_OK && !chk_scr_seen && !(wr_en && (addr ==
    ADDR_SCRATCH)) && dut_en_pending));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 52:
         GROUP 2A, ACROSS A RESET PULSE. Group 2a's claim
         p_switch_rise_keeps_keys restated so it holds across a reset pulse
         that falls wholly between two edges, which returns the registers it
         reads to their reset values with neither edge sampling rst_n low. Each
         |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_switch_with_disable_key of group 2a with out_of_reset high.
*/

property p_switch_rise_keeps_keys_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_switch_quiet)
      |=> (out_of_reset -> ($stable({dut_disable_armed, dut_unlock_armed})));

endproperty

a_switch_rise_keeps_keys_across_reset: assert property (p_switch_rise_keeps_keys_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_switch_rise_keeps_keys_across_reset: a switch press moved the keys, disable_armed %0b->%0b unlock_armed %0b->%0b",
      $past(dut_disable_armed), dut_disable_armed, $past(dut_unlock_armed), dut_unlock_armed));

  end

c_switch_with_disable_key_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (chk_switch_quiet && dut_disable_armed));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 53:
         GROUP 1G, ACROSS A RESET PULSE. Group 1g's claims
         p_switch_keeps_pending_control, p_switch_keeps_pending_scratch
         restated so they hold across a reset pulse that falls wholly between
         two edges, which returns the registers they read to their reset values
         with neither edge sampling rst_n low. Each |=> claim keeps its
         antecedent and has its consequent gated on out_of_reset, which reads 0
         on the edge after such a pulse. Cover: c_switch_veto_disable_armed of
         group 1g with out_of_reset high.
*/

property p_switch_keeps_pending_control_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_switch_quiet && dut_en_pending)
      |=> (out_of_reset -> (dut_en_pending));

endproperty

a_switch_keeps_pending_control_across_reset: assert property (p_switch_keeps_pending_control_across_reset)
  else begin

    sva_pkg::note_failure("a_switch_keeps_pending_control_across_reset: a switch press cancelled a pending CONTROL change");

  end

property p_switch_keeps_pending_scratch_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && chk_switch_quiet && dut_scratch_pending)
      |=> (out_of_reset -> (dut_scratch_pending));

endproperty

a_switch_keeps_pending_scratch_across_reset: assert property (p_switch_keeps_pending_scratch_across_reset)
  else begin

    sva_pkg::note_failure("a_switch_keeps_pending_scratch_across_reset: a switch press discarded a pending SCRATCH write");

  end

c_switch_veto_disable_armed_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (en_switch_rise && dut_disable_armed && !spi_enable));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 54:
         GROUP 1M, ACROSS A RESET PULSE. Group 1m's claims
         p_trip_run_clamped_full_width, p_trip_ss_clamped_full_width,
         p_cyc_step_clamped_full_width, p_hiccup_clamped_full_width restated so
         they hold across a reset pulse that falls wholly between two edges,
         which returns the registers they read to their reset values with
         neither edge sampling rst_n low. Each |=> claim keeps its antecedent
         and has its consequent gated on out_of_reset, which reads 0 on the
         edge after such a pulse. Cover: c_trip_run_commit of group 1m with
         out_of_reset high.
*/

property p_trip_run_clamped_full_width_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && dut_temp_dirty[0] && !chk_reject)
      |=> (out_of_reset -> ((32'(trip_run) == $past(chk_trip_run_clamped))));

endproperty

a_trip_run_clamped_full_width_across_reset: assert property (p_trip_run_clamped_full_width_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_trip_run_clamped_full_width_across_reset: trip_run=%0d, raw %0d clamps to %0d",
      trip_run, $past(chk_raw_trip_run), $past(chk_trip_run_clamped)));

  end

property p_trip_ss_clamped_full_width_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && dut_temp_dirty[1] && !chk_reject)
      |=> (out_of_reset -> ((32'(trip_ss) == $past(chk_trip_ss_clamped))));

endproperty

a_trip_ss_clamped_full_width_across_reset: assert property (p_trip_ss_clamped_full_width_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_trip_ss_clamped_full_width_across_reset: trip_ss=%0d, raw %0d clamps to %0d",
      trip_ss, $past(chk_raw_trip_ss), $past(chk_trip_ss_clamped)));

  end

property p_cyc_step_clamped_full_width_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && dut_temp_dirty[7] && !chk_reject)
      |=> (out_of_reset -> ((32'(cycles_per_step) == $past(chk_cyc_clamped))));

endproperty

a_cyc_step_clamped_full_width_across_reset: assert property (p_cyc_step_clamped_full_width_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_cyc_step_clamped_full_width_across_reset: cycles_per_step=%0d, raw %0d clamps to %0d",
      cycles_per_step, $past(dut_temp_cyc_step), $past(chk_cyc_clamped)));

  end

property p_hiccup_clamped_full_width_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && integrity_OK && chk_hiccup_all && !chk_reject)
      |=> (out_of_reset -> ((32'(hiccup_base) == $past(chk_hiccup_clamped))));

endproperty

a_hiccup_clamped_full_width_across_reset: assert property (p_hiccup_clamped_full_width_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_hiccup_clamped_full_width_across_reset: hiccup_base=%0d, raw %0d clamps to %0d",
      hiccup_base, $past(dut_temp_hiccup_full), $past(chk_hiccup_clamped)));

  end

c_trip_run_commit_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 (integrity_OK && dut_temp_dirty[0] && !chk_reject));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 55:
         GROUP 12, ACROSS A RESET PULSE. Group 12's claim
         p_staged_cyc_step_moves_only_on_strobe restated so it holds across a
         reset pulse that falls wholly between two edges, which returns the
         registers it reads to their reset values with neither edge sampling
         rst_n low. Each |=> claim keeps its antecedent and has its consequent
         gated on out_of_reset, which reads 0 on the edge after such a pulse.
         Cover: c_staged_cyc_step_moves_only_on_strobe of group 12 with
         out_of_reset high.
*/

property p_staged_cyc_step_moves_only_on_strobe_across_reset;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en
      |=> (out_of_reset -> ($stable(dut_temp_cyc_step)));

endproperty

a_staged_cyc_step_moves_only_on_strobe_across_reset: assert property (p_staged_cyc_step_moves_only_on_strobe_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_cyc_step_moves_only_on_strobe_across_reset: temp_cyc_step changed with no data strobe on the clock before"));

  end

c_staged_cyc_step_moves_only_on_strobe_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ($past(rst_n) && $changed(dut_temp_cyc_step)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 56:
         GROUP 13, ACROSS A RESET PULSE. Group 13's claim
         p_staged_hiccup_moves_only_on_strobe restated so it holds across a
         reset pulse that falls wholly between two edges, which returns the
         registers it reads to their reset values with neither edge sampling
         rst_n low. Each |=> claim keeps its antecedent and has its consequent
         gated on out_of_reset, which reads 0 on the edge after such a pulse.
         Cover: c_staged_hiccup_moves_only_on_strobe of group 13 with
         out_of_reset high.
*/

property p_staged_hiccup_moves_only_on_strobe_across_reset;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en
      |=> (out_of_reset -> ($stable(dut_temp_hiccup_full)));

endproperty

a_staged_hiccup_moves_only_on_strobe_across_reset: assert property (p_staged_hiccup_moves_only_on_strobe_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_hiccup_moves_only_on_strobe_across_reset: the staged HICCUP bytes changed with no data strobe on the clock before"));

  end

c_staged_hiccup_moves_only_on_strobe_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ($past(rst_n) && $changed(dut_temp_hiccup_full)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 57:
         GROUP 14, ACROSS A RESET PULSE. Group 14's claim
         p_staged_clean_run_moves_only_on_strobe restated so it holds across a
         reset pulse that falls wholly between two edges, which returns the
         registers it reads to their reset values with neither edge sampling
         rst_n low. Each |=> claim keeps its antecedent and has its consequent
         gated on out_of_reset, which reads 0 on the edge after such a pulse.
         Cover: c_staged_clean_run_moves_only_on_strobe of group 14 with
         out_of_reset high.
*/

property p_staged_clean_run_moves_only_on_strobe_across_reset;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && !wr_en
      |=> (out_of_reset -> ($stable(dut_temp_clean_full)));

endproperty

a_staged_clean_run_moves_only_on_strobe_across_reset: assert property (p_staged_clean_run_moves_only_on_strobe_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_clean_run_moves_only_on_strobe_across_reset: the staged CLEAN_RUN bytes changed with no data strobe on the clock before"));

  end

c_staged_clean_run_moves_only_on_strobe_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ($past(rst_n) && $changed(dut_temp_clean_full)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 58:
         GROUP 15, ACROSS A RESET PULSE. Group 15's claim
         p_staged_hiccup_change_is_marked restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |-> claim that reaches one edge back has out_of_reset added to
         its antecedent, so the edge after such a pulse is not judged against
         the edge before it. Cover: c_staged_hiccup_change_is_marked of group
         15 with out_of_reset high.
*/

property p_staged_hiccup_change_is_marked_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && (($past(rst_n) && $changed(dut_temp_hiccup_full))))
      |-> (|(dut_temp_dirty[6:4]));

endproperty

a_staged_hiccup_change_is_marked_across_reset: assert property (p_staged_hiccup_change_is_marked_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_hiccup_change_is_marked_across_reset: the staged HICCUP bytes changed with no HICCUP dirty bit set"));

  end

c_staged_hiccup_change_is_marked_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ($past(rst_n) && $changed(dut_temp_hiccup_full)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 59:
         GROUP 16, ACROSS A RESET PULSE. Group 16's claim
         p_staged_clean_run_change_is_marked restated so it holds across a
         reset pulse that falls wholly between two edges, which returns the
         registers it reads to their reset values with neither edge sampling
         rst_n low. Each |-> claim that reaches one edge back has out_of_reset
         added to its antecedent, so the edge after such a pulse is not judged
         against the edge before it. Cover: c_staged_clean_run_change_is_marked
         of group 16 with out_of_reset high.
*/

property p_staged_clean_run_change_is_marked_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (out_of_reset && (($past(rst_n) && $changed(dut_temp_clean_full))))
      |-> (|(dut_temp_dirty[10:8]));

endproperty

a_staged_clean_run_change_is_marked_across_reset: assert property (p_staged_clean_run_change_is_marked_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_staged_clean_run_change_is_marked_across_reset: the staged CLEAN_RUN bytes changed with no CLEAN_RUN dirty bit set"));

  end

c_staged_clean_run_change_is_marked_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ($past(rst_n) && $changed(dut_temp_clean_full)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 60:
         GROUP 17, ACROSS A RESET PULSE. Group 17's claim
         p_mark_follows_time_while_enabled restated so it holds across a reset
         pulse that falls wholly between two edges, which returns the registers
         it reads to their reset values with neither edge sampling rst_n low.
         Each |=> claim keeps its antecedent and has its consequent gated on
         out_of_reset, which reads 0 on the edge after such a pulse. Cover:
         c_mark_follows_time_while_enabled of group 17 with out_of_reset high.
*/

property p_mark_follows_time_while_enabled_across_reset;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && spi_enable
      |=> (out_of_reset -> ((dut_wd_mark == $past(timestamp_ms))));

endproperty

a_mark_follows_time_while_enabled_across_reset: assert property (p_mark_follows_time_while_enabled_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_mark_follows_time_while_enabled_across_reset: wd_mark did not take timestamp_ms while spi_enable was high"));

  end

c_mark_follows_time_while_enabled_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
    out_of_reset ##0 ($past(rst_n) && spi_enable && $changed(timestamp_ms)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 61:
         RESET VALUES ON THE FIRST EDGE AFTER ANY RESET. Groups 1 and 2a
         check the registers only while an edge samples rst_n low. On the
         first edge with rst_n high after a reset - sampled, or a pulse
         between two edges that no edge sampled - out_of_reset reads 0, and
         the DUT has not yet moved out of its reset values, so they read as
         group 1 and group 2a's snapshot claim demand, and the arm timer, the
         staging bank, the pending enable value and the watchdog mark read
         zero as well. A register left off the asynchronous reset keeps its
         value across such a pulse and fails here.

         The bus-error count is checked by a second property, on the edge
         after a pulse no edge sampled ($past(rst_n) high) only: the host_if
         suite's bus_error_counter_saturates deposits 0xFFFE into the count
         on the clock a sampled reset is released, before the first edge
         that samples rst_n high, so the release edge of a sampled reset
         does not hold its reset value there. Group 1 checks it while rst_n
         is low. The second property shares the group's cover; the suites
         build no pulse between edges, so its own antecedent is never hit
         by them.

         Cover: that edge. The repository suites build no pulse between
         edges, so it is hit by the release edge of each ordinary reset.
*/

property p_reset_values_after_any_reset;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !out_of_reset)
      |-> ((trip_run         == TRIP_W'(TRIP_RUN_DEFAULT))
        && (trip_ss          == TRIP_W'(TRIP_SS_DEFAULT))
        && (max_strikes      == STRIKE_W'(MAX_STRIKES_DEFAULT))
        && (max_on_limit     == ON_TIME_W'(MAX_ON_COUNTS_DEFAULT))
        && (hiccup_base      == HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS))
        && (cycles_per_step  == CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT))
        && (clean_run_target == CLEAN_RUN_W'(CLEAN_RUN_CYCLES))
        && spi_enable
        && (dut_scratch_r == 8'h00)
        && !dut_disable_armed && !dut_unlock_armed
        && !dut_write_rejected && !dut_wd_restored
        && (dut_temp_dirty == '0) && !dut_en_pending && !dut_en_pending_val && !dut_scratch_pending
        && (dut_arm_timer == '0) && (dut_temp_cyc_step == '0)
        && (dut_temp_hiccup_full == '0) && (dut_temp_clean_full == '0)
        && (dut_wd_mark == '0) && (dut_timestamp_snap == '0));

endproperty

a_reset_values_after_any_reset: assert property (p_reset_values_after_any_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_reset_values_after_any_reset: trip_run=%0d trip_ss=%0d strikes=%0d max_on=%0d en=%0b scratch=%0h armed=%0b/%0b rej=%0b dirty=%0h timer=%0d mark=%0d snap=%0d",
      trip_run, trip_ss, max_strikes, max_on_limit, spi_enable, dut_scratch_r,
      dut_disable_armed, dut_unlock_armed, dut_write_rejected, dut_temp_dirty,
      dut_arm_timer, dut_wd_mark, dut_timestamp_snap));

  end

property p_bus_err_zero_after_reset_pulse;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !out_of_reset && $past(rst_n)) |-> (dut_bus_err_count == 16'h0000);

endproperty

a_bus_err_zero_after_reset_pulse: assert property (p_bus_err_zero_after_reset_pulse)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_bus_err_zero_after_reset_pulse: bus-error count %0d on the first edge after a reset pulse",
      dut_bus_err_count));

  end

c_reset_values_after_any_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                    rst_n && !out_of_reset);

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire

