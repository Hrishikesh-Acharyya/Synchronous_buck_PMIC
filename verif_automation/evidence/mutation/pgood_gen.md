# Mutation record: pgood_gen

`rtl-systemverilog/status/pgood_gen.sv`. Written by `tools/mutation/record.py` from `pgood_gen.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 72 | 59 | 12 | 0 | 0 | 1 | 0 | 0 | 98.6% |
| AI-written | 18 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 100.0% |
| all | 90 | 77 | 12 | 0 | 0 | 1 | 0 | 0 | 98.9% |

Survivors: 1 - 1 decided equivalent, 0 accepted, 0 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 100.0%.
2 earlier mutants are not in these numbers: 2 AI-written ones the designer withdrew, 0 the generator no longer makes because the RTL changed. Their history is kept below.

## Survivors (1)

### `pgood_gen.138.SDL.1` - delete 'qualify_counter <= TARGET;'

- before: `qualify_counter <= TARGET;`
- after: `;`
- AI judgement (step 12): **equivalent**, high confidence - This branch runs only when qualify_counter == TARGET (line 132), so the deleted line wrote TARGET into a register that already holds TARGET. Without it, the register keeps the same value, and nothing else in the module depends on the assignment.
- designer's decision (step 17): **equivalent** - the branch runs only when qualify_counter == TARGET, so the deleted line rewrote the value already held

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-11-17 00:00 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 8, proposed 7, accepted 6, rejected 1; `ai_runs/2026-11-16_write_mutants` |
| 2 | 2026-11-17 00:02 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 8, proposed 4, accepted 4, rejected 0; `ai_runs/2026-11-17_write_mutants` |
| 3 | 2026-11-17 00:06 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 2, rejected 1; `ai_runs/2026-11-17_write_mutants_2` |
| 4 | 2026-11-17 00:11 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 3, accepted 3, rejected 0; `ai_runs/2026-11-17_write_mutants_3` |
| 5 | 2026-11-17 00:12 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 1, accepted 1, rejected 0; `ai_runs/2026-11-17_write_mutants_4` |
| 6 | 2026-11-17 00:15 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 1, accepted 1, rejected 0; `ai_runs/2026-11-17_write_mutants_5` |
| 7 | 2026-11-17 00:16 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 2, accepted 2, rejected 0; `ai_runs/2026-11-17_write_mutants_6` |
| 8 | 2026-11-17 00:19 | 230d2e1 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 1, accepted 1, rejected 0; `ai_runs/2026-11-17_write_mutants_7` |
| 9 | 2026-11-17 00:23 | 230d2e1 | designer withdrew AI-written mutants | pgood_gen.124.AIM.3 - the union of AIM.11 and AIM.12: both conditions cleared only at a cycle boundary; killed whenever those two are |
| 10 | 2026-11-17 00:23 | 230d2e1 | designer withdrew AI-written mutants | pgood_gen.134.AIM.4 - same fault as AIM.9 at the output: the counter runs past TARGET and PGOOD drops one cycle after asserting; they differ only after 2**PGOOD_DELAY_W cycles |
| 11 | 2026-11-17 00:26 | 230d2e1 | mutation run - every mutant of the module | 90 mutants: 36 killed, 12 lint, 21 covers, 21 survived; score 76.7% |
| 12 | 2026-11-17 00:27 | 230d2e1 | AI judged survivors (claude-opus-5-5) | 21 judged, 1 called equivalent with high confidence; `ai_runs/2026-11-17_judge_survivors` |
| 13 | 2026-11-17 00:30 | 230d2e1 | designer's decision: gap | pgood_gen.72.STK.2, pgood_gen.72.VNG.1, pgood_gen.89.AIM.1, pgood_gen.89.CTD.2, pgood_gen.89.CTN.1, pgood_gen.89.LCR.1, pgood_gen.89.UOD.1, pgood_gen.89.VNG.1, pgood_gen.132.CSK.2, pgood_gen.140.AOR.1 - qualification time never measured from outside: the checker takes the cycle boundary and count from the module itself; needs PGOOD's rise timed in pwm_sync falling edges from the start of a good run (some of these qualify after one cycle) |
| 14 | 2026-11-17 00:30 | 230d2e1 | designer's decision: gap | pgood_gen.124.AIM.7 - a comparator dip or S_RUN exit on the same clock as pwm_fall is never tested; the count must restart, not advance |
| 15 | 2026-11-17 00:30 | 230d2e1 | designer's decision: gap | pgood_gen.64.CSK.1, pgood_gen.66.CST.1, pgood_gen.66.SDL.1, pgood_gen.114.CSK.1, pgood_gen.116.CST.1, pgood_gen.116.SDL.1 - reset values untested: reset only at time zero, where a two-state simulator holds 0; needs a reset applied mid-qualification and with pwm_sync high |
| 16 | 2026-11-17 00:30 | 230d2e1 | designer's decision: accepted | pgood_gen.79.AIM.16, pgood_gen.89.AIM.2, pgood_gen.70.AIM.13 - PGOOD qualification moves by at most one switching cycle (under 2.2 us) on a 9 ms delay; no consumer depends on that resolution |
| 17 | 2026-11-17 00:30 | 230d2e1 | designer's decision: equivalent | pgood_gen.134.SDL.1 - the branch runs only when qualify_counter == TARGET, so the deleted line rewrote the value already held |
| 18 | 2026-12-03 17:23 | 22aeefb | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_172018_close_gaps: 3 gap groups, 3 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_8` |
| 19 | 2026-12-03 17:25 | 22aeefb | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_172018_close_gaps: killed pgood_gen.72.STK.2, pgood_gen.72.VNG.1, pgood_gen.89.AIM.1, pgood_gen.89.CTD.2, pgood_gen.89.CTN.1, pgood_gen.89.LCR.1, pgood_gen.89.UOD.1, pgood_gen.89.VNG.1, pgood_gen.132.CSK.2, pgood_gen.140.AOR.1, pgood_gen.124.AIM.7, pgood_gen.64.CSK.1, pgood_gen.66.CST.1, pgood_gen.66.SDL.1, pgood_gen.114.CSK.1, pgood_gen.116.CST.1, pgood_gen.116.SDL.1; still alive none |
| 20 | 2026-12-03 17:26 | 22aeefb + | designer promoted the new checkers | scratch run 2026-12-03_172018_close_gaps: sva/status/pgood_gen_sva.sv, tb/status/pgood_gen_tb.sv |
| 21 | 2026-12-03 17:27 | 22aeefb + | mutation run - ids pgood_gen.114.CSK.1,pgood_gen.116.CST.1,pgood_gen.116.SDL.1,pgood_gen.124.AIM.7,pgood_gen.132.CSK.2,pgood_gen.140.AOR.1,pgood_gen.64.CSK.1,pgood_gen.66.CST.1,pgood_gen.66.SDL.1,pgood_gen.72.STK.2,pgood_gen.72.VNG.1,pgood_gen.89.AIM.1,pgood_gen.89.CTD.2,pgood_gen.89.CTN.1,pgood_gen.89.LCR.1,pgood_gen.89.UOD.1,pgood_gen.89.VNG.1 | 17 mutants: 17 killed; score 100.0% |
| 22 | 2026-12-21 22:39 | bb2ceb7 | mutation run - every mutant of the module | 90 mutants: 77 killed, 12 lint, 1 survived; score 98.9% |
| 23 | 2026-12-28 19:34 | 26b109f | mutation run - every mutant of the module | 90 mutants: 77 killed, 12 lint, 1 survived; score 98.9% |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (20)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | wrong_event | The cycle-boundary pulse fires on both PWM edges, so the qualifying counter advances twice per switching cycle | killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| 2 | 1 | wrong_event | The cycle boundary is taken on the rising edge of the PWM, not the falling edge that ends the cycle | killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| 3 | 1 | wrong_event | The qualifying counter is cleared only at a switching-cycle boundary, not on every clock where the rail is bad or the supervisor is not in S_RUN | withdrawn: the union of AIM.11 and AIM.12: both conditions cleared only at a cycle boundary; killed whenever those two are |  |
| 4 | 1 | boundary | The qualifying counter keeps incrementing past TARGET (wraps) instead of saturating there | withdrawn: same fault as AIM.9 at the output: the counter runs past TARGET and PGOOD drops one cycle after asserting; they differ only after 2**PGOOD_DELAY_W cycles |  |
| 5 | 1 | boundary | The qualifying target is one cycle short of PGOOD_DELAY_CYCLES (off-by-one in the counter's terminal value) | killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| 6 | 1 | sequencing | PGOOD is taken from the saturated counter alone, relying on the counter's synchronous clear for deassertion instead of gating it with the live conditions | killed | a_pgood_drops_immediately |
| 7 | 2 | priority | The cycle-boundary increment takes priority over the synchronous clear, so a bad rail or a departure from S_RUN on the clock that pwm_fall fires advances the qualifying counter instead of restarting it | killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| 8 | 2 | reset_init | The qualifying counter is restarted only while it is still qualifying; once at TARGET, a comparator dip or exit from S_RUN leaves it saturated, as though the live gating on PGOOD were enough | killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| 9 | 2 | boundary | The qualifying counter saturates at its all-ones value (as the package comment describes) instead of at TARGET, so it runs past the count PGOOD compares against | killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| 10 | 2 | boundary | PGOOD treats the counter's top bit as the 'qualified' flag instead of comparing it with TARGET | killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +1 |
| 11 | 3 | wrong_event | The comparator is sampled only at the switching-cycle boundary for the restart, so a comparator dip that recovers before the next PWM falling edge does not restart the qualifying count | killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| 12 | 3 | wrong_event | A departure from S_RUN restarts the qualifying count only if it is seen on a switching-cycle boundary, so leaving S_RUN between PWM falling edges (or while PWM is stopped) leaves the count intact | killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| 13 | 4 | wrong_event | The delayed PWM copy is only tracked while the supervisor is in S_RUN, so on entry to S_RUN the cycle-boundary detector compares the live PWM with a stale sample | killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset |
| 14 | 4 | reset_init | Leaving S_RUN pauses the qualifying count instead of restarting it; only a comparator dip clears it | killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| 15 | 4 | boundary | PGOOD compares the counter with one less than the terminal value the counter saturates at, an off-by-one meant to make up for the counter's register delay | killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| 16 | 5 | sequencing | The cycle-boundary pulse is registered instead of combinational, so the qualifying counter advances one clock after the PWM falling edge is seen rather than on it | killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| 17 | 6 | sequencing | PGOOD looks ahead to the counter's next value: it asserts on the PWM falling edge that will take the counter to TARGET, instead of once the counter has reached it | killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +1 |
| 18 | 7 | field | TARGET is taken from the package's PGOOD_DELAY_CYCLES instead of the module parameter, so a call-site override of the qualifying delay does not reach the saturation value or the PGOOD comparison | killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| 19 | 7 | boundary | The qualifying counter saturates one count short of TARGET, while PGOOD still compares against TARGET itself | killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| 20 | 8 | boundary | PGOOD treats a qualifying count that has started (counter non-zero) as qualified, instead of one that has reached TARGET, which confuses 'qualifying' with 'qualified' | killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +1 |

Rejected by the gate in step 1 (1):

- A comparator dip in S_RUN pauses the qualifying count instead of restarting it, so the good period is cumulative rather than consecutive - **changes 7 lines; at most 6**

Rejected by the gate in step 3 (1):

- The qualifying counter advances on every clock while the PWM is high, not once per switching cycle at the PWM falling edge - **the same edit as pgood_gen.130.SIB.1**

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `pgood_gen.55.AIM.18` | TARGET is taken from the package's PGOOD_DELAY_CYCLES instead of the module parameter, so a call-site override of the qualifying delay does not reach the saturation value or the PGOOD comparison | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| `pgood_gen.55.AIM.5` | The qualifying target is one cycle short of PGOOD_DELAY_CYCLES (off-by-one in the counter's terminal value) | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| `pgood_gen.58.EDG.1` | posedge clk -> negedge clk | 11:covers 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.68.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 11:survived 21:killed 22:killed 23:killed | a_reset_values_after_any_reset, a_qualify_counter_matches_pwm_sync_falls +3 |
| `pgood_gen.68.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 11:covers 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.68.UOD.1` | drop the '!' before rst_n | 11:covers 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +5 |
| `pgood_gen.70.CST.1` | 0 -> 1 | 11:survived 21:killed 22:killed 23:killed | a_reset_values_after_any_reset, a_qualify_counter_matches_pwm_sync_falls +3 |
| `pgood_gen.70.SDL.1` | delete 'pwm_sync_d<=0;' | 11:survived 21:killed 22:killed 23:killed | a_reset_values_after_any_reset, a_qualify_counter_matches_pwm_sync_falls +3 |
| `pgood_gen.74.AIM.13` | The delayed PWM copy is only tracked while the supervisor is in S_RUN, so on entry to S_RUN the cycle-boundary detector compares the live PWM with a stale sample | 11:survived 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset |
| `pgood_gen.76.SDL.1` | delete 'pwm_sync_d <= pwm_sync;' | 11:covers 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.76.SIB.1` | pwm_sync -> pwm_fall | 11:covers 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.76.STK.1` | pwm_sync_d stuck at all-zeros (was 'pwm_sync') | 11:covers 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.76.STK.2` | pwm_sync_d stuck at all-ones (was 'pwm_sync') | 11:survived 21:killed 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.76.VNG.1` | pwm_sync_d inverted (was 'pwm_sync') | 11:survived 21:killed 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.83.AIM.16` | The cycle-boundary pulse is registered instead of combinational, so the qualifying counter advances one clock after the PWM falling edge is seen rather than on it | 11:survived 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.93.AIM.1` | The cycle-boundary pulse fires on both PWM edges, so the qualifying counter advances twice per switching cycle | 11:survived 21:killed 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.93.AIM.2` | The cycle boundary is taken on the rising edge of the PWM, not the falling edge that ends the cycle | 11:survived 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.93.CTD.1` | drop the term 'pwm_sync_d' | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.93.CTD.2` | drop the term '~pwm_sync' | 11:survived 21:killed 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.93.CTN.1` | negate the term 'pwm_sync_d' | 11:survived 21:killed 22:killed 23:killed | a_reset_values_after_any_reset, a_pwm_fall_is_pwm_sync_falling_edge +5 |
| `pgood_gen.93.DLY.1` | pwm_sync_d -> pwm_sync | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.93.DLY.2` | pwm_sync -> pwm_sync_d | 11:covers 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.93.LCR.1` | & -> \| | 11:survived 21:killed 22:killed 23:killed | a_reset_values_after_any_reset, a_pwm_fall_is_pwm_sync_falling_edge +5 |
| `pgood_gen.93.SDL.1` | delete 'pwm_fall = pwm_sync_d & ~pwm_sync;' | 11:lint 22:lint 23:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `pgood_gen.93.SIB.1` | pwm_sync -> pwm_fall | 11:lint 22:lint 23:lint | make lint: ALWCOMBORDER, UNOPTFLAT |
| `pgood_gen.93.STK.1` | pwm_fall stuck at all-zeros (was 'pwm_sync_d & ~pwm_sync') | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.93.STK.2` | pwm_fall stuck at all-ones (was 'pwm_sync_d & ~pwm_sync') | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.93.UOD.1` | drop the '~' before pwm_sync | 11:survived 21:killed 22:killed 23:killed | a_pwm_fall_is_pwm_sync_falling_edge, a_pwm_fall_is_pwm_sync_falling_edge_across_reset +4 |
| `pgood_gen.93.VNG.1` | pwm_fall inverted (was 'pwm_sync_d & ~pwm_sync') | 11:survived 21:killed 22:killed 23:killed | a_reset_values_after_any_reset, a_pwm_fall_is_pwm_sync_falling_edge +5 |
| `pgood_gen.98.EDG.1` | posedge clk -> negedge clk | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +5 |
| `pgood_gen.118.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 11:survived 21:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| `pgood_gen.118.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.118.UOD.1` | drop the '!' before rst_n | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.120.CST.1` | 0 -> 1 | 11:survived 21:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| `pgood_gen.120.SDL.1` | delete 'qualify_counter <= 0;' | 11:survived 21:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| `pgood_gen.128.AIM.11` | The comparator is sampled only at the switching-cycle boundary for the restart, so a comparator dip that recovers before the next PWM falling edge does not restart the qualifying count | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| `pgood_gen.128.AIM.12` | A departure from S_RUN restarts the qualifying count only if it is seen on a switching-cycle boundary, so leaving S_RUN between PWM falling edges (or while PWM is stopped) leaves the count intact | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| `pgood_gen.128.AIM.14` | Leaving S_RUN pauses the qualifying count instead of restarting it; only a comparator dip clears it | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.AIM.7` | The cycle-boundary increment takes priority over the synchronous clear, so a bad rail or a departure from S_RUN on the clock that pwm_fall fires advances the qualifying counter instead of restarting it | 11:survived 21:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.128.AIM.8` | The qualifying counter is restarted only while it is still qualifying; once at TARGET, a comparator dip or exit from S_RUN leaves it saturated, as though the live gating on PGOOD were enough | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.CND.1` | if (!run_active \|\| !pgood_comp) -> if (!(...)) | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.CSK.1` | if (!run_active \|\| !pgood_comp) -> if (1'b0): never taken | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.CSK.2` | if (!run_active \|\| !pgood_comp) -> if (1'b1): always taken | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.128.CTD.1` | drop the term '!run_active' | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.CTD.2` | drop the term '!pgood_comp' | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.EDL.1` | delete the else branch at line 128 | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.128.LCR.1` | \|\| -> && | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.UOD.1` | drop the '!' before run_active | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.128.UOD.2` | drop the '!' before pgood_comp | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.130.CST.1` | 0 -> 1 | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +5 |
| `pgood_gen.130.SDL.1` | delete 'qualify_counter <= 0;' | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.134.CND.1` | if (pwm_fall) -> if (!(...)) | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +3 |
| `pgood_gen.134.CSK.1` | if (pwm_fall) -> if (1'b0): never taken | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.134.CSK.2` | if (pwm_fall) -> if (1'b1): always taken | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.134.EDL.1` | delete the else branch at line 134 | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.134.SIB.1` | pwm_fall -> pwm_sync | 11:lint 22:lint 23:lint | make lint: UNUSEDSIGNAL |
| `pgood_gen.136.AIM.19` | The qualifying counter saturates one count short of TARGET, while PGOOD still compares against TARGET itself | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.136.AIM.9` | The qualifying counter saturates at its all-ones value (as the package comment describes) instead of at TARGET, so it runs past the count PGOOD compares against | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.136.CSK.1` | if (qualify_counter == TARGET) -> if (1'b0): never taken | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.136.CSK.2` | if (qualify_counter == TARGET) -> if (1'b1): always taken | 11:survived 21:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +2 |
| `pgood_gen.136.ROR.1` | == -> != | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +6 |
| `pgood_gen.138.SDL.1` | delete 'qualify_counter <= TARGET;' | 11:survived 22:survived 23:survived |  |
| `pgood_gen.138.STK.1` | qualify_counter stuck at all-zeros (was 'TARGET') | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.138.STK.2` | qualify_counter stuck at all-ones (was 'TARGET') | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.138.VNG.1` | qualify_counter inverted (was 'TARGET') | 11:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +4 |
| `pgood_gen.144.AOR.1` | + -> - | 11:survived 21:killed 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.144.CST.1` | 1 -> 0 | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.144.CST.2` | 1 -> 2 | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.144.SDL.1` | delete 'qualify_counter <= qualify_counter + 1;' | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.144.STK.1` | qualify_counter stuck at all-zeros (was 'qualify_counter + 1') | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.144.STK.2` | qualify_counter stuck at all-ones (was 'qualify_counter + 1') | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.144.VNG.1` | qualify_counter inverted (was 'qualify_counter + 1') | 11:covers 22:killed 23:killed | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_matches_pwm_sync_falls_across_reset +2 |
| `pgood_gen.173.AIM.10` | PGOOD treats the counter's top bit as the 'qualified' flag instead of comparing it with TARGET | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +1 |
| `pgood_gen.173.AIM.15` | PGOOD compares the counter with one less than the terminal value the counter saturates at, an off-by-one meant to make up for the counter's register delay | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| `pgood_gen.173.AIM.17` | PGOOD looks ahead to the counter's next value: it asserts on the PWM falling edge that will take the counter to TARGET, instead of once the counter has reached it | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +1 |
| `pgood_gen.173.AIM.20` | PGOOD treats a qualifying count that has started (counter non-zero) as qualified, instead of one that has reached TARGET, which confuses 'qualifying' with 'qualified' | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +1 |
| `pgood_gen.173.AIM.6` | PGOOD is taken from the saturated counter alone, relying on the counter's synchronous clear for deassertion instead of gating it with the live conditions | 11:killed 22:killed 23:killed | a_pgood_drops_immediately |
| `pgood_gen.173.CTD.1` | drop the term '(qualify_counter == TARGET)' | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +2 |
| `pgood_gen.173.CTD.2` | drop the term 'pgood_comp' | 11:killed 22:killed 23:killed | a_pgood_drops_immediately |
| `pgood_gen.173.CTD.3` | drop the term 'run_active' | 11:killed 22:killed 23:killed | a_pgood_drops_immediately |
| `pgood_gen.173.CTN.1` | negate the term '(qualify_counter == TARGET)' | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +4 |
| `pgood_gen.173.CTN.2` | negate the term 'pgood_comp' | 11:killed 22:killed 23:killed | a_pgood_asserts_when_qualified, a_pgood_asserts_when_qualified_across_reset +1 |
| `pgood_gen.173.CTN.3` | negate the term 'run_active' | 11:killed 22:killed 23:killed | a_pgood_asserts_when_qualified, a_pgood_asserts_when_qualified_across_reset +1 |
| `pgood_gen.173.LCR.1` | & -> \| | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| `pgood_gen.173.LCR.2` | & -> \| | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +3 |
| `pgood_gen.173.ROR.1` | == -> != | 11:killed 22:killed 23:killed | a_pgood_low_until_timed_qualified, a_pgood_low_until_timed_qualified_across_reset +4 |
| `pgood_gen.173.SDL.1` | delete 'PGOOD = ((qualify_counter == TARGET) & pgood_comp & run_acti' | 11:lint 22:lint 23:lint | make lint: UNDRIVEN |
| `pgood_gen.173.STK.1` | PGOOD stuck at all-zeros (was '((qualify_counter == TARGET) & pgood_com') | 11:covers 22:killed 23:killed | a_pgood_asserts_when_qualified, a_pgood_asserts_when_qualified_across_reset |
| `pgood_gen.173.STK.2` | PGOOD stuck at all-ones (was '((qualify_counter == TARGET) & pgood_com') | 11:killed 22:killed 23:killed | a_rst_n_mean_pgood_low, a_pgood_low_until_timed_qualified +3 |
| `pgood_gen.173.VNG.1` | PGOOD inverted (was '((qualify_counter == TARGET) & pgood_com') | 11:killed 22:killed 23:killed | a_rst_n_mean_pgood_low, a_pgood_low_until_timed_qualified +5 |
| `pgood_gen.124.AIM.3` | The qualifying counter is cleared only at a switching-cycle boundary, not on every clock where the rail is bad or the supervisor is not in S_RUN | not run (withdrawn at step 9) |  |
| `pgood_gen.134.AIM.4` | The qualifying counter keeps incrementing past TARGET (wraps) instead of saturating there | not run (withdrawn at step 10) |  |
