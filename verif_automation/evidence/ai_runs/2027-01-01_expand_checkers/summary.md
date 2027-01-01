# Contract expansion for `pmic_top` - 2027-01-01 - commit 060efda

Scratch run: `2027-01-01_032111_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | already_checked | a_reset_safe, a_en_only_switching_states, a_en_gated_by_faults, a_pwm_only_when_modulator, a_pgood_only_running | - |
| C2 | description | static | - | - |
| C3 | description | static | - | - |
| C4 | description | needs_dut_port | - | - |
| C5 | description | needs_dut_port | - | - |
| C6 | description | needs_dut_port | - | - |
| C7 | description | static | - | - |
| C8 | description | untestable | - | - |
| C9 | description | static | - | - |
| C10 | description | added | - | a_reset_clears_supply_and_miso, c_reset_clears_supply_and_miso |
| C11 | description | already_checked | a_reset_safe | - |
| C12 | description | added | - | a_flags_faulted_after_reset, c_flags_faulted_after_reset |
| C13 | description | added | - | a_start_when_allowed, c_start_when_allowed |
| C14 | description | added | - | a_pwm_follows_modulator, c_pwm_follows_modulator |
| C15 | description | already_checked | a_pwm_only_when_modulator | - |
| C16 | description | added | - | a_pwm_follows_while_off, c_pwm_follows_while_off |
| C17 | description | already_checked | a_en_gated_by_faults, a_shutdown_forces_off | - |
| C18 | description | added | - | a_run_entered_from_ss, c_run_entered_from_ss |
| C19 | description | needs_dut_port | - | - |
| C20 | description | scoreboard | - | - |
| C21 | description | added | - | a_latch_out_held_until_reset, c_latch_out_held_until_reset |
| C22 | description | scoreboard | - | - |
| C23 | description | added | - | a_pgood_after_run_qualify, c_pgood_after_run_qualify |
| C24 | description | already_checked | a_pgood_only_running, a_switch_supply_is_pgood | - |
| C25 | description | scoreboard | - | - |
| C26 | description | scoreboard | - | - |
| C27 | port:rst_n_pin | already_checked | a_reset_safe | - |
| C28 | port:MISO | cross_module | - | - |
| C29 | port:PWM_out | already_checked | a_pwm_only_when_modulator, a_pwm_on_time_capped | - |
| C30 | port:En | already_checked | a_en_only_switching_states, a_en_gated_by_faults | - |
| C31 | port:PGOOD | already_checked | a_pgood_only_running, a_switch_supply_is_pgood | - |
| C32 | port:latch_out | cross_module | a_reset_safe, a_en_gated_by_faults | - |
| C33 | port:switch_supply | already_checked | a_switch_supply_is_pgood | - |
| C34 | port:Green_LED | scoreboard | - | - |
| C35 | port:pgood_LED | scoreboard | - | - |
| C36 | port:Red_LED1 | scoreboard | - | - |
| C37 | port:Red_LED2 | scoreboard | - | - |
| C38 | port:Red_LED3 | scoreboard | - | - |
| C39 | param:TELEMETRY_EN | static | a_miso_silent_without_telemetry | - |

- C1: "Instantiates the reset synchroniser and one input synchroniser per asynchronous pin, then wires the supervisor FSM to the soft-start ramp, per-cycle PWM mask, rolling fault window, hiccup cool-down, strike counter and power-good generator." - The instantiation is fixed at elaboration; the wiring shows at the pins and on the nets the supervisor is fed, which groups 1 to 4 check: a block wired to the wrong net breaks one of them.

- C2: "All clock domain crossing lives here: every signal from the analog side is comparator output with no relation to clk, and no submodule sees a raw pin." - Where the synchronisers sit and what each submodule is connected to is a fact of the netlist, not a value on a clock edge.

- C3: "Each asynchronous input is synchronised once and the result distributed." - As C2: the number of synchronisers per pin and their fan-out are fixed at elaboration.

- C4: "OTP, UVLO, latch_stat and the enable switch pass through input_debounce between the synchroniser and the supervisor." - The checker sees only the debounced nets; that they are debounced copies of the synchronised pins needs the synchronised, undebounced nets (OTP_sync and the like) as ports. The reset value they start from is C12.

- C5: "CP_trig does not: fault_arbiter's rolling window already provides the duration filter." - That the valley-current comparator reaches fault_arbiter undebounced needs CP_sync or the pin, neither a port of this checker.

- C6: "PGOOD_comp does not either: pgood_gen's deassert is immediate by design so the rail hands back before the output collapses." - PGOOD_comp and its synchronised copy are not ports; the immediate deassert is pgood_gen's own clause in its checker. The hand-back follows PGOOD on the same edge (a_switch_supply_is_pgood).

- C7: "TELEMETRY_EN selects the host-facing blocks in or out: SPI slave, register file, fault log, timestamp and PWM statistics, with the SPI line synchronisers and filters that exist only for them." - Which blocks a generate condition builds is fixed at elaboration.

- C8: "With it 0 the control path runs on the package defaults - the same values reg_file resets to - so a disabled build behaves exactly as an enabled one the host never writes." - An equivalence between two builds; a bound checker sees one build, and the cocotb suite that binds this checker builds TELEMETRY_EN=1.

- C9: "The Silicluster submission is the enabled build; the disabled build only costs the telemetry." - A configuration fact about which build is submitted.

- C10: "Reset. rst_n_pin low clears every output at once." - Group 1 holds En, PWM_out, latch_out and PGOOD low in reset; switch_supply is tied to PGOOD only under disable iff and MISO not at all. The new group holds both low on every edge the synchronised reset is low. The LED pins are not ports of this checker; that the pin asserts the internal reset asynchronously is reset_sync's clause.

- C11: "It is also the protection latch's drain button, so the SCR and latch_out always clear together." - latch_out is low whenever the synchronised reset is low (group 1). The SCR itself is a board part, read back only through latch_stat.

- C12: "After release the fault flags read as faulted and the switch as off until each has qualified, so with the switch already on the converter starts about 20 ms after reset." - On the first edge out of reset (out_of_reset still low) the debounced OTP, UVLO and latch read-back are high and the debounced switch low. A debouncer reset to clear or on fails. How long each takes to qualify (the 20 ms) is input_debounce's clause in its own checker.

- C13: "Start. With the switch on, the host enable set and OTP, UVLO and the latch clear, En rises and soft start widens the on-time ceiling from 12 to 83 clocks (w), one clock every 16 switching cycles (w), about 2.5 ms in all." - An edge in S_OFF with every enable given and every hard fault clear is followed by S_SS, where En is high (group 2 ties En to the same conditions). A top that never starts passes every existing group. The ramp's start, step and end are soft_start's clauses; at the pin the ceiling is bounded by group 6.

- C14: "Gate. PWM_out is Osc_in three clocks later, cut to the ceiling plus one clock." - Groups 3 and 6 say only that the pin is never longer than the modulator or the package ceiling; a pin stuck low passes both. The cut keeps at least the first clock, so a rise of Osc_sync is on PWM_out one edge later. The Osc_in-to-Osc_sync part of the latency needs the pin.

- C15: "It is never longer than the modulator's pulse." - PWM_out high only when Osc_sync was high one edge before.

- C16: "It keeps following Osc_in while the converter is off: En is what stops the power stage." - C14's check with En low on both edges: a top that gates PWM_out with En, or shuts the mask outside S_SS and S_RUN, fails here.

- C17: "Stop. En falls once OTP_trig, UVLO_trig or latch_stat has been high for 1 ms, once the switch has been low for 20 ms, or when a valid SPI frame disables the converter." - En is low on any edge where a debounced fault is live, the debounced switch is off or the host enable is clear, and the supervisor is in S_OFF on the next. The 1 ms and 20 ms are input_debounce's; which frame disables is reg_file's and spi_slave's.

- C18: "It restarts through soft start when the cause has gone." - S_RUN is entered only from S_SS. That it restarts at all once the cause has gone is C13's a_start_when_allowed.

- C19: "Overcurrent. CP_trig is sampled once per switching cycle." - CP_sync and fault_arbiter's sample strobe are not ports of this checker; the sampling is fault_arbiter's clause.

- C20: "12 faulted cycles of the last 16 in S_RUN (w), or 28 of 32 in soft start (w), drop En for a cool-down of 10 ms after the first strike and 20 ms after the second (w), then soft start runs again." - Which strike level and cool-down a sequence of overcurrent cycles leads to is an M claim; the checker header hands it to the cocotb model (supervisor_model.py). The return through soft start is C18's a_run_entered_from_ss.

- C21: "The third strike (w) raises latch_out instead, and only reset clears it." - Once latch_out is high out of reset it stays high: a pin driven from anything that can fall fails. When the third strike falls is the cocotb model's.

- C22: "One second of fault-free S_RUN (w) clears the strikes; switching off or a host disable does not." - The strike count is not a port; what a sequence of events does to it is the cocotb model's, by the checker header.

- C23: "Power good. PGOOD and switch_supply rise after 9 ms of good PGOOD_comp in S_RUN." - When PGOOD rises, the checker's own count of Osc_sync rises since S_RUN was entered is at least PGOOD_DELAY_CYCLES less a slack of three cycles. A shorter delay or PGOOD_comp wired straight through fails. That PGOOD_comp was good needs the pin.

- C24: "They fall two clocks after PGOOD_comp does, or as soon as S_RUN is left." - PGOOD (and switch_supply with it) is low on every edge outside S_RUN. The two clocks after PGOOD_comp needs PGOOD_comp, not a port; pgood_gen's checker holds its immediate deassert.

- C25: "Indicators. Green_LED is lit in soft start and S_RUN with no fault live." - The LED pins are not ports of this checker; the checker header hands the LEDs to the cocotb model.

- C26: "Red_LED1 is solid on a latched trip and blinks, 125 ms on and 125 ms off, while strikes are outstanding; it can be lit together with Green_LED." - As C25.

- C27: "asynchronous external reset, active low; also drains the SCR latch" - While the synchronised reset is low every power-stage output is safe and latch_out is low; the asynchronous assertion is reset_sync's clause.

- C28: "SPI data out, supervisor to master; low outside read data" - What MISO carries in a frame, and that it is low outside read data, is spi_slave's clause (its checker); CS_n and the frame state are not ports here. In reset it is C10's new check.

- C29: "masked PWM to the LM5106 IN pin" - Never longer than the modulator's pulse, never above the package ceiling plus one clock.

- C30: "LM5106 enable driven by the supervisor FSM" - High only in S_SS or S_RUN and only with every enable given and every hard fault clear.

- C31: "supply changeover and telemetry" - High only in S_RUN and driving the changeover pin exactly; telemetry is reg_file's.

- C32: "CPLD-driven trip into the shared latch" - When the trip rises is strike_counter's clause; at the pin, it stops En (group 2), clears in reset (group 1) and is held until reset (C21).

- C33: "NPN drive for the housekeeping rail changeover" - switch_supply equals PGOOD on every edge.

- C34: "running, no fault present" - The LED pins are not ports of this checker; the checker header hands the LEDs to the cocotb model (supervisor_model.py).

- C35: "output rail in regulation" - The LED pins are not ports of this checker; the checker header hands the LEDs to the cocotb model (supervisor_model.py).

- C36: "latched trip (solid) or strikes outstanding (blink)" - The LED pins are not ports of this checker; the checker header hands the LEDs to the cocotb model (supervisor_model.py).

- C37: "over-temperature" - The LED pins are not ports of this checker; the checker header hands the LEDs to the cocotb model (supervisor_model.py).

- C38: "input undervoltage" - The LED pins are not ports of this checker; the checker header hands the LEDs to the cocotb model (supervisor_model.py).

- C39: "TELEMETRY_EN: 1 builds the SPI host interface, register file, fault log, timestamp and PWM statistics; 0 leaves them out and ties the control values to their package defaults. A generate condition, so sv2v and synthesis see only one configuration." - A generate condition fixed at elaboration (C7, C8); its one clocked consequence here, MISO low without telemetry, is group 5, never armed in the enabled build.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_flags_faulted_after_reset | 10 |
| c_latch_out_held_until_reset | 2397659 |
| c_pgood_after_run_qualify | 5 |
| c_pwm_follows_modulator | 180063 |
| c_pwm_follows_while_off | 137935 |
| c_reset_clears_supply_and_miso | 216 |
| c_run_entered_from_ss | 14 |
| c_start_when_allowed | 15 |

Assertions armed: 15 before, 23 after. Covers hit: 22 of 22 before, 30 of 30 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_pgood_after_run_qualify is thin: 5 hits (under 10)

## Checker additions

```diff
--- a/sva/top/pmic_top_sva.sv
+++ b/sva/top/pmic_top_sva.sv
@@ -643,4 +643,356 @@
 
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: CONTRACT-EXTRACTED CHECKERS
+         Clauses C10, C12, C13, C14, C16, C18, C21, C23 of the pmic_top
+         contract, as make contract extracts it from the module header,
+         parameters and ports. Added by the expand_checkers task; everything
+         above this banner - the handwritten groups 1 to 5, the earlier
+         contract-extracted group 6 and the trace-mined groups 7 to 13 - is
+         unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+// osc_sync_q: Osc_sync as sampled one edge earlier, cleared by reset - the
+//             checker's own edge detector for the switching-cycle count below
+logic osc_sync_q;
+// model_run_cycles: switching cycles (rises of Osc_sync) seen since S_RUN was
+//                   last entered, from the checker's ports alone; zero
+//                   whenever run_active is low and saturating at all-ones.
+//                   PGOOD_DELAY_W bits hold PGOOD_DELAY_CYCLES.
+logic [pmic_types_pkg::PGOOD_DELAY_W-1:0] model_run_cycles;
+
+always_ff @(posedge clk or negedge rst_n) begin
+
+  /*
+  Purpose:
+  ---
+  The reference group 21 measures PGOOD against: one count per switching
+  cycle while the supervisor stays in S_RUN, restarted at zero on every clock
+  outside it, built from Osc_sync and run_active only.
+  */
+
+  if (!rst_n) begin
+
+    osc_sync_q       <= 1'b0;
+    model_run_cycles <= '0;
+
+  end
+  else begin
+
+    osc_sync_q <= Osc_sync;
+    if (!run_active) begin
+
+      model_run_cycles <= '0;
+
+    end
+    else if (Osc_sync && !osc_sync_q && (model_run_cycles != '1)) begin
+
+      model_run_cycles <= model_run_cycles + 1'b1;
+
+    end
+
+  end
+
+end
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 14 (contract clause C10):
+         RESET CLEARS THE OTHER PINS TOO. The contract: "rst_n_pin low clears
+         every output at once." Group 1 holds En, PWM_out, latch_out and PGOOD
+         low in reset; switch_supply is tied to PGOOD only under disable iff
+         (group 4), so a changeover pin driven around the reset passes every
+         group, and nothing holds MISO in reset. Here both are low on every
+         edge the synchronised reset is low. A property about reset, so it
+         carries no disable iff. The LED pins are not ports of this checker.
+         Cover: reset seen with both pins low.
+*/
+
+property p_reset_clears_supply_and_miso;
+
+  @(posedge clk)
+    !rst_n |-> (!switch_supply && !MISO);
+
+endproperty
+
+a_reset_clears_supply_and_miso: assert property (p_reset_clears_supply_and_miso)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_reset_clears_supply_and_miso: in reset with switch_supply=%b MISO=%b",
+      switch_supply, MISO));
+
+  end
+
+c_reset_clears_supply_and_miso: cover property (@(posedge clk) !rst_n);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 15 (contract clause C12):
+         FAULTS READ AS FAULTED UNTIL QUALIFIED. The contract: "After release
+         the fault flags read as faulted and the switch as off until each has
+         qualified". On the first edge out of reset (rst_n high, out_of_reset
+         still low) the debounced OTP, UVLO and latch read-back the supervisor
+         is fed are high and the debounced switch is low. A top that resets a
+         debouncer to "clear" or "on" would let the converter start before its
+         input had qualified, and no group catches it: groups 2 and 11 only
+         gate En on the values as they are. No edge back is read.
+         Cover: the first edge after a reset release.
+*/
+
+property p_flags_faulted_after_reset;
+
+  @(posedge clk) disable iff (!rst_n)
+    !out_of_reset |-> (OTP_sync_db && UVLO_sync_db && latch_stat_sync_db && !en_from_switch_sync_db);
+
+endproperty
+
+a_flags_faulted_after_reset: assert property (p_flags_faulted_after_reset)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_flags_faulted_after_reset: first edge after reset with OTP=%b UVLO=%b latch_stat=%b switch=%b",
+      OTP_sync_db, UVLO_sync_db, latch_stat_sync_db, en_from_switch_sync_db));
+
+  end
+
+c_flags_faulted_after_reset: cover property (@(posedge clk) disable iff (!rst_n) !out_of_reset);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 16 (contract clause C13):
+         THE CONVERTER STARTS WHEN ALLOWED. The contract: "With the switch on,
+         the host enable set and OTP, UVLO and the latch clear, En rises and
+         soft start widens the on-time ceiling". Groups 2, 7, 10 and 11 say
+         only when En must be low; a top that never starts passes all of
+         them. Here an edge in S_OFF (no state decode high) with every enable
+         given and every hard fault clear is followed by S_SS on the next
+         edge. The ramp itself is soft_start's clause. One edge back and one
+         forward: out_of_reset on the antecedent edge, and on the next edge,
+         where a reset pulse between the two clears it.
+         Cover: the antecedent, S_OFF with every condition to start met.
+*/
+
+property p_start_when_allowed;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && out_of_reset && !ss_active && !run_active && !hiccup_active &&
+     en_from_switch_sync_db && spi_enable && !OTP_sync_db && !UVLO_sync_db &&
+     !latch_stat_sync_db && !latch_out)
+      |=> (!out_of_reset || ss_active);
+
+endproperty
+
+a_start_when_allowed: assert property (p_start_when_allowed)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_start_when_allowed: not in S_SS one edge after S_OFF with every start condition met (ss=%b run=%b hiccup=%b)",
+      ss_active, run_active, hiccup_active));
+
+  end
+
+c_start_when_allowed: cover property (@(posedge clk) disable iff (!rst_n)
+                        $past(rst_n) && out_of_reset && !ss_active && !run_active && !hiccup_active &&
+                        en_from_switch_sync_db && spi_enable && !OTP_sync_db && !UVLO_sync_db &&
+                        !latch_stat_sync_db && !latch_out);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 17 (contract clause C14):
+         THE GATE PULSE FOLLOWS THE MODULATOR. The contract: "PWM_out is
+         Osc_in three clocks later, cut to the ceiling plus one clock." Groups
+         3 and 6 say only that the pin is never longer than the modulator's
+         pulse or the package ceiling; a PWM_out stuck low passes both. Since
+         the cut leaves at least the first clock of every pulse, a rise of the
+         synchronised modulator is on the pin one edge later. The latency
+         from the Osc_in pin to Osc_sync needs the pin, not a port here. Two
+         edges back, so out_of_reset on this edge and the one before.
+         Cover: the antecedent, a modulator rise.
+*/
+
+property p_pwm_follows_modulator;
+
+  @(posedge clk) disable iff (!rst_n)
+    (out_of_reset && $past(out_of_reset) && $past(Osc_sync) && !$past(Osc_sync, 2)) |-> PWM_out;
+
+endproperty
+
+a_pwm_follows_modulator: assert property (p_pwm_follows_modulator)
+  else begin
+
+    sva_pkg::note_failure("a_pwm_follows_modulator: PWM_out low one edge after the modulator rose");
+
+  end
+
+c_pwm_follows_modulator: cover property (@(posedge clk) disable iff (!rst_n)
+                           out_of_reset && $past(out_of_reset) && $past(Osc_sync) && !$past(Osc_sync, 2));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 18 (contract clause C16):
+         THE GATE PULSE FOLLOWS WHILE OFF. Group 17 for the converter off: the
+         contract: "It keeps following Osc_in while the converter is off: En
+         is what stops the power stage." A top that gates PWM_out with En, or
+         holds the mask shut outside S_SS and S_RUN, fails here and not in
+         group 17's switching runs alone. The same claim, with En low on both
+         edges. Two edges back, so out_of_reset on this edge and the one
+         before.
+         Cover: the antecedent, a modulator rise with the converter off.
+*/
+
+property p_pwm_follows_while_off;
+
+  @(posedge clk) disable iff (!rst_n)
+    (out_of_reset && $past(out_of_reset) && !En && !$past(En) &&
+     $past(Osc_sync) && !$past(Osc_sync, 2)) |-> PWM_out;
+
+endproperty
+
+a_pwm_follows_while_off: assert property (p_pwm_follows_while_off)
+  else begin
+
+    sva_pkg::note_failure("a_pwm_follows_while_off: PWM_out low one edge after the modulator rose, converter off");
+
+  end
+
+c_pwm_follows_while_off: cover property (@(posedge clk) disable iff (!rst_n)
+                           out_of_reset && $past(out_of_reset) && !En && !$past(En) &&
+                           $past(Osc_sync) && !$past(Osc_sync, 2));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 19 (contract clause C18):
+         EVERY START GOES THROUGH SOFT START. The contract: "It restarts
+         through soft start when the cause has gone." (and the hiccup
+         paragraph's "then soft start runs again"). S_RUN is entered only from
+         S_SS: an edge in S_RUN after one outside it had S_SS on that one. A
+         top whose supervisor jumps from S_OFF or S_HICCUP straight to S_RUN
+         would put the full on-time ceiling on a discharged output; groups 8,
+         9 and 13 do not see the order of states. One edge back, so gated by
+         $past(rst_n) and out_of_reset.
+         Cover: the antecedent, S_RUN entered.
+*/
+
+property p_run_entered_from_ss;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && out_of_reset && run_active && !$past(run_active)) |-> $past(ss_active);
+
+endproperty
+
+a_run_entered_from_ss: assert property (p_run_entered_from_ss)
+  else begin
+
+    sva_pkg::note_failure("a_run_entered_from_ss: S_RUN entered from a state other than S_SS");
+
+  end
+
+c_run_entered_from_ss: cover property (@(posedge clk) disable iff (!rst_n)
+                         $past(rst_n) && out_of_reset && run_active && !$past(run_active));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 20 (contract clause C21):
+         ONLY RESET CLEARS THE TRIP. The contract: "The third strike (w)
+         raises latch_out instead, and only reset clears it." Once latch_out
+         is high on an edge out of reset it is still high on the next. The
+         strike counter's checker holds its own latch_assert set-only; a top
+         that drives the pin from anything that can fall - the hiccup state,
+         a strike count that later clears - passes it and fails here. When
+         the third strike falls is the cocotb model's. One edge back, so gated
+         by $past(rst_n) and out_of_reset.
+         Cover: the antecedent, the trip held.
+*/
+
+property p_latch_out_held_until_reset;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && out_of_reset && $past(latch_out)) |-> latch_out;
+
+endproperty
+
+a_latch_out_held_until_reset: assert property (p_latch_out_held_until_reset)
+  else begin
+
+    sva_pkg::note_failure("a_latch_out_held_until_reset: latch_out fell with no reset");
+
+  end
+
+c_latch_out_held_until_reset: cover property (@(posedge clk) disable iff (!rst_n)
+                                $past(rst_n) && out_of_reset && $past(latch_out));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 21 (contract clause C23):
+         POWER GOOD WAITS 9 MS OF S_RUN. The contract: "PGOOD and
+         switch_supply rise after 9 ms of good PGOOD_comp in S_RUN." The
+         package states the interval as PGOOD_DELAY_CYCLES switching cycles,
+         "less up to one partial first cycle". The rail must be good the
+         whole time, so S_RUN must have lasted at least that long: when PGOOD
+         rises, the checker's own count of modulator cycles since S_RUN was
+         entered (model_run_cycles) is within a small slack of
+         PGOOD_DELAY_CYCLES - three cycles, for the partial first cycle and
+         the synchroniser and strobe delays between Osc_sync and the
+         qualifying counter. Group 12 holds only that PGOOD does not rise on
+         S_RUN's first clock; a top that wires a shorter delay, or PGOOD_comp
+         straight to PGOOD, fails here. That PGOOD_comp was good needs the
+         pin, not a port here. switch_supply follows PGOOD (group 4). One
+         edge back, so gated by $past(rst_n) and out_of_reset.
+         Cover: the antecedent, PGOOD rising.
+*/
+
+property p_pgood_after_run_qualify;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && out_of_reset && PGOOD && !$past(PGOOD))
+      |-> (model_run_cycles >= pmic_types_pkg::PGOOD_DELAY_W'(pmic_types_pkg::PGOOD_DELAY_CYCLES - 3));
+
+endproperty
+
+a_pgood_after_run_qualify: assert property (p_pgood_after_run_qualify)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_pgood_after_run_qualify: PGOOD rose after %0d switching cycles of S_RUN, below %0d - 3",
+      model_run_cycles, pmic_types_pkg::PGOOD_DELAY_CYCLES));
+
+  end
+
+c_pgood_after_run_qualify: cover property (@(posedge clk) disable iff (!rst_n)
+                             $past(rst_n) && out_of_reset && PGOOD && !$past(PGOOD));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

Agent's note: Eight clauses added, as groups 14 to 21 in a second Contract-extracted checkers section below the trace-mined groups: reset clears switch_supply and MISO (C10), the debounced flags start faulted (C12), the converter starts when allowed (C13), the gate pulse follows the modulator in every state and while off (C14, C16), S_RUN is entered only from S_SS (C18), only reset clears latch_out (C21) and PGOOD waits PGOOD_DELAY_CYCLES of S_RUN (C23). The checker already holds an earlier Contract-extracted checkers section (group 6), and the new section must sit below the trace-mined groups, so the file has the banner twice. The debounce and no-debounce clauses need nets the checker does not see; the strike, hiccup and LED clauses are the cocotb model's by the checker's own header.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
