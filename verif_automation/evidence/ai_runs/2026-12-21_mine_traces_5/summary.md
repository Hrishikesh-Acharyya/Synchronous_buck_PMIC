# Trace-mined candidates judged for `pgood_gen` - 2026-12-21 - commit 04fc5d0

Scratch run: `2026-12-21_153734_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `qualify_counter <= PGOOD_DELAY_CYCLES` | 630862 | already_checked | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_saturates | - |
| M2 | past | `pwm_sync_d == $past(pwm_sync)` | 630231 | already_checked | a_pwm_fall_is_pwm_sync_falling_edge, a_qualify_counter_matches_pwm_sync_falls | - |
| M3 | implies_and | `(pwm_sync && (qualify_counter == 3'd5)) -> PGOOD` | 15 | coincidence | - | - |
| M4 | next_and | `(pwm_sync && (qualify_counter == 3'd5)) |=> PGOOD` | 15 | coincidence | - | - |

Verdicts: intended 0, already_checked 2, coincidence 2, looks_wrong 0

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M3 `(pwm_sync && (qualify_counter == 3'd5)) -> PGOOD` (support 15): PGOOD is (qualify_counter == TARGET) && pgood_comp && run_active; pwm_sync plays no part. A comparator dip or a departure from S_RUN on a clock where the counter is saturated and pwm_sync is high makes PGOOD low there (group 2) and breaks the rule - the shadow stimulus does exactly that with its own TARGET of 4 (E2 of N1: counter 4, pwm_sync high, pgood_comp low, PGOOD low). The rule held only on the testbench build's 15 clocks with the counter at 5 (its PGOOD_DELAY_CYCLES; the shadow build never reaches 5) because the testbench never dipped the rail or left S_RUN on a saturated clock with pwm_sync high.
- M4 `(pwm_sync && (qualify_counter == 3'd5)) |=> PGOOD` (support 15): As M3 one clock later: PGOOD on the next clock also needs pgood_comp and run_active still high there, and a dip on that clock would break it (group 2 then holds PGOOD low). It held only on the testbench build's 15 saturated clocks with pwm_sync high, none of which was followed by a dip; the constant 5 is that build's PGOOD_DELAY_CYCLES, which the shadow build (4) never reaches.

## Already checked

- M1 `qualify_counter <= PGOOD_DELAY_CYCLES` (support 630862): Group 7 holds the DUT's counter equal to the checker's model_qual_count on every edge out of reset, and the model, by its own definition, never advances past QUAL_CYCLES (it advances only while model_qual_count != QUAL_CYCLES and otherwise holds or clears). So a counter above QUAL_CYCLES differs from the model and fails group 7; group 6 also holds a saturated counter stable while the rail is good. The proof engine leaves the always_ff model's value free at the checked edge, which is likely why this was not listed as implied.
- M2 `pwm_sync_d == $past(pwm_sync)` (support 630231): pwm_sync_d is the internal delayed copy behind pwm_fall = pwm_sync_d & ~pwm_sync, and pwm_fall is the only thing it drives. The trace-mined group 11 already holds pwm_fall == $fell(pwm_sync) on every edge after the first out of reset, so a pwm_sync_d that was not $past(pwm_sync) fails group 11 on every clock where pwm_sync is low; where pwm_sync is high, pwm_fall is low whatever pwm_sync_d holds, and no output can tell. Group 7's model also times the count from pwm_sync seen from outside. No dut_ port is needed.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | implies_and | `(!pgood_comp && !run_active) -> (qualify_counter == 3'd0)` | 155394 | E1, E2, E3 | legal_corner_case | a_qualify_counter_resets, a_pgood_drops_immediately | - |

Anomaly verdicts: legal_corner_case 1, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `(!pgood_comp && !run_active) -> (qualify_counter == 3'd0)` (support 155394, broken 3 times): E1 (shadow_r3 clock 8269) and E2 (shadow_r5 clock 56600): pgood_comp and run_active fell together at *0 with the counter saturated at 4 (the shadow build's PGOOD_DELAY_CYCLES); PGOOD dropped on that same edge and the counter cleared on the next (+1). E3 (shadow_r5 clock 106735): the counter had just stepped to 1 on a pwm_sync fall at -1, and both conditions fell at *0; it cleared at +1. The clear is synchronous, by the RTL's own comment ('Synchronous clear, kept separate from the asynchronous rst_n branch'), so on the edge where the conditions fall the counter still holds its old value; the rule held elsewhere only because the two conditions were usually already low. What the module promises - the counter is zero on the edge after either condition is low, and PGOOD low on the same edge - is groups 4 and 2.

Agent's note: No property is added: groups 1 to 11 pin PGOOD, the counter against an outside model of pwm_sync falling edges, and pwm_fall (group 11, the earlier trace-mined property). M2's pwm_sync_d no longer needs a dut_ port: group 11 makes it observable where it matters. Test weaknesses: the testbench build (PGOOD_DELAY_CYCLES 5) is the only one where the counter reaches 5, and it reached it on only 61 clocks - it never dips the rail or leaves S_RUN on a saturated clock with pwm_sync high (M3, M4); the shadow build (4) does, but only at its own TARGET. The shadow stimulus never cleared the counter from 5 and the testbench never cleared it from 1, 3 or 4 (quality.md's only-in-one-kind steps). run_active never rose again while the counter was 2, 3 or 5: since the clear is synchronous, that is a departure from S_RUN of one clock taken while the counter held one of those values, and only the counts of 1 and 4 saw one - a gap for groups 2 and 4, not a rule. The differential's testbench-only rules (PGOOD and the counter change only after pwm_sync low) are the testbench's slow PWM pace; the shadow stimulus breaks them, as it should.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
