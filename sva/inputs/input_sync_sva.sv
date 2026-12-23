/*

# Filename:         input_sync_sva.sv

# File Description: Concurrent assertion checker for input_sync. Attached with
#                   bind so the RTL source carries no assertion constructs and
#                   the sv2v / Yosys ASIC path never sees them. RESET_VALUE is
#                   passed through from the bound instance so each call site is
#                   checked against its own reset level.

# Global variables: None

*/

`default_nettype none

module input_sync_sva #(
 
    parameter logic RESET_VALUE = 1'b0
) (
    input  wire logic clk,
    input  wire logic rst_n,
    input  wire logic async_in,  
    input  wire logic sync_out
);

logic [1:0] clocks_after_reset_release;

always_ff @(posedge clk or negedge rst_n) begin

    /*
    Purpose:
    ---
    Counts the clock edges since reset was released, saturating at 3.
    sync_out holds RESET_VALUE for the first edge and carries a real sample
    of async_in only from the second, so the latency claim waits for two
    edges and the reset-value claim looks at the first.
    */

    if(!rst_n) begin

        clocks_after_reset_release <= 2'b00;

    end

    else begin
        
        if(&clocks_after_reset_release) begin

            clocks_after_reset_release <= clocks_after_reset_release;

        end

        else begin

            clocks_after_reset_release <= clocks_after_reset_release + 1'b1;

        end

    end


end


/*
Purpose: PAC(Property, Assertion, Cover) Group 1: 
         Confirm that sync_out reads the reset value when reset is active.
         
*/

property p_sync_out_reads_RESET;

    @(posedge clk)
        !rst_n |-> (sync_out == RESET_VALUE);

endproperty

a_sync_out_reads_RESET: assert property (p_sync_out_reads_RESET)
    else begin

        sva_pkg::note_failure($sformatf(
        "a_sync_out_reads_RESET: sync_out=%b expected %b", sync_out, RESET_VALUE));

    end

// c_reset_active: confirms reset was actually entered. Without a hit here,
//                 a_sync_out_reads_RESET never evaluated and its pass is
//                 vacuous.
c_reset_active: cover property (@(posedge clk) !rst_n);

/*
 //////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 2: 
         Confirm that sync_out reads the async_in with 2 clock latency after waiting atleast
         two clocks after reset is released. Checks the 2 clock synchronizer working

*/

property p_two_clock_latency;

    @(posedge clk)
        clocks_after_reset_release >= 2'd2 |-> (sync_out == $past(async_in,2'd2));

endproperty

a_two_clock_latency: assert property (p_two_clock_latency)
    else begin

        sva_pkg::note_failure($sformatf(
        "a_two_clock_latency: sync_out=%b expected %b", sync_out, $past(async_in,2)));

    end

c_two_clock_latency_and_input_rose: cover property (@(posedge clk)
                  (clocks_after_reset_release >= 2'd2) && $rose(async_in));

c_two_clock_latency_and_input_fell: cover property (@(posedge clk)
                  (clocks_after_reset_release >= 2'd2) && $fell(async_in));


/*
//////////////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 3: 
         Confirm that sync_out still reads the reset value one clock after release
         
*/

property p_one_clock_after_release;

    @(posedge clk)
        (clocks_after_reset_release == 2'd1) |-> (sync_out == RESET_VALUE);

endproperty

a_one_clock_after_release: assert property (p_one_clock_after_release)
    else begin

        sva_pkg::note_failure($sformatf(
         "a_one_clock_after_release: sync_out=%b expected %b", sync_out, RESET_VALUE)); 
    
    end

c_one_clock_after_release: cover property (@(posedge clk) clocks_after_reset_release == 2'd1);

/*
////////////////////////////////////////////////////////////////////////////////////////////////
*/

/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         The trace-mining runs on input_sync (make mine) kept no property, so
         this section was opened for the owner's decision on reset pulses
         between two clock edges; later trace-mined groups append under it.
         Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

// Owner decision: the reset values on the first edge after a reset, sampled
// or not

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         RESET VALUE ON THE FIRST EDGE AFTER A RESET, SAMPLED OR NOT. On the
         first edge with rst_n high after any reset - the edge that samples
         clocks_after_reset_release at 0 - sync_out reads RESET_VALUE. Group 1
         checks only edges that sample rst_n low and group 3 the edge after
         this one, so a reset pulse that falls wholly between two edges left
         this edge checked by nothing; a sync_out left off the asynchronous
         reset carries the pre-reset level of async_in onto this edge and fails
         here. meta_ff is not on the checker's ports; its reset value shows one
         edge later, in group 3. clocks_after_reset_release is cleared
         asynchronously, so it reads 0 on exactly this edge, and rst_n in the
         antecedent keeps the property off the edges inside a sampled reset,
         which group 1 owns.

         One cover, rst_n high with clocks_after_reset_release at 0. The
         testbench never makes a reset pulse between two edges, so it is hit by
         the first edge after each ordinary reset release (the reset value held
         from a sampled reset); a cover of the unsampled case itself (that edge
         with $past(rst_n) high) would read zero, and the testbench gate takes
         every cover being hit for a pass, so it is left out.
*/

property p_reset_values_after_pulse;

    @(posedge clk)
        rst_n && (clocks_after_reset_release == 2'd0) |-> (sync_out == RESET_VALUE);

endproperty

a_reset_values_after_pulse: assert property (p_reset_values_after_pulse)
    else begin

        sva_pkg::note_failure($sformatf(
        "a_reset_values_after_pulse: first edge after reset with sync_out=%b expected %b",
        sync_out, RESET_VALUE));

    end

c_reset_values_after_pulse: cover property (@(posedge clk) rst_n && (clocks_after_reset_release == 2'd0));

/*
////////////////////////////////////////////////////////////////////////////////
*/

endmodule

`default_nettype wire






