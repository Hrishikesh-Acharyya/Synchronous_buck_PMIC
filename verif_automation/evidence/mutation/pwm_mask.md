# Mutation record: pwm_mask

`rtl-systemverilog/protect/pwm_mask.sv`. Written by `tools/mutation/record.py` from `pwm_mask.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 60 | 48 | 10 | 0 | 0 | 2 | 0 | 0 | 96.7% |
| AI-written | 11 | 9 | 0 | 0 | 0 | 2 | 0 | 0 | 81.8% |
| all | 71 | 57 | 10 | 0 | 0 | 4 | 0 | 0 | 94.4% |

Survivors: 4 - 1 decided equivalent, 3 accepted, 0 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 100.0%.

## Survivors (4)

### `pwm_mask.88.AIM.9` - A zero on-time ceiling is treated as 'no limit', so pulses are passed through untruncated instead of being cut to one clock

- before: `if(run_counter < max_on_counts) begin`
- after: `if(run_counter < max_on_counts || max_on_counts == 0) begin`
- AI judgement (step 5): **plausible**, high confidence - With max_on_counts==0 the original takes the else branch (pulse_allowed<=0), but the mutant counts and keeps pulse_allowed=1. The pulse passes through untruncated.
- designer's decision (step 17): **accepted** - differs only at a ceiling of 0; the floor is MIN_ON_COUNTS and reg_file clamps MAX_ON to it

### `pwm_mask.91.SDL.1` - delete 'pulse_allowed <= 1;'

- before: `pulse_allowed <= 1;`
- after: `;`
- AI judgement (step 5): **plausible**, high confidence - pulse_allowed can be 0 while pwm_sync is high and run_counter < max_on_counts if max_on_counts rises after line 85 has fired. The original re-opens at line 79; the mutant stays closed.
- designer's decision (step 15): **accepted** - differ only if max_on_counts rises during a pulse; soft_start raises it only at pwm_fall, between pulses

### `pwm_mask.96.SDL.1` - delete 'run_counter <= run_counter;'

- before: `run_counter <= run_counter;`
- after: `;`
- AI judgement (step 5): **equivalent**, high confidence - In an always_ff, a register that is not assigned keeps its value. Deleting the self-assignment 'run_counter <= run_counter' at line 84 therefore leaves the same hold behaviour.
- designer's decision (step 6): **equivalent** - deleting the self-assignment leaves the register holding its value, as before
- designer's decision (step 10): **equivalent** - deleting the self-assignment leaves the register holding its value, as before

### `pwm_mask.106.AIM.6` - The envelope is re-armed only once run_counter has already been cleared, one clock into the low phase, not on its first clock

- before: `pulse_allowed <= 1;`
- after: `pulse_allowed <= (run_counter == 0);`
- AI judgement (step 5): **plausible**, high confidence - On the first low clock after a pulse, run_counter is still nonzero, so pulse_allowed becomes 0. If pwm_sync goes high again after a one-clock low gap, line 125 outputs 0 instead of 1.
- designer's decision (step 16): **accepted** - differs only for a one-clock low phase; the 70% analog duty clamp keeps every low phase above 6 clocks

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-11-15 14:46 | 2f2864f | AI wrote mutants (claude-opus-5-5) | asked 8, proposed 6, accepted 6, rejected 0; `ai_runs/2026-11-15_write_mutants_10` |
| 2 | 2026-11-15 14:49 | 2f2864f | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 3, rejected 0; `ai_runs/2026-11-15_write_mutants_11` |
| 3 | 2026-11-15 14:51 | 2f2864f | AI wrote mutants (claude-opus-5-5) | asked 8, proposed 2, accepted 2, rejected 0; `ai_runs/2026-11-15_write_mutants_12` |
| 4 | 2026-11-15 14:59 | bbc2995 | mutation run - every mutant of the module | 71 mutants: 32 killed, 10 lint, 7 covers, 22 survived; score 69.0% |
| 5 | 2026-11-15 15:00 | bbc2995 | AI judged survivors (claude-opus-5-5) | 22 judged, 1 called equivalent with high confidence; `ai_runs/2026-11-15_judge_survivors_3` |
| 6 | 2026-11-15 15:05 | bbc2995 | designer's decision: equivalent | pwm_mask.84.SDL.1 - deleting the self-assignment leaves the register holding its value, as before |
| 7 | 2026-11-15 15:05 | bbc2995 | designer's decision: gap | pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1 - reset values untested: reset only at time zero with pwm_sync low; needs a reset applied mid-pulse and released with pwm_sync high |
| 8 | 2026-11-15 15:05 | bbc2995 | designer's decision: gap | pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1 - truncation point checked only as an upper bound; needs a check that a pulse longer than the ceiling is cut at exactly max_on_counts+1 clocks and one shorter passes whole |
| 9 | 2026-11-15 15:05 | bbc2995 | designer's decision: gap | pwm_mask.76.AIM.4, pwm_mask.85.AIM.10 - ceiling lowered below the elapsed count mid-pulse never tested; reachable in the design via a MAX_ON write during soft start |
| 10 | 2026-11-15 15:05 | bbc2995 | designer's decision: equivalent | pwm_mask.84.SDL.1 - deleting the self-assignment leaves the register holding its value, as before |
| 11 | 2026-11-15 15:05 | bbc2995 | designer's decision: gap | pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1 - reset values untested: reset only at time zero with pwm_sync low; needs a reset applied mid-pulse and released with pwm_sync high |
| 12 | 2026-11-15 15:05 | bbc2995 | designer's decision: gap | pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1 - truncation point checked only as an upper bound; needs a check that a pulse longer than the ceiling is cut at exactly max_on_counts+1 clocks and one shorter passes whole |
| 13 | 2026-11-15 15:05 | bbc2995 | designer's decision: gap | pwm_mask.76.AIM.4, pwm_mask.85.AIM.10 - ceiling lowered below the elapsed count mid-pulse never tested; reachable in the design via a MAX_ON write during soft start |
| 14 | 2026-11-15 15:06 | bbc2995 | designer's decision: gap | pwm_mask.84.AIM.1, pwm_mask.84.VNG.1 - pwm_sync never held high long after truncation; needs a stuck-high input longer than the counter range, with a ceiling above half the range |
| 15 | 2026-11-15 15:06 | bbc2995 | designer's decision: accepted | pwm_mask.79.SDL.1, pwm_mask.84.STK.2, pwm_mask.84.AIM.8 - differ only if max_on_counts rises during a pulse; soft_start raises it only at pwm_fall, between pulses |
| 16 | 2026-11-15 15:06 | bbc2995 | designer's decision: accepted | pwm_mask.94.AIM.6 - differs only for a one-clock low phase; the 70% analog duty clamp keeps every low phase above 6 clocks |
| 17 | 2026-11-15 15:06 | bbc2995 | designer's decision: accepted | pwm_mask.76.AIM.9 - differs only at a ceiling of 0; the floor is MIN_ON_COUNTS and reg_file clamps MAX_ON to it |
| 18 | 2026-12-01 06:48 | d6ce4c7 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-01_064307_close_gaps: 4 gap groups, 4 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-01_close_gaps` |
| 19 | 2026-12-01 06:48 | d6ce4c7 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-01_064307_close_gaps: killed pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1, pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1, pwm_mask.76.AIM.4, pwm_mask.85.AIM.10, pwm_mask.84.AIM.1, pwm_mask.84.VNG.1; still alive none |
| 20 | 2026-12-01 06:49 | d6ce4c7 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-01_064307_close_gaps: killed pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1, pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1, pwm_mask.76.AIM.4, pwm_mask.85.AIM.10, pwm_mask.84.AIM.1, pwm_mask.84.VNG.1; still alive none |
| 21 | 2026-12-01 15:29 | aafacd1 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-01_064307_close_gaps: killed pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1, pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1, pwm_mask.76.AIM.4, pwm_mask.85.AIM.10, pwm_mask.84.AIM.1, pwm_mask.84.VNG.1; still alive none |
| 22 | 2026-12-01 17:05 | 5cc33a5 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-01_170005_close_gaps: 4 gap groups, 4 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-01_close_gaps_2` |
| 23 | 2026-12-01 17:06 | 5cc33a5 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-01_170005_close_gaps: killed pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1, pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1, pwm_mask.76.AIM.4, pwm_mask.85.AIM.10, pwm_mask.84.AIM.1, pwm_mask.84.VNG.1; still alive none |
| 24 | 2026-12-01 17:06 | 5f86a0c | gap mutants run against the new checkers (scratch) | scratch run 2026-12-01_170005_close_gaps: killed pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1, pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1, pwm_mask.76.AIM.4, pwm_mask.85.AIM.10, pwm_mask.84.AIM.1, pwm_mask.84.VNG.1; still alive none |
| 25 | 2026-12-02 00:17 | d653a56 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-01_230346_close_gaps: killed pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1, pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1, pwm_mask.76.AIM.4, pwm_mask.85.AIM.10, pwm_mask.84.AIM.1, pwm_mask.84.VNG.1; still alive none |
| 26 | 2026-12-02 00:19 | d653a56 + | designer promoted the new checkers | scratch run 2026-12-01_230346_close_gaps: sva/protect/pwm_mask_sva.sv, tb/protect/pwm_mask_tb.sv |
| 27 | 2026-12-02 00:22 | d653a56 + | mutation run - every mutant of the module | 71 mutants: 55 killed, 10 lint, 6 survived; score 91.5% |
| 28 | 2026-12-21 22:36 | c55e154 | mutation run - every mutant of the module | 71 mutants: 57 killed, 10 lint, 4 survived; score 94.4% |
| 29 | 2026-12-28 16:14 | 53e1d9f | mutation run - every mutant of the module | 71 mutants: 57 killed, 10 lint, 4 survived; score 94.4% |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (11)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | boundary | run_counter keeps counting past max_on_counts and wraps instead of saturating at the ceiling | killed | a_run_counter_holds_at_ceiling, a_run_counter_moves_only_below_ceiling_across_reset +6 |
| 2 | 1 | wrong_event | The envelope is re-armed whenever the gated pulse ends, not only when pwm_sync goes low, so a truncated pulse re-arms while pwm_sync is still high | killed | a_run_counter_moves_only_below_ceiling_across_reset, a_run_counter_moves_only_below_ceiling +6 |
| 3 | 1 | priority | The saturated-hold branch wins over the low-phase re-arm, so a counter at the ceiling is never cleared | killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +6 |
| 4 | 1 | boundary | The ceiling test is equality instead of less-than, so a ceiling lowered below the running count is missed | killed | a_run_counter_holds_at_ceiling, a_run_counter_moves_only_below_ceiling_across_reset +5 |
| 5 | 1 | sequencing | pulse_allowed is decided from the post-increment count instead of the pre-edge run_counter, which removes the documented +1 clk offset | killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +4 |
| 6 | 1 | sequencing | The envelope is re-armed only once run_counter has already been cleared, one clock into the low phase, not on its first clock | survived |  |
| 7 | 2 | reset_init | run_counter is cleared on the low phase only after a pulse that was truncated, so the on-time of a pulse that ended under the ceiling carries over into the next pulse | killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +1 |
| 8 | 2 | boundary | The saturation branch clamps run_counter to the present ceiling instead of holding it, so a ceiling lowered mid-pulse pulls the elapsed count down to it | killed | a_run_counter_steps, a_run_counter_holds_at_ceiling +2 |
| 9 | 2 | boundary | A zero on-time ceiling is treated as 'no limit', so pulses are passed through untruncated instead of being cut to one clock | survived |  |
| 10 | 3 | missing_case | The envelope is closed only when the elapsed count equals the ceiling, so the case of a ceiling that has dropped below the elapsed count leaves pulse_allowed open | killed | a_long_pulses_truncated, a_gc3_lowered_ceiling_cuts +2 |
| 11 | 3 | wrong_event | The output takes 'pulse in progress' from run_counter being non-zero instead of from pwm_sync, so it follows the counter's one-clock-late view of the pulse | killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `pwm_mask.49.EDG.1` | posedge clk -> negedge clk | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +6 |
| `pwm_mask.77.BDL.1` | empty the 2-statement body of the if at line 77 | 4:survived 27:killed 28:killed 29:killed | a_gc1_reset_clears_counter, a_reset_values_after_pulse +4 |
| `pwm_mask.77.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 4:survived 27:killed 28:killed 29:killed | a_gc1_reset_clears_counter, a_reset_values_after_pulse +4 |
| `pwm_mask.77.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 4:covers 27:killed 28:killed 29:killed | a_gc2_pulse_cut_after_ceiling, a_gc4_stuck_high_stays_cut +4 |
| `pwm_mask.77.UOD.1` | drop the '!' before rst_n | 4:covers 27:killed 28:killed 29:killed | a_gc2_pulse_cut_after_ceiling, a_gc4_stuck_high_stays_cut +6 |
| `pwm_mask.79.CST.1` | 0 -> 1 | 4:survived 27:killed 28:killed 29:killed | a_gc1_reset_clears_counter, a_reset_values_after_pulse +2 |
| `pwm_mask.79.SDL.1` | delete 'run_counter <= 0;' | 4:survived 27:killed 28:killed 29:killed | a_gc1_reset_clears_counter, a_reset_values_after_pulse +2 |
| `pwm_mask.80.CST.1` | 1 -> 0 | 4:survived 27:killed 28:killed 29:killed | a_reset_rearms_pulse_after_pulse, a_gc1_reset_rearms_pulse +4 |
| `pwm_mask.80.CST.2` | 1 -> 2 | 4:lint 27:lint 28:lint 29:lint | make lint: WIDTHTRUNC |
| `pwm_mask.80.SDL.1` | delete 'pulse_allowed <= 1;' | 4:survived 27:killed 28:killed 29:killed | a_reset_rearms_pulse_after_pulse, a_gc1_reset_rearms_pulse +4 |
| `pwm_mask.84.EDL.1` | delete the else branch at line 84 | 4:lint 27:lint 28:lint 29:lint | make lint: UNUSEDSIGNAL |
| `pwm_mask.86.AIM.2` | The envelope is re-armed whenever the gated pulse ends, not only when pwm_sync goes low, so a truncated pulse re-arms while pwm_sync is still high | 4:killed 27:killed 28:killed 29:killed | a_run_counter_moves_only_below_ceiling_across_reset, a_run_counter_moves_only_below_ceiling +6 |
| `pwm_mask.86.AIM.3` | The saturated-hold branch wins over the low-phase re-arm, so a counter at the ceiling is never cleared | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +6 |
| `pwm_mask.86.CND.1` | if (pwm_sync) -> if (!(...)) | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_cut_after_ceiling +5 |
| `pwm_mask.86.CSK.1` | if (pwm_sync) -> if (1'b0): never taken | 4:covers 27:killed 28:killed 29:killed | a_gc2_pulse_cut_after_ceiling, a_gc4_stuck_high_stays_cut +4 |
| `pwm_mask.86.CSK.2` | if (pwm_sync) -> if (1'b1): always taken | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +6 |
| `pwm_mask.86.SIB.1` | pwm_sync -> pwm_out | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_cut_after_ceiling +6 |
| `pwm_mask.88.AIM.4` | The ceiling test is equality instead of less-than, so a ceiling lowered below the running count is missed | 4:survived 27:killed 28:killed 29:killed | a_run_counter_holds_at_ceiling, a_run_counter_moves_only_below_ceiling_across_reset +5 |
| `pwm_mask.88.AIM.5` | pulse_allowed is decided from the post-increment count instead of the pre-edge run_counter, which removes the documented +1 clk offset | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +4 |
| `pwm_mask.88.AIM.9` | A zero on-time ceiling is treated as 'no limit', so pulses are passed through untruncated instead of being cut to one clock | 4:survived 27:survived 28:survived 29:survived |  |
| `pwm_mask.88.BDL.1` | empty the 2-statement body of the if at line 88 | 4:covers 27:killed 28:killed 29:killed | a_gc2_pulse_cut_after_ceiling, a_gc4_stuck_high_stays_cut +4 |
| `pwm_mask.88.CND.1` | if (run_counter < max_on_counts) -> if (!(...)) | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +4 |
| `pwm_mask.88.CSK.1` | if (run_counter < max_on_counts) -> if (1'b0): never taken | 4:lint 27:lint 28:lint 29:lint | make lint: UNUSEDSIGNAL |
| `pwm_mask.88.CSK.2` | if (run_counter < max_on_counts) -> if (1'b1): always taken | 4:lint 27:lint 28:lint 29:lint | make lint: UNUSEDSIGNAL |
| `pwm_mask.88.ROR.1` | < -> <= | 4:killed 27:killed 28:killed 29:killed | a_run_counter_holds_at_ceiling, a_run_counter_moves_only_below_ceiling_across_reset +6 |
| `pwm_mask.88.ROR.2` | < -> > | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +4 |
| `pwm_mask.90.AOR.1` | + -> - | 4:survived 27:killed 28:killed 29:killed | a_run_counter_steps, a_gc2_pulse_passes_to_ceiling +1 |
| `pwm_mask.90.CST.1` | 1 -> 0 | 4:covers 27:killed 28:killed 29:killed | a_gc2_pulse_cut_after_ceiling, a_gc4_stuck_high_stays_cut +4 |
| `pwm_mask.90.CST.2` | 1 -> 2 | 4:survived 27:killed 28:killed 29:killed | a_run_counter_steps, a_gc2_pulse_passes_to_ceiling +1 |
| `pwm_mask.90.SDL.1` | delete 'run_counter <= run_counter + 1;' | 4:covers 27:killed 28:killed 29:killed | a_gc2_pulse_cut_after_ceiling, a_gc4_stuck_high_stays_cut +4 |
| `pwm_mask.90.STK.1` | run_counter stuck at all-zeros (was 'run_counter + 1') | 4:covers 27:killed 28:killed 29:killed | a_gc2_pulse_cut_after_ceiling, a_gc4_stuck_high_stays_cut +4 |
| `pwm_mask.90.STK.2` | run_counter stuck at all-ones (was 'run_counter + 1') | 4:survived 27:killed 28:killed 29:killed | a_run_counter_steps, a_gc2_pulse_passes_to_ceiling +1 |
| `pwm_mask.90.VNG.1` | run_counter inverted (was 'run_counter + 1') | 4:survived 27:killed 28:killed 29:killed | a_run_counter_steps, a_gc2_pulse_passes_to_ceiling +1 |
| `pwm_mask.91.CST.1` | 1 -> 0 | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +4 |
| `pwm_mask.91.CST.2` | 1 -> 2 | 4:lint 27:lint 28:lint 29:lint | make lint: WIDTHTRUNC |
| `pwm_mask.91.SDL.1` | delete 'pulse_allowed <= 1;' | 4:survived 27:survived 28:survived 29:survived |  |
| `pwm_mask.94.EDL.1` | delete the else branch at line 94 | 4:killed 27:killed 28:killed 29:killed | a_long_pulses_truncated, a_gc2_pulse_cut_after_ceiling +6 |
| `pwm_mask.96.AIM.1` | run_counter keeps counting past max_on_counts and wraps instead of saturating at the ceiling | 4:survived 27:killed 28:killed 29:killed | a_run_counter_holds_at_ceiling, a_run_counter_moves_only_below_ceiling_across_reset +6 |
| `pwm_mask.96.AIM.8` | The saturation branch clamps run_counter to the present ceiling instead of holding it, so a ceiling lowered mid-pulse pulls the elapsed count down to it | 4:survived 27:survived 28:killed 29:killed | a_run_counter_steps, a_run_counter_holds_at_ceiling +2 |
| `pwm_mask.96.SDL.1` | delete 'run_counter <= run_counter;' | 4:survived 27:survived 28:survived 29:survived |  |
| `pwm_mask.96.STK.1` | run_counter stuck at all-zeros (was 'run_counter') | 4:killed 27:killed 28:killed 29:killed | a_run_counter_moves_only_below_ceiling_across_reset, a_run_counter_moves_only_below_ceiling +6 |
| `pwm_mask.96.STK.2` | run_counter stuck at all-ones (was 'run_counter') | 4:survived 27:survived 28:killed 29:killed | a_run_counter_steps, a_run_counter_holds_at_ceiling +2 |
| `pwm_mask.96.VNG.1` | run_counter inverted (was 'run_counter') | 4:survived 27:killed 28:killed 29:killed | a_run_counter_steps, a_run_counter_holds_at_ceiling +6 |
| `pwm_mask.97.AIM.10` | The envelope is closed only when the elapsed count equals the ceiling, so the case of a ceiling that has dropped below the elapsed count leaves pulse_allowed open | 4:survived 27:killed 28:killed 29:killed | a_long_pulses_truncated, a_gc3_lowered_ceiling_cuts +2 |
| `pwm_mask.97.CST.1` | 0 -> 1 | 4:killed 27:killed 28:killed 29:killed | a_long_pulses_truncated, a_gc2_pulse_cut_after_ceiling +6 |
| `pwm_mask.97.SDL.1` | delete 'pulse_allowed <= 0;' | 4:killed 27:killed 28:killed 29:killed | a_long_pulses_truncated, a_gc2_pulse_cut_after_ceiling +6 |
| `pwm_mask.103.EDL.1` | delete the else branch at line 103 | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +6 |
| `pwm_mask.105.AIM.7` | run_counter is cleared on the low phase only after a pulse that was truncated, so the on-time of a pulse that ended under the ceiling carries over into the next pulse | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +1 |
| `pwm_mask.105.CST.1` | 0 -> 1 | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_run_counter_steps +3 |
| `pwm_mask.105.SDL.1` | delete 'run_counter <= 0;' | 4:killed 27:killed 28:killed 29:killed | a_counter_0_in_low_phase, a_gc2_pulse_passes_to_ceiling +1 |
| `pwm_mask.106.AIM.6` | The envelope is re-armed only once run_counter has already been cleared, one clock into the low phase, not on its first clock | 4:survived 27:survived 28:survived 29:survived |  |
| `pwm_mask.106.CST.1` | 1 -> 0 | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |
| `pwm_mask.106.CST.2` | 1 -> 2 | 4:lint 27:lint 28:lint 29:lint | make lint: WIDTHTRUNC |
| `pwm_mask.106.SDL.1` | delete 'pulse_allowed <= 1;' | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |
| `pwm_mask.115.EDG.1` | posedge clk -> negedge clk | 4:killed 27:killed 28:killed 29:killed | a_mask_doesnt_produce_pwm, a_gc2_pulse_passes_to_ceiling +6 |
| `pwm_mask.130.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 4:survived 27:killed 28:killed 29:killed | a_pwm_out_low_on_reset, a_reset_values_after_pulse |
| `pwm_mask.130.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |
| `pwm_mask.130.UOD.1` | drop the '!' before rst_n | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |
| `pwm_mask.132.CST.1` | 0 -> 1 | 4:killed 27:killed 28:killed 29:killed | a_pwm_out_low_on_reset, a_reset_values_after_pulse |
| `pwm_mask.132.SDL.1` | delete 'pwm_out <= 0;' | 4:survived 27:killed 28:killed 29:killed | a_pwm_out_low_on_reset, a_reset_values_after_pulse |
| `pwm_mask.137.AIM.11` | The output takes 'pulse in progress' from run_counter being non-zero instead of from pwm_sync, so it follows the counter's one-clock-late view of the pulse | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |
| `pwm_mask.137.CTD.1` | drop the term 'pwm_sync' | 4:killed 27:killed 28:killed 29:killed | a_mask_doesnt_produce_pwm |
| `pwm_mask.137.CTD.2` | drop the term 'pulse_allowed' | 4:lint 27:lint 28:lint 29:lint | make lint: UNUSEDSIGNAL |
| `pwm_mask.137.CTN.1` | negate the term 'pwm_sync' | 4:killed 27:killed 28:killed 29:killed | a_mask_doesnt_produce_pwm, a_gc2_pulse_passes_to_ceiling +6 |
| `pwm_mask.137.CTN.2` | negate the term 'pulse_allowed' | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |
| `pwm_mask.137.LCR.1` | & -> \| | 4:killed 27:killed 28:killed 29:killed | a_mask_doesnt_produce_pwm, a_long_pulses_truncated +6 |
| `pwm_mask.137.SDL.1` | delete 'pwm_out <= pwm_sync & pulse_allowed;' | 4:lint 27:lint 28:lint 29:lint | make lint: UNUSEDSIGNAL |
| `pwm_mask.137.SIB.1` | pwm_sync -> pwm_out | 4:killed 27:killed 28:killed 29:killed | a_gc2_pulse_passes_to_ceiling, a_pulse_passes_to_ceiling_across_reset +6 |
| `pwm_mask.137.STK.1` | pwm_out stuck at all-zeros (was 'pwm_sync & pulse_allowed') | 4:lint 27:lint 28:lint 29:lint | make lint: UNUSEDSIGNAL |
| `pwm_mask.137.STK.2` | pwm_out stuck at all-ones (was 'pwm_sync & pulse_allowed') | 4:lint 27:lint 28:lint 29:lint | make lint: UNUSEDSIGNAL |
| `pwm_mask.137.VNG.1` | pwm_out inverted (was 'pwm_sync & pulse_allowed') | 4:killed 27:killed 28:killed 29:killed | a_mask_doesnt_produce_pwm, a_gc2_pulse_passes_to_ceiling +6 |
