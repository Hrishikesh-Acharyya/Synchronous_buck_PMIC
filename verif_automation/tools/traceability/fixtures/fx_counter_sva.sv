/*

# Filename:         fx_counter_sva.sv

# File Description: Fixture checker for fx_counter.sv - read by the
#                   traceability self-check only, never bound or
#                   simulated. Four PAC groups with known links, hits and
#                   kills (fixtures/fx_evidence.json): group 1 is fully
#                   verified, group 2 catches no mutant, group 3's cover is
#                   never hit, group 4 has no cover and no requirement.

# Global variables: None

*/

`default_nettype none

module fx_counter_sva (
    input  wire logic       clk,
    input  wire logic       rst_n,
    input  wire logic       enable,
    input  wire logic       load,
    input  wire logic [3:0] load_value,
    input  wire logic [3:0] count
);

/*
Purpose: PAC(Property, Assertion, Cover) Group 1:
         The count wraps from its top value to zero.
*/

a_count_wraps: assert property (@(posedge clk) disable iff (!rst_n)
  (enable && !load && count == 4'd15) |=> count == 4'd0);

c_count_wrapped: cover property (@(posedge clk) disable iff (!rst_n)
  enable && !load && count == 4'd15);

/*
Purpose: PAC(Property, Assertion, Cover) Group 2:
         While enable is low the count holds.
*/

a_hold_when_disabled: assert property (@(posedge clk) disable iff (!rst_n)
  (!enable && !load) |=> $stable(count));

c_held: cover property (@(posedge clk) disable iff (!rst_n) !enable && !load);

/*
Purpose: PAC(Property, Assertion, Cover) Group 3:
         A load writes load_value into the count on the next clock.
*/

a_load_takes_value: assert property (@(posedge clk) disable iff (!rst_n)
  load |=> count == $past(load_value));

c_loaded: cover property (@(posedge clk) disable iff (!rst_n) load);

/*
Purpose: PAC(Property, Assertion, Cover) Group 4:
         The count is never unknown out of reset.
*/

a_count_known: assert property (@(posedge clk) disable iff (!rst_n) !$isunknown(count));

endmodule

`default_nettype wire
