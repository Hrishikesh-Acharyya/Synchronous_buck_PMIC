# Mutation record: pwm_stats

`rtl-systemverilog/telemetry/pwm_stats.sv`. Written by `tools/mutation/record.py` from `pwm_stats.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 100 | 89 | 10 | 0 | 0 | 1 | 0 | 0 | 99.0% |
| AI-written | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 100.0% |
| all | 123 | 112 | 10 | 0 | 0 | 1 | 0 | 0 | 99.2% |

Survivors: 1 - 1 decided equivalent, 0 accepted, 0 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 100.0%.

## Survivors (1)

### `pwm_stats.155.STK.2` - duty_count stuck at all-ones (was 'period_counter')

- before: `if (pwm_fall) duty_count <= period_counter;`
- after: `if (pwm_fall) duty_count <= '1;`
- AI judgement (step 8): **equivalent**, high confidence - Line 146 only runs inside the branch guarded by `period_counter == '1` at line 144. There period_counter is exactly all-ones at the full width CNT_W, which is also duty_count's width, so assigning '1 writes the same value. If period_counter is X, the condition is not true and the branch does not run in either version.
- designer's decision (step 9): **equivalent** - the branch runs only when period_counter == '1, the same width as duty_count, so '1 is the value it would copy

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-11-17 00:33 | a6f5452 | AI wrote mutants (claude-opus-5-5) | asked 8, proposed 6, accepted 6, rejected 0; `ai_runs/2026-11-17_write_mutants_8` |
| 2 | 2026-11-17 00:35 | a6f5452 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 7, accepted 7, rejected 0; `ai_runs/2026-11-17_write_mutants_9` |
| 3 | 2026-11-17 00:37 | a6f5452 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 3, rejected 0; `ai_runs/2026-11-17_write_mutants_10` |
| 4 | 2026-11-17 00:40 | a6f5452 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 3, rejected 0; `ai_runs/2026-11-17_write_mutants_11` |
| 5 | 2026-11-17 00:41 | a6f5452 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 2, accepted 2, rejected 0; `ai_runs/2026-11-17_write_mutants_12` |
| 6 | 2026-11-17 00:43 | a6f5452 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 2, accepted 2, rejected 0; `ai_runs/2026-11-17_write_mutants_13` |
| 7 | 2026-11-17 00:48 | a6f5452 | mutation run - every mutant of the module | 123 mutants: 109 killed, 10 lint, 4 survived; score 96.7% |
| 8 | 2026-11-17 00:49 | a6f5452 | AI judged survivors (claude-opus-5-5) | 4 judged, 1 called equivalent with high confidence; `ai_runs/2026-11-17_judge_survivors_2` |
| 9 | 2026-11-17 00:51 | a6f5452 | designer's decision: equivalent | pwm_stats.146.STK.2 - the branch runs only when period_counter == '1, the same width as duty_count, so '1 is the value it would copy |
| 10 | 2026-11-17 00:51 | a6f5452 | designer's decision: gap | pwm_stats.84.CSK.1, pwm_stats.86.CST.1, pwm_stats.86.SDL.1 - pwm_sync_d reset untested: reset only at time zero with pwm_sync low; needs a reset released with pwm_sync high, which makes the first period one clock off |
| 11 | 2026-12-03 17:07 | d5dd4ad | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_170605_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_4` |
| 12 | 2026-12-03 17:07 | d5dd4ad | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_170605_close_gaps: killed pwm_stats.84.CSK.1, pwm_stats.86.CST.1, pwm_stats.86.SDL.1; still alive none |
| 13 | 2026-12-03 17:09 | 1a99e0f + | designer promoted the new checkers | scratch run 2026-12-03_170605_close_gaps: sva/telemetry/pwm_stats_sva.sv |
| 14 | 2026-12-03 17:09 | 1a99e0f + | mutation run - ids pwm_stats.84.CSK.1,pwm_stats.86.CST.1,pwm_stats.86.SDL.1 | 3 mutants: 3 killed; score 100.0% |
| 15 | 2026-12-21 22:40 | a14ce89 | mutation run - every mutant of the module | 123 mutants: 112 killed, 10 lint, 1 survived; score 99.2% |
| 16 | 2026-12-28 16:19 | 26e6ee6 | mutation run - every mutant of the module | 123 mutants: 112 killed, 10 lint, 1 survived; score 99.2% |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (23)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | priority | The saturation hold takes precedence over pwm_rise, so a rising edge seen while period_counter is saturated neither captures prev_period nor restarts the counter. | killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +5 |
| 2 | 1 | priority | pwm_fall is handled before the saturation hold, so a falling edge on a saturated counter takes the normal fall branch and increments the counter past all-ones. | killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +5 |
| 3 | 1 | missing_case | Saturation applies only while PWM is high (the stall-high case named in the comment), and a stall with pwm_sync held low is forgotten. | killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +5 |
| 4 | 1 | boundary | The counter saturates at the nominal period CLKS_PER_SW (111) instead of the counter's all-ones limit, which forgets the drift headroom CNT_W was sized for. | killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| 5 | 1 | reset_init | duty_count is cleared at the start of every switching period as if it were run state, but it is a held snapshot that should keep the last high-phase length. | killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset |
| 6 | 1 | boundary | prev_period adds one for the rise clock, so the period is counted differently from duty_count, which is taken from the same counter run without the +1. | killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| 7 | 2 | other | PWM polarity misremembered as active-low: the switching period is taken from falling edge to falling edge and the duty snapshot is taken on the rising edge, so duty_count measures the low (LS) phase instead of HS conduction. | killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| 8 | 2 | wrong_event | The start-of-cycle detector fires on any PWM edge rather than only the rising edge, so the period counter is restarted at the end of HS conduction as well. | killed | a_counter_never_wraps, a_counter_never_wraps_across_reset +6 |
| 9 | 2 | missing_case | A rising edge that ends a saturated (stalled) period is treated as invalid and does not update prev_period, so the all-ones out-of-range marker is never exported. | killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| 10 | 2 | boundary | The saturation test looks ahead at the next count, so the period counter stops one short at all-ones minus one instead of reaching the all-ones out-of-range marker. | killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| 11 | 2 | wrong_event | When a stalled-high PWM finally falls, the saturated period counter is restarted at the fall as if measurement had recovered, rather than held until the next rising edge. | killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +5 |
| 12 | 2 | wrong_event | The duty snapshot is taken on the PWM low level instead of on the falling edge, so duty_count keeps being overwritten throughout the low phase. | killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset |
| 13 | 2 | sequencing | The falling-edge clock is counted as part of HS conduction, so duty_count is one higher than the count taken from the same counter run for prev_period. | killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| 14 | 3 | boundary | The saturation test reads the extra drift-headroom MSB as an overflow flag, so the period counter stops at 2^(CNT_W-1) (128) instead of the all-ones out-of-range marker. | killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| 15 | 3 | wrong_event | The prev_period snapshot is copied into the falling-edge branch too, so the period export is overwritten at the end of HS conduction as well as at the start of the cycle. | killed | a_prev_period_stable_otherwise, a_prev_period_stable_otherwise_across_reset |
| 16 | 3 | other | The period counter is gated by the PWM level, as if it were an on-time counter, so it stops during the LS phase and does not span the whole switching period. | killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +2 |
| 17 | 4 | field | The drift-headroom MSB of the period counter is treated as internal only and is dropped from the prev_period export, so the exported period is taken modulo 2^(CNT_W-1). | killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| 18 | 4 | missing_case | The saturation hold is applied only to a stall with pwm_sync held low (a dead modulator taken to mean PWM low). The stalled-high case named in the comment is left out, so the counter wraps. | killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +6 |
| 19 | 4 | sequencing | The start-of-cycle strobe pwm_rise is registered, unlike pwm_fall, so the period counter is restarted one clock after the rising edge while the duty snapshot still uses the combinational fall. | killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| 20 | 5 | sequencing | The out-of-range marker is published to prev_period as soon as period_counter saturates, mid-period, instead of when the next rising edge closes the stalled period. | killed | a_prev_period_stable_otherwise, a_prev_period_stable_otherwise_across_reset |
| 21 | 5 | wrong_event | 'Both captured from the same counter run' is misread as 'both captured at the same rising edge', so duty_count is also loaded with the full period count at every rising edge. | killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset |
| 22 | 6 | field | The duty snapshot is assumed never to exceed the nominal period (111 < 128), so the drift-headroom MSB of period_counter is dropped from duty_count and the high-phase length is exported modulo 2^(CNT_W-1). | killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| 23 | 6 | reset_init | The out-of-range marker is made sticky: a rising edge that ends a saturated period captures all-ones into prev_period but does not restart period_counter, so the counter stays saturated until reset. | killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset |

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `pwm_stats.84.EDG.1` | posedge clk -> negedge clk | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.93.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 7:survived 14:killed 15:killed 16:killed | a_rise_after_reset_release, a_rise_after_any_reset +4 |
| `pwm_stats.93.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.93.UOD.1` | drop the '!' before rst_n | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.95.CST.1` | 0 -> 1 | 7:survived 14:killed 15:killed 16:killed | a_rise_after_reset_release, a_rise_after_any_reset +4 |
| `pwm_stats.95.SDL.1` | delete 'pwm_sync_d <= 0;' | 7:survived 14:killed 15:killed 16:killed | a_rise_after_reset_release, a_rise_after_any_reset +4 |
| `pwm_stats.101.SDL.1` | delete 'pwm_sync_d <= pwm_sync;' | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.101.SIB.1` | pwm_sync -> pwm_fall | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.101.SIB.2` | pwm_sync -> pwm_rise | 7:killed 15:killed 16:killed | a_counter_never_wraps, a_counter_never_wraps_across_reset +6 |
| `pwm_stats.101.STK.1` | pwm_sync_d stuck at all-zeros (was 'pwm_sync') | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.101.STK.2` | pwm_sync_d stuck at all-ones (was 'pwm_sync') | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +6 |
| `pwm_stats.101.VNG.1` | pwm_sync_d inverted (was 'pwm_sync') | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +6 |
| `pwm_stats.113.AIM.7` | PWM polarity misremembered as active-low: the switching period is taken from falling edge to falling edge and the duty snapshot is taken on the rising edge, so duty_count measures the low (LS) phase instead of HS conduction. | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.113.CTD.1` | drop the term 'pwm_sync_d' | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset |
| `pwm_stats.113.CTD.2` | drop the term '~pwm_sync' | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +1 |
| `pwm_stats.113.CTN.1` | negate the term 'pwm_sync_d' | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +4 |
| `pwm_stats.113.DLY.1` | pwm_sync_d -> pwm_sync | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.113.DLY.2` | pwm_sync -> pwm_sync_d | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.113.LCR.1` | & -> \| | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +1 |
| `pwm_stats.113.SDL.1` | delete 'pwm_fall = pwm_sync_d & ~pwm_sync;' | 7:lint 15:lint 16:lint | make lint: UNDRIVEN |
| `pwm_stats.113.SIB.1` | pwm_sync -> pwm_fall | 7:lint 15:lint 16:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `pwm_stats.113.SIB.2` | pwm_sync -> pwm_rise | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +1 |
| `pwm_stats.113.STK.1` | pwm_fall stuck at all-zeros (was 'pwm_sync_d & ~pwm_sync') | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.113.STK.2` | pwm_fall stuck at all-ones (was 'pwm_sync_d & ~pwm_sync') | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +1 |
| `pwm_stats.113.UOD.1` | drop the '~' before pwm_sync | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +5 |
| `pwm_stats.113.VNG.1` | pwm_fall inverted (was 'pwm_sync_d & ~pwm_sync') | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +5 |
| `pwm_stats.114.AIM.19` | The start-of-cycle strobe pwm_rise is registered, unlike pwm_fall, so the period counter is restarted one clock after the rising edge while the duty snapshot still uses the combinational fall. | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.114.AIM.8` | The start-of-cycle detector fires on any PWM edge rather than only the rising edge, so the period counter is restarted at the end of HS conduction as well. | 7:killed 15:killed 16:killed | a_counter_never_wraps, a_counter_never_wraps_across_reset +6 |
| `pwm_stats.114.CTD.1` | drop the term '~pwm_sync_d' | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.114.CTD.2` | drop the term 'pwm_sync' | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.114.CTN.1` | negate the term 'pwm_sync' | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.114.DLY.1` | pwm_sync_d -> pwm_sync | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.114.DLY.2` | pwm_sync -> pwm_sync_d | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.114.LCR.1` | & -> \| | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.114.SDL.1` | delete 'pwm_rise = ~pwm_sync_d & pwm_sync;' | 7:lint 15:lint 16:lint | make lint: UNDRIVEN |
| `pwm_stats.114.SIB.1` | pwm_sync -> pwm_fall | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.114.SIB.2` | pwm_sync -> pwm_rise | 7:lint 15:lint 16:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `pwm_stats.114.STK.1` | pwm_rise stuck at all-zeros (was '~pwm_sync_d & pwm_sync') | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.114.STK.2` | pwm_rise stuck at all-ones (was '~pwm_sync_d & pwm_sync') | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.114.UOD.1` | drop the '~' before pwm_sync_d | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.114.VNG.1` | pwm_rise inverted (was '~pwm_sync_d & pwm_sync') | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.116.EDG.1` | posedge clk -> negedge clk | 7:killed 15:killed 16:killed | a_reset_values_after_pulse, a_counter_never_wraps +6 |
| `pwm_stats.130.BDL.1` | empty the 3-statement body of the if at line 130 | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse +1 |
| `pwm_stats.130.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse +2 |
| `pwm_stats.130.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.130.UOD.1` | drop the '!' before rst_n | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse +6 |
| `pwm_stats.132.CST.1` | 0 -> 1 | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse +2 |
| `pwm_stats.132.SDL.1` | delete 'period_counter <= 0;' | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse +1 |
| `pwm_stats.133.CST.1` | 0 -> 1 | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse |
| `pwm_stats.133.SDL.1` | delete 'duty_count <= 0;' | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse |
| `pwm_stats.134.CST.1` | 0 -> 1 | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse |
| `pwm_stats.134.SDL.1` | delete 'prev_period <= 0;' | 7:killed 15:killed 16:killed | a_outputs_zero_in_reset, a_reset_values_after_pulse |
| `pwm_stats.138.AIM.1` | The saturation hold takes precedence over pwm_rise, so a rising edge seen while period_counter is saturated neither captures prev_period nor restarts the counter. | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +5 |
| `pwm_stats.138.BDL.1` | empty the 2-statement body of the if at line 138 | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_prev_period_measured_at_port_across_reset +6 |
| `pwm_stats.138.CND.1` | if (pwm_rise) -> if (!(...)) | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.138.CSK.1` | if (pwm_rise) -> if (1'b0): never taken | 7:lint 15:lint 16:lint | make lint: UNUSEDSIGNAL |
| `pwm_stats.138.CSK.2` | if (pwm_rise) -> if (1'b1): always taken | 7:lint 15:lint 16:lint | make lint: UNUSEDSIGNAL |
| `pwm_stats.138.EDL.1` | delete the else branch at line 138 | 7:lint 15:lint 16:lint | make lint: UNUSEDSIGNAL |
| `pwm_stats.138.SIB.1` | pwm_rise -> pwm_fall | 7:lint 15:lint 16:lint | make lint: UNUSEDSIGNAL |
| `pwm_stats.138.SIB.2` | pwm_rise -> pwm_sync | 7:lint 15:lint 16:lint | make lint: UNUSEDSIGNAL |
| `pwm_stats.140.AIM.17` | The drift-headroom MSB of the period counter is treated as internal only and is dropped from the prev_period export, so the exported period is taken modulo 2^(CNT_W-1). | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| `pwm_stats.140.AIM.6` | prev_period adds one for the rise clock, so the period is counted differently from duty_count, which is taken from the same counter run without the +1. | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| `pwm_stats.140.AIM.9` | A rising edge that ends a saturated (stalled) period is treated as invalid and does not update prev_period, so the all-ones out-of-range marker is never exported. | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| `pwm_stats.140.SDL.1` | delete 'prev_period <= period_counter;' | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| `pwm_stats.140.STK.1` | prev_period stuck at all-zeros (was 'period_counter') | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| `pwm_stats.140.STK.2` | prev_period stuck at all-ones (was 'period_counter') | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +2 |
| `pwm_stats.140.VNG.1` | prev_period inverted (was 'period_counter') | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +3 |
| `pwm_stats.141.AIM.21` | 'Both captured from the same counter run' is misread as 'both captured at the same rising edge', so duty_count is also loaded with the full period count at every rising edge. | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset |
| `pwm_stats.141.AIM.23` | The out-of-range marker is made sticky: a rising edge that ends a saturated period captures all-ones into prev_period but does not restart period_counter, so the counter stays saturated until reset. | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset |
| `pwm_stats.141.CST.1` | 0 -> 1 | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +6 |
| `pwm_stats.141.SDL.1` | delete 'period_counter <= 0;' | 7:killed 15:killed 16:killed | a_counter_clears_on_rise, a_counter_clears_on_rise_across_reset +4 |
| `pwm_stats.142.AIM.5` | duty_count is cleared at the start of every switching period as if it were run state, but it is a held snapshot that should keep the last high-phase length. | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset |
| `pwm_stats.153.AIM.10` | The saturation test looks ahead at the next count, so the period counter stops one short at all-ones minus one instead of reaching the all-ones out-of-range marker. | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.153.AIM.14` | The saturation test reads the extra drift-headroom MSB as an overflow flag, so the period counter stops at 2^(CNT_W-1) (128) instead of the all-ones out-of-range marker. | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.153.AIM.18` | The saturation hold is applied only to a stall with pwm_sync held low (a dead modulator taken to mean PWM low). The stalled-high case named in the comment is left out, so the counter wraps. | 7:killed 15:killed 16:killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +6 |
| `pwm_stats.153.AIM.2` | pwm_fall is handled before the saturation hold, so a falling edge on a saturated counter takes the normal fall branch and increments the counter past all-ones. | 7:killed 15:killed 16:killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +5 |
| `pwm_stats.153.AIM.3` | Saturation applies only while PWM is high (the stall-high case named in the comment), and a stall with pwm_sync held low is forgotten. | 7:killed 15:killed 16:killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +5 |
| `pwm_stats.153.AIM.4` | The counter saturates at the nominal period CLKS_PER_SW (111) instead of the counter's all-ones limit, which forgets the drift headroom CNT_W was sized for. | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.153.CSK.1` | if (period_counter == '1) -> if (1'b0): never taken | 7:killed 15:killed 16:killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +6 |
| `pwm_stats.153.CSK.2` | if (period_counter == '1) -> if (1'b1): always taken | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.153.CST.1` | '1 -> '0 | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.153.EDL.1` | delete the else branch at line 153 | 7:lint 15:lint 16:lint | make lint: UNUSEDSIGNAL |
| `pwm_stats.153.ROR.1` | == -> != | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.155.AIM.11` | When a stalled-high PWM finally falls, the saturated period counter is restarted at the fall as if measurement had recovered, rather than held until the next rising edge. | 7:killed 15:killed 16:killed | a_counter_holds_at_ceiling, a_counter_holds_at_ceiling_across_reset +5 |
| `pwm_stats.155.AIM.22` | The duty snapshot is assumed never to exceed the nominal period (111 < 128), so the drift-headroom MSB of period_counter is dropped from duty_count and the high-phase length is exported modulo 2^(CNT_W-1). | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.155.CND.1` | if (pwm_fall) -> if (!(...)) | 7:killed 15:killed 16:killed | a_duty_within_period, a_duty_count_stable_otherwise +1 |
| `pwm_stats.155.CSK.1` | if (pwm_fall) -> if (1'b1): always taken | 7:killed 15:killed 16:killed | a_duty_within_period, a_duty_count_stable_otherwise +1 |
| `pwm_stats.155.SDL.1` | delete 'duty_count <= period_counter;' | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.155.SIB.1` | pwm_fall -> pwm_rise | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.155.SIB.2` | pwm_fall -> pwm_sync | 7:killed 15:killed 16:killed | a_duty_within_period, a_duty_count_stable_otherwise +1 |
| `pwm_stats.155.STK.1` | duty_count stuck at all-zeros (was 'period_counter') | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.155.STK.2` | duty_count stuck at all-ones (was 'period_counter') | 7:survived 15:survived 16:survived |  |
| `pwm_stats.155.VNG.1` | duty_count inverted (was 'period_counter') | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.156.AIM.20` | The out-of-range marker is published to prev_period as soon as period_counter saturates, mid-period, instead of when the next rising edge closes the stalled period. | 7:killed 15:killed 16:killed | a_prev_period_stable_otherwise, a_prev_period_stable_otherwise_across_reset |
| `pwm_stats.159.AIM.12` | The duty snapshot is taken on the PWM low level instead of on the falling edge, so duty_count keeps being overwritten throughout the low phase. | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset |
| `pwm_stats.159.BDL.1` | empty the 2-statement body of the if at line 159 | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_duty_count_measured_at_port_across_reset +6 |
| `pwm_stats.159.CND.1` | if (pwm_fall) -> if (!(...)) | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +5 |
| `pwm_stats.159.CSK.1` | if (pwm_fall) -> if (1'b0): never taken | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.159.CSK.2` | if (pwm_fall) -> if (1'b1): always taken | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +1 |
| `pwm_stats.159.EDL.1` | delete the else branch at line 159 | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.159.SIB.1` | pwm_fall -> pwm_rise | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.159.SIB.2` | pwm_fall -> pwm_sync | 7:killed 15:killed 16:killed | a_duty_count_stable_otherwise, a_duty_count_stable_otherwise_across_reset +5 |
| `pwm_stats.161.AIM.13` | The falling-edge clock is counted as part of HS conduction, so duty_count is one higher than the count taken from the same counter run for prev_period. | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.161.SDL.1` | delete 'duty_count <= period_counter;' | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.161.STK.1` | duty_count stuck at all-zeros (was 'period_counter') | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +2 |
| `pwm_stats.161.STK.2` | duty_count stuck at all-ones (was 'period_counter') | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +3 |
| `pwm_stats.161.VNG.1` | duty_count inverted (was 'period_counter') | 7:killed 15:killed 16:killed | a_duty_count_measured_at_port_across_reset, a_duty_count_measured_at_port +3 |
| `pwm_stats.162.AIM.15` | The prev_period snapshot is copied into the falling-edge branch too, so the period export is overwritten at the end of HS conduction as well as at the start of the cycle. | 7:killed 15:killed 16:killed | a_prev_period_stable_otherwise, a_prev_period_stable_otherwise_across_reset |
| `pwm_stats.162.AOR.1` | + -> - | 7:killed 15:killed 16:killed | a_counter_never_wraps, a_counter_never_wraps_across_reset +4 |
| `pwm_stats.162.CST.1` | 1 -> 0 | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +2 |
| `pwm_stats.162.CST.2` | 1 -> 2 | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +2 |
| `pwm_stats.162.SDL.1` | delete 'period_counter <= period_counter + 1;' | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +2 |
| `pwm_stats.162.STK.1` | period_counter stuck at all-zeros (was 'period_counter + 1') | 7:killed 15:killed 16:killed | a_counter_never_wraps, a_counter_never_wraps_across_reset +4 |
| `pwm_stats.162.STK.2` | period_counter stuck at all-ones (was 'period_counter + 1') | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +2 |
| `pwm_stats.162.VNG.1` | period_counter inverted (was 'period_counter + 1') | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +2 |
| `pwm_stats.168.AIM.16` | The period counter is gated by the PWM level, as if it were an on-time counter, so it stops during the LS phase and does not span the whole switching period. | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +2 |
| `pwm_stats.168.AOR.1` | + -> - | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +6 |
| `pwm_stats.168.CST.1` | 1 -> 0 | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.168.CST.2` | 1 -> 2 | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.168.SDL.1` | delete 'period_counter <= period_counter + 1;' | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +4 |
| `pwm_stats.168.STK.1` | period_counter stuck at all-zeros (was 'period_counter + 1') | 7:killed 15:killed 16:killed | a_counter_advances_otherwise, a_counter_advances_otherwise_across_reset +6 |
| `pwm_stats.168.STK.2` | period_counter stuck at all-ones (was 'period_counter + 1') | 7:killed 15:killed 16:killed | a_prev_period_measured_at_port_across_reset, a_prev_period_measured_at_port +4 |
| `pwm_stats.168.VNG.1` | period_counter inverted (was 'period_counter + 1') | 7:killed 15:killed 16:killed | a_counter_never_wraps, a_counter_never_wraps_across_reset +6 |
