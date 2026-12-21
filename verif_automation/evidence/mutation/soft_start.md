# Mutation record: soft_start

`rtl-systemverilog/protect/soft_start.sv`. Written by `tools/mutation/record.py` from `soft_start.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 123 | 106 | 16 | 0 | 0 | 1 | 0 | 0 | 99.2% |
| AI-written | 50 | 45 | 1 | 0 | 0 | 4 | 0 | 0 | 92.0% |
| all | 173 | 151 | 17 | 0 | 0 | 5 | 0 | 0 | 97.1% |

Survivors: 5 - 2 decided equivalent, 3 accepted, 0 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 100.0%.
5 earlier mutants are not in these numbers: 5 AI-written ones the designer withdrew, 0 the generator no longer makes because the RTL changed. Their history is kept below.

## Survivors (5)

### `soft_start.54.CST.2` - localparam MIN_ON_CNT: 1 -> 2

- before: `localparam logic [ON_TIME_W-1:0] MIN_ON_CNT = MIN_ON_COUNTS[ON_TIME_W-1:0];`
- after: `localparam logic [ON_TIME_W-1:0] MIN_ON_CNT = MIN_ON_COUNTS[ON_TIME_W-2:0];`
- AI judgement (step 16): **equivalent**, high confidence - With the package values, MIN_ON_COUNTS = (50*240+999)/1000 = 12 and ON_TIME_W = $clog2(83+1) = 7. Bit 6 of 12 is 0, so MIN_ON_COUNTS[5:0] zero-extended to 7 bits is still 12, the same as [6:0]; pmic_top.sv:319 does not override the parameters, so MIN_ON_CNT (line 44) is unchanged.
- designer's decision (step 18): **equivalent** - MIN_ON_COUNTS is 12 and bit 6 of 12 is 0, so [5:0] and [6:0] give the same MIN_ON_CNT; pmic_top does not override the parameter

### `soft_start.78.AIM.47` - The edge detector's delayed PWM copy is re-armed low outside S_SS, like the rest of the ramp state, instead of always tracking pwm_sync.

- before: `else begin`
- after: `else if (!ss_active) begin /  / pwm_sync_d <= 1'b0; /  / end /  / else begin`
- AI judgement (step 16): **plausible**, high confidence - On the first S_SS clock, pwm_sync_d is 0 in the mutant but holds the previous pwm_sync in the original. If PWM was high before S_SS and falls on that clock, the original sees pwm_fall and the mutant does not, so cycle_counter and step timing (lines 126-154) change.
- designer's decision (step 19): **accepted** - differ only when a PWM fall lands on the first clock of S_SS: the first step window is one switching cycle (about 2.2 us) longer or shorter, and the rest of the ramp is unchanged

### `soft_start.78.AIM.6` - The edge detector's delayed PWM copy is only updated in S_SS, so it holds a stale value from the previous soft start.

- before: `else begin`
- after: `else if (ss_active) begin`
- AI judgement (step 16): **plausible**, high confidence - Outside S_SS, pwm_sync_d stops updating and keeps a stale value, so on the first S_SS clock pwm_fall (line 88) can differ from the original: a missed fall, or a false one. That changes cycle_counter and when max_on_counts steps.
- designer's decision (step 19): **accepted** - differ only when a PWM fall lands on the first clock of S_SS: the first step window is one switching cycle (about 2.2 us) longer or shorter, and the rest of the ramp is unchanged

### `soft_start.138.AIM.52` - The step-window counter wraps at or past its terminal count (the at-or-past form of the target test), while the ceiling-step test still requires the count to equal it.

- before: `if (cycle_counter == cycles_per_step - 1'b1) begin`
- after: `if (cycle_counter >= cycles_per_step - 1'b1) begin`
- AI judgement (step 16): **plausible**, high confidence - cycles_per_step is an input that can drop below the running cycle_counter mid-ramp. The mutant then wraps cycle_counter to 0 at once, while the original counts up to 127 and wraps. The step condition on line 152 then fires at different times, so max_on_counts changes.
- designer's decision (step 21): **accepted** - differs only after cycles_per_step is lowered below the running count mid-ramp: the mutant wraps at once, the original runs to 127 and wraps; both give one slower window, the safe direction

### `soft_start.162.AIM.43` - The ceiling-step test copies the at-or-past (>=) form of the target test, while the step-window counter still wraps only on equality. A cycles_per_step lowered below the running count therefore steps the ceiling on every switching cycle until the counter wraps.

- before: `else if (pwm_fall && (cycle_counter == cycles_per_step - 1'b1)) begin`
- after: `else if (pwm_fall && (cycle_counter >= cycles_per_step - 1'b1)) begin`
- AI judgement (step 16): **plausible**, high confidence - If cycles_per_step is lowered below the running cycle_counter, the mutant's >= test steps max_on_counts on every pwm_fall until the counter wraps. The original's == test does not step. This changes max_on_counts and SS_done timing at the ports.
- designer's decision (step 20): **gap** - no test lowers cycles_per_step below the running count mid-ramp; the mutant then steps the ceiling every switching cycle until the counter wraps, a fast ramp and more inrush; needs a check that the ceiling never steps twice within one programmed window
- designer's decision (step 28): **gap** - reachable without breaking the input contract: a_contract_step_stable binds only while ss_active stays high, and reg_file accepts a cycles_per_step change in S_OFF. The step-window count is not cleared when a ramp ends, so a ramp left part-way (ss_active low, e.g. disable or hiccup), cycles_per_step lowered below the count reached, then a new ramp, leaves the count above the new terminal value. The mutant then steps the ceiling on every switching cycle until the count wraps; needs that stimulus and a check that the ceiling never steps twice within one programmed window
- designer's decision (step 32): **equivalent** - no legal input sequence reaches it: cycles_per_step changes only in S_OFF (reg_file refuses it elsewhere; a_contract_step_stable holds it while a ramp runs), and soft_start clears the step-window count whenever neither ss_active nor run_active is high, so every ramp starts with the count at 0, never above a lowered terminal value. The >= and == step tests then agree on every fall

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-11-17 10:20 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 10, proposed 6, accepted 6, rejected 0; `ai_runs/2026-11-17_write_mutants_19` |
| 2 | 2026-11-17 16:16 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 10, proposed 6, accepted 5, rejected 1; `ai_runs/2026-11-17_write_mutants_20` |
| 3 | 2026-11-17 16:25 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 10, proposed 5, accepted 5, rejected 0; `ai_runs/2026-11-17_write_mutants_21` |
| 4 | 2026-11-17 16:29 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 10, proposed 5, accepted 5, rejected 0; `ai_runs/2026-11-17_write_mutants_22` |
| 5 | 2026-11-17 16:40 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 10, accepted 10, rejected 0; `ai_runs/2026-11-17_write_mutants_23` |
| 6 | 2026-11-17 16:48 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 8, accepted 8, rejected 0; `ai_runs/2026-11-17_write_mutants_24` |
| 7 | 2026-11-17 16:54 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 3, rejected 0; `ai_runs/2026-11-17_write_mutants_25` |
| 8 | 2026-11-17 16:58 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 3, rejected 0; `ai_runs/2026-11-17_write_mutants_26` |
| 9 | 2026-11-17 17:01 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 4, accepted 4, rejected 0; `ai_runs/2026-11-17_write_mutants_27` |
| 10 | 2026-11-17 17:05 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 3, rejected 0; `ai_runs/2026-11-17_write_mutants_28` |
| 11 | 2026-11-17 17:12 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 2, accepted 2, rejected 0; `ai_runs/2026-11-17_write_mutants_29` |
| 12 | 2026-11-17 17:17 | 4f4a294 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 1, accepted 1, rejected 0; `ai_runs/2026-11-17_write_mutants_30` |
| 13 | 2026-11-17 17:25 | 4f4a294 | designer withdrew AI-written mutants | soft_start.145.AIM.9 - AIM.51 and AIM.53 together: SS_done timing is the same as AIM.51 and the clamp timing the same as AIM.53, so any test that kills AIM.51 kills it |
| 14 | 2026-11-17 17:26 | 4f4a294 | designer withdrew AI-written mutants | soft_start.126.AIM.28, soft_start.148.AIM.44, soft_start.158.AIM.45, soft_start.166.AIM.55 - differ only if the ramp resumes after SS_done is set while still in S_SS, which needs max_on_limit raised in the single S_SS clock before the supervisor leaves on SS_done; before done SS_done is 0 anyway |
| 15 | 2026-11-17 17:40 | 4f4a294 | mutation run - every mutant of the module | 173 mutants: 147 killed, 17 lint, 9 survived; score 94.8% |
| 16 | 2026-11-17 17:42 | 4f4a294 | AI judged survivors (claude-opus-5-5) | 9 judged, 1 called equivalent with high confidence; `ai_runs/2026-11-17_judge_survivors_4` |
| 17 | 2026-11-17 17:44 | 4f4a294 | designer's decision: gap | soft_start.62.CSK.1, soft_start.64.SDL.1, soft_start.115.SDL.1, soft_start.117.SDL.1 - reset values of pwm_sync_d, cycle_counter and SS_done untested: reset only at time zero, where a two-state simulator holds 0; needs a reset applied mid-run |
| 18 | 2026-11-17 17:44 | 4f4a294 | designer's decision: equivalent | soft_start.44.CST.2 - MIN_ON_COUNTS is 12 and bit 6 of 12 is 0, so [5:0] and [6:0] give the same MIN_ON_CNT; pmic_top does not override the parameter |
| 19 | 2026-11-17 17:44 | 4f4a294 | designer's decision: accepted | soft_start.68.AIM.47, soft_start.68.AIM.6 - differ only when a PWM fall lands on the first clock of S_SS: the first step window is one switching cycle (about 2.2 us) longer or shorter, and the rest of the ramp is unchanged |
| 20 | 2026-11-17 17:45 | 4f4a294 | designer's decision: gap | soft_start.152.AIM.43 - no test lowers cycles_per_step below the running count mid-ramp; the mutant then steps the ceiling every switching cycle until the counter wraps, a fast ramp and more inrush; needs a check that the ceiling never steps twice within one programmed window |
| 21 | 2026-11-17 17:45 | 4f4a294 | designer's decision: accepted | soft_start.128.AIM.52 - differs only after cycles_per_step is lowered below the running count mid-ramp: the mutant wraps at once, the original runs to 127 and wraps; both give one slower window, the safe direction |
| 22 | 2026-12-03 17:15 | 22aeefb | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_171327_close_gaps: 2 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_6` |
| 23 | 2026-12-03 17:15 | 22aeefb | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_171327_close_gaps: killed soft_start.64.SDL.1, soft_start.115.SDL.1, soft_start.117.SDL.1; still alive soft_start.62.CSK.1, soft_start.152.AIM.43 |
| 24 | 2026-12-03 17:27 | 22aeefb + | designer promoted the new checkers | scratch run 2026-12-03_171327_close_gaps: tb/protect/soft_start_tb.sv |
| 25 | 2026-12-03 17:27 | 22aeefb + | mutation run - ids soft_start.115.SDL.1,soft_start.117.SDL.1,soft_start.152.AIM.43,soft_start.62.CSK.1,soft_start.64.SDL.1 | 5 mutants: 3 killed, 2 survived; score 60.0% |
| 26 | 2026-12-03 17:30 | b212256 + | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_172903_close_gaps: 1 gap groups, 1 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_9` |
| 27 | 2026-12-03 17:31 | b212256 + | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_172903_close_gaps: killed none; still alive soft_start.62.CSK.1 |
| 28 | 2026-12-03 19:19 | 0a94c4d | designer's decision: gap | soft_start.152.AIM.43 - reachable without breaking the input contract: a_contract_step_stable binds only while ss_active stays high, and reg_file accepts a cycles_per_step change in S_OFF. The step-window count is not cleared when a ramp ends, so a ramp left part-way (ss_active low, e.g. disable or hiccup), cycles_per_step lowered below the count reached, then a new ramp, leaves the count above the new terminal value. The mutant then steps the ceiling on every switching cycle until the count wraps; needs that stimulus and a check that the ceiling never steps twice within one programmed window |
| 29 | 2026-12-03 19:25 | 0a94c4d | AI wrote checkers for the gaps (claude-opus-5-5) | scratch run 2026-12-03_191909_close_gaps: 2 gap groups, 2 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_16` |
| 30 | 2026-12-03 19:26 | 0a94c4d | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_191909_close_gaps: killed none; still alive soft_start.62.CSK.1, soft_start.152.AIM.43 |
| 31 | 2026-12-03 19:51 | 0a94c4d | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_191909_close_gaps: killed soft_start.62.CSK.1; still alive soft_start.152.AIM.43 |
| 32 | 2026-12-03 20:10 | 0a94c4d + | designer's decision: equivalent | soft_start.152.AIM.43 - no legal input sequence reaches it: cycles_per_step changes only in S_OFF (reg_file refuses it elsewhere; a_contract_step_stable holds it while a ramp runs), and soft_start clears the step-window count whenever neither ss_active nor run_active is high, so every ramp starts with the count at 0, never above a lowered terminal value. The >= and == step tests then agree on every fall |
| 33 | 2026-12-03 20:10 | 0a94c4d + | designer promoted the new checkers | scratch run 2026-12-03_191909_close_gaps: sva/protect/soft_start_sva.sv, tb/protect/soft_start_tb.sv |
| 34 | 2026-12-03 20:10 | 0a94c4d + | mutation run - ids soft_start.62.CSK.1 | 1 mutants: 1 killed; score 100.0% |
| 35 | 2026-12-21 22:49 | 369cd37 | mutation run - every mutant of the module | 173 mutants: 151 killed, 17 lint, 5 survived; score 97.1% |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (55)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | wrong_event | The cycle boundary is taken on the rising edge of the PWM instead of the falling edge, so the ceiling steps at the start of a pulse rather than after it. | killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +2 |
| 2 | 1 | missing_case | A max_on_limit lowered during S_RUN is clamped onto the held ceiling straight away, instead of being left until the next ramp. | killed | a_hold_in_run, a_ceiling_moves_by_known_path |
| 3 | 1 | wrong_event | The ceiling steps on the first switching cycle of each step window instead of its last. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| 4 | 1 | reset_init | SS_done is cleared on entry to S_RUN rather than held for all of S_RUN. | killed | a_done_falls_on_exit, a_hold_in_run |
| 5 | 1 | boundary | The look-ahead meant only for SS_done is also used in the target test, so the last step lands as soon as the ceiling is one below the limit, without waiting out its step window. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path, 2 testbench checks |
| 6 | 1 | sequencing | The edge detector's delayed PWM copy is only updated in S_SS, so it holds a stale value from the previous soft start. | survived |  |
| 7 | 2 | boundary | The target test checks for equality instead of at-or-past, so a ceiling already above a lowered max_on_limit is never clamped back down (the bug the header says >= was brought in to fix). | killed | a_ceiling_within_limit, a_done_follows_target +1, 1 testbench checks |
| 8 | 2 | priority | The ramp step is an independent if after the at-target clamp rather than its else branch, so on a step boundary the later step assignment wins over the clamp. | killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit |
| 9 | 2 | wrong_event | The at-target clamp and SS_done are only acted on at a PWM falling edge, as if they were a ceiling update that has to wait for the pulse to end, instead of on any clock. | withdrawn: AIM.51 and AIM.53 together: SS_done timing is the same as AIM.51 and the clamp timing the same as AIM.53, so any test that kills AIM.51 kills it |  |
| 10 | 2 | reset_init | The hold condition also keeps the ceiling while SS_done is set, so a completed ramp is not reset to the floor when the supervisor leaves S_RUN for hiccup or idle. | killed | a_floor_when_idle, a_window_steps_ceiling, 3 testbench checks |
| 11 | 2 | reset_init | Outside S_SS and S_RUN the ceiling is only reset to the floor if the ramp had finished, so a soft start aborted mid-ramp leaves its partial ceiling in place. | killed | a_floor_when_idle, 1 testbench checks |
| 12 | 3 | sequencing | The SS_done look-ahead is tested on every clock below the target instead of only on the clock the last step lands, so SS_done rises as soon as the ceiling is one count below max_on_limit. | killed | a_done_rises_at_target, 3 testbench checks |
| 13 | 3 | sequencing | On the at-target branch SS_done only counts as done when the ceiling already equals the limit, so a ceiling clamped down from above a lowered max_on_limit finishes one clock late. | killed | a_done_follows_target, 1 testbench checks |
| 14 | 3 | reset_init | Outside S_SS and S_RUN the ceiling is reset to the target max_on_limit (a copy of the clamp line) instead of to the MIN_ON_CNT floor. | killed | a_floor_when_idle, a_ceiling_moves_by_known_path, 3 testbench checks |
| 15 | 3 | wrong_event | The step-window counter advances on the PWM rising edge, while the ceiling step is still taken at the falling edge. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| 16 | 3 | boundary | The idle re-arm sets the ceiling one count above the MIN_ON_CNT floor, unlike the power-on reset, so a re-ramp starts at the first step instead of the floor. | killed | a_floor_when_idle, a_ceiling_moves_by_known_path, 3 testbench checks |
| 17 | 4 | wrong_event | The cycle-boundary detector is written as a generic any-edge detector, so both the rising and the falling edge of each PWM pulse count as a switching-cycle boundary. | killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +1, 3 testbench checks |
| 18 | 4 | wrong_event | The ceiling step is qualified by the PWM being low (the 'pulse is over' level) instead of by the one-clock falling-edge pulse. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path, 3 testbench checks |
| 19 | 4 | wrong_event | The return to the floor outside S_SS/S_RUN waits for a PWM falling edge, as if it were a ceiling update that must not land mid-pulse. | killed | a_floor_when_idle, a_window_steps_ceiling, 4 testbench checks |
| 20 | 4 | reset_init | The idle re-arm loads the step-window counter with its terminal count instead of zero, so each soft start begins at the end of a step window. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| 21 | 4 | missing_case | The ramp branch is entered in S_RUN as well as S_SS, so the ramp keeps running under the regulating loop instead of the ceiling being held. | killed | a_hold_in_run, a_ceiling_moves_by_known_path |
| 22 | 5 | wrong_event | The ramp branch is gated off once SS_done is set, so the last S_SS clock after the ramp finishes falls through to the idle reset branch. | killed | a_done_follows_target, a_done_falls_on_exit +1, 1 testbench checks |
| 23 | 5 | missing_case | The at-target clamp is applied only while SS_done is still low, as if finishing the ramp needed acting on only once, so on the last S_SS clock after done the step branch is reachable again. | killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit |
| 24 | 5 | other | In S_RUN the digital ceiling is opened to full scale, leaving only the analog duty clamp, instead of holding the ceiling the ramp reached as a backstop. | killed | a_hold_in_run, a_ceiling_moves_by_known_path |
| 25 | 5 | boundary | At the end of a step window the cycle counter wraps to 1 instead of 0, counting the wrapping cycle as the first of the next window, so every window after the first is one switching cycle short. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 4 testbench checks |
| 26 | 5 | sequencing | The SS_done look-ahead on a ramp step tests the current ceiling instead of the value about to land, so the last step does not raise SS_done itself. | killed | a_done_with_last_step, 3 testbench checks |
| 27 | 5 | other | In S_RUN SS_done is treated as a live 'ceiling at target' status and recomputed against max_on_limit, instead of being held as the latched end of the ramp. | killed | a_done_falls_on_exit, a_hold_in_run |
| 28 | 5 | wrong_event | The step-window counter only runs while a ramp step is still owed, not on every switching cycle of S_SS as the design says, so it freezes once the ceiling reaches the target. | withdrawn: differ only if the ramp resumes after SS_done is set while still in S_SS, which needs max_on_limit raised in the single S_SS clock before the supervisor leaves on SS_done; before done SS_done is 0 anyway |  |
| 29 | 5 | missing_case | The step-window counter wraps at the package default CYCLES_PER_STEP_DEFAULT instead of at the host-programmed cycles_per_step, so the register only reaches the step test and not the window length. | killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path, 4 testbench checks |
| 30 | 5 | wrong_event | The ceiling step is taken on the PWM rising edge of the window's last cycle, while the step-window counter still counts falling edges, so the ceiling widens at the start of a pulse instead of after it. | killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +2 |
| 31 | 5 | sequencing | The ceiling step tests the step-window counter's next value instead of its current value, so the step lands one switching cycle before the window ends. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 5 testbench checks |
| 32 | 6 | boundary | The SS_done look-ahead on a ramp step compares the landing ceiling with the package MAX_ON_COUNTS_DEFAULT (the 'MAX_ON_COUNTS' of the port comment) instead of the programmed max_on_limit. | killed | a_done_rises_at_target, 4 testbench checks |
| 33 | 6 | boundary | The at-target test compares the ceiling with the package default MAX_ON_COUNTS_DEFAULT instead of the programmed max_on_limit, while the clamp still loads max_on_limit. | killed | a_ceiling_moves_by_known_path, a_done_follows_target +1, 4 testbench checks |
| 34 | 6 | field | When the ramp reaches or passes its target, the ceiling is clamped to the package MAX_ON_COUNTS_DEFAULT instead of the programmed max_on_limit. | killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit +2 |
| 35 | 6 | missing_case | The ceiling-step test compares the step-window counter with the package CYCLES_PER_STEP_DEFAULT instead of the programmed cycles_per_step, while the counter still wraps at cycles_per_step. | killed | a_window_steps_ceiling, 6 testbench checks |
| 36 | 6 | other | When the ramp reaches or passes its target, the at-target branch loads the MIN_ON_CNT floor (a copy of the idle re-arm line) instead of clamping the ceiling to max_on_limit. | killed | a_ceiling_moves_by_known_path, a_done_rises_at_target, 1 testbench checks |
| 37 | 6 | boundary | The at-target clamp treats max_on_limit as an exclusive bound and loads one count below it, so a finished ramp settles one count short of its target. | killed | a_ceiling_moves_by_known_path, a_done_rises_at_target, 1 testbench checks |
| 38 | 6 | wrong_event | The step-window counter wraps on any clock that finds it at its terminal count, not only on a switching-cycle boundary, so it never waits at the terminal count for the PWM falling edge that should end the window. | killed | a_window_steps_ceiling, 2 testbench checks |
| 39 | 6 | sequencing | The ramp stops on the latched SS_done flag instead of on the live ceiling-vs-max_on_limit comparison, so the at-target clamp acts only after the look-ahead has already finished the ramp. | killed | a_done_follows_target, a_ceiling_within_limit +1, 2 testbench checks |
| 40 | 7 | missing_case | The at-target test is suppressed while the ceiling is still at the MIN_ON_CNT floor, as if to stop the ramp finishing on S_SS entry. Because of that, a max_on_limit equal to the floor is not finished on the first clock, which the header requires. | killed | a_done_follows_target, 1 testbench checks |
| 41 | 7 | reset_init | The idle re-arm loads the step-window counter with 1, counting cycles from one, instead of 0. The first step window of every soft start is therefore one switching cycle short. | killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 5 testbench checks |
| 42 | 7 | other | A ceiling found above a lowered max_on_limit is walked down one count per clock, as a gentle ramp-down, instead of being clamped to the limit at once. SS_done is still raised at once. | killed | a_ceiling_within_limit, a_done_rises_at_target +1, 1 testbench checks |
| 43 | 8 | boundary | The ceiling-step test copies the at-or-past (>=) form of the target test, while the step-window counter still wraps only on equality. A cycles_per_step lowered below the running count therefore steps the ceiling on every switching cycle until the counter wraps. | survived |  |
| 44 | 8 | reset_init | Reaching the target also clears the step-window counter, as if a finished ramp should re-arm its window. The window then restarts on every at-target clock instead of running on every switching cycle of S_SS. | withdrawn: differ only if the ramp resumes after SS_done is set while still in S_SS, which needs max_on_limit raised in the single S_SS clock before the supervisor leaves on SS_done; before done SS_done is 0 anyway |  |
| 45 | 8 | sequencing | On a ramp step SS_done is assigned from the look-ahead comparison instead of only being set by it. Each step that does not land on the target therefore clears a SS_done that was already latched in S_SS. | withdrawn: differ only if the ramp resumes after SS_done is set while still in S_SS, which needs max_on_limit raised in the single S_SS clock before the supervisor leaves on SS_done; before done SS_done is 0 anyway |  |
| 46 | 9 | wrong_event | The step-window counter is cleared when the ramp hands over to S_RUN instead of in the idle/hiccup branch, so it is only re-armed after a ramp that finished. | killed | a_window_steps_ceiling, 2 testbench checks |
| 47 | 9 | reset_init | The edge detector's delayed PWM copy is re-armed low outside S_SS, like the rest of the ramp state, instead of always tracking pwm_sync. | survived |  |
| 48 | 9 | other | Each ramp step widens the ceiling by cycles_per_step counts instead of one count, mixing up the step period with the step size. | lint | Verilator: WIDTHTRUNC |
| 49 | 9 | sequencing | On the step that would land on max_on_limit, only SS_done is raised and the ceiling step itself is skipped, as if signalling done replaced the last step. | killed | a_done_rises_at_target, a_window_steps_ceiling, 2 testbench checks |
| 50 | 10 | wrong_event | A max_on_limit raised during S_RUN widens the held ceiling at once, as if only a lowered limit had to wait for the next ramp, instead of every change being deferred to the next soft start. | killed | a_hold_in_run, a_ceiling_moves_by_known_path +1 |
| 51 | 10 | sequencing | On the at-target branch SS_done waits for a PWM falling edge, as if it were a ceiling update that must land between pulses, while the clamp itself still acts on the clock it is found. | killed | a_done_follows_target, 2 testbench checks |
| 52 | 10 | boundary | The step-window counter wraps at or past its terminal count (the at-or-past form of the target test), while the ceiling-step test still requires the count to equal it. | survived |  |
| 53 | 11 | sequencing | The clamp of a ceiling at or past max_on_limit waits for a PWM falling edge, treated like a ceiling update that must not land mid-pulse, but SS_done is still raised on the clock the target is found. | killed | a_ceiling_within_limit, a_done_rises_at_target, 1 testbench checks |
| 54 | 11 | other | A ceiling found above a lowered max_on_limit is handled like an aborted ramp and sent back to the MIN_ON_CNT floor to re-ramp, instead of being clamped to the limit and finishing. | killed | a_done_follows_target, a_ceiling_moves_by_known_path, 1 testbench checks |
| 55 | 12 | reset_init | In S_SS, SS_done is treated as a live 'ceiling at target' flag and cleared on any clock that finds the ceiling below max_on_limit with no step landing, instead of staying latched once the ramp has finished. | withdrawn: differ only if the ramp resumes after SS_done is set while still in S_SS, which needs max_on_limit raised in the single S_SS clock before the supervisor leaves on SS_done; before done SS_done is 0 anyway |  |

Rejected by the gate in step 2 (1):

- The step-window counter advances on every clock while the PWM is high, not once per switching cycle at the falling edge. - **the same edit as soft_start.126.SIB.1**

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `soft_start.54.CST.1` | localparam MIN_ON_CNT: 1 -> 0 | 15:lint 35:lint | make lint: WIDTHTRUNC |
| `soft_start.54.CST.2` | localparam MIN_ON_CNT: 1 -> 2 | 15:survived 35:survived |  |
| `soft_start.54.CST.3` | localparam MIN_ON_CNT: 0 -> 1 | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse +2, 4 testbench checks |
| `soft_start.63.EDG.1` | posedge clk -> negedge clk | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.72.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 15:survived 25:survived 34:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path |
| `soft_start.72.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.72.UOD.1` | drop the '!' before rst_n | 15:killed 35:killed | a_window_steps_ceiling, a_step_waits_whole_window +1, 6 testbench checks |
| `soft_start.74.CST.1` | 1'b0 -> 1'b1 | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path |
| `soft_start.74.SDL.1` | delete 'pwm_sync_d <= 1'b0;' | 15:survived 25:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path |
| `soft_start.78.AIM.47` | The edge detector's delayed PWM copy is re-armed low outside S_SS, like the rest of the ramp state, instead of always tracking pwm_sync. | 15:survived 35:survived |  |
| `soft_start.78.AIM.6` | The edge detector's delayed PWM copy is only updated in S_SS, so it holds a stale value from the previous soft start. | 15:survived 35:survived |  |
| `soft_start.80.SDL.1` | delete 'pwm_sync_d <= pwm_sync;' | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.80.SIB.1` | pwm_sync -> pwm_fall | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.80.STK.1` | pwm_sync_d stuck at all-zeros (was 'pwm_sync') | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.80.STK.2` | pwm_sync_d stuck at all-ones (was 'pwm_sync') | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.80.VNG.1` | pwm_sync_d inverted (was 'pwm_sync') | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| `soft_start.98.AIM.1` | The cycle boundary is taken on the rising edge of the PWM instead of the falling edge, so the ceiling steps at the start of a pulse rather than after it. | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +2 |
| `soft_start.98.AIM.17` | The cycle-boundary detector is written as a generic any-edge detector, so both the rising and the falling edge of each PWM pulse count as a switching-cycle boundary. | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +1, 3 testbench checks |
| `soft_start.98.CTD.1` | drop the term 'pwm_sync_d' | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.98.CTD.2` | drop the term '~pwm_sync' | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +1, 3 testbench checks |
| `soft_start.98.CTN.1` | negate the term 'pwm_sync_d' | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| `soft_start.98.DLY.1` | pwm_sync_d -> pwm_sync | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.98.DLY.2` | pwm_sync -> pwm_sync_d | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.98.LCR.1` | & -> \| | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 3 testbench checks |
| `soft_start.98.SDL.1` | delete 'pwm_fall = pwm_sync_d & ~pwm_sync;' | 15:lint 35:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `soft_start.98.SIB.1` | pwm_sync -> pwm_fall | 15:lint 35:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `soft_start.98.STK.1` | pwm_fall stuck at all-zeros (was 'pwm_sync_d & ~pwm_sync') | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.98.STK.2` | pwm_fall stuck at all-ones (was 'pwm_sync_d & ~pwm_sync') | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.98.UOD.1` | drop the '~' before pwm_sync | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +2 |
| `soft_start.98.VNG.1` | pwm_fall inverted (was 'pwm_sync_d & ~pwm_sync') | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +2, 3 testbench checks |
| `soft_start.103.EDG.1` | posedge clk -> negedge clk | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +6 |
| `soft_start.123.BDL.1` | empty the 3-statement body of the if at line 123 | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse +2 |
| `soft_start.123.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse +2 |
| `soft_start.123.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 15:killed 35:killed | a_window_steps_ceiling, a_done_follows_target, 7 testbench checks |
| `soft_start.123.UOD.1` | drop the '!' before rst_n | 15:killed 35:killed | a_window_steps_ceiling, a_done_follows_target, 7 testbench checks |
| `soft_start.125.CST.1` | '0 -> '1 | 15:killed 35:killed | a_window_steps_ceiling |
| `soft_start.125.SDL.1` | delete 'cycle_counter <= '0;' | 15:survived 25:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path |
| `soft_start.126.SDL.1` | delete 'max_on_counts <= MIN_ON_CNT;' | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse |
| `soft_start.126.STK.1` | max_on_counts stuck at all-zeros (was 'MIN_ON_CNT') | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse |
| `soft_start.126.STK.2` | max_on_counts stuck at all-ones (was 'MIN_ON_CNT') | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse |
| `soft_start.126.VNG.1` | max_on_counts inverted (was 'MIN_ON_CNT') | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse |
| `soft_start.127.CST.1` | 1'b0 -> 1'b1 | 15:killed 35:killed | a_reset_floor, a_reset_values_after_pulse |
| `soft_start.127.SDL.1` | delete 'SS_done <= 1'b0;' | 15:survived 25:killed 35:killed | a_reset_floor, a_reset_values_after_pulse |
| `soft_start.131.AIM.21` | The ramp branch is entered in S_RUN as well as S_SS, so the ramp keeps running under the regulating loop instead of the ceiling being held. | 15:killed 35:killed | a_hold_in_run, a_ceiling_moves_by_known_path |
| `soft_start.131.AIM.22` | The ramp branch is gated off once SS_done is set, so the last S_SS clock after the ramp finishes falls through to the idle reset branch. | 15:killed 35:killed | a_done_follows_target, a_done_falls_on_exit +1, 1 testbench checks |
| `soft_start.131.BDL.1` | empty the 2-statement body of the if at line 131 | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.131.CND.1` | if (ss_active) -> if (!(...)) | 15:killed 35:killed | a_done_rises_at_target, a_floor_when_idle +5, 7 testbench checks |
| `soft_start.131.CSK.1` | if (ss_active) -> if (1'b0): never taken | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.131.CSK.2` | if (ss_active) -> if (1'b1): always taken | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.131.EDL.1` | delete the else branch at line 131 | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.131.SIB.1` | ss_active -> run_active | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.136.AIM.15` | The step-window counter advances on the PWM rising edge, while the ceiling step is still taken at the falling edge. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| `soft_start.136.AIM.38` | The step-window counter wraps on any clock that finds it at its terminal count, not only on a switching-cycle boundary, so it never waits at the terminal count for the PWM falling edge that should end the window. | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.136.CND.1` | if (pwm_fall) -> if (!(...)) | 15:killed 35:killed | a_window_steps_ceiling, a_step_waits_whole_window +1, 2 testbench checks |
| `soft_start.136.CSK.1` | if (pwm_fall) -> if (1'b0): never taken | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.136.CSK.2` | if (pwm_fall) -> if (1'b1): always taken | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path |
| `soft_start.136.SIB.1` | pwm_fall -> pwm_sync | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| `soft_start.138.AIM.29` | The step-window counter wraps at the package default CYCLES_PER_STEP_DEFAULT instead of at the host-programmed cycles_per_step, so the register only reaches the step test and not the window length. | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path, 4 testbench checks |
| `soft_start.138.AIM.52` | The step-window counter wraps at or past its terminal count (the at-or-past form of the target test), while the ceiling-step test still requires the count to equal it. | 15:survived 35:survived |  |
| `soft_start.138.AOR.1` | - -> + | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.138.CND.1` | if (cycle_counter == cycles_per_step - 1'b1) -> if (!(...)) | 15:killed 35:killed | a_window_steps_ceiling, 4 testbench checks |
| `soft_start.138.CSK.1` | if (cycle_counter == cycles_per_step - 1'b1) -> if (1'b0): never taken | 15:killed 35:killed | a_window_steps_ceiling, 5 testbench checks |
| `soft_start.138.CSK.2` | if (cycle_counter == cycles_per_step - 1'b1) -> if (1'b1): always taken | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.138.CST.1` | 1'b1 -> 1'b0 | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.138.ROR.1` | == -> != | 15:killed 35:killed | a_window_steps_ceiling, 4 testbench checks |
| `soft_start.140.AIM.25` | At the end of a step window the cycle counter wraps to 1 instead of 0, counting the wrapping cycle as the first of the next window, so every window after the first is one switching cycle short. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 4 testbench checks |
| `soft_start.140.CST.1` | '0 -> '1 | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.140.SDL.1` | delete 'cycle_counter <= '0;' | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path, 1 testbench checks |
| `soft_start.146.AOR.1` | + -> - | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.146.CST.1` | 1 -> 0 | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.146.CST.2` | 1 -> 2 | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| `soft_start.146.SDL.1` | delete 'cycle_counter <= cycle_counter + 1;' | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.146.STK.1` | cycle_counter stuck at all-zeros (was 'cycle_counter + 1') | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.146.STK.2` | cycle_counter stuck at all-ones (was 'cycle_counter + 1') | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.146.VNG.1` | cycle_counter inverted (was 'cycle_counter + 1') | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.155.AIM.23` | The at-target clamp is applied only while SS_done is still low, as if finishing the ramp needed acting on only once, so on the last S_SS clock after done the step branch is reachable again. | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit |
| `soft_start.155.AIM.33` | The at-target test compares the ceiling with the package default MAX_ON_COUNTS_DEFAULT instead of the programmed max_on_limit, while the clamp still loads max_on_limit. | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_done_follows_target +1, 4 testbench checks |
| `soft_start.155.AIM.39` | The ramp stops on the latched SS_done flag instead of on the live ceiling-vs-max_on_limit comparison, so the at-target clamp acts only after the look-ahead has already finished the ramp. | 15:killed 35:killed | a_done_follows_target, a_ceiling_within_limit +1, 2 testbench checks |
| `soft_start.155.AIM.40` | The at-target test is suppressed while the ceiling is still at the MIN_ON_CNT floor, as if to stop the ramp finishing on S_SS entry. Because of that, a max_on_limit equal to the floor is not finished on the first clock, which the header requires. | 15:killed 35:killed | a_done_follows_target, 1 testbench checks |
| `soft_start.155.AIM.5` | The look-ahead meant only for SS_done is also used in the target test, so the last step lands as soon as the ceiling is one below the limit, without waiting out its step window. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path, 2 testbench checks |
| `soft_start.155.AIM.54` | A ceiling found above a lowered max_on_limit is handled like an aborted ramp and sent back to the MIN_ON_CNT floor to re-ramp, instead of being clamped to the limit and finishing. | 15:killed 35:killed | a_done_follows_target, a_ceiling_moves_by_known_path, 1 testbench checks |
| `soft_start.155.AIM.7` | The target test checks for equality instead of at-or-past, so a ceiling already above a lowered max_on_limit is never clamped back down (the bug the header says >= was brought in to fix). | 15:killed 35:killed | a_ceiling_within_limit, a_done_follows_target +1, 1 testbench checks |
| `soft_start.155.BDL.1` | empty the 2-statement body of the if at line 155 | 15:killed 35:killed | a_done_follows_target, a_ceiling_within_limit, 2 testbench checks |
| `soft_start.155.CND.1` | if (max_on_counts >= max_on_limit) -> if (!(...)) | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit +2, 5 testbench checks |
| `soft_start.155.CSK.1` | if (max_on_counts >= max_on_limit) -> if (1'b0): never taken | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_done_follows_target +1, 2 testbench checks |
| `soft_start.155.CSK.2` | if (max_on_counts >= max_on_limit) -> if (1'b1): always taken | 15:killed 35:killed | a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.155.ROR.1` | >= -> <= | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit, 4 testbench checks |
| `soft_start.155.ROR.2` | >= -> > | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_done_follows_target +1, 1 testbench checks |
| `soft_start.155.SIB.1` | max_on_counts -> max_on_limit | 15:killed 35:killed | a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.155.SIB.2` | max_on_limit -> max_on_counts | 15:killed 35:killed | a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.157.AIM.34` | When the ramp reaches or passes its target, the ceiling is clamped to the package MAX_ON_COUNTS_DEFAULT instead of the programmed max_on_limit. | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit +2 |
| `soft_start.157.AIM.36` | When the ramp reaches or passes its target, the at-target branch loads the MIN_ON_CNT floor (a copy of the idle re-arm line) instead of clamping the ceiling to max_on_limit. | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_done_rises_at_target, 1 testbench checks |
| `soft_start.157.AIM.37` | The at-target clamp treats max_on_limit as an exclusive bound and loads one count below it, so a finished ramp settles one count short of its target. | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_done_rises_at_target, 1 testbench checks |
| `soft_start.157.AIM.42` | A ceiling found above a lowered max_on_limit is walked down one count per clock, as a gentle ramp-down, instead of being clamped to the limit at once. SS_done is still raised at once. | 15:killed 35:killed | a_ceiling_within_limit, a_done_rises_at_target +1, 1 testbench checks |
| `soft_start.157.AIM.53` | The clamp of a ceiling at or past max_on_limit waits for a PWM falling edge, treated like a ceiling update that must not land mid-pulse, but SS_done is still raised on the clock the target is found. | 15:killed 35:killed | a_ceiling_within_limit, a_done_rises_at_target, 1 testbench checks |
| `soft_start.157.SDL.1` | delete 'max_on_counts <= max_on_limit;' | 15:killed 35:killed | a_ceiling_within_limit, a_done_rises_at_target, 1 testbench checks |
| `soft_start.157.STK.1` | max_on_counts stuck at all-zeros (was 'max_on_limit') | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_step_waits_whole_window +1, 1 testbench checks |
| `soft_start.157.STK.2` | max_on_counts stuck at all-ones (was 'max_on_limit') | 15:killed 35:killed | a_ceiling_within_limit, a_ceiling_moves_by_known_path +2, 1 testbench checks |
| `soft_start.157.VNG.1` | max_on_counts inverted (was 'max_on_limit') | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_step_waits_whole_window +2, 1 testbench checks |
| `soft_start.158.AIM.13` | On the at-target branch SS_done only counts as done when the ceiling already equals the limit, so a ceiling clamped down from above a lowered max_on_limit finishes one clock late. | 15:killed 35:killed | a_done_follows_target, 1 testbench checks |
| `soft_start.158.AIM.51` | On the at-target branch SS_done waits for a PWM falling edge, as if it were a ceiling update that must land between pulses, while the clamp itself still acts on the clock it is found. | 15:killed 35:killed | a_done_follows_target, 2 testbench checks |
| `soft_start.158.CST.1` | 1'b1 -> 1'b0 | 15:killed 35:killed | a_done_follows_target, a_done_falls_on_exit, 2 testbench checks |
| `soft_start.158.SDL.1` | delete 'SS_done <= 1'b1;' | 15:killed 35:killed | a_done_follows_target, 2 testbench checks |
| `soft_start.162.AIM.12` | The SS_done look-ahead is tested on every clock below the target instead of only on the clock the last step lands, so SS_done rises as soon as the ceiling is one count below max_on_limit. | 15:killed 35:killed | a_done_rises_at_target, 3 testbench checks |
| `soft_start.162.AIM.18` | The ceiling step is qualified by the PWM being low (the 'pulse is over' level) instead of by the one-clock falling-edge pulse. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.162.AIM.3` | The ceiling steps on the first switching cycle of each step window instead of its last. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| `soft_start.162.AIM.30` | The ceiling step is taken on the PWM rising edge of the window's last cycle, while the step-window counter still counts falling edges, so the ceiling widens at the start of a pulse instead of after it. | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +2 |
| `soft_start.162.AIM.31` | The ceiling step tests the step-window counter's next value instead of its current value, so the step lands one switching cycle before the window ends. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 5 testbench checks |
| `soft_start.162.AIM.35` | The ceiling-step test compares the step-window counter with the package CYCLES_PER_STEP_DEFAULT instead of the programmed cycles_per_step, while the counter still wraps at cycles_per_step. | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.162.AIM.43` | The ceiling-step test copies the at-or-past (>=) form of the target test, while the step-window counter still wraps only on equality. A cycles_per_step lowered below the running count therefore steps the ceiling on every switching cycle until the counter wraps. | 15:survived 25:survived 35:survived |  |
| `soft_start.162.AIM.8` | The ramp step is an independent if after the at-target clamp rather than its else branch, so on a step boundary the later step assignment wins over the clamp. | 15:killed 35:killed | a_ceiling_moves_by_known_path, a_ceiling_within_limit |
| `soft_start.162.AOR.1` | - -> + | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.162.BDL.1` | empty the 2-statement body of the if at line 162 | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.162.CND.1` | if (pwm_fall && (cycle_counter == cycles_per_step - 1') -> if (!(...)) | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +2, 3 testbench checks |
| `soft_start.162.CSK.1` | if (pwm_fall && (cycle_counter == cycles_per_step - 1') -> if (1'b1): always taken | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 3 testbench checks |
| `soft_start.162.CST.1` | 1'b1 -> 1'b0 | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.162.CTD.1` | drop the term 'pwm_fall' | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 3 testbench checks |
| `soft_start.162.CTD.2` | drop the term '(cycle_counter == cycles_per_step - 1'b1' | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path, 1 testbench checks |
| `soft_start.162.CTN.1` | negate the term 'pwm_fall' | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +2, 3 testbench checks |
| `soft_start.162.CTN.2` | negate the term '(cycle_counter == cycles_per_step - 1'b1' | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 5 testbench checks |
| `soft_start.162.EDL.1` | delete the else branch at line 162 | 15:killed 35:killed | a_window_steps_ceiling, 6 testbench checks |
| `soft_start.162.LCR.1` | && -> \|\| | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 3 testbench checks |
| `soft_start.162.ROR.1` | == -> != | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 5 testbench checks |
| `soft_start.162.SIB.1` | pwm_fall -> pwm_sync | 15:killed 35:killed | a_ceiling_widens_only_after_low, a_step_waits_whole_window +2, 3 testbench checks |
| `soft_start.164.AIM.48` | Each ramp step widens the ceiling by cycles_per_step counts instead of one count, mixing up the step period with the step size. | 15:lint 35:lint | Verilator: WIDTHTRUNC |
| `soft_start.164.AIM.49` | On the step that would land on max_on_limit, only SS_done is raised and the ceiling step itself is skipped, as if signalling done replaced the last step. | 15:killed 35:killed | a_done_rises_at_target, a_window_steps_ceiling, 2 testbench checks |
| `soft_start.164.AOR.1` | + -> - | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path +1, 2 testbench checks |
| `soft_start.164.CST.1` | 1 -> 0 | 15:killed 35:killed | a_window_steps_ceiling, a_done_rises_at_target, 6 testbench checks |
| `soft_start.164.CST.2` | 1 -> 2 | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path +2, 5 testbench checks |
| `soft_start.164.SDL.1` | delete 'max_on_counts <= max_on_counts + 1;' | 15:killed 35:killed | a_window_steps_ceiling, a_done_rises_at_target, 6 testbench checks |
| `soft_start.164.SIB.1` | max_on_counts -> max_on_limit | 15:killed 35:killed | a_ceiling_within_limit, a_window_steps_ceiling +1, 4 testbench checks |
| `soft_start.164.STK.1` | max_on_counts stuck at all-zeros (was 'max_on_counts + 1') | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path, 6 testbench checks |
| `soft_start.164.STK.2` | max_on_counts stuck at all-ones (was 'max_on_counts + 1') | 15:killed 35:killed | a_ceiling_within_limit, a_window_steps_ceiling +1, 3 testbench checks |
| `soft_start.164.VNG.1` | max_on_counts inverted (was 'max_on_counts + 1') | 15:killed 35:killed | a_ceiling_within_limit, a_window_steps_ceiling +2, 5 testbench checks |
| `soft_start.168.AIM.26` | The SS_done look-ahead on a ramp step tests the current ceiling instead of the value about to land, so the last step does not raise SS_done itself. | 15:killed 35:killed | a_done_with_last_step, 3 testbench checks |
| `soft_start.168.AIM.32` | The SS_done look-ahead on a ramp step compares the landing ceiling with the package MAX_ON_COUNTS_DEFAULT (the 'MAX_ON_COUNTS' of the port comment) instead of the programmed max_on_limit. | 15:killed 35:killed | a_done_rises_at_target, 4 testbench checks |
| `soft_start.168.AOR.1` | + -> - | 15:killed 35:killed | a_done_with_last_step, 3 testbench checks |
| `soft_start.168.CND.1` | if (max_on_counts + 1 == max_on_limit) -> if (!(...)) | 15:killed 35:killed | a_done_rises_at_target, 4 testbench checks |
| `soft_start.168.CSK.1` | if (max_on_counts + 1 == max_on_limit) -> if (1'b1): always taken | 15:killed 35:killed | a_done_rises_at_target, 4 testbench checks |
| `soft_start.168.CST.1` | 1 -> 0 | 15:killed 35:killed | a_done_with_last_step, 3 testbench checks |
| `soft_start.168.CST.2` | 1 -> 2 | 15:killed 35:killed | a_done_rises_at_target, 4 testbench checks |
| `soft_start.168.ROR.1` | == -> != | 15:killed 35:killed | a_done_rises_at_target, 4 testbench checks |
| `soft_start.168.SIB.1` | max_on_counts -> max_on_limit | 15:killed 35:killed | a_done_with_last_step, 3 testbench checks |
| `soft_start.168.SIB.2` | max_on_limit -> max_on_counts | 15:killed 35:killed | a_done_with_last_step, 3 testbench checks |
| `soft_start.170.CST.1` | 1'b1 -> 1'b0 | 15:killed 35:killed | a_done_with_last_step, 3 testbench checks |
| `soft_start.170.SDL.1` | delete 'SS_done <= 1'b1;' | 15:killed 35:killed | a_done_with_last_step, 3 testbench checks |
| `soft_start.178.AIM.10` | The hold condition also keeps the ceiling while SS_done is set, so a completed ramp is not reset to the floor when the supervisor leaves S_RUN for hiccup or idle. | 15:killed 35:killed | a_floor_when_idle, a_window_steps_ceiling, 3 testbench checks |
| `soft_start.178.CND.1` | if (run_active) -> if (!(...)) | 15:killed 35:killed | a_floor_when_idle, a_done_falls_on_exit +3, 3 testbench checks |
| `soft_start.178.CSK.1` | if (run_active) -> if (1'b0): never taken | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.178.CSK.2` | if (run_active) -> if (1'b1): always taken | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.178.EDL.1` | delete the else branch at line 178 | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.178.SIB.1` | run_active -> ss_active | 15:lint 35:lint | make lint: UNUSEDSIGNAL |
| `soft_start.180.AIM.2` | A max_on_limit lowered during S_RUN is clamped onto the held ceiling straight away, instead of being left until the next ramp. | 15:killed 35:killed | a_hold_in_run, a_ceiling_moves_by_known_path |
| `soft_start.180.AIM.4` | SS_done is cleared on entry to S_RUN rather than held for all of S_RUN. | 15:killed 35:killed | a_done_falls_on_exit, a_hold_in_run |
| `soft_start.181.AIM.24` | In S_RUN the digital ceiling is opened to full scale, leaving only the analog duty clamp, instead of holding the ceiling the ramp reached as a backstop. | 15:killed 35:killed | a_hold_in_run, a_ceiling_moves_by_known_path |
| `soft_start.181.AIM.27` | In S_RUN SS_done is treated as a live 'ceiling at target' status and recomputed against max_on_limit, instead of being held as the latched end of the ramp. | 15:killed 35:killed | a_done_falls_on_exit, a_hold_in_run |
| `soft_start.181.AIM.50` | A max_on_limit raised during S_RUN widens the held ceiling at once, as if only a lowered limit had to wait for the next ramp, instead of every change being deferred to the next soft start. | 15:killed 35:killed | a_hold_in_run, a_ceiling_moves_by_known_path +1 |
| `soft_start.182.AIM.46` | The step-window counter is cleared when the ramp hands over to S_RUN instead of in the idle/hiccup branch, so it is only re-armed after a ramp that finished. | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.184.AIM.19` | The return to the floor outside S_SS/S_RUN waits for a PWM falling edge, as if it were a ceiling update that must not land mid-pulse. | 15:killed 35:killed | a_floor_when_idle, a_window_steps_ceiling, 4 testbench checks |
| `soft_start.184.EDL.1` | delete the else branch at line 184 | 15:killed 35:killed | a_floor_when_idle, a_window_steps_ceiling, 4 testbench checks |
| `soft_start.186.AIM.20` | The idle re-arm loads the step-window counter with its terminal count instead of zero, so each soft start begins at the end of a step window. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 1 testbench checks |
| `soft_start.186.AIM.41` | The idle re-arm loads the step-window counter with 1, counting cycles from one, instead of 0. The first step window of every soft start is therefore one switching cycle short. | 15:killed 35:killed | a_step_waits_whole_window, a_ceiling_moves_by_known_path +1, 5 testbench checks |
| `soft_start.186.CST.1` | '0 -> '1 | 15:killed 35:killed | a_window_steps_ceiling, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.186.SDL.1` | delete 'cycle_counter <= '0;' | 15:killed 35:killed | a_window_steps_ceiling, 2 testbench checks |
| `soft_start.187.AIM.11` | Outside S_SS and S_RUN the ceiling is only reset to the floor if the ramp had finished, so a soft start aborted mid-ramp leaves its partial ceiling in place. | 15:killed 35:killed | a_floor_when_idle, 1 testbench checks |
| `soft_start.187.AIM.14` | Outside S_SS and S_RUN the ceiling is reset to the target max_on_limit (a copy of the clamp line) instead of to the MIN_ON_CNT floor. | 15:killed 35:killed | a_floor_when_idle, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.187.AIM.16` | The idle re-arm sets the ceiling one count above the MIN_ON_CNT floor, unlike the power-on reset, so a re-ramp starts at the first step instead of the floor. | 15:killed 35:killed | a_floor_when_idle, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.187.SDL.1` | delete 'max_on_counts <= MIN_ON_CNT;' | 15:killed 35:killed | a_floor_when_idle, 3 testbench checks |
| `soft_start.187.STK.1` | max_on_counts stuck at all-zeros (was 'MIN_ON_CNT') | 15:killed 35:killed | a_floor_when_idle, a_ceiling_moves_by_known_path, 4 testbench checks |
| `soft_start.187.STK.2` | max_on_counts stuck at all-ones (was 'MIN_ON_CNT') | 15:killed 35:killed | a_floor_when_idle, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.187.VNG.1` | max_on_counts inverted (was 'MIN_ON_CNT') | 15:killed 35:killed | a_floor_when_idle, a_ceiling_moves_by_known_path, 3 testbench checks |
| `soft_start.188.CST.1` | 1'b0 -> 1'b1 | 15:killed 35:killed | a_done_rises_at_target, a_floor_when_idle, 4 testbench checks |
| `soft_start.188.SDL.1` | delete 'SS_done <= 1'b0;' | 15:killed 35:killed | a_floor_when_idle, 2 testbench checks |
| `soft_start.126.AIM.28` | The step-window counter only runs while a ramp step is still owed, not on every switching cycle of S_SS as the design says, so it freezes once the ceiling reaches the target. | not run (withdrawn at step 14) |  |
| `soft_start.145.AIM.9` | The at-target clamp and SS_done are only acted on at a PWM falling edge, as if they were a ceiling update that has to wait for the pulse to end, instead of on any clock. | not run (withdrawn at step 13) |  |
| `soft_start.148.AIM.44` | Reaching the target also clears the step-window counter, as if a finished ramp should re-arm its window. The window then restarts on every at-target clock instead of running on every switching cycle of S_SS. | not run (withdrawn at step 14) |  |
| `soft_start.158.AIM.45` | On a ramp step SS_done is assigned from the look-ahead comparison instead of only being set by it. Each step that does not land on the target therefore clears a SS_done that was already latched in S_SS. | not run (withdrawn at step 14) |  |
| `soft_start.166.AIM.55` | In S_SS, SS_done is treated as a live 'ceiling at target' flag and cleared on any clock that finds the ceiling below max_on_limit with no step landing, instead of staying latched once the ramp has finished. | not run (withdrawn at step 14) |  |
