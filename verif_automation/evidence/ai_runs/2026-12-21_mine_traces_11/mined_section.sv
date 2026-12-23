/*
////////////////////////////////////////////////////////////////////////////////

Section: TRACE-MINED CHECKERS
         From candidates M10, M17 (judged intended) of the fault_cause trace-
         mining run (make mine), by the mine_traces task, passed by its gate:
         lint clean, the module's testbench passing on the real RTL, every
         cover hit. Everything above this banner is unchanged.

////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 7 (trace-mined candidate M10):
         INPUT CONTRACT. The OVP inference reads latch_state high with
         latch_assert low as an analog trip. That is sound only because a CPLD
         trip raises latch_assert first and the latch and latch_assert clear
         together (rst_n is the drain button): so on the clock after
         latch_assert was high the latch never reads set with latch_assert low.
         A violation would log a CPLD trip as OVP; this points at
         strike_counter or the latch read-back, not at fault_cause.
*/

// mined: next `latch_assert |=> !ovp`, support 65082 (antecedent held on
// testbench 29, shadow 1561, shadow_r2 4400, shadow_r3 7661, shadow_r4 12206,
// shadow_r5 15472, shadow_r6 11527, shadow_r7 12226 clocks); restated:
// restated: ovp as (latch_state && !latch_assert) (ovp defined on the value
// combinations the traces reached)

property p_contract_latch_clears_with_trip;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && latch_assert |=> (out_of_reset -> !(latch_state && !latch_assert));

endproperty

a_contract_latch_clears_with_trip: assert property (p_contract_latch_clears_with_trip)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_contract_latch_clears_with_trip: the latch read back set with latch_assert low on the clock after latch_assert was high, which would record a CPLD trip as OVP"));

  end

c_contract_latch_clears_with_trip: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && latch_assert && latch_state);

/*
////////////////////////////////////////////////////////////////////////////////
*/

/*
Purpose: PAC(Property, Assertion, Cover) Group 8 (trace-mined candidate M17):
         INPUT CONTRACT. On the clock after latch_assert is high, the OVP
         reading (latch_state with latch_assert low) does not change: a CPLD
         trip and the latch it sets clear together, by reset alone, so
         latch_assert never falls while the latch reads set. The same condition
         as the trip contract above, stated as stability; both point at the
         neighbours, not at fault_cause.
*/

// mined: changes_only_when `ovp changes only on the clock after
// !latch_assert`, support 290 (tested on testbench 498, shadow 15807,
// shadow_r2 31655, shadow_r3 63168, shadow_r4 126449, shadow_r5 126427,
// shadow_r6 126477, shadow_r7 126439 clocks); restated: restated: ovp as
// (latch_state && !latch_assert) (ovp defined on the value combinations the
// traces reached)

property p_contract_no_ovp_after_trip;

  @(posedge clk) disable iff (!rst_n)
    $past(rst_n) && latch_assert |=> (out_of_reset -> $stable(latch_state && !latch_assert));

endproperty

a_contract_no_ovp_after_trip: assert property (p_contract_no_ovp_after_trip)
  else begin

    sva_pkg::note_failure($sformatf(
     "a_contract_no_ovp_after_trip: the OVP reading changed on the clock after latch_assert was high"));

  end

c_contract_no_ovp_after_trip: cover property (@(posedge clk) disable iff (!rst_n)
  $past(rst_n) && latch_assert && $past(latch_assert));

/*
////////////////////////////////////////////////////////////////////////////////
*/

