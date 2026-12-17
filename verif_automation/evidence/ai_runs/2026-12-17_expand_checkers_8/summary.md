# Contract expansion for `pmic_top` - 2026-12-17 - commit a7e630f

Scratch run: `2026-12-17_214343_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | already_checked | a_reset_safe, a_en_only_switching_states, a_en_gated_by_faults, a_pwm_only_when_modulator, a_pgood_only_running | - |
| C2 | description | static | - | - |
| C3 | description | static | - | - |
| C4 | description | needs_dut_port | a_en_gated_by_faults | - |
| C5 | description | needs_dut_port | - | - |
| C6 | description | needs_dut_port | a_switch_supply_is_pgood | - |
| C7 | description | static | - | - |
| C8 | description | untestable | a_miso_silent_without_telemetry | - |
| C9 | description | static | - | - |
| C10 | param:TELEMETRY_EN | static | a_miso_silent_without_telemetry | - |
| C11 | port:rst_n_pin | already_checked | a_reset_safe | - |
| C12 | port:PWM_out | added | - | a_pwm_on_time_capped, c_pwm_on_time_capped |
| C13 | port:En | already_checked | a_en_only_switching_states, a_en_gated_by_faults | - |
| C14 | port:PGOOD | already_checked | a_pgood_only_running, a_switch_supply_is_pgood | - |
| C15 | port:latch_out | cross_module | a_reset_safe, a_en_gated_by_faults | - |
| C16 | port:switch_supply | already_checked | a_switch_supply_is_pgood | - |
| C17 | port:Green_LED | scoreboard | - | - |
| C18 | port:pgood_LED | scoreboard | - | - |
| C19 | port:Red_LED1 | scoreboard | - | - |
| C20 | port:Red_LED2 | scoreboard | - | - |
| C21 | port:Red_LED3 | scoreboard | - | - |

- C1: "Instantiates the reset synchroniser and one input synchroniser per asynchronous pin, then wires the supervisor FSM to the soft-start ramp, per-cycle PWM mask, rolling fault window, hiccup cool-down, strike counter and power-good generator." - The instantiation itself is fixed at elaboration. The wiring it promises is checked where it shows at the pins and on the nets the supervisor is fed: reset makes every power-stage output safe; En follows the supervisor's switching states and every enable and hard fault it is wired to, the strike counter's latch_out included; PWM_out only ever passes a modulator pulse (and, new in group 6, is cut by the mask); PGOOD is confined to S_RUN.

- C2: "All clock domain crossing lives here: every signal from the analog side is comparator output with no relation to clk, and no submodule sees a raw pin." - A fact about the netlist - where the synchronisers sit and what each submodule is connected to - not about any value on a clock edge. A bound checker sees the synchronised nets only and cannot tell a raw pin from a synchronised one; it is a structural (CDC) review.

- C3: "Each asynchronous input is synchronised once and the result distributed." - As C2: the number of synchronisers per pin and their fan-out are fixed at elaboration.

- C4: "OTP, UVLO, latch_stat and the enable switch pass through input_debounce between the synchroniser and the supervisor." - a_en_gated_by_faults ties En to the debounced nets (OTP_sync_db, UVLO_sync_db, latch_stat_sync_db, en_from_switch_sync_db), but only as necessity: a supervisor fed from the undebounced synchronised net drops En earlier, which that assertion allows. Showing that a pulse shorter than the debounce never reaches the supervisor needs the synchronised nets before input_debounce (OTP_sync, UVLO_sync, latch_stat_sync, en_from_switch_sync), which are not ports of the checker. The filtering itself is input_debounce's checker's; the cocotb test short_glitches_filtered drives such pulses at the pins and checks the board through its model. Request in pkg_request.md.

- C5: "CP_trig does not: fault_arbiter's rolling window already provides the duration filter." - That the valley-current comparator reaches fault_arbiter undebounced needs CP_sync, which is not a port of the checker; the rolling window that filters it is fault_arbiter's and is checked by fault_arbiter_sva. Request in pkg_request.md.

- C6: "PGOOD_comp does not either: pgood_gen's deassert is immediate by design so the rail hands back before the output collapses." - The immediate deassert is pgood_gen's own clause, proven by pgood_gen_sva; the hand-back follows PGOOD on the same edge (a_switch_supply_is_pgood). What only the top adds - PGOOD_comp's synchronised net reaching pgood_gen with no filter in between - needs PGOOD_comp_sync, which is not a port of the checker. Request in pkg_request.md.

- C7: "TELEMETRY_EN selects the host-facing blocks in or out: SPI slave, register file, fault log, timestamp and PWM statistics, with the SPI line synchronisers and filters that exist only for them." - Which blocks a generate condition builds is fixed at elaboration.

- C8: "With it 0 the control path runs on the package defaults - the same values reg_file resets to - so a disabled build behaves exactly as an enabled one the host never writes." - An equivalence between two builds: a bound checker sees one build only. Only tb_top_cocotb binds this checker, and it builds TELEMETRY_EN=1, so a_miso_silent_without_telemetry is vacuous there; the TELEMETRY_EN=0 testbenches (tb_top_notel) bind no checkers. The comparison belongs to running the same board events on both builds.

- C9: "The Silicluster submission is the enabled build; the disabled build only costs the telemetry." - Which build is submitted, and what the other leaves out, is a configuration fact, not a value on a clock edge.

- C10: "TELEMETRY_EN: 1 builds the SPI host interface, register file, fault log, timestamp and PWM statistics; 0 leaves them out and ties the control values to their package defaults. A generate condition, so sv2v and synthesis see only one configuration." - A generate condition fixed at elaboration (C7, C8). The one clocked consequence the checker can see, MISO held low without telemetry, is a_miso_silent_without_telemetry, never armed in the enabled build the cocotb suite runs.

- C11: "asynchronous external reset, active low" - While the synchronised reset is low every power-stage output is safe. That the pin asserts the internal reset asynchronously is reset_sync's clause and checker.

- C12: "masked PWM to the LM5106 IN pin" - Group 3 (a_pwm_only_when_modulator) holds only that the pin never extends a modulator pulse; a PWM_out wired around pwm_mask passes it. The checker now counts the clocks the gate pulse has been high at the pin, from PWM_out alone, and asserts that a pulse still high after MAX_ON_COUNTS_DEFAULT high clocks (its last allowed clock, the package ceiling that max_on_limit is clamped to plus pwm_mask's one-clock offset) is low on the next edge; the count rises one per high clock from zero, so every longer pulse passes through that clock. A pin that bypasses the mask, or a mask fed a ceiling above the package maximum, fails when the modulator asks for more. Cover: a pulse on its last allowed clock. The per-cycle ceiling (the ramping max_on_counts) needs max_on_counts, not a port here; pwm_mask_sva checks it on the block.

- C13: "LM5106 enable driven by the supervisor FSM" - En is high only in S_SS or S_RUN and only while every enable is given and every hard fault the supervisor is wired to is clear.

- C14: "supply changeover and telemetry" - PGOOD is high only in S_RUN and drives the changeover pin exactly; telemetry is reg_file's (its checker and the cocotb scoreboard).

- C15: "CPLD-driven trip into the shared latch" - When the trip rises (MAX_STRIKES reached) and that it is set-only until reset are strike_counter's clauses on latch_assert, which pmic_top drives straight to the pin; strike_counter_sva proves them. The top's share - the pin low in reset, and a trip taking En down - is in a_reset_safe and a_en_gated_by_faults; c_latch_out_rises shows it fires.

- C16: "NPN drive for the housekeeping rail changeover" - switch_supply equals PGOOD on every edge.

- C17: "running, no fault present" - The checker's header hands which LEDs a sequence of board events lights to the cocotb model (supervisor_model.py); the LED pins are not ports of this checker, and fault_LED_sva checks the block's own map. If the designer wants the pin-level map as an I-claim as well, the request in pkg_request.md names the ports.

- C18: "output rail in regulation" - The checker's header hands which LEDs a sequence of board events lights to the cocotb model (supervisor_model.py); the LED pins are not ports of this checker, and fault_LED_sva checks the block's own map. If the designer wants the pin-level map as an I-claim as well, the request in pkg_request.md names the ports.

- C19: "latched trip (solid) or strikes outstanding (blink)" - The checker's header hands which LEDs a sequence of board events lights to the cocotb model (supervisor_model.py); the LED pins are not ports of this checker, and fault_LED_sva checks the block's own map. If the designer wants the pin-level map as an I-claim as well, the request in pkg_request.md names the ports.

- C20: "over-temperature" - The checker's header hands which LEDs a sequence of board events lights to the cocotb model (supervisor_model.py); the LED pins are not ports of this checker, and fault_LED_sva checks the block's own map. If the designer wants the pin-level map as an I-claim as well, the request in pkg_request.md names the ports.

- C21: "input undervoltage" - The checker's header hands which LEDs a sequence of board events lights to the cocotb model (supervisor_model.py); the LED pins are not ports of this checker, and fault_LED_sva checks the block's own map. If the designer wants the pin-level map as an I-claim as well, the request in pkg_request.md names the ports.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_pwm_on_time_capped | 91 |

Assertions armed: 7 before, 8 after. Covers hit: 14 of 14 before, 15 of 15 after. Testbench verdict: PASS (was PASS).

## Checker additions

```diff
--- a/sva/top/pmic_top_sva.sv
+++ b/sva/top/pmic_top_sva.sv
@@ -284,4 +284,103 @@
 */
 
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: CONTRACT-EXTRACTED CHECKERS
+         Clause C12 of the pmic_top contract, as make contract extracts it
+         from the module header, parameters and ports. Added by the
+         expand_checkers task; everything above this banner - the handwritten
+         groups 1 to 5 - is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+// model_pwm_on_clks: edges in a row, up to the one before, on which PWM_out
+//                    was high - the checker's own measure of the gate pulse
+//                    at the pin. ON_TIME_W bits hold MAX_ON_COUNTS_DEFAULT;
+//                    it saturates rather than wraps.
+logic [pmic_types_pkg::ON_TIME_W-1:0] model_pwm_on_clks;
+
+always_ff @(posedge clk or negedge rst_n) begin
+
+  /*
+  Purpose:
+  ---
+  Counts the clocks the gate pulse has been high at the pin, from PWM_out
+  alone, and restarts at every low clock.
+  */
+
+  if (!rst_n) begin
+
+    model_pwm_on_clks <= '0;
+
+  end
+  else if (!PWM_out) begin
+
+    model_pwm_on_clks <= '0;
+
+  end
+  else if (model_pwm_on_clks != '1) begin
+
+    model_pwm_on_clks <= model_pwm_on_clks + 1'b1;
+
+  end
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 6 (contract clause C12):
+         THE GATE PULSE AT THE PIN IS MASKED. The contract calls PWM_out the
+         "masked PWM to the LM5106 IN pin". Group 3 holds only that the pin
+         never extends the modulator's pulse; a PWM_out wired to the
+         synchronised modulator itself, around pwm_mask, passes it, and a
+         modulator stuck high would then hold the gate on for as long as it
+         stays high.
+
+         The ceiling the mask enforces is at most the package's
+         MAX_ON_COUNTS_DEFAULT: soft_start's ramp ends at max_on_limit, which
+         reg_file only ever clamps downward from that value (and a build
+         without telemetry ties to it), and pwm_mask cuts a pulse one clock
+         after its count reaches the ceiling. So no gate pulse at the pin is
+         high for more than MAX_ON_COUNTS_DEFAULT + 1 clocks: once the
+         checker's own count shows MAX_ON_COUNTS_DEFAULT high edges behind a
+         pulse that is still high, that is its last allowed clock, and PWM_out
+         must be low on the next edge. The count rises one per high clock
+         from zero, so every longer pulse passes through that clock. A pin
+         that bypasses the mask, or a mask fed a ceiling above the package
+         maximum, fails here when the modulator asks for more. One edge
+         forward, so gated by out_of_reset, as group 3 is.
+
+         Cover: the antecedent, a gate pulse on its last allowed clock - the
+         ceiling reached at the pin, not only approached.
+*/
+
+property p_pwm_on_time_capped;
+
+  @(posedge clk) disable iff (!rst_n)
+    (out_of_reset && PWM_out &&
+     (model_pwm_on_clks == pmic_types_pkg::ON_TIME_W'(pmic_types_pkg::MAX_ON_COUNTS_DEFAULT)))
+      |=> !PWM_out;
+
+endproperty
+
+a_pwm_on_time_capped: assert property (p_pwm_on_time_capped)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_pwm_on_time_capped: PWM_out still high after %0d + 1 high clocks, the package ceiling",
+      pmic_types_pkg::MAX_ON_COUNTS_DEFAULT));
+
+  end
+
+c_pwm_on_time_capped: cover property (@(posedge clk) disable iff (!rst_n)
+                        out_of_reset && PWM_out &&
+                        (model_pwm_on_clks == pmic_types_pkg::ON_TIME_W'(pmic_types_pkg::MAX_ON_COUNTS_DEFAULT)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Request for a sva_pkg helper or dut_ port - nothing was changed, the designer decides

Ports on pmic_top_sva, each connected by the existing .* in both binds: the synchronised nets before input_debounce (OTP_sync, UVLO_sync, latch_stat_sync, en_from_switch_sync) for C4, CP_sync for C5 and PGOOD_comp_sync for C6; optionally the five LED pins for C17-C21. See out/pkg_request.md.

Agent's note: One clause added: the on-time ceiling at the PWM_out pin (C12). The debounce and no-debounce clauses (C4-C6) need nets the checker does not see; the LED clauses are the cocotb model's by the checker's own header; TELEMETRY_EN=0 cannot be seen from the enabled build. PWM_out low whenever En is low is not a clause of this contract, and the RTL states that PWM_out is deliberately not gated by En (the LM5106 enable holds the gate low), so no such check was added.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
