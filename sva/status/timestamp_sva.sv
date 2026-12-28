/*

# Filename:         timestamp_sva.sv

# File Description: Concurrent assertion checker for timestamp. Attached with
#                   bind so the RTL source carries no assertion constructs and
#                   the sv2v / Yosys ASIC path never sees them. PRESCALE_VAL
#                   and TIMESTAMP_W are passed through from the bound
#                   instance, so the testbench can run at five clocks per tick
#                   and a sixteen-tick wrap while pmic_top is still checked
#                   against the real 50,000 and 2**24.
#
#                   Every claim here is an invariant - the module is two
#                   free-running counters with no inputs beyond the clock and
#                   reset, so nothing has to be constructed and the testbench
#                   is stimulus-free apart from the reset and letting the
#                   clock run.
#
#
#                   timestamp_ms is telemetry and drives no control path, but
#                   fault_cause latches it into the fault log and reg_file
#                   measures the host watchdog against it, so a prescaler
#                   dividing by the wrong number would put every logged
#                   timestamp and the 5 s bus timeout out by the same factor.

# Global variables: None

*/

`default_nettype none

module timestamp_sva #(
    parameter int PRESCALE_VAL = pmic_types_pkg::PRESCALE_VAL,
    parameter int TIMESTAMP_W  = pmic_types_pkg::TIMESTAMP_W,
    parameter int PRESCALAR_W  = $clog2(PRESCALE_VAL + 1)
)(
    input  wire logic                   clk,
    input  wire logic                   rst_n,
    input  wire logic [TIMESTAMP_W-1:0] timestamp_ms,
    // DUT internal, connected explicitly in bind_sva.sv. The prescaler is
    // named in timestamp.sv's own header and is what the module's whole
    // contract is about, so it is part of the contract rather than an
    // implementation detail.
    input  wire logic [PRESCALAR_W-1:0] dut_prescalar
);

// PRESCALE_MAX: the value the prescaler reaches before wrapping. The DUT
//               compares against PRESCALE_VAL-1, so a division by
//               PRESCALE_VAL takes the counter through 0 to PRESCALE_MAX
//               inclusive - PRESCALE_VAL distinct values, one tick.
localparam logic [PRESCALAR_W-1:0] PRESCALE_MAX = PRESCALAR_W'(PRESCALE_VAL - 1);


/*
Purpose: PAC(Property, Assertion, Cover) Group 1:
         Both counters read zero at every edge while rst_n is low. Carries no
         disable iff - reset is the condition under test, and disabling on it
         would silence the property exactly when it has something to say.

         Limitation: only a reset an edge samples is checked. After a reset
         pulse that falls wholly between two edges the DUT reads its reset
         values on the next edge, but rst_n reads high there, so a counter
         left off the asynchronous reset is not seen here. Group 11 in the
         RESET-PULSE GAPS section at the end of this file checks the reset
         values on the first edge after any reset, sampled or not.
*/

property p_counters_zero_in_reset;

  @(posedge clk)
    (!rst_n) |-> ((timestamp_ms == '0) && (dut_prescalar == '0));

endproperty

a_counters_zero_in_reset: assert property (p_counters_zero_in_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counters_zero_in_reset: in reset with timestamp_ms=%0d prescalar=%0d",
      timestamp_ms, dut_prescalar));

  end

c_counters_zero_in_reset: cover property (@(posedge clk) (!rst_n));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2:
         The prescaler never exceeds its wrap point. A plain invariant with no
         antecedent - true at every edge, so it needs no implication.

         Subsumed in principle by groups 3 and 4, but kept because it is the
         one property that still holds if the prescaler is loaded wrongly out
         of reset rather than counting wrongly, and because it costs one line.
*/

property p_prescalar_in_range;

  @(posedge clk) disable iff (!rst_n)
    (dut_prescalar <= PRESCALE_MAX);

endproperty

a_prescalar_in_range: assert property (p_prescalar_in_range)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prescalar_in_range: prescalar=%0d exceeds max=%0d",
      dut_prescalar, PRESCALE_MAX));

  end

c_prescalar_at_max: cover property (@(posedge clk) disable iff (!rst_n)
                        (dut_prescalar == PRESCALE_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         Below the wrap point the prescaler advances by exactly one per clock.
         Catches a counter that skipped values or stalled - either would
         change the division ratio without changing the wrap point, so group 4
         alone would not see it.

         Limitation: a two-edge property guarded only by $past(rst_n). A reset
         pulse that falls wholly between the antecedent edge and the next one
         clears the prescaler with neither edge sampling rst_n low, so this
         group fires on correct hardware there. The guard also leaves the
         first edge after a sampled reset unchecked. It stays as written;
         group 8 in the RESET-PULSE GAPS section at the end of this file
         covers both.
*/

property p_prescalar_advances_by_one;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_prescalar != PRESCALE_MAX)) |=> (dut_prescalar == $past(dut_prescalar) + 1'b1);

endproperty

a_prescalar_advances_by_one: assert property (p_prescalar_advances_by_one)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prescalar_advances_by_one: prescalar went %0d -> %0d",
      $past(dut_prescalar), dut_prescalar));

  end

c_prescalar_advances_by_one: cover property (@(posedge clk) disable iff (!rst_n)
                                 (dut_prescalar != PRESCALE_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         At the wrap point the prescaler returns to zero on the next clock.
         The complement of group 3: together they pin the division ratio to
         exactly PRESCALE_VAL clocks per tick, and neither alone does.
*/

property p_prescalar_wraps_to_zero;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_prescalar == PRESCALE_MAX)) |=> (dut_prescalar == '0);

endproperty

a_prescalar_wraps_to_zero: assert property (p_prescalar_wraps_to_zero)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prescalar_wraps_to_zero: prescalar read %0d on the clock after max=%0d",
      dut_prescalar, PRESCALE_MAX));

  end

c_prescalar_wraps_to_zero: cover property (@(posedge clk) disable iff (!rst_n)
                               (dut_prescalar == PRESCALE_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 5:
         timestamp_ms increments by exactly one on each prescaler wrap. The +
         is unsigned and the counter is TIMESTAMP_W wide, so this holds across
         the natural wrap at 2**TIMESTAMP_W without a special case.

         Limitation: as group 3's. A reset pulse between the wrap edge and the
         next one clears timestamp_ms, so this group fires on correct hardware
         there (unless the count was all-ones). It stays as written; group 9
         in the RESET-PULSE GAPS section at the end of this file is the same
         claim with the consequent gated on out_of_reset.
*/

property p_timestamp_increments_on_wrap;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_prescalar == PRESCALE_MAX)) |=> (timestamp_ms == $past(timestamp_ms) + 1'b1);

endproperty

a_timestamp_increments_on_wrap: assert property (p_timestamp_increments_on_wrap)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_timestamp_increments_on_wrap: timestamp_ms went %0d -> %0d on a prescaler wrap",
      $past(timestamp_ms), timestamp_ms));

  end

c_timestamp_wraps: cover property (@(posedge clk) disable iff (!rst_n)
                       (timestamp_ms == '1) ##1 (timestamp_ms == '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 6:
         timestamp_ms is stable on every clock that is not a prescaler wrap.
         The free-running claim: no fault, state change or host read may move
         it, and the only thing that clears it is rst_n.

         Without this a counter that incremented on every clock would satisfy
         group 5 - group 5 only constrains the wrap clocks, not the others.

         Limitation: as group 3's. A reset pulse between the two edges clears
         a non-zero timestamp_ms, so this group fires on correct hardware
         there. It stays as written; group 10 in the RESET-PULSE GAPS section
         at the end of this file is the same claim with the consequent gated
         on out_of_reset.
*/

property p_timestamp_stable_otherwise;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_prescalar != PRESCALE_MAX)) |=> $stable(timestamp_ms);

endproperty

a_timestamp_stable_otherwise: assert property (p_timestamp_stable_otherwise)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_timestamp_stable_otherwise: timestamp_ms went %0d -> %0d with prescalar=%0d",
      $past(timestamp_ms), timestamp_ms, $past(dut_prescalar)));

  end

c_timestamp_stable_otherwise: cover property (@(posedge clk) disable iff (!rst_n)
                                  (dut_prescalar != PRESCALE_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
////////////////////////////////////////////////////////////////////////////////

Section: CONTRACT-EXTRACTED CHECKERS
         Clauses C4, C5 of the timestamp contract, as make contract extracts
         it from the module header, parameters and ports. Added by the
         expand_checkers task; everything above this banner - the handwritten
         groups 1 to 6 - is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// model_clks: the checker's own count of clocks into the current tick, from 0
//             at reset to PRESCALE_VAL-1 and back - built from clk and rst_n
//             alone, never from dut_prescalar
logic [PRESCALAR_W-1:0] model_clks;
// model_ms: the checker's own count of whole PRESCALE_VAL-clock periods since
//           reset, TIMESTAMP_W wide so it wraps where the contract says the
//           port does
logic [TIMESTAMP_W-1:0] model_ms;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  The reference the port is measured against: elapsed time since reset, in
  ticks of PRESCALE_VAL clocks. Cleared only by rst_n, asynchronously, as the
  contract says the counter is; nothing else stops or clears it.
  */

  if (!rst_n) begin

    model_clks <= '0;
    model_ms   <= '0;

  end
  else if (model_clks == PRESCALE_MAX) begin

    model_clks <= '0;
    model_ms   <= model_ms + 1'b1;

  end
  else begin

    model_clks <= model_clks + 1'b1;

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (contract clauses C4, C5):
         timestamp_ms reads the elapsed ticks, measured at the port. The
         contract makes PRESCALE_VAL "clocks per timestamp tick" (C4) and the
         counter one that "free-runs in every supervisor state and wraps
         naturally; it is cleared only by rst_n" (C5). Groups 3 to 6 time the
         tick through dut_prescalar, so a prescaler that divided by the wrong
         number, and agreed with itself, would show only where it crosses
         PRESCALE_MAX.

         Here the checker counts the clocks itself: at every edge out of
         reset, timestamp_ms equals the number of whole PRESCALE_VAL-clock
         periods since reset, modulo 2**TIMESTAMP_W. A wrong division ratio,
         a skipped or doubled tick, a pause, a clear by anything but rst_n,
         or a wrap anywhere but 2**TIMESTAMP_W fails it. A plain equality on
         one edge: both sides are registered from the same reset, so neither
         needs $past.

         The cover is the first edge of a new tick with the count past zero -
         the edge where the port has just moved and the equality has
         something to check.
*/

property p_timestamp_counts_elapsed_ticks;

  @(posedge clk) disable iff (!rst_n)
    (timestamp_ms == model_ms);

endproperty

a_timestamp_counts_elapsed_ticks: assert property (p_timestamp_counts_elapsed_ticks)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_timestamp_counts_elapsed_ticks: timestamp_ms=%0d, but %0d ticks of %0d clocks have passed since reset (%0d clocks into the next)",
      timestamp_ms, model_ms, PRESCALE_VAL, model_clks));

  end

c_timestamp_counts_elapsed_ticks: cover property (@(posedge clk) disable iff (!rst_n)
                                      (model_clks == '0) && (model_ms != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/



/*
////////////////////////////////////////////////////////////////////////////////

Section: RESET-PULSE GAPS
         Owner decision: two-edge checks and reset values that hold across a
         reset pulse that starts and ends between two clock edges. The DUT
         sees such a pulse (both counters reset asynchronously) but neither
         edge does, so $past(rst_n) and disable iff miss it: groups 3, 5 and
         6 can then fire on correct hardware, and group 1 never sees the
         reset values that follow it. The groups below restate them so they
         hold across it. Group 4 is safe as written: a pulse between its two
         edges leaves the prescaler at 0, the value it demands. Groups 2 and
         7 read one edge; group 7's model resets asynchronously, as the DUT
         does. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// out_of_reset: low from an asynchronous reset until the first clock edge with
//               rst_n high. Entering edge k it reads 1 only if no reset was
//               seen since edge k-1, so it gates every claim that reaches one
//               edge forward - $past(rst_n) and disable iff see only the
//               edges, and miss a reset pulse that falls between two.
logic out_of_reset;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  The checker's own reset tracker for the groups below. Cleared
  asynchronously, so a reset pulse between two edges still disarms the
  two-edge claims at the second of them.
  */

  if (!rst_n) begin

    out_of_reset <= 1'b0;

  end

  else begin

    out_of_reset <= 1'b1;

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 8:
         THE PRESCALER ADVANCES BY ONE, ACROSS A RESET PULSE. Group 3's claim
         - below the wrap point the prescaler advances by exactly one per
         clock - with the consequent gated on out_of_reset. Group 3 fires
         when a reset pulse falls between its two edges: the pulse clears the
         prescaler, while $past(dut_prescalar) still reads the value from
         before it. out_of_reset reads 0 on that edge and disarms the claim;
         the edge's reset values are group 11's.

         The antecedent edge takes no guard, unlike group 3's $past(rst_n):
         on the first edge out of any reset the prescaler reads 0, below the
         wrap point, and must read 1 on the next edge, which group 3 left
         unchecked.

         Cover: the antecedent with out_of_reset high on its edge.
*/

property p_prescalar_advances_by_one_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (dut_prescalar != PRESCALE_MAX) |=> (out_of_reset -> (dut_prescalar == $past(dut_prescalar) + 1'b1));

endproperty

a_prescalar_advances_by_one_across_reset: assert property (p_prescalar_advances_by_one_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_prescalar_advances_by_one_across_reset: prescalar went %0d -> %0d",
      $past(dut_prescalar), dut_prescalar));

  end

c_prescalar_advances_by_one_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                              out_of_reset && (dut_prescalar != PRESCALE_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9:
         TIMESTAMP_MS INCREMENTS ON A WRAP, ACROSS A RESET PULSE. Group 5's
         claim - timestamp_ms increments by exactly one on each prescaler
         wrap - with the consequent gated on out_of_reset, as group 8 gates
         group 3. Group 5 fires when a reset pulse falls between the wrap
         edge and the next one: the pulse clears timestamp_ms, while
         $past(timestamp_ms) still reads the count from before it.

         The antecedent edge takes no guard: the prescaler reads 0 on the
         first edge out of any reset, so that edge is never a wrap, and
         dropping the guard changes nothing but the reset it no longer needs.

         Cover: a wrap with out_of_reset high on its edge.
*/

property p_timestamp_increments_on_wrap_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (dut_prescalar == PRESCALE_MAX) |=> (out_of_reset -> (timestamp_ms == $past(timestamp_ms) + 1'b1));

endproperty

a_timestamp_increments_on_wrap_across_reset: assert property (p_timestamp_increments_on_wrap_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_timestamp_increments_on_wrap_across_reset: timestamp_ms went %0d -> %0d on a prescaler wrap",
      $past(timestamp_ms), timestamp_ms));

  end

c_timestamp_increments_on_wrap_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                                 out_of_reset && (dut_prescalar == PRESCALE_MAX));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 10:
         TIMESTAMP_MS STABLE OFF A WRAP, ACROSS A RESET PULSE. Group 6's
         claim - timestamp_ms is stable on every clock that is not a
         prescaler wrap - with the consequent gated on out_of_reset. Group 6
         fires when a reset pulse falls between its two edges and clears a
         non-zero timestamp_ms.

         The antecedent edge takes no guard, unlike group 6's $past(rst_n):
         on the first edge out of any reset timestamp_ms reads 0 and the
         prescaler 0, so it must still read 0 on the next edge, which group 6
         left unchecked.

         Cover: the antecedent with out_of_reset high on its edge and a
         non-zero count to hold.
*/

property p_timestamp_stable_otherwise_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (dut_prescalar != PRESCALE_MAX) |=> (out_of_reset -> $stable(timestamp_ms));

endproperty

a_timestamp_stable_otherwise_across_reset: assert property (p_timestamp_stable_otherwise_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_timestamp_stable_otherwise_across_reset: timestamp_ms went %0d -> %0d with prescalar=%0d",
      $past(timestamp_ms), timestamp_ms, $past(dut_prescalar)));

  end

c_timestamp_stable_otherwise_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                               out_of_reset && (dut_prescalar != PRESCALE_MAX)
                                               && (timestamp_ms != '0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11:
         RESET VALUES ON THE FIRST EDGE AFTER ANY RESET. Group 1 checks the
         counters only while an edge samples rst_n low. On the first edge
         with rst_n high after a reset - sampled, or a pulse between two
         edges that no edge sampled - out_of_reset reads 0, and the DUT has
         not yet counted out of its reset values, so both counters read 0
         there. A counter left off the asynchronous reset keeps its count
         across such a pulse and fails here.

         Cover: that edge. The repository testbench builds no pulse between
         edges, so it is hit by the release edge of each ordinary reset.
*/

property p_counters_zero_after_any_reset;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !out_of_reset) |-> ((timestamp_ms == '0) && (dut_prescalar == '0));

endproperty

a_counters_zero_after_any_reset: assert property (p_counters_zero_after_any_reset)
  else begin

    sva_pkg::note_failure($sformatf(
      "a_counters_zero_after_any_reset: first edge after a reset with timestamp_ms=%0d prescalar=%0d",
      timestamp_ms, dut_prescalar));

  end

c_counters_zero_after_any_reset: cover property (@(posedge clk) disable iff (!rst_n)
                                     rst_n && !out_of_reset);

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire

