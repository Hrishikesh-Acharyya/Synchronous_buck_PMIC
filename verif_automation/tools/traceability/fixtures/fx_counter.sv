/*

# Filename:         fx_counter.sv

# File Description: Fixture for the traceability self-check only - not part
#                   of the design, never simulated or synthesised. A small
#                   counter with a known contract, so trace_check.py can
#                   build a matrix whose gaps are known in advance.
#                   The counter wraps from its top value to zero. While
#                   enable is low the count holds. A load writes load_value
#                   into the count on the next clock. The count is never
#                   unknown out of reset.
#
# Global variables: None

*/
`timescale 1ns/1ps
`default_nettype none

module fx_counter (
    input  wire logic       clk,
    input  wire logic       rst_n,
    // enable: counts while high; the count holds while it is low
    input  wire logic       enable,
    // load: writes load_value into the count on the next clock
    input  wire logic       load,
    // load_value: the value a load writes
    input  wire logic [3:0] load_value,
    // count: the present count, zero out of reset
    output logic      [3:0] count
);

always_ff @(posedge clk or negedge rst_n) begin

    /*
    Purpose:
    ---
    The count: cleared by reset, loaded, counted or held.
    */

    if (!rst_n) begin

        count <= 4'd0;

    end
    else if (load) begin

        count <= load_value;

    end
    else if (enable) begin

        count <= count + 4'd1;

    end

end

endmodule

`default_nettype wire
