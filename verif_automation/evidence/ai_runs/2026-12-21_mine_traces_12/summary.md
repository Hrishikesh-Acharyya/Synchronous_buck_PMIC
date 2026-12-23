# Trace-mined candidates judged for `pwm_mask` - 2026-12-21 - commit d8ae2e7

Scratch run: `2026-12-21_155447_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 1.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `run_counter <= 96` | 112029 | coincidence | - | - |
| M2 | next | `!pwm_sync |=> pulse_allowed` | 55288 | already_checked | a_short_pulses_pass, a_gc2_pulse_passes_to_ceiling | - |
| M3 | next | `!pulse_allowed |=> !pwm_out` | 19028 | already_checked | a_long_pulses_truncated | - |
| M4 | holds_until | `!pwm_out, once true, ends only on the clock after pulse_allowed` | 72411 | already_checked | a_long_pulses_truncated, a_mask_doesnt_produce_pwm | - |
| M5 | holds_until | `pulse_allowed, once true, ends only on the clock after pwm_sync` | 92979 | already_checked | a_short_pulses_pass | - |
| M6 | changes_with | `run_counter changes only on a clock where pulse_allowed` | 42256 | already_checked | a_run_counter_steps, a_run_counter_holds_at_ceiling, a_pwm_out_cannot_go_back_up_once_truncated, a_counter_0_in_low_phase | - |
| M7 | counter_bound | `run_counter saturates at 96: from there it only holds or clears` | 48 | already_checked | a_run_counter_holds_at_ceiling | - |
| M8 | next_and | `(pwm_sync && pulse_allowed) |=> pwm_out` | 39618 | intended | - | kept: a_pwm_out_follows_envelope |

Verdicts: intended 1, already_checked 6, coincidence 1, looks_wrong 0

Restated by the judge over the checker's own ports and $past (not expressible as drafted): M8.

## Intended

- M8 `(pwm_sync && pulse_allowed) |=> pwm_out` (support 39618): pulse_allowed has no port, but it is a register of ports the checker sees: pulse_allowed == $past(!pwm_sync || (dut_run_counter < max_on_counts)) out of reset (RTL: armed on the low phase, kept while the count is below the ceiling, cleared once it is not). Restated over the ports, the rule is the output register's definition: a high pwm_sync with the envelope open reaches pwm_out on the next edge (RTL: pwm_out <= pwm_sync & pulse_allowed, flopped so the gate driver sees no glitch). Group 5 says it only where the count is still below the ceiling on this clock, and gap group 2 only where max_on_counts was steady for the whole pulse. Neither covers the clock on which the count has just reached the ceiling while the ceiling was moved in mid-pulse (a MAX_ON write during soft start), nor a ceiling of 0, where the envelope is still open and the RTL passes the pulse for that clock - the documented max_on_counts + 1 on-time. A DUT that cut there one clock early, or decided the envelope from the post-edge count, passes every existing group; this one fails it. The lower bound of the envelope, beside group 6's upper bound.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `run_counter <= 96` (support 112029): 96 is the largest max_on_counts the testbench drives; the shadow's ceilings stop at 30. run_counter saturates at max_on_counts, which ON_TIME_W 7 lets reach 127 (soft_start ramps it from MIN_ON_COUNTS to MAX_ON_COUNTS), so a larger legal ceiling breaks the bound. The real bound, the hold at the ceiling, is the trace-mined group 8.

## Already checked

- M2 `!pwm_sync |=> pulse_allowed` (support 55288): pulse_allowed has no port, but it is a register of ports the checker sees: pulse_allowed == $past(!pwm_sync || (dut_run_counter < max_on_counts)) out of reset (RTL: armed on the low phase, kept while the count is below the ceiling, cleared once it is not). So the rule is that the low phase re-arms the envelope. A DUT that left it closed after the low phase would cut the first clock of the next pulse, where the count is 0 and below the ceiling: group 5 (a high pwm_sync with the count below the ceiling reaches pwm_out on the next edge) fails, and so does the gap group 2 pass claim.
- M3 `!pulse_allowed |=> !pwm_out` (support 19028): pulse_allowed has no port, but it is a register of ports the checker sees: pulse_allowed == $past(!pwm_sync || (dut_run_counter < max_on_counts)) out of reset (RTL: armed on the low phase, kept while the count is below the ceiling, cleared once it is not). So !pulse_allowed means the clock before had pwm_sync high with the count at or past the ceiling, and the rule says pwm_out is low on the next edge - two edges after that clock: exactly group 6.
- M4 `!pwm_out, once true, ends only on the clock after pulse_allowed` (support 72411): Once pwm_out is low it rises again only on the edge after the envelope is open; with pulse_allowed restated as in M3, a rise with the envelope closed is a pulse past the ceiling on the edge group 6 forbids, and a rise without pwm_sync is group 1.
- M5 `pulse_allowed, once true, ends only on the clock after pwm_sync` (support 92979): pulse_allowed has no port, but it is a register of ports the checker sees: pulse_allowed == $past(!pwm_sync || (dut_run_counter < max_on_counts)) out of reset (RTL: armed on the low phase, kept while the count is below the ceiling, cleared once it is not). pulse_allowed falls only on the clock after one with pwm_sync high at the ceiling. A DUT that closed the envelope in the low phase would cut the first clock of the next pulse, which group 5 forbids.
- M6 `run_counter changes only on a clock where pulse_allowed` (support 42256): With pulse_allowed restated as in M2, the rule says the count moves only on the clock after it was below the ceiling (a +1) or after a low phase (the clear). The checker allows only hold, +1 or clear (trace-mined group 7), a count at or past the ceiling only holds or clears (group 8), and a clear in mid-pulse at the ceiling would reopen the envelope with pwm_sync still high, which group 2 and gap group 4 forbid.
- M7 `run_counter saturates at 96: from there it only holds or clears` (support 48): The trace-mined group 8 already states the saturation, restated from 96 to the ceiling itself (the count at or past max_on_counts only holds or clears).

## Anomalies

The miner listed no anomaly (no near-rule).

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_pwm_out_follows_envelope | 9 |

Assertions armed: 14 before, 15 after. Covers hit: 16 of 16 before, 17 of 17 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_pwm_out_follows_envelope is thin: 9 hits (under 10)

## Surviving mutants against the new checker

Killed by a kept property: 0 of 6; by a kept property alone: 0. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| pwm_mask.94.AIM.6 | AIM.6 | accepted | survived | - | - |
| pwm_mask.84.AIM.8 | AIM.8 | accepted | killed | - | a_run_counter_holds_at_ceiling, a_run_counter_steps |
| pwm_mask.76.AIM.9 | AIM.9 | accepted | survived | - | - |
| pwm_mask.79.SDL.1 | 1dff5ae146#2 | accepted | survived | - | - |
| pwm_mask.84.SDL.1 | 8c54a6c73d#1 | equivalent | survived | - | - |
| pwm_mask.84.STK.2 | 77d5e95848#1 | accepted | killed | - | a_run_counter_holds_at_ceiling, a_run_counter_steps |

## Checker additions

```diff
--- a/sva/protect/pwm_mask_sva.sv
+++ b/sva/protect/pwm_mask_sva.sv
@@ -545,2 +545,54 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidate M8 (judged intended) of the pwm_mask trace-mining run
+         (make mine), by the mine_traces task, passed by its gate: lint clean,
+         the module's testbench passing on the real RTL, every cover hit.
+         Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 9 (trace-mined candidate M8):
+         The envelope's lower bound, over the ports: pulse_allowed is the
+         register of (pwm_sync low, or the on-time count below the ceiling)
+         from the clock before, and pwm_out is the register of pwm_sync and
+         pulse_allowed. So a high pwm_sync with that condition true on the
+         clock before reaches pwm_out on the next edge. This covers the clock
+         the count reaches the ceiling - the +1 of the documented max_on_counts
+         + 1 on-time - also when the ceiling was moved in mid-pulse or is 0,
+         which group 5 and gap group 2 leave out. The cover is that last passed
+         clock.
+*/
+
+// mined: next_and `(pwm_sync && pulse_allowed) |=> pwm_out`, support 39618
+// (tested on testbench 168, shadow 5542, shadow_r2 11355, shadow_r3 22553
+// clocks)
+
+property p_pwm_out_follows_envelope;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && pwm_sync && $past(!pwm_sync || (dut_run_counter < max_on_counts)) |=> pwm_out;
+
+endproperty
+
+a_pwm_out_follows_envelope: assert property (p_pwm_out_follows_envelope)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_pwm_out_follows_envelope: pwm_sync was high with the envelope open but pwm_out stayed low on the next edge"));
+
+  end
+
+c_pwm_out_follows_envelope: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && pwm_sync && $past(pwm_sync) && $past(dut_run_counter < max_on_counts) && (dut_run_counter >= max_on_counts));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: Eight candidates, no anomaly. Seven of them are over pulse_allowed, which has no port; it is a register of ports the checker sees, pulse_allowed == $past(!pwm_sync || (dut_run_counter < max_on_counts)), and restated so the rules are either the definitions of the registers or already said by groups 1, 2, 5, 6 and the trace-mined 7 and 8. One property is added (M8, restated): pwm_out follows the envelope, the lower bound of the on-time stated for every clock, including the last passed clock after a mid-pulse ceiling change and a ceiling of 0, which the existing pass claims exclude. Tool note: the port wishlist says no definition over the checker's ports was found for pulse_allowed; it is a one-clock-later function (a registered condition, not a copy of one signal), which the miner's restatement does not try. Test weaknesses: the shadow's ceilings stop at 30 and the testbench's reach 96, so no trace has a ceiling above 96 or the 7-bit maximum 127 (M1); the testbench never builds a pulse shorter than 3 clocks or a gap shorter than 4 (the differential: pwm_out is high at least 3 and low at least 4 clocks only there), so single-clock pulses and back-to-back pulses come from the shadow alone; and pulse_allowed holding for the first two clocks after every reset release is only the stimulus's pace (no input moved then).

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
