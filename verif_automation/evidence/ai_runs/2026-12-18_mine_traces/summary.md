# Trace-mined candidates judged for `pgood_gen` - 2026-12-18 - commit 10443fa

Scratch run: `2026-12-18_184400_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 1.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `qualify_counter <= PGOOD_DELAY_CYCLES` | 120085 | already_checked | a_qualify_counter_matches_pwm_sync_falls | - |
| M2 | past | `pwm_sync_d == $past(pwm_sync)` | 119958 | intended | - | needs a dut_ port: pwm_sync_d |
| M3 | past | `pwm_fall == $fell(pwm_sync)` | 119958 | intended | - | kept: a_pwm_fall_is_pwm_sync_falling_edge |
| M4 | implies | `PGOOD -> pgood_comp` | 18084 | already_checked | a_pgood_drops_immediately | - |
| M5 | implies | `PGOOD -> run_active` | 18084 | already_checked | a_pgood_drops_immediately | - |
| M6 | implies | `PGOOD -> (qualify_counter == PGOOD_DELAY_CYCLES)` | 18084 | already_checked | a_pgood_assertion | - |
| M7 | next | `!pgood_comp |=> (qualify_counter == 3'd0)` | 61329 | already_checked | a_qualify_counter_resets | - |
| M8 | next | `!run_active |=> (qualify_counter == 3'd0)` | 63762 | already_checked | a_qualify_counter_resets | - |
| M9 | next | `PGOOD |=> (qualify_counter == PGOOD_DELAY_CYCLES)` | 18070 | already_checked | a_pgood_assertion, a_pgood_drops_immediately, a_qualify_counter_saturates | - |
| M10 | holds_until | `!PGOOD, once true, ends only on the clock after pwm_fall` | 102001 | already_checked | a_pgood_assertion, a_qualify_counter_resets, a_run_counter_advances_on_pwm_fall | - |
| M11 | holds_until | `!PGOOD, once true, ends only on the clock after pgood_comp` | 102001 | already_checked | a_qualify_counter_resets, a_pgood_assertion | - |
| M12 | changes_only_when | `PGOOD changes only on the clock after (qualify_counter >= PGOOD_DELAY_CYCLES - 1)` | 284 | already_checked | a_pgood_assertion, a_qualify_counter_matches_pwm_sync_falls | - |
| M13 | changes_only_when | `PGOOD changes only on the clock after run_active` | 284 | already_checked | a_pgood_drops_immediately, a_qualify_counter_resets, a_pgood_assertion | - |
| M14 | changes_only_when | `qualify_counter changes only on the clock after !PGOOD` | 964 | already_checked | a_pgood_assertion, a_pgood_drops_immediately, a_qualify_counter_saturates | - |
| M15 | changes_with | `PGOOD changes only on a clock where (qualify_counter == PGOOD_DELAY_CYCLES)` | 284 | already_checked | a_pgood_assertion, a_qualify_counter_saturates | - |
| M16 | changes_need_input | `PGOOD changes only within 1 clock of a change of an input` | 284 | already_checked | a_run_counter_advances_on_pwm_fall, a_qualify_counter_matches_pwm_sync_falls, a_pgood_asserts_when_qualified, a_pgood_drops_immediately | - |
| M17 | changes_need_input | `qualify_counter changes only within 1 clock of a change of an input` | 964 | already_checked | a_qualify_counter_matches_pwm_sync_falls | - |
| M18 | counter_step | `qualify_counter steps only by hold, +1, clear to 0` | 754 | already_checked | a_qualify_counter_matches_pwm_sync_falls | - |
| M19 | counter_bound | `qualify_counter saturates at PGOOD_DELAY_CYCLES: from there it only holds or clears` | 18070 | already_checked | a_qualify_counter_saturates, a_qualify_counter_matches_pwm_sync_falls | - |

Verdicts: intended 2, already_checked 17, coincidence 0, looks_wrong 0

## Intended

- M2 `pwm_sync_d == $past(pwm_sync)` (support 119958): pwm_sync_d is the module's one-clock delay of pwm_sync, the stored half of its cycle-boundary detector (RTL comment: pwm_sync delayed one clk, used to detect the cycle boundary). The checker has no port for it, and written over the ports it has it becomes $past(pwm_sync) == $past(pwm_sync), which says nothing. Its only observable effect is pwm_fall, which M3 checks exactly over the checker's ports, so no dut_ port is needed for it.
- M3 `pwm_fall == $fell(pwm_sync)` (support 119958): The RTL documents pwm_fall as the one-clock pulse marking the end of a switching cycle, the cycle boundary being the falling edge of pwm_sync; on every clock out of reset it must equal $fell(pwm_sync). No existing assertion checks the pulse itself: group 5 only uses it as the witness for a counter step and group 7 checks the counter, so a spurious or missing pulse while the counter is cleared or saturated fails nothing today - only a wrong pulse while the counter is counting shows, through the count. The first clock after reset release is left out by the $past(rst_n) guard, where the register's reset value 0 and the pwm_sync sampled during reset may differ.

## Already checked

- M1 `qualify_counter <= PGOOD_DELAY_CYCLES` (support 120085): The counter is held equal to the checker's own model count (group 7), which only counts up to QUAL_CYCLES and then holds, so a counter above QUAL_CYCLES differs from the model on that edge.
- M4 `PGOOD -> pgood_comp` (support 18084): Group 2: pgood_comp low gives PGOOD low on the same edge, the contrapositive of this rule.
- M5 `PGOOD -> run_active` (support 18084): Group 2: run_active low gives PGOOD low on the same edge, the contrapositive.
- M6 `PGOOD -> (qualify_counter == PGOOD_DELAY_CYCLES)` (support 18084): Group 3 is this rule: PGOOD |-> dut_qualify_counter == QUAL_CYCLES.
- M7 `!pgood_comp |=> (qualify_counter == 3'd0)` (support 61329): Group 4: !pgood_comp |=> dut_qualify_counter == 0.
- M8 `!run_active |=> (qualify_counter == 3'd0)` (support 63762): Group 4: !run_active |=> dut_qualify_counter == 0.
- M9 `PGOOD |=> (qualify_counter == PGOOD_DELAY_CYCLES)` (support 18070): PGOOD high means the counter is at QUAL_CYCLES (group 3) with pgood_comp and run_active high (group 2); group 6 then holds the counter stable on the next edge.
- M10 `!PGOOD, once true, ends only on the clock after pwm_fall` (support 102001): For PGOOD to rise the counter must reach QUAL_CYCLES on that edge (group 3) from below - a counter already there with a live condition low is cleared (group 4) - and group 5 requires a pwm_fall pulse on the clock before any advance.
- M11 `!PGOOD, once true, ends only on the clock after pgood_comp` (support 102001): With pgood_comp low the counter is zero on the next edge (group 4), so PGOOD cannot be high there (group 3).
- M12 `PGOOD changes only on the clock after (qualify_counter >= PGOOD_DELAY_CYCLES - 1)` (support 284): With PGOOD low and the counter below QUAL_CYCLES - 1, a rise on the next edge needs the counter at QUAL_CYCLES there (group 3), a jump of two or more that the model count (group 7) never makes.
- M13 `PGOOD changes only on the clock after run_active` (support 284): With run_active low PGOOD is low (group 2) and the counter is cleared on the next edge (group 4), so PGOOD cannot rise there (group 3).
- M14 `qualify_counter changes only on the clock after !PGOOD` (support 964): PGOOD high means a saturated counter with both live conditions high, which group 6 holds stable on the next edge.
- M15 `PGOOD changes only on a clock where (qualify_counter == PGOOD_DELAY_CYCLES)` (support 284): A rise lands on a counter at QUAL_CYCLES (group 3). A fall from PGOOD high starts from a saturated counter with both conditions high, which group 6 keeps at QUAL_CYCLES on the edge of the fall.
- M16 `PGOOD changes only within 1 clock of a change of an input` (support 284): PGOOD is a function of the counter and the two live conditions. With no input change for two clocks a rise needs a counter step with no pwm_sync falling edge (groups 5 and 7 fail), and a fall with the counter saturated and both conditions high fails group 10.
- M17 `qualify_counter changes only within 1 clock of a change of an input` (support 964): The counter equals the model count (group 7), which moves only on a pwm_sync falling edge or on a live condition dropping - both input changes on that clock or the one before.
- M18 `qualify_counter steps only by hold, +1, clear to 0` (support 754): The model count (group 7) only holds, steps by one or clears to zero, so any other step of the counter differs from it.
- M19 `qualify_counter saturates at PGOOD_DELAY_CYCLES: from there it only holds or clears` (support 18070): Group 6 holds a saturated counter stable while both conditions are high, and group 4 with the model (group 7) clears it otherwise; no other step out of QUAL_CYCLES matches the model.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | implies | `(qualify_counter == 3'd3) -> run_active` | 2003 | E1, E2, E3 | legal_corner_case | a_qualify_counter_resets, a_pgood_drops_immediately | - |

Anomaly verdicts: legal_corner_case 1, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `(qualify_counter == 3'd3) -> run_active` (support 2003, broken 3 times): All three breaks (E1 in shadow_r2, E2 and E3 in shadow_r4, each more than a thousand clocks after the last reset) show the same thing: run_active falls while the counter sits at 3, mid-way through a qualifying run, and on the next clock the counter is 0 and PGOOD stays low. That is legal: the supervisor may leave S_RUN at any count, and the module answers exactly as documented - the qualifying period measures consecutive cycles, so a departure from S_RUN restarts it. The mined rule held 2,003 times only because run_active rarely drops (about once in 400 clocks of shadow stimulus) and the counter spends few clocks at 3. The behaviour the window does show - a counter cleared on the edge after run_active falls, PGOOD held low - is already checked by groups 4 and 2; no weaker property is added.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_pwm_fall_is_pwm_sync_falling_edge | 49 |

Assertions armed: 10 before, 11 after. Covers hit: 10 of 10 before, 11 of 11 after. Testbench verdict: PASS (was PASS).

## Surviving mutants against the new checker

Killed by a kept property: 3 of 4; by a kept property alone: 1. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| pgood_gen.93.AIM.2 | AIM.2 | accepted | killed | a_pwm_fall_is_pwm_sync_falling_edge | a_pgood_low_until_timed_qualified, a_pwm_fall_is_pwm_sync_falling_edge, a_qualify_counter_matches_pwm_sync_falls |
| pgood_gen.74.AIM.13 | AIM.13 | accepted | killed | a_pwm_fall_is_pwm_sync_falling_edge | a_pwm_fall_is_pwm_sync_falling_edge |
| pgood_gen.83.AIM.16 | AIM.16 | accepted | killed | a_pwm_fall_is_pwm_sync_falling_edge | a_pgood_asserts_when_qualified, a_pwm_fall_is_pwm_sync_falling_edge, a_qualify_counter_matches_pwm_sync_falls |
| pgood_gen.138.SDL.1 | 1b2b08aef2#1 | equivalent | survived | - | - |

## Checker additions

```diff
--- a/sva/status/pgood_gen_sva.sv
+++ b/sva/status/pgood_gen_sva.sv
@@ -460,2 +460,54 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidate M3 (judged intended) of the pgood_gen trace-mining run
+         (make mine), by the mine_traces task, passed by its gate: lint clean,
+         the module's testbench passing on the real RTL, every cover hit.
+         Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined candidate M3):
+         pwm_fall, the module's cycle-boundary pulse, is high on exactly the
+         clocks where pwm_sync has just fallen - one clock per switching cycle,
+         never otherwise - on every clock after the first out of reset. Group 5
+         takes the pulse as the witness for a counter step and group 7 checks
+         the counter against falling edges seen from outside, so a wrong pulse
+         shows only while the counter is counting; a pulse that fires
+         spuriously, or not at all, while the counter is cleared or saturated
+         passed both. Trace mining found the relation on every counted clock
+         pair of five traces (119,958).
+*/
+
+// mined: past `pwm_fall == $fell(pwm_sync)`, support 119958 (tested on
+// testbench 353, shadow 7986, shadow_r2 15946, shadow_r3 31947, shadow_r4
+// 63853 clocks)
+
+property p_pwm_fall_is_pwm_sync_falling_edge;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) |-> (dut_pwm_fall == $fell(pwm_sync));
+
+endproperty
+
+a_pwm_fall_is_pwm_sync_falling_edge: assert property (p_pwm_fall_is_pwm_sync_falling_edge)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_pwm_fall_is_pwm_sync_falling_edge: pwm_fall is not the falling edge of pwm_sync"));
+
+  end
+
+c_pwm_fall_is_pwm_sync_falling_edge: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && dut_pwm_fall);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: Nineteen candidates and one anomaly, all but two already implied by the handwritten groups and the gap-closure model (group 7), which pins the counter to the count of pwm_sync falling edges seen from outside. The one property added checks the cycle-boundary pulse itself, the only internal signal whose behaviour no group checked directly. The trace-quality report names the stimulus gap worth closing: neither pgood_comp nor run_active ever dropped for a single clock while the counter was mid-count (a one-clock dip rising again on the next clock with the counter at 1 to 4), so the restart on a one-clock dip that group 6's purpose describes is reached by no captured trace; the shadow profile's hold-change rates (0.01 and 0.005) make long dips only.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
