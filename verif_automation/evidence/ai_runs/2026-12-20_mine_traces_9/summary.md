# Trace-mined candidates judged for `strike_counter` - 2026-12-20 - commit b823da9

Scratch run: `2026-12-20_231928_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 4.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `clean_counter <= 74` | 650396 | coincidence | - | - |
| M2 | past | `hiccup_active_d == $past(hiccup_active)` | 648760 | already_checked | a_strike_per_entry, a_level_moves_by_known_path, a_entry_after_release | - |
| M3 | past | `hiccup_entry == $rose(hiccup_active)` | 648760 | already_checked | a_strike_per_entry, a_level_moves_by_known_path | - |
| M4 | past | `pwm_sync_d == $past(pwm_sync)` | 648760 | intended | - | kept: a_pwm_sync_d_is_last_pwm_sync |
| M5 | past | `pwm_fall == $fell(pwm_sync)` | 648760 | intended | - | kept: a_clean_counter_matches_model |
| M6 | implies | `(strike_level == 2'd3) -> latch_assert` | 27847 | already_checked | a_last_strike_trips, a_latch_held, a_level_moves_by_known_path | - |
| M7 | eventually | `(max_strikes == 2'd1) is followed by (strike_level == 2'd2) within the run (longest wait 1318)` | 76227 | coincidence | - | - |
| M8 | eventually | `(max_strikes == 2'd1) is followed by (strike_level == 2'd3) within the run (longest wait 1368)` | 46476 | coincidence | - | - |
| M9 | eventually | `(clean_run_target == 4'd6) is followed by (strike_level == 2'd2) within the run (longest wait 864)` | 26238 | coincidence | - | - |
| M10 | eventually | `(clean_run_target == 4'd8) is followed by (strike_level == 2'd2) within the run (longest wait 1033)` | 30163 | coincidence | - | - |
| M11 | eventually | `(clean_run_target == 4'd8) is followed by (strike_level == 2'd3) within the run (longest wait 1168)` | 19089 | coincidence | - | - |
| M12 | sticky | `latch_assert stays true until reset` | 243690 | already_checked | a_latch_held | - |
| M13 | changes_only_when | `latch_assert changes only on the clock after hiccup_entry` | 742 | already_checked | a_latch_earned, a_latch_held | - |
| M14 | changes_with | `latch_assert changes only on a clock where hiccup_active_d` | 742 | already_checked | a_latch_earned, a_latch_held | - |
| M15 | changes_need_input | `strike_level changes only within 2 clocks of a change of an input` | 4753 | already_checked | a_level_moves_by_known_path, a_clean_run_clears, a_contract_states_exclusive | - |
| M16 | changes_need_input | `latch_assert changes only within 1 clock of a change of an input` | 625 | already_checked | a_latch_earned, a_latch_held | - |
| M17 | changes_need_input | `clean_counter changes only within 1 clock of a change of an input` | 10395 | intended | - | kept: a_clean_counter_moves_on_cause |
| M18 | counter_step | `strike_level steps only by hold, +1, clear to 0` | 3644 | already_checked | a_level_moves_by_known_path | - |
| M19 | counter_step | `clean_counter steps only by hold, +1, clear to 0` | 8916 | intended | - | kept: a_clean_counter_steps |
| M20 | counter_bound | `clean_counter saturates at 74: from there it only holds or clears` | 90036 | coincidence | - | - |

Verdicts: intended 4, already_checked 9, coincidence 7, looks_wrong 0

Restated by the judge over the checker's own ports and $past (not expressible as drafted): M5.

## Intended

- M4 `pwm_sync_d == $past(pwm_sync)` (support 648760): pwm_sync_d is documented as pwm_sync delayed one clk, used to detect the cycle boundary. No assertion checks it out of reset: group 12 checks only its reset value, and its effect (pwm_fall, then the clean-run count) reaches strike_level only while strikes are held and only in the clock a clean run completes, so a copy that is stale - for instance one updated only in S_RUN, which leaves a level from the last run in place at the start of the next - shifts the clear by a cycle at most and passes groups 7 and 8. The drafted property is kept, with the checker's out_of_reset added beside $past(rst_n) as its other two-edge groups use, so a reset pulse between edges cannot read as a failure.
- M5 `pwm_fall == $fell(pwm_sync)` (support 648760): pwm_fall is the one-clk pulse marking the end of a switching cycle, the falling edge of pwm_sync. The checker has no port for it, and its only effect is the clean-run counter's +1 step. Restated over what the checker sees: the checker already detects the same edge with its own copy (fall) and counts exactly those edges in clean_cycles, with the RTL's documented clears (leaving S_RUN, window_trip) and saturation at clean_run_target, so the DUT's clean_counter must equal clean_cycles on every clock. A pulse that fired without a fall, missed one, or outranked the streak break would move the count away from clean_cycles; no group compares the two today (group 12 checks the count at reset only, and groups 7 and 8 see the count only through a strike clear). The equality holds by construction even when clean_run_target is moved mid-run, since both use the same compare.
- M17 `clean_counter changes only within 1 clock of a change of an input` (support 10395): The RTL changes clean_counter only in two ways out of reset: to 0 on a clock with run_active low or window_trip high, and by +1 (or hold at target) on a pwm_fall. Restated in those terms rather than as any input change within a clock: the count changes only on the clock after a cycle boundary or a streak break, both seen with the checker's own signals (fall is its edge detector). No group checks the counter out of reset. It is implied by the model match given under M5; it is kept as its own group because it names the two causes directly and fails on the first spurious step even where the model and the DUT happen to agree in value.
- M19 `clean_counter steps only by hold, +1, clear to 0` (support 8916): The counter counts consecutive fault-free cycles, saturating at the terminal value rather than wrapping, and clears synchronously on a streak break (RTL Purpose of the counter block): its only steps are hold, +1 and clear to 0. No group checks the counter's steps. The drafted property is kept, with out_of_reset beside $past(rst_n) as the checker's other two-edge groups have.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `clean_counter <= 74` (support 650396): 74 is not a bound of the module: the count passed every clean_run_target (1 to 8) only because the shadow stimulus changes clean_run_target at random while run_active is high, which reg_file never does (header: clean_run_target changes only in S_OFF, where run_active is low and the count is held at 0, so the equality compare can never be passed over; checker input contract a_contract_target_stable). Once the target drops below a running count the counter counts on past it, which is how 9 to 74 were reached. Under the input contract the count stays at or below clean_run_target; the testbench's own maximum is 5, its constant target. The drafted 4'd74 does not even fit the testbench build's CLEAN_RUN_W of 4. The count's real bound is said by the model match given under M5.
- M7 `(max_strikes == 2'd1) is followed by (strike_level == 2'd2) within the run (longest wait 1318)` (support 76227): max_strikes at 1 followed by a second strike within the run is a property of the shadow stimulus, whose hiccup_active bursts (change rate 0.03) make entries every few hundred clocks; nothing in the module makes a strike follow a value of max_strikes. A run whose stimulus made no further hiccup after max_strikes was set to 1, or reset first, breaks it legally.
- M8 `(max_strikes == 2'd1) is followed by (strike_level == 2'd3) within the run (longest wait 1368)` (support 46476): max_strikes at 1 followed by a third strike within the run is a property of the shadow stimulus, whose hiccup_active bursts (change rate 0.03) make entries every few hundred clocks; nothing in the module makes a strike follow a value of max_strikes. A run whose stimulus made no further hiccup after max_strikes was set to 1, or reset first, breaks it legally.
- M9 `(clean_run_target == 4'd6) is followed by (strike_level == 2'd2) within the run (longest wait 864)` (support 26238): clean_run_target at 6 being followed by strike_level 2 within the run is a property of the shadow stimulus's dense hiccup bursts, not of the module; clean_run_target sets only when strikes are forgiven. A run with fewer hiccups, or one that completes the clean run first, breaks it legally.
- M10 `(clean_run_target == 4'd8) is followed by (strike_level == 2'd2) within the run (longest wait 1033)` (support 30163): clean_run_target at 8 being followed by strike_level 2 within the run is a property of the shadow stimulus's dense hiccup bursts, not of the module; clean_run_target sets only when strikes are forgiven. A run with fewer hiccups, or one that completes the clean run first, breaks it legally.
- M11 `(clean_run_target == 4'd8) is followed by (strike_level == 2'd3) within the run (longest wait 1168)` (support 19089): clean_run_target at 8 being followed by strike_level 3 within the run is a property of the shadow stimulus's dense hiccup bursts, not of the module; clean_run_target sets only when strikes are forgiven. A run with fewer hiccups, or one that completes the clean run first, breaks it legally.
- M20 `clean_counter saturates at 74: from there it only holds or clears` (support 90036): The saturation value 74 is the shadow stimulus's, reached only because clean_run_target was moved below a running count in S_RUN, which reg_file never does (a_contract_target_stable). The module's documented saturation is at clean_run_target, and it is checked by the model match under M5, which holds the count at the checker's clean_cycles, itself held at the target. The drafted 4'd74 does not fit the testbench build's CLEAN_RUN_W of 4.

## Already checked

- M2 `hiccup_active_d == $past(hiccup_active)` (support 648760): hiccup_active_d is the stored half of the hiccup entry detector. Its only effect is hiccup_entry, and every hiccup_entry adds one to strike_level on that edge (the first branch of the strike block, with no other condition). A copy that was not the one-clock delay of hiccup_active would give an entry where hiccup_active did not rise, or miss one where it did, and strike_level would step without the checker's own entry (a_level_moves_by_known_path) or fail to step on it (a_strike_per_entry); its reset value is checked by a_entry_after_release. Over the checker's ports the rule itself reads $past(hiccup_active) == $past(hiccup_active), which says nothing.
- M3 `hiccup_entry == $rose(hiccup_active)` (support 648760): hiccup_entry restated over the ports is $rose(hiccup_active), which is the checker's own entry. Every hiccup_entry adds exactly one strike on its edge, so an entry pulse that differed from the checker's entry shows as a strike step without entry (a_level_moves_by_known_path) or a missing step on one (a_strike_per_entry).
- M6 `(strike_level == 2'd3) -> latch_assert` (support 27847): With STRIKE_W 2, max_strikes is at most 3, so the entry that takes strike_level from 2 to 3 always satisfies level + 1 >= max_strikes and must raise latch_assert on that edge (a_last_strike_trips); latch_assert then stays high (a_latch_held), and level 3 is reachable only by that entry (a_level_moves_by_known_path). The rule is a consequence of those groups at this width, not a promise of its own: at a wider STRIKE_W the all-ones level would not mean the latch.
- M12 `latch_assert stays true until reset` (support 243690): latch_assert is set-only until reset: exactly group 6.
- M13 `latch_assert changes only on the clock after hiccup_entry` (support 742): Restated over the ports, latch_assert changes only on the clock after the checker's entry. It can only rise (a_latch_held forbids a fall without reset), and a rise must follow an entry (a_latch_earned checks $past(entry)).
- M14 `latch_assert changes only on a clock where hiccup_active_d` (support 742): The restated rule ($past(hiccup_active) on a change of latch_assert) is weaker than M13: a rise needs $past(entry), which implies $past(hiccup_active) (a_latch_earned), and there is no fall (a_latch_held).
- M15 `strike_level changes only within 2 clocks of a change of an input` (support 4753): Every change of strike_level is either +1 on the edge after an entry, which is a rise of hiccup_active one clock earlier, or a clear on the edge after the clean run is due with no entry (a_level_moves_by_known_path); due first becomes true on the edge after a pwm_sync fall or a target change (both input changes, two clocks back at most), and the first due clock clears any held strike (a_clean_run_clears), so later due clocks change nothing unless an entry lands in S_RUN, which a_contract_states_exclusive forbids. The groups together imply the rule; on its own it says little more than they do.
- M16 `latch_assert changes only within 1 clock of a change of an input` (support 625): latch_assert changes only by rising on the edge after an entry, a rise of hiccup_active one clock earlier (a_latch_earned), and never falls out of reset (a_latch_held).
- M18 `strike_level steps only by hold, +1, clear to 0` (support 3644): strike_level moves only by +1 on an entry, to 0 on a clean run, or by reset: group 3 lists exactly those paths.

## Anomalies

The miner listed no anomaly (no near-rule).

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_clean_counter_matches_model | 45000 |
| c_clean_counter_moves_on_cause | 45052 |
| c_clean_counter_steps | 45052 |
| c_pwm_sync_d_is_last_pwm_sync | 45056 |

Assertions armed: 15 before, 19 after. Covers hit: 22 of 22 before, 26 of 26 after. Testbench verdict: PASS (was PASS).

## Surviving mutants against the new checker

Killed by a kept property: 5 of 11; by a kept property alone: 5. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| strike_counter.196.AIM.10 | AIM.10 | accepted | killed | a_clean_counter_matches_model | a_clean_counter_matches_model |
| strike_counter.188.AIM.18 | AIM.18 | accepted | survived | - | - |
| strike_counter.82.AIM.19 | AIM.19 | accepted | survived | - | - |
| strike_counter.142.AIM.22 | AIM.22 | accepted | survived | - | - |
| strike_counter.196.AIM.25 | AIM.25 | accepted | survived | - | - |
| strike_counter.150.AIM.28 | AIM.28 | accepted | survived | - | - |
| strike_counter.196.CSK.1 | 96c99a30bd#1 | equivalent | killed | a_clean_counter_matches_model | a_clean_counter_matches_model |
| strike_counter.198.SDL.1 | 8d983432f7#1 | equivalent | survived | - | - |
| strike_counter.198.STK.1 | c931124704#1 | equivalent | killed | a_clean_counter_matches_model | a_clean_counter_matches_model |
| strike_counter.198.STK.2 | 2cc7daecdf#1 | equivalent | killed | a_clean_counter_matches_model, a_clean_counter_steps | a_clean_counter_matches_model, a_clean_counter_steps |
| strike_counter.198.VNG.1 | 1aaded3edd#1 | equivalent | killed | a_clean_counter_matches_model, a_clean_counter_steps | a_clean_counter_matches_model, a_clean_counter_steps |

## Checker additions

```diff
--- a/sva/protect/strike_counter_sva.sv
+++ b/sva/protect/strike_counter_sva.sv
@@ -700,2 +700,162 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidates M4, M5, M17, M19 (judged intended) of the
+         strike_counter trace-mining run (make mine), by the mine_traces task,
+         passed by its gate: lint clean, the module's testbench passing on the
+         real RTL, every cover hit. Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 13 (trace-mined candidate M4):
+         pwm_sync_d, the stored half of the cycle-boundary detector, holds the
+         value pwm_sync had on the previous clock on every clock out of reset,
+         in every supervisor state. A copy that froze outside S_RUN, or lagged,
+         would start a run comparing against a stale level and add or drop a
+         clean cycle; group 12 checks only its reset value. Trace mining found
+         the relation on every counted clock pair of eight traces (648,760).
+*/
+
+// mined: past `pwm_sync_d == $past(pwm_sync)`, support 648760 (tested on
+// testbench 90400, shadow 11911, shadow_r2 23869, shadow_r3 47652, shadow_r4
+// 95305, shadow_r5 127074, shadow_r6 127148, shadow_r7 127037 clocks)
+
+property p_pwm_sync_d_is_last_pwm_sync;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && out_of_reset |-> (dut_pwm_sync_d == $past(pwm_sync));
+
+endproperty
+
+a_pwm_sync_d_is_last_pwm_sync: assert property (p_pwm_sync_d_is_last_pwm_sync)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_pwm_sync_d_is_last_pwm_sync: pwm_sync_d is not the value pwm_sync had on the previous clock"));
+
+  end
+
+c_pwm_sync_d_is_last_pwm_sync: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && out_of_reset && dut_pwm_sync_d && !pwm_sync);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 14 (trace-mined candidate M5):
+         The DUT's clean-run count equals the checker's own count of pwm_sync
+         falling edges seen in S_RUN with no window_trip, cleared on either
+         break and held at clean_run_target, on every clock. This checks the
+         cycle-boundary pulse pwm_fall and the counter it drives, which the
+         strike groups see only on the clock a clean run completes with strikes
+         held: a spurious or missing boundary, a boundary that wins over the
+         streak break, or a count that does not hold at its target fails here
+         at once. Restated from the trace-mined pwm_fall == $fell(pwm_sync)
+         (648,760 clock pairs), which has no checker port.
+*/
+
+// mined: past `pwm_fall == $fell(pwm_sync)`, support 648760 (tested on
+// testbench 90400, shadow 11911, shadow_r2 23869, shadow_r3 47652, shadow_r4
+// 95305, shadow_r5 127074, shadow_r6 127148, shadow_r7 127037 clocks)
+
+property p_clean_counter_matches_model;
+
+  @(posedge clk) disable iff (!rst_n)
+    dut_clean_counter == clean_cycles;
+
+endproperty
+
+a_clean_counter_matches_model: assert property (p_clean_counter_matches_model)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_clean_counter_matches_model: clean_counter differs from the checker count of fault-free switching cycles"));
+
+  end
+
+c_clean_counter_matches_model: cover property (@(posedge clk) disable iff (!rst_n)
+  run_active && !window_trip && fall && clean_run_due);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 15 (trace-mined candidate M17):
+         The clean-run count changes only on the clock after a pwm_sync falling
+         edge (a counted cycle) or after a streak break (run_active low or
+         window_trip high, which clear it). A count that moved with no
+         boundary, counted clocks, or stepped on its own would forgive strikes
+         on a run that was not clean. Trace mining found every one of 10,395
+         changes of the count within a clock of an input change.
+*/
+
+// mined: changes_need_input `clean_counter changes only within 1 clock of a
+// change of an input`, support 10395 (tested on testbench 90400, shadow 11911,
+// shadow_r2 23869, shadow_r3 47652, shadow_r4 95305, shadow_r5 127074,
+// shadow_r6 127148, shadow_r7 127037 clocks)
+
+property p_clean_counter_moves_on_cause;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && out_of_reset && $changed(dut_clean_counter)) |-> $past(fall || !run_active || window_trip);
+
+endproperty
+
+a_clean_counter_moves_on_cause: assert property (p_clean_counter_moves_on_cause)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_clean_counter_moves_on_cause: clean_counter changed without a switching-cycle boundary or a streak break"));
+
+  end
+
+c_clean_counter_moves_on_cause: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && out_of_reset && $changed(dut_clean_counter) && (dut_clean_counter != '0));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 16 (trace-mined candidate M19):
+         The clean-run count only holds, adds one on a counted cycle, or clears
+         to zero on a streak break; it never loads, skips or counts down. A
+         step of more than one would forgive strikes early. Trace mining found
+         8,916 increments and 1,479 clears and no other step over eight traces.
+*/
+
+// mined: counter_step `clean_counter steps only by hold, +1, clear to 0`,
+// support 8916 (tested on testbench 90400, shadow 11911, shadow_r2 23869,
+// shadow_r3 47652, shadow_r4 95305, shadow_r5 127074, shadow_r6 127148,
+// shadow_r7 127037 clocks)
+
+property p_clean_counter_steps;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && out_of_reset |-> ((dut_clean_counter == $past(dut_clean_counter)) || (dut_clean_counter == $past(dut_clean_counter) + 1'b1) || (dut_clean_counter == '0));
+
+endproperty
+
+a_clean_counter_steps: assert property (p_clean_counter_steps)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_clean_counter_steps: clean_counter stepped by something other than hold, plus one or a clear"));
+
+  end
+
+c_clean_counter_steps: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && out_of_reset && (dut_clean_counter == $past(dut_clean_counter) + 1'b1));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: Twenty candidates, no anomaly. The handwritten groups and their gap closures check every port behaviour; what nothing checked was the clean-run counter and its cycle-boundary detector out of reset, which reach a port only on the clock a clean run completes with strikes held. Four properties are added for them: the pwm_sync copy (M4), the counter equal to the checker's own clean-cycle count (M5, restated from pwm_fall), the counter's causes (M17) and its steps (M19); they overlap on purpose, the model match being the strongest. Stimulus notes from the trace-quality report: the testbench never changes clean_run_target (constant 5), and the shadow profile changes it at random in S_RUN and drives hiccup_active and run_active high together, both of which the input contracts forbid - so the counts of 9 to 74 and the long eventually rules come from illegal stimulus, and a shadow profile that moved clean_run_target only while run_active is low would mine the legal bound. The shadow stimulus also never raised hiccup_active or dropped run_active while the count was above 17 or so; with targets of 1 to 8 that is expected. The testbench drives pwm_sync only in S_RUN (drive_cycle is called from run_cycles and inside resets), so a cycle boundary outside S_RUN, or on the clock S_RUN is left, is never built: a pwm_sync copy that froze outside S_RUN, or a boundary that won over the streak break, would pass groups 13 and 14 here. A few switching cycles driven during a hiccup or in S_OFF would close that.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
