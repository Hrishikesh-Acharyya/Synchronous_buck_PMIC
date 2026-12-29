/*

# Filename:         pgood_gen_sva.sv

# File Description: Concurrent assertion checker for pgood_gen. Attached with
#                   bind so the RTL source carries no assertion constructs and
#                   the sv2v / Yosys ASIC path never sees them.
#                   PGOOD_DELAY_W is passed through from the bound instance so
#                   the saturation comparisons match the call site's width.
#
#                   PGOOD drives
#                   the changeover that moves the secondary analog circuitry
#                   off the input LDO and onto the converter's own output, so
#                   the load must be handed back before the rail collapses,
#                   not a clock after.
#
#                   The asymmetry is the whole point of the module: assertion
#                   is slow, gated on a full qualifying count, while
#                   deassertion is immediate.
#
#                   qualify_counter advances on the switching-cycle boundary,
#                   not on every clock - a counter that advanced per clock
#                   would give a delay roughly two orders of magnitude short
#                   and no other property would notice.

# Global variables: None

*/

`default_nettype none

module pgood_gen_sva #(
    // QUAL_CYCLES: switching cycles the rail must be continuously good before
    //              PGOOD asserts. The DUT compares qualify_counter against this
    //              directly, so the realised delay is the millisecond figure the
    //              parameter was derived from.
    parameter int QUAL_CYCLES   = pmic_types_pkg::PGOOD_DELAY_CYCLES,
    parameter int PGOOD_DELAY_W = $clog2(QUAL_CYCLES + 1)
)(
    input  wire logic                     clk,
    input  wire logic                     rst_n,
    input  wire logic                     pgood_comp,
    input  wire logic                     run_active,
    input  wire logic                     PGOOD,
    input  wire logic                     pwm_sync,
    // DUT internals, connected explicitly in bind_sva.sv
    input  wire logic [PGOOD_DELAY_W-1:0] dut_qualify_counter,
    input  wire logic                     dut_pwm_fall
);


/*
Purpose: PAC(Property, Assertion, Cover) Group 1:
         PGOOD is low at every edge while rst_n is low. Carries no disable iff
         - reset is the condition under test, and disabling on it would
         silence the property exactly when it has something to say. PGOOD is
         combinational on the counter, which reset clears, so this holds
         through the output expression rather than through a reset branch of
         its own.

         Limitation: only a reset an edge samples is checked. After a reset
         pulse that falls wholly between two edges the DUT holds its reset
         values on the next edge, but rst_n reads high there, so a register
         left off the asynchronous reset is not seen here. Group 17 in the
         RESET-PULSE GAPS section at the end of this file checks the reset
         values on the first edge after any reset, sampled or not.
*/

property p_rst_n_mean_pgood_low;

  @(posedge clk)
    (!rst_n) |-> (!PGOOD);

endproperty

a_rst_n_mean_pgood_low: assert property (p_rst_n_mean_pgood_low)
  else begin
    
    sva_pkg::note_failure($sformatf(
     "a_rst_n_mean_pgood_low: rst did not pull pgood low"));

  end

c_rst_n_mean_pgood_low: cover property (@(posedge clk) (!rst_n));



/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2:
         IMMEDIATE DEASSERT. If either live condition is low, PGOOD is low on
         that same edge - no clock of latency. This is the safety half of the
         module's asymmetry: the secondary circuitry must be handed back to
         the input LDO before the rail collapses, and a registered output
         would cost a clock the rail may not have.

*/

property p_pgood_drops_immediately;

  @(posedge clk) disable iff (!rst_n)
    (!pgood_comp || !run_active) |-> !PGOOD;

endproperty

a_pgood_drops_immediately: assert property (p_pgood_drops_immediately)
  else begin
    
    sva_pkg::note_failure($sformatf(
     "a_pgood_drops_immediately: pgood did not deassert on pgood_comp = %b, run_active = %b",
     pgood_comp,run_active));

  end

c_buck_is_not_in_smooth_run: cover property (@(posedge clk) disable iff
 (!rst_n) (!pgood_comp || !run_active));


/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         SLOW ASSERT. PGOOD high implies the qualifying count was reached -
         the rail cannot be declared good early. Same-edge, since PGOOD is
         combinational on the counter.

      
*/

property p_pgood_assertion;

  @(posedge clk) disable iff (!rst_n)
    PGOOD |-> dut_qualify_counter == QUAL_CYCLES;

endproperty

a_pgood_assertion: assert property (p_pgood_assertion)
  else begin
    
    sva_pkg::note_failure($sformatf(
     "a_pgood_assertion: PGOOD high even though qualify counter not saturated and is at = %0d",
     dut_qualify_counter));

  end

c_pgood_assertion: cover property (@(posedge clk) disable iff (!rst_n) PGOOD);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         The qualifying period measures CONSECUTIVE good cycles. Any dip below
         the comparator threshold, or any departure from S_RUN, clears the
         counter rather than pausing it, so the rail must earn the full delay
         again from zero.

         Antecedent is the same expression as c_buck_is_not_in_smooth_run in
         group 2, which is why this group carries no cover of its own.
*/

property p_qualify_counter_resets;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (!pgood_comp || !run_active)) |=> (dut_qualify_counter == 0);

endproperty

a_qualify_counter_resets: assert property (p_qualify_counter_resets)
  else begin
    
    sva_pkg::note_failure($sformatf(
     "a_qualify_counter_resets: run counter did not reset even though pgood comp = %b and run_active = %b",
     pgood_comp,run_active));

  end

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 5:
         The counter advances once per switching cycle, not once per clock.
         Any movement must have been preceded by a pwm_fall pulse.

         A counter that
         ticked per clock would still saturate, still gate PGOOD, still pass
         groups 3, 4 and 6 - and would qualify the rail roughly a hundred
         times too fast, which on a real board means handing the secondary
         load over before the output has settled.


*/

property p_run_counter_advances_on_pwm_fall;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && (dut_qualify_counter > $past(dut_qualify_counter))) |-> $past(dut_pwm_fall);

endproperty

a_run_counter_advances_on_pwm_fall: assert property (p_run_counter_advances_on_pwm_fall)
  else begin
    
    sva_pkg::note_failure($sformatf(
     "a_run_counter_advances_on_pwm_fall: run counter advanced without cause"));

  end

c_run_counter_advances_on_pwm_fall: cover property (@(posedge clk) disable iff (!rst_n)
  (dut_qualify_counter > $past(dut_qualify_counter)));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 6:
         The counter saturates at the target rather than wrapping. A wrap
         would drop the count back below the qualifying value and drag PGOOD
         low again on a rail that is still good - a spurious changeover back
         to the LDO.

         Only a saturated counter that is NOT being cleared is held to it: a
         drop in pgood_comp or run_active legitimately clears the counter,
         which group 4 asserts. The condition sits in the antecedent, on the
         same edge whose sampled inputs the RTL acts on. Placed as a guard on
         the consequent it read pgood_comp one clock late, so a rail drop-out
         of a single clock - cleared on edge N, rail good again by edge N+1 -
         was reported as a wrap.

         Limitation: a two-edge property guarded only by $past(rst_n). A reset
         pulse that falls wholly between its two edges clears the saturated
         counter with neither edge sampling rst_n low, so this group fires on
         correct hardware there. It stays as written; group 12 in the
         RESET-PULSE GAPS section at the end of this file is the same claim
         with the consequent gated on out_of_reset.
*/

property p_qualify_counter_saturates;

  @(posedge clk) disable iff (!rst_n)
        ($past(rst_n) && (dut_qualify_counter == QUAL_CYCLES) && pgood_comp && run_active)
        |=> $stable(dut_qualify_counter);

endproperty

a_qualify_counter_saturates: assert property (p_qualify_counter_saturates)
  else begin
    
    sva_pkg::note_failure($sformatf(
     "a_qualify_counter_saturates: run counter went past saturation, it reads = %0d", dut_qualify_counter));

  end

c_qualify_counter_saturates: cover property (@(posedge clk) disable iff (!rst_n)
 (dut_qualify_counter == QUAL_CYCLES));



/*
////////////////////////////////////////////////////////////////////////////////
*/


// Gap closure: groups 1, 2, 3 of the pgood_gen gap decisions

logic [PGOOD_DELAY_W-1:0] model_qual_count;
logic                     model_pwm_prev;
logic                     model_pwm_fall;

assign model_pwm_fall = model_pwm_prev && !pwm_sync;

always_ff @(posedge clk) begin

    /*
    Purpose:
    ---
    Checker-local reference for the qualifying count, rebuilt from the module's
    ports and its documented behaviour. The previous pwm_sync is remembered
    here, not read from the DUT, so a fault in the DUT's own edge detector or
    its reset values shows up as a difference. Reset clears everything; a bad
    rail or a departure from S_RUN restarts the count and wins over a cycle
    boundary on the same clock; otherwise the count advances once per falling
    edge of pwm_sync and holds at QUAL_CYCLES.
    */

    if (!rst_n) begin

        model_pwm_prev   <= 1'b0;
        model_qual_count <= '0;

    end
    else begin

        model_pwm_prev <= pwm_sync;

        if (!pgood_comp || !run_active) begin

            model_qual_count <= '0;

        end
        else if (model_pwm_fall && (model_qual_count != QUAL_CYCLES)) begin

            model_qual_count <= model_qual_count + PGOOD_DELAY_W'(1);

        end

    end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (closes gap groups 1 and 3):
         The DUT's qualifying counter equals the count of pwm_sync falling
         edges seen from outside since the start of the current good run, on
         every edge out of reset. The first edge after reset release is
         included, so a reset value that is wrong - in the counter or in the
         stored previous pwm_sync, which shows as a spurious cycle boundary on
         the first clock - is seen there. Qualification time is therefore
         timed in pwm_sync falling edges, not in the module's own pulse.

         Limitation: model_qual_count and model_pwm_prev have only a clocked
         reset, while the DUT resets asynchronously. A reset pulse that falls
         wholly between two edges clears the DUT's counter and pwm_sync_d but
         not the model, which keeps its count, so this group fires on correct
         hardware there. It stays as written; group 13 in the RESET-PULSE GAPS
         section at the end of this file is the same claim over a copy of the
         model with an asynchronous reset.
*/

property p_qualify_counter_matches_pwm_sync_falls;

  @(posedge clk) disable iff (!rst_n)
    dut_qualify_counter == model_qual_count;

endproperty

a_qualify_counter_matches_pwm_sync_falls: assert property (p_qualify_counter_matches_pwm_sync_falls)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_qualify_counter_matches_pwm_sync_falls: counter reads %0d, pwm_sync falling edges give %0d",
     dut_qualify_counter, model_qual_count));

  end

c_qualify_counter_midcount: cover property (@(posedge clk) disable iff (!rst_n)
  (model_qual_count != 0) && (model_qual_count != QUAL_CYCLES));

c_first_edge_after_reset_good: cover property (@(posedge clk) disable iff (!rst_n)
  !$past(rst_n) && pgood_comp && run_active && !pwm_sync);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 8 (closes gap group 1):
         PGOOD stays low until the externally timed count has reached
         QUAL_CYCLES falling edges of pwm_sync. A rise one cycle early, or on
         the wrong edge of pwm_sync, is seen on the edge where it happens.

         Limitation: reads model_qual_count, which a reset pulse between two
         edges does not clear (see group 7). After such a pulse with the model
         at QUAL_CYCLES the DUT qualifies again from zero, and this group does
         not hold PGOOD low through that time (missed check). It stays as
         written; group 14 in the RESET-PULSE GAPS section at the end of this
         file is the same claim over the asynchronously reset model.
*/

property p_pgood_low_until_timed_qualified;

  @(posedge clk) disable iff (!rst_n)
    (model_qual_count != QUAL_CYCLES) |-> !PGOOD;

endproperty

a_pgood_low_until_timed_qualified: assert property (p_pgood_low_until_timed_qualified)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pgood_low_until_timed_qualified: PGOOD high with only %0d pwm_sync falling edges counted",
     model_qual_count));

  end

c_timed_count_short_rail_good: cover property (@(posedge clk) disable iff (!rst_n)
  (model_qual_count != QUAL_CYCLES) && pgood_comp && run_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 9 (closes gap group 2):
         A cycle boundary on the same clock as a comparator dip or a departure
         from S_RUN restarts the count; it does not advance it. The count is
         zero on the next edge whatever the boundary did.
*/

property p_dip_on_cycle_boundary_restarts;

  @(posedge clk) disable iff (!rst_n)
    ($past(rst_n) && model_pwm_fall && (!pgood_comp || !run_active))
    |=> (dut_qualify_counter == 0);

endproperty

a_dip_on_cycle_boundary_restarts: assert property (p_dip_on_cycle_boundary_restarts)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_dip_on_cycle_boundary_restarts: counter reads %0d after a dip on a pwm_sync falling edge",
     dut_qualify_counter));

  end

c_dip_on_cycle_boundary: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && model_pwm_fall && (!pgood_comp || !run_active));

/*
////////////////////////////////////////////////////////////////////////////////
*/


/*
////////////////////////////////////////////////////////////////////////////////

Section: CONTRACT-EXTRACTED CHECKERS
         Clause C1 of the pgood_gen contract, as make contract extracts it
         from the module header, parameters and ports. Added by the
         expand_checkers task; everything above this banner - the handwritten
         groups 1 to 6 and the gap-closure groups 7 to 9 - is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 10 (contract clause C1):
         QUALIFIED MEANS ASSERTED. The slow assert is also sufficient: the
         contract says PGOOD "asserts once the output comparator has reported
         a good rail continuously for a qualifying period while the
         supervisor is regulating". Groups 3 and 8 hold only the other
         direction - PGOOD high implies the period was served - so a PGOOD
         stuck low passed every assertion and showed only as a lost cover.

         Once the checker's own count of pwm_sync falling edges
         (model_qual_count, group 7) has reached QUAL_CYCLES while the rail
         is good and the supervisor is in S_RUN, PGOOD must be high on that
         same edge. Deassertion is immediate on either live condition, so the
         qualified state with both conditions high leaves no clock in which
         PGOOD may still be low.

         The cover is the antecedent: a qualified rail with both live
         conditions high, the state the testbench must hold PGOOD in.

         Limitation: reads model_qual_count, which a reset pulse between two
         edges does not clear (see group 7). After such a pulse with the model
         at QUAL_CYCLES the DUT counts again from zero and PGOOD is rightly
         low, so this group fires on correct hardware there. It stays as
         written; group 15 in the RESET-PULSE GAPS section at the end of this
         file is the same claim over the asynchronously reset model.
*/

property p_pgood_asserts_when_qualified;

  @(posedge clk) disable iff (!rst_n)
    ((model_qual_count == QUAL_CYCLES) && pgood_comp && run_active) |-> PGOOD;

endproperty

a_pgood_asserts_when_qualified: assert property (p_pgood_asserts_when_qualified)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pgood_asserts_when_qualified: PGOOD low with %0d pwm_sync falling edges counted, pgood_comp = %b, run_active = %b",
     model_qual_count, pgood_comp, run_active));

  end

c_pgood_asserts_when_qualified: cover property (@(posedge clk) disable iff (!rst_n)
  (model_qual_count == QUAL_CYCLES) && pgood_comp && run_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/


/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidate M3 (judged intended) of the pgood_gen trace-mining run
         (make mine), by the mine_traces task, passed by its gate: lint clean,
         the module's testbench passing on the real RTL, every cover hit.
         Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M3):
         pwm_fall, the module's cycle-boundary pulse, is high on exactly the
         clocks where pwm_sync has just fallen - one clock per switching cycle,
         never otherwise - on every clock after the first out of reset. Group 5
         takes the pulse as the witness for a counter step and group 7 checks
         the counter against falling edges seen from outside, so a wrong pulse
         shows only while the counter is counting; a pulse that fires
         spuriously, or not at all, while the counter is cleared or saturated
         passed both. Trace mining found the relation on every counted clock
         pair of five traces (119,958).

         Limitation: the $past(rst_n) guard does not skip a reset pulse that
         falls wholly between the two edges. The pulse clears pwm_sync_d, so
         dut_pwm_fall is low on the next edge while $fell(pwm_sync) can read
         high, and this group fires on correct hardware there. It stays as
         written; group 16 in the RESET-PULSE GAPS section at the end of this
         file is the same claim gated on out_of_reset.
*/

// mined: past `pwm_fall == $fell(pwm_sync)`, support 119958 (tested on
// testbench 353, shadow 7986, shadow_r2 15946, shadow_r3 31947, shadow_r4
// 63853 clocks)

property p_pwm_fall_is_pwm_sync_falling_edge;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) |-> (dut_pwm_fall == $fell(pwm_sync));

endproperty

a_pwm_fall_is_pwm_sync_falling_edge: assert property (p_pwm_fall_is_pwm_sync_falling_edge)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pwm_fall_is_pwm_sync_falling_edge: pwm_fall is not the falling edge of pwm_sync"));

  end

c_pwm_fall_is_pwm_sync_falling_edge: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && dut_pwm_fall);

/*
////////////////////////////////////////////////////////////////////////////////
*/



/*
////////////////////////////////////////////////////////////////////////////////

Section: RESET-PULSE GAPS
         Owner decision: two-edge checks, the model and reset values that hold
         across a reset pulse that starts and ends between two clock edges.
         The DUT sees such a pulse (pwm_sync_d and qualify_counter reset
         asynchronously) but neither edge does, so $past(rst_n) and disable
         iff miss it, and the gap-closure model, reset only on a clock edge,
         keeps counting through it. Groups 6, 7, 10 and 11 can then fire on
         correct hardware, group 8 misses the re-qualification after it, and
         group 1 never sees the reset values that follow it. The groups below
         restate them so they hold across it. Safe as written: groups 2 and 3
         (one edge), groups 4 and 9 (a pulse leaves the counter at 0, the
         value they demand; group 9 reads the model's edge only in its
         antecedent), group 5 (a pulse leaves the counter at 0, never above
         its value one edge back). Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// out_of_reset: low from an asynchronous reset until the first clock edge with
//               rst_n high. Entering edge k it reads 1 only if no reset was
//               seen since edge k-1, and rst_n was high at edge k-1, so it
//               gates every claim that reaches one edge back or forward -
//               $past(rst_n) and disable iff see only the edges, and miss a
//               reset pulse that falls between two.
// model_pwm_prev_ar, model_qual_count_ar, model_pwm_fall_ar: the gap-closure
//               model of groups 7 to 9 again, with an asynchronous reset, so
//               a reset pulse that no edge sampled restarts it as it restarts
//               the DUT
logic                     out_of_reset;
logic [PGOOD_DELAY_W-1:0] model_qual_count_ar;
logic                     model_pwm_prev_ar;
logic                     model_pwm_fall_ar;

assign model_pwm_fall_ar = model_pwm_prev_ar && !pwm_sync;

always_ff @(posedge clk or negedge rst_n) begin

  /*
  Purpose:
  ---
  The checker's own reset tracker and the asynchronously reset copy of the
  gap-closure model, for the groups below. The model steps as the gap
  closure block's does: a bad rail or a departure from S_RUN restarts the
  count and wins over a cycle boundary on the same clock; otherwise the
  count advances once per falling edge of pwm_sync and holds at
  QUAL_CYCLES. Cleared asynchronously, so a reset pulse between two edges
  clears it, as it clears the DUT.
  */

  if (!rst_n) begin

    out_of_reset        <= 1'b0;
    model_pwm_prev_ar   <= 1'b0;
    model_qual_count_ar <= '0;

  end

  else begin

    out_of_reset      <= 1'b1;
    model_pwm_prev_ar <= pwm_sync;

    if (!pgood_comp || !run_active) begin

      model_qual_count_ar <= '0;

    end

    else if (model_pwm_fall_ar && (model_qual_count_ar != QUAL_CYCLES)) begin

      model_qual_count_ar <= model_qual_count_ar + PGOOD_DELAY_W'(1);

    end

  end

end

/*
Purpose: PAC(Property, Assertion, Cover) Group 12:
         THE COUNTER SATURATES, ACROSS A RESET PULSE. Group 6's claim - a
         saturated counter that is not being cleared holds - with the
         consequent gated on out_of_reset. Group 6 fires when a reset pulse
         falls between its two edges and clears the counter. The antecedent
         edge takes no guard: a counter at QUAL_CYCLES is never the first edge
         out of a reset, and on any edge that samples rst_n high the DUT
         acts on the sampled inputs.

         Cover as in group 6, here with out_of_reset high.
*/

property p_qualify_counter_saturates_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ((dut_qualify_counter == QUAL_CYCLES) && pgood_comp && run_active)
      |=> (out_of_reset -> $stable(dut_qualify_counter));

endproperty

a_qualify_counter_saturates_across_reset: assert property (p_qualify_counter_saturates_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_qualify_counter_saturates_across_reset: run counter went past saturation, it reads = %0d",
     dut_qualify_counter));

  end

c_qualify_counter_saturates_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
  out_of_reset && (dut_qualify_counter == QUAL_CYCLES) && pgood_comp && run_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 13:
         THE COUNTER MATCHES THE PWM_SYNC FALLS, ACROSS A RESET PULSE. Group
         7's claim - the DUT's qualifying counter equals the count of
         pwm_sync falling edges since the start of the current good run, on
         every edge out of reset - over model_qual_count_ar, which a reset
         pulse between two edges clears as it clears the DUT. Group 7's model
         keeps its count across such a pulse and fires. The first edge after
         any reset is included, as in group 7, so a counter or a stored
         previous pwm_sync left off the asynchronous reset shows here.

         Cover: a mid-count, as group 7's.
*/

property p_qualify_counter_matches_pwm_sync_falls_across_reset;

  @(posedge clk) disable iff (!rst_n)
    dut_qualify_counter == model_qual_count_ar;

endproperty

a_qualify_counter_matches_pwm_sync_falls_across_reset: assert property (p_qualify_counter_matches_pwm_sync_falls_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_qualify_counter_matches_pwm_sync_falls_across_reset: counter reads %0d, pwm_sync falling edges give %0d",
     dut_qualify_counter, model_qual_count_ar));

  end

c_qualify_counter_midcount_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
  (model_qual_count_ar != 0) && (model_qual_count_ar != QUAL_CYCLES));

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 14:
         PGOOD LOW UNTIL TIMED QUALIFIED, ACROSS A RESET PULSE. Group 8's
         claim over model_qual_count_ar: PGOOD stays low until the externally
         timed count, restarted by any reset, has reached QUAL_CYCLES. Group 8
         reads the clock-reset model, which after a pulse can stand at
         QUAL_CYCLES while the DUT qualifies again from zero, and so leaves
         that time unchecked.

         Cover as in group 8, over the asynchronously reset model.
*/

property p_pgood_low_until_timed_qualified_across_reset;

  @(posedge clk) disable iff (!rst_n)
    (model_qual_count_ar != QUAL_CYCLES) |-> !PGOOD;

endproperty

a_pgood_low_until_timed_qualified_across_reset: assert property (p_pgood_low_until_timed_qualified_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pgood_low_until_timed_qualified_across_reset: PGOOD high with only %0d pwm_sync falling edges counted",
     model_qual_count_ar));

  end

c_timed_count_short_rail_good_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
  (model_qual_count_ar != QUAL_CYCLES) && pgood_comp && run_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 15:
         QUALIFIED MEANS ASSERTED, ACROSS A RESET PULSE. Group 10's claim over
         model_qual_count_ar: once the count since the last reset, sampled or
         not, has reached QUAL_CYCLES with the rail good and the supervisor
         in S_RUN, PGOOD is high on that same edge. Group 10 reads the
         clock-reset model, which a pulse does not clear, and fires while the
         DUT rightly qualifies again.

         Cover: the antecedent, as group 10's.
*/

property p_pgood_asserts_when_qualified_across_reset;

  @(posedge clk) disable iff (!rst_n)
    ((model_qual_count_ar == QUAL_CYCLES) && pgood_comp && run_active) |-> PGOOD;

endproperty

a_pgood_asserts_when_qualified_across_reset: assert property (p_pgood_asserts_when_qualified_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pgood_asserts_when_qualified_across_reset: PGOOD low with %0d pwm_sync falling edges counted, pgood_comp = %b, run_active = %b",
     model_qual_count_ar, pgood_comp, run_active));

  end

c_pgood_asserts_when_qualified_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
  (model_qual_count_ar == QUAL_CYCLES) && pgood_comp && run_active);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 16:
         PWM_FALL IS THE FALLING EDGE OF PWM_SYNC, ACROSS A RESET PULSE. Group
         11's claim gated on out_of_reset instead of $past(rst_n).
         out_of_reset reads 1 at an edge only if rst_n was high at the edge
         before and no reset came between, which is exactly when pwm_sync_d
         holds the pwm_sync of that edge; a pulse between the edges clears
         pwm_sync_d, reads 0 here and disarms the claim, and the edge's
         reset value is group 17's.

         Cover: a fall with out_of_reset high, as group 11's.
*/

property p_pwm_fall_is_pwm_sync_falling_edge_across_reset;

  @(posedge clk) disable iff (!rst_n)
    out_of_reset |-> (dut_pwm_fall == $fell(pwm_sync));

endproperty

a_pwm_fall_is_pwm_sync_falling_edge_across_reset: assert property (p_pwm_fall_is_pwm_sync_falling_edge_across_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_pwm_fall_is_pwm_sync_falling_edge_across_reset: pwm_fall=%b, pwm_sync went %b -> %b",
     dut_pwm_fall, $past(pwm_sync), pwm_sync));

  end

c_pwm_fall_is_pwm_sync_falling_edge_across_reset: cover property (@(posedge clk) disable iff (!rst_n)
  out_of_reset && dut_pwm_fall);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 17:
         RESET VALUES ON THE FIRST EDGE AFTER ANY RESET. Group 1 checks PGOOD
         only while an edge samples rst_n low. On the first edge with rst_n
         high after a reset - sampled, or a pulse between two edges that no
         edge sampled - out_of_reset reads 0 and the DUT has not yet moved out
         of its reset values: the counter reads 0 and pwm_sync_d 0, so no
         cycle boundary shows there whatever pwm_sync reads. A pwm_sync_d left
         off the asynchronous reset keeps a high value across such a pulse
         and shows a spurious boundary here.

         Cover: that edge. The repository testbench builds no pulse between
         edges, so it is hit by the release edge of each ordinary reset.
*/

property p_reset_values_after_any_reset;

  @(posedge clk) disable iff (!rst_n)
    (rst_n && !out_of_reset) |-> ((dut_qualify_counter == '0) && !dut_pwm_fall);

endproperty

a_reset_values_after_any_reset: assert property (p_reset_values_after_any_reset)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_reset_values_after_any_reset: first edge after a reset with qualify_counter=%0d pwm_fall=%b",
     dut_qualify_counter, dut_pwm_fall));

  end

c_reset_values_after_any_reset: cover property (@(posedge clk) disable iff (!rst_n)
  rst_n && !out_of_reset);

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire

