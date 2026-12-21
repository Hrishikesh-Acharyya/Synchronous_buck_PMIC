# Trace-mined candidates judged for `fault_LED` - 2026-12-21 - commit 1f9be6e

Scratch run: `2026-12-21_194605_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 1.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | bounded_response | `(blink_counter == 3'd0) |-> ##[1:4] blink` | 28004 | already_checked | a_blink_counter_advances, a_blink_counter_wraps, a_blink_toggles_on_wrap, a_blink_stable_otherwise | - |
| M2 | changes_with | `blink changes only on a clock where (blink_counter == 3'd0)` | 27960 | already_checked | a_blink_stable_otherwise, a_blink_toggles_on_wrap, a_blink_counter_wraps | - |
| M3 | pulse_width | `blink is high at least 4 clocks at a time` | 14014 | already_checked | a_blink_counter_advances, a_blink_counter_wraps, a_blink_toggles_on_wrap, a_blink_stable_otherwise | - |
| M4 | min_gap | `Green_LED stays low at least 2 clocks between pulses` | 554 | coincidence | - | - |
| M5 | counter_step | `blink_counter steps only by +1, clear to 0` | 84043 | already_checked | a_blink_counter_advances, a_blink_counter_wraps | - |
| M6 | recurs | `blink holds at least once in every 5 consecutive clocks` | 111861 | already_checked | a_blink_counter_advances, a_blink_counter_wraps, a_blink_toggles_on_wrap, a_blink_stable_otherwise, a_blink_timebase_clear_in_reset | - |
| M7 | implies_and | `(otp_state && latch_state) -> !Green_LED` | 1695 | coincidence | - | - |
| M8 | implies_and | `(latch_assert && ss_active) -> Green_LED` | 85 | coincidence | - | - |
| M9 | implies_and | `(latch_state && latch_assert) -> Red_LED1` | 1031 | coincidence | - | - |
| M10 | implies_and | `(latch_state && latch_assert) -> !Green_LED` | 1031 | coincidence | - | - |
| M11 | implies_and | `(uvlo_state && latch_assert) -> !Green_LED` | 909 | coincidence | - | - |
| M12 | implies_and | `(uvlo_state && latch_state) -> !Green_LED` | 771 | coincidence | - | - |
| M13 | after_reset | `!blink holds on the first 4 clocks after every reset release` | 132 | intended | - | kept: a_blink_first_step_after_release |

Verdicts: intended 1, already_checked 5, coincidence 7, looks_wrong 0

## Intended

- M13 `!blink holds on the first 4 clocks after every reset release` (support 132): The RTL header promises: the blink timebase is free-running from reset and starts low; the blink on Red_LED1 rises on the (LED_BLINK_HALF_CLKS+1)-th clock edge that samples rst_n high. Group 9 clears the counter and blink while rst_n is low, and groups 7 and 8 pin every step after that - but Groups 7 and 8 start every antecedent with $past(rst_n), so the attempt on the first edge after a release (rst_n low on the edge before) never fires: the timebase's first step out of reset, from that edge to the next, is checked by no assertion (the logic proof finds the same gap - this candidate is not implied, while its siblings from counter values 1 and 2 are). So a timebase whose first step out of reset was wrong (blink inverted on the first clock, or the counter loaded to another value) would leave Red_LED1 blinking on the wrong phase for the whole run with every assertion passing. The mined rule, blink low on the first 4 clocks after a release, is that promise for this build's LED_BLINK_HALF_CLKS = 4 only, so it is restated in the parameter's terms: on the first step out of reset the counter and blink move exactly as groups 7 and 8 say they move on every later step. With group 9 (the reset values) this gives the header's promise for any LED_BLINK_HALF_CLKS, and with it M1, M2, M3, M5 and M6 hold on every clock.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M4 `Green_LED stays low at least 2 clocks between pulses` (support 554): Green_LED is (ss_active || run_active) && !fault_live one edge back (group 3) and nothing in the module stretches it, so a single clock on which that condition drops - a one-clock fault glitch while running, or a one-clock gap between ss_active and run_active - gives a one-clock dark gap. The stimulus never made a one-clock drop between two lit stretches: the shadow profile couples the faults to the supervisor leaving S_SS or S_RUN, and the testbench's fault pulses end the run. Legal behaviour the module does not exclude.
- M7 `(otp_state && latch_state) -> !Green_LED` (support 1695): otp_state and latch_state together with Green_LED lit is legal for one clock: Green_LED is registered and shows (ss_active || run_active) && !fault_live from the edge before (group 3), so a fault raised on this clock does not darken it until the next. The rule held only because the stimulus never raised these two faults on the same clock straight after a healthy running clock; N9 and N10 are the same shape with other pairs of faults, and they broke exactly so (E1, E3).
- M8 `(latch_assert && ss_active) -> Green_LED` (support 85): latch_assert in S_SS with Green_LED lit holds only on the first clock of the latch_assert: Green_LED shows the edge before (group 3), so with latch_assert held a second clock in S_SS, or with a fault already live the clock before, Green_LED is dark with latch_assert and ss_active both high. The stimulus had the two together only on the one clock before ss_active fell (85 clocks): the real supervisor leaves S_SS on the next edge, but fault_LED takes ss_active and latch_assert as independent inputs and promises nothing about their order.
- M9 `(latch_state && latch_assert) -> Red_LED1` (support 1031): Red_LED1 goes solid one edge after a latch (group 4), not on the same edge: if latch_state and latch_assert rose together from a clean clock, Red_LED1 would still be dark, or blinking, on that edge. The stimulus never raised the two together from a clean clock; in the system latch_state is the debounced read-back of the latch and follows latch_assert by several clocks, but the module takes them independently.
- M10 `(latch_state && latch_assert) -> !Green_LED` (support 1031): latch_state and latch_assert together with Green_LED lit is legal for one clock, for the one-edge lag of group 3 (as M7). The stimulus never raised the two onto a clock that followed a healthy running clock.
- M11 `(uvlo_state && latch_assert) -> !Green_LED` (support 909): uvlo_state and latch_assert together with Green_LED lit is legal for one clock, for the one-edge lag of group 3 (as M7). The stimulus never raised the two onto a clock that followed a healthy running clock.
- M12 `(uvlo_state && latch_state) -> !Green_LED` (support 771): uvlo_state and latch_state together with Green_LED lit is legal for one clock, for the one-edge lag of group 3 (as M7). The stimulus never raised the two onto a clock that followed a healthy running clock.

## Already checked

- M1 `(blink_counter == 3'd0) |-> ##[1:4] blink` (support 28004): From blink_counter == 0 with blink low, the counter climbs by one to BLINK_MAX (group 7) and blink inverts on the clock after it (group 8), so blink is high within LED_BLINK_HALF_CLKS clocks; every trace was built with LED_BLINK_HALF_CLKS = 4 (BLINK_MAX 3), so the 4 is this build's and the rule in the parameter's terms is what groups 7 and 8 state. Groups 7 and 8 start every antecedent with $past(rst_n), so the attempt on the first edge after a release (rst_n low on the edge before) never fires: the timebase's first step out of reset, from that edge to the next, is checked by no assertion (the logic proof finds the same gap - this candidate is not implied, while its siblings from counter values 1 and 2 are). That first step is the one clock this rule is not checked on; the group given under M13 closes it, and with it in place the rule follows everywhere.
- M2 `blink changes only on a clock where (blink_counter == 3'd0)` (support 27960): blink changes only on the clock after the counter was at BLINK_MAX (group 8's stability half) and the counter is 0 on that clock (group 7's wrap). Groups 7 and 8 start every antecedent with $past(rst_n), so the attempt on the first edge after a release (rst_n low on the edge before) never fires: the timebase's first step out of reset, from that edge to the next, is checked by no assertion (the logic proof finds the same gap - this candidate is not implied, while its siblings from counter values 1 and 2 are). A blink that changed on that first step would not fail groups 7 and 8; the group given under M13 pins the first step, so with it the rule holds on every clock.
- M3 `blink is high at least 4 clocks at a time` (support 14014): blink holds while the counter is below BLINK_MAX and inverts after it (group 8), and the counter takes exactly LED_BLINK_HALF_CLKS clocks per half period (group 7), so every high half period is exactly LED_BLINK_HALF_CLKS long; the 4 is this build's LED_BLINK_HALF_CLKS. Groups 7 and 8 start every antecedent with $past(rst_n), so the attempt on the first edge after a release (rst_n low on the edge before) never fires: the timebase's first step out of reset, from that edge to the next, is checked by no assertion (the logic proof finds the same gap - this candidate is not implied, while its siblings from counter values 1 and 2 are). A blink that rose on that first step, with the counter loaded near BLINK_MAX, would give a short pulse no assertion sees; the group given under M13 closes that.
- M5 `blink_counter steps only by +1, clear to 0` (support 84043): Group 7: the counter steps by +1 below BLINK_MAX and to 0 at it; no hold, no other step. Groups 7 and 8 start every antecedent with $past(rst_n), so the attempt on the first edge after a release (rst_n low on the edge before) never fires: the timebase's first step out of reset, from that edge to the next, is checked by no assertion (the logic proof finds the same gap - this candidate is not implied, while its siblings from counter values 1 and 2 are). The draft's $past(rst_n) guard does test that first step (on the edge after it), so it is the one step of this rule the checker misses; the group given under M13 pins it.
- M6 `blink holds at least once in every 5 consecutive clocks` (support 111861): Groups 7 and 8 make every low half period exactly LED_BLINK_HALF_CLKS clocks, and after a reset the timebase starts from zero with blink low (group 9), so blink is low at most LED_BLINK_HALF_CLKS counted clocks in a row (5 here is this build's LED_BLINK_HALF_CLKS + 1). Groups 7 and 8 start every antecedent with $past(rst_n), so the attempt on the first edge after a release (rst_n low on the edge before) never fires: the timebase's first step out of reset, from that edge to the next, is checked by no assertion (the logic proof finds the same gap - this candidate is not implied, while its siblings from counter values 1 and 2 are). The group given under M13 closes it.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | changes_only_when | `Green_LED changes only on the clock after !Red_LED2` | 1289 | E2, E6 | legal_corner_case | a_green_shows_healthy_running, a_red2_follows_otp | - |
| N2 | changes_with | `Red_LED2 changes only on a clock where !Green_LED` | 485 | E2, E6 | legal_corner_case | a_green_shows_healthy_running, a_red2_follows_otp | - |
| N3 | holds_until | `Red_LED3, once true, ends only on the clock after !ss_active` | 10246 | E5 | legal_corner_case | a_red3_follows_uvlo | - |
| N4 | holds_until | `!currently_faulted, once true, ends only on the clock after !Red_LED2` | 73364 | E11, E12 | legal_corner_case | a_red2_follows_otp, a_red3_follows_uvlo | - |
| N5 | holds_until | `currently_faulted, once true, ends only on the clock after !ss_active` | 38771 | E6, E13, E14 | legal_corner_case | a_green_shows_healthy_running | - |
| N6 | mutex | `never Red_LED2 and ss_active together` | 11878 | E4, E5 | legal_corner_case | a_red2_follows_otp | - |
| N7 | mutex | `never Red_LED3 and ss_active together` | 10246 | E4, E10 | legal_corner_case | a_red3_follows_uvlo | - |
| N8 | next | `Red_LED2 |=> !Green_LED` | 11865 | E2, E6 | legal_corner_case | a_green_shows_healthy_running, a_red2_follows_otp | - |
| N9 | implies_and | `(otp_state && uvlo_state) -> !Green_LED` | 1011 | E1 | legal_corner_case | a_green_shows_healthy_running | - |
| N10 | implies_and | `(otp_state && latch_assert) -> !Green_LED` | 927 | E3 | legal_corner_case | a_green_shows_healthy_running, a_red1_solid_on_latch, a_red2_follows_otp | - |
| N11 | implies_and | `(run_active && !pgood) -> Green_LED` | 10442 | E7, E8, E9 | legal_corner_case | a_green_shows_healthy_running | - |

Anomaly verdicts: legal_corner_case 11, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `Green_LED changes only on the clock after !Red_LED2` (support 1289, broken 2 times): E2 (testbench clock 152) and E6 (clock 293): otp_state fell at -1 while running with no other fault live, so Green_LED rose at *0 on the same edge Red_LED2 fell from showing the OTP of -2. Every indicator is registered and follows its own input one edge back (groups 2 and 3); both LEDs are right at every clock, and the rule only held because the stimulus usually ends an OTP after the supervisor has left S_SS or S_RUN.
- N2 `Red_LED2 changes only on a clock where !Green_LED` (support 485, broken 2 times): E2 and E6: Red_LED2 fell and Green_LED rose on the same edge, both following the clock at -1 where otp_state was already low and the converter running. Each follows its input one edge back (groups 2 and 3).
- N3 `Red_LED3, once true, ends only on the clock after !ss_active` (support 10246, broken 1 time): E5 (testbench clock 290): uvlo_state, high from -4, fell at -1 while ss_active stayed high, so Red_LED3 fell at *0 with ss_active still high. Red_LED3 is uvlo_state one edge back (group 2) and has nothing to do with ss_active; the rule held elsewhere because the stimulus usually ends an undervoltage after the supervisor is out of S_SS.
- N4 `!currently_faulted, once true, ends only on the clock after !Red_LED2` (support 73364, broken 2 times): E11 and E12 (shadow_r2): otp_state fell at -1 and uvlo_state rose at *0, so the fault inputs were all clear for one clock while Red_LED2 still showed the OTP of -2. The rule is a pattern of the inputs (currently_faulted is their OR), which are free; the module promises nothing about them, and Red_LED2, Red_LED3 and Green_LED are right at every clock (groups 2 and 3).
- N5 `currently_faulted, once true, ends only on the clock after !ss_active` (support 38771, broken 3 times): E6 (otp_state fell at -1 in S_SS), E13 (a one-clock uvlo_state at -1 in S_SS) and E14 (a one-clock latch_assert at -1 in S_SS): a fault cleared while ss_active stayed high. The rule is a pattern of the inputs, which the module takes as they come; the indicators follow them one edge later (groups 2 to 5).
- N6 `never Red_LED2 and ss_active together` (support 11878, broken 2 times): E4 (testbench clock 286): ss_active rose at *0 while Red_LED2 still showed the OTP of -1; E5 (clock 290): otp_state high at -1 and *0 with ss_active high, so Red_LED2 lit in S_SS. Red_LED2 follows otp_state one edge back (group 2); fault_LED makes no promise tying the over-temperature indicator to the supervisor state.
- N7 `never Red_LED3 and ss_active together` (support 10246, broken 2 times): E4: uvlo_state high while ss_active rose; E10 (clock 424): uvlo_state rose at -1 with ss_active high, so Red_LED3 lit in S_SS at *0. Red_LED3 follows uvlo_state one edge back (group 2). Legal.
- N8 `Red_LED2 |=> !Green_LED` (support 11865, broken 2 times): E2 and E6: Red_LED2 at -1 showed the OTP of -2, and Green_LED at *0 showed the healthy running clock at -1. Every indicator is registered and follows its own input one edge back (groups 2 and 3).
- N9 `(otp_state && uvlo_state) -> !Green_LED` (support 1011, broken 1 time): E1 (testbench clock 134): otp_state and uvlo_state rose together at *0 after a healthy running clock, so Green_LED was still lit at *0 and dark at +1. Green_LED is the edge before's running-and-no-fault (group 3), so a same-clock fault does not darken it. Legal; the same lag makes M7 and M10 to M12 coincidences.
- N10 `(otp_state && latch_assert) -> !Green_LED` (support 927, broken 1 time): E3 (testbench clock 187): otp_state and latch_assert rose together at *0 after a healthy running clock; Green_LED went dark, Red_LED1 solid and Red_LED2 lit at +1. The one-clock lag of groups 2 to 4, as N9.
- N11 `(run_active && !pgood) -> Green_LED` (support 10442, broken 3 times): E7, E8 and E9 (testbench clocks 304, 316, 325): run_active rose at *0 after clocks with neither ss_active nor run_active, so Green_LED was dark at *0 and lit at +1. Green_LED shows the edge before (group 3); pgood plays no part. Legal; the rule held elsewhere because run_active nearly always follows ss_active, which keeps Green_LED lit through the step.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_blink_first_step_after_release | 4 |

Assertions armed: 14 before, 15 after. Covers hit: 13 of 13 before, 14 of 14 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_blink_first_step_after_release is thin: 4 hits (under 10)

## Surviving mutants against the new checker

Killed by a kept property: 0 of 1; by a kept property alone: 0. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| fault_LED.95.EDG.1 | 495af01178#1 | accepted | survived | - | - |

## Checker additions

```diff
--- a/sva/status/fault_LED_sva.sv
+++ b/sva/status/fault_LED_sva.sv
@@ -490,2 +490,56 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidate M13 (judged intended) of the fault_LED trace-mining run
+         2026-12-21_194605_mine_traces (make mine), by the mine_traces task,
+         passed by its gate: lint clean, the module's testbench passing on the
+         real RTL, every cover hit. Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 10 (trace-mined candidate M13 of
+         run 2026-12-21_194605_mine_traces):
+         BLINK TIMEBASE, FIRST STEP OUT OF RESET. On the edge after the first
+         edge that samples rst_n high, the counter and blink have moved exactly
+         as groups 7 and 8 require of every other step: the counter by one
+         below BLINK_MAX and to zero at it, blink held below BLINK_MAX and
+         inverted at it. Groups 7 and 8 start their antecedents with
+         $past(rst_n), so the attempt on the first edge after a release never
+         fires and this one step was checked by nothing. With group 9 (counter
+         and blink clear in reset) it gives the header's promise that the blink
+         starts low and rises on the (LED_BLINK_HALF_CLKS+1)-th edge that
+         samples rst_n high, for any LED_BLINK_HALF_CLKS.
+*/
+
+// mined: after_reset `!blink holds on the first 4 clocks after every reset
+// release`, support 132 (tested on testbench 220, shadow 7992, shadow_r2
+// 15993, shadow_r3 31993 clocks)
+
+property p_blink_first_step_after_release;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && !$past(rst_n, 2) |-> (dut_blink_counter == (($past(dut_blink_counter) == BLINK_MAX) ? BLINK_W'(0) : ($past(dut_blink_counter) + 1'b1))) && (dut_blink == (($past(dut_blink_counter) == BLINK_MAX) ? !$past(dut_blink) : $past(dut_blink)));
+
+endproperty
+
+a_blink_first_step_after_release: assert property (p_blink_first_step_after_release)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_blink_first_step_after_release: the blink timebase took a wrong first step out of reset"));
+
+  end
+
+c_blink_first_step_after_release: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && !$past(rst_n, 2));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: One gap, found by the logic proof and missed by the earlier judged run: groups 7 and 8 guard every antecedent with $past(rst_n), so the blink timebase's first step out of reset (from the first edge that samples rst_n high to the next) is checked by no assertion; M13's group (blink_first_step_after_release) closes it, and M1, M2, M3, M5 and M6 are then implied on every clock. Test weaknesses: the shadow stimulus never has a fault while run_active or ss_active stays high for long (the differential's shadow-only rules - run_active -> Green_LED, Red_LED2 and Red_LED3 never with ss_active or run_active - are broken by the testbench alone, 122 clocks); it never raises two faults on the same clock after a healthy one (M7, M10 to M12), never holds latch_assert in S_SS (M8), and never raises latch_state and latch_assert together from a clean clock (M9). ss_active and run_active are never high together, which the supervisor's decode forbids. Every trace is built with LED_BLINK_HALF_CLKS = 4, so bit 2 of blink_counter never toggles and every timing constant is this build's; a second build with an odd half period would let the miner write them in the parameter's terms. Checker observation, nothing changed: groups 2 and 3 guard with $past(rst_n), which does not skip the edge after a reset pulse that falls entirely between two edges; the RTL clears the LEDs asynchronously there, so a testbench that pulsed rst_n between edges with otp_state, uvlo_state or pgood high would see them fail on the real RTL. This testbench never does.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
