# Trace-mined candidates judged for `supervisor` - 2026-12-21 - commit d71f5e4

Scratch run: `2026-12-21_152916_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 1.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | implies | `OTP -> (next_state == 2'd0)` | 23471 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault | - |
| M2 | implies | `UVLO -> (next_state == 2'd0)` | 17650 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault | - |
| M3 | implies | `latch_state -> (next_state == 2'd0)` | 22324 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault | - |
| M4 | implies | `latch_assert -> (next_state == 2'd0)` | 21542 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault | - |
| M5 | implies | `(state_out == 2'd0) -> !en_from_state` | 182034 | already_checked | a_en_only_in_ss_or_run | - |
| M6 | implies | `(state_out == 2'd1) -> en_from_state` | 63083 | already_checked | a_en_high_when_allowed | - |
| M7 | implies | `(state_out == 2'd2) -> en_from_state` | 69738 | already_checked | a_en_high_when_allowed | - |
| M8 | implies | `(state_out == 2'd3) -> !en_from_state` | 65713 | already_checked | a_en_only_in_ss_or_run | - |
| M9 | implies | `g_en -> en_SW` | 244246 | already_checked | a_hard_fault_holds_en_low, a_hard_fault_to_off, a_off_holds_on_fault | - |
| M10 | implies | `g_en -> spi_enable` | 244246 | already_checked | a_hard_fault_holds_en_low, a_hard_fault_to_off, a_off_holds_on_fault | - |
| M11 | implies | `(next_state == 2'd0) -> !en` | 181830 | already_checked | a_en_only_in_ss_or_run, a_hard_fault_holds_en_low, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds | - |
| M12 | implies | `(next_state == 2'd1) -> !run_active` | 63144 | already_checked | a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_run_active_decode | - |
| M13 | implies | `(next_state == 2'd2) -> en` | 69803 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_ss_to_hiccup, a_ss_to_run, a_ss_holds | - |
| M14 | implies | `!g_en -> (next_state == 2'd0)` | 136322 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault | - |
| M15 | next | `!en |=> !run_active` | 250182 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M16 | next | `run_active |=> !ss_active` | 69673 | already_checked | a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_run_active_decode, a_ss_active_decode | - |
| M17 | next | `(state_out == 2'd0) |=> !hiccup_active` | 181851 | already_checked | a_off_holds_on_fault, a_off_to_ss, a_hiccup_active_decode | - |
| M18 | next | `(state_out == 2'd2) |=> !ss_active` | 69673 | already_checked | a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_ss_active_decode | - |
| M19 | next | `(next_state == 2'd0) |=> (state_out == 2'd0)` | 181644 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds, a_hiccup_to_ss, a_hiccup_holds | - |
| M20 | next | `(next_state == 2'd1) |=> (state_out == 2'd1)` | 63083 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds, a_hiccup_to_ss, a_hiccup_holds | - |
| M21 | next | `(next_state == 2'd3) |=> (state_out == 2'd3)` | 65713 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds, a_hiccup_to_ss, a_hiccup_holds | - |
| M22 | holds_until | `!en, once true, ends only on the clock after (next_state == 2'd1)` | 250448 | already_checked | a_en_high_when_allowed, a_en_only_in_ss_or_run, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds | - |
| M23 | holds_until | `!en, once true, ends only on the clock after !en_from_state` | 250448 | already_checked | a_en_high_when_allowed, a_en_only_in_ss_or_run, a_hard_fault_to_off | - |
| M24 | holds_until | `!ss_active, once true, ends only on the clock after !en_from_state` | 317485 | already_checked | a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_ss_active_decode | - |
| M25 | holds_until | `!run_active, once true, ends only on the clock after ss_active` | 310830 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode, a_ss_active_decode | - |
| M26 | holds_until | `!hiccup_active, once true, ends only on the clock after en` | 314855 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_en_high_when_allowed, a_ss_to_hiccup, a_run_to_hiccup, a_hiccup_active_decode | - |
| M27 | holds_until | `!en_from_state, once true, ends only on the clock after (next_state == 2'd1)` | 247747 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds | - |
| M28 | changes_only_when | `en changes only on the clock after g_en` | 22777 | already_checked | a_hard_fault_holds_en_low, a_hard_fault_to_off, a_off_holds_on_fault, a_en_only_in_ss_or_run | - |
| M29 | changes_only_when | `ss_active changes only on the clock after !run_active` | 25017 | already_checked | a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_ss_active_decode, a_run_active_decode | - |
| M30 | changes_only_when | `run_active changes only on the clock after en_from_state` | 6523 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M31 | changes_with | `run_active changes only on a clock where !ss_active` | 6523 | already_checked | a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_run_active_decode, a_ss_active_decode | - |
| M32 | changes_with | `hiccup_active changes only on a clock where !run_active` | 19344 | already_checked | a_hard_fault_to_off, a_hiccup_to_ss, a_hiccup_holds, a_hiccup_active_decode, a_run_active_decode | - |
| M33 | changes_with | `g_en changes only on a clock where !en` | 8661 | already_checked | a_hard_fault_holds_en_low, a_hard_fault_to_off, a_off_holds_on_fault, a_en_only_in_ss_or_run | - |
| M34 | changes_with | `en_from_state changes only on a clock where !run_active` | 24952 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M35 | changes_need_input | `g_en changes only within 0 clocks of a change of an input` | 8661 | already_checked | a_hard_fault_holds_en_low, a_en_high_when_allowed, a_off_to_ss | - |
| M36 | min_gap | `run_active stays low at least 2 clocks between pulses` | 2982 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M37 | transitions | `state_out steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->3, 3->0, 3->1` | 29629 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds, a_hiccup_to_ss, a_hiccup_holds | - |
| M38 | transitions | `next_state steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->1, 2->3, 3->0, 3->1` | 29447 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds, a_hiccup_to_ss, a_hiccup_holds | - |
| M39 | implies_and | `(window_trip_SS && (next_state == 2'd1)) -> !en` | 6696 | already_checked | a_ss_to_hiccup, a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_en_only_in_ss_or_run | - |
| M40 | implies_and | `(!hiccup_done && (next_state == 2'd1)) -> !hiccup_active` | 31822 | already_checked | a_hiccup_holds, a_hard_fault_to_off, a_hiccup_active_decode | - |
| M41 | implies_and | `(!en && (next_state == 2'd3)) -> !run_active` | 56070 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off, a_run_active_decode | - |
| M42 | implies_and | `(!en && (next_state inside {2'd1, 2'd3})) -> !ss_active` | 68618 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off, a_ss_active_decode | - |
| M43 | implies_and | `(hiccup_done && (next_state == 2'd3)) -> en` | 7866 | already_checked | a_hiccup_to_ss, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_en_high_when_allowed | - |
| M44 | implies_and | `(!en && (next_state == 2'd3)) -> hiccup_active` | 56070 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_active_decode | - |
| M45 | implies_and | `(!ss_active && (next_state == 2'd2)) -> run_active` | 66507 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M46 | implies_and | `(en && (next_state == 2'd1)) -> ss_active` | 50596 | already_checked | a_en_only_in_ss_or_run, a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_ss_active_decode | - |
| M47 | implies_and | `(!en && run_active) -> (next_state == 2'd0)` | 1351 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off | - |
| M48 | implies_and | `(SS_done && (next_state == 2'd1)) -> !en` | 3867 | already_checked | a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_hard_fault_to_off, a_run_to_hiccup, a_run_holds, a_en_only_in_ss_or_run | - |
| M49 | implies_and | `(hiccup_done && (next_state == 2'd3)) -> !hiccup_active` | 7866 | already_checked | a_hiccup_to_ss, a_hard_fault_to_off, a_hiccup_active_decode | - |
| M50 | implies_and | `(!window_trip && (next_state == 2'd3)) -> !run_active` | 39372 | already_checked | a_run_holds, a_hard_fault_to_off, a_run_active_decode | - |
| M51 | implies_and | `(!window_trip_SS && (next_state == 2'd3)) -> !ss_active` | 35313 | already_checked | a_ss_to_run, a_ss_holds, a_hard_fault_to_off, a_ss_active_decode | - |
| M52 | implies_and | `(!SS_done && (next_state == 2'd2)) -> run_active` | 34019 | already_checked | a_ss_holds, a_ss_to_hiccup, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M53 | implies_and | `(window_trip && (next_state == 2'd2)) -> ss_active` | 1577 | already_checked | a_run_to_hiccup, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_ss_active_decode | - |
| M54 | implies_and | `(!en && ss_active) -> (next_state == 2'd0)` | 1350 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off | - |
| M55 | implies_and | `(window_trip && (next_state == 2'd2)) -> !run_active` | 1577 | already_checked | a_run_to_hiccup, a_hard_fault_to_off, a_run_active_decode | - |
| M56 | implies_and | `(!SS_done && (next_state == 2'd2)) -> !ss_active` | 34019 | already_checked | a_ss_holds, a_ss_to_hiccup, a_hard_fault_to_off, a_ss_active_decode | - |
| M57 | implies_and | `(window_trip_SS && (next_state == 2'd2)) -> run_active` | 11457 | already_checked | a_ss_to_hiccup, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M58 | implies_and | `(window_trip_SS && (next_state inside {2'd1, 2'd2})) -> !ss_active` | 18153 | already_checked | a_ss_to_hiccup, a_hard_fault_to_off, a_ss_active_decode | - |
| M59 | implies_and | `(SS_done && (next_state == 2'd1)) -> !ss_active` | 3867 | already_checked | a_ss_to_run, a_ss_to_hiccup, a_hard_fault_to_off, a_ss_active_decode | - |
| M60 | next_and | `(window_trip_SS && ss_active) |=> !en` | 8374 | already_checked | a_ss_to_hiccup, a_hard_fault_to_off, a_en_only_in_ss_or_run | - |
| M61 | next_and | `(hiccup_done && !en) |=> !hiccup_active` | 69522 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_active_decode | - |
| M62 | next_and | `(window_trip && !ss_active) |=> !run_active` | 72637 | already_checked | a_run_to_hiccup, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode, a_ss_active_decode | - |
| M63 | next_and | `(SS_done && en) |=> !ss_active` | 39471 | already_checked | a_en_only_in_ss_or_run, a_hard_fault_holds_en_low, a_ss_to_run, a_ss_to_hiccup, a_run_to_hiccup, a_run_holds, a_ss_active_decode | - |
| M64 | next_and | `(!en && run_active) |=> (state_out == 2'd0)` | 1350 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off | - |
| M65 | next_and | `(window_trip && run_active) |=> !en` | 2388 | already_checked | a_run_to_hiccup, a_hard_fault_to_off, a_en_only_in_ss_or_run | - |
| M66 | next_and | `(hiccup_done && hiccup_active) |=> !hiccup_active` | 8793 | already_checked | a_hiccup_to_ss, a_hard_fault_to_off, a_hiccup_active_decode | - |
| M67 | next_and | `(!SS_done && window_trip) |=> !run_active` | 62439 | already_checked | a_run_to_hiccup, a_ss_holds, a_ss_to_hiccup, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M68 | next_and | `(window_trip_SS && en) |=> !ss_active` | 19352 | already_checked | a_en_only_in_ss_or_run, a_hard_fault_holds_en_low, a_ss_to_hiccup, a_run_to_hiccup, a_run_holds, a_ss_active_decode | - |
| M69 | next_and | `(!en && ss_active) |=> (state_out == 2'd0)` | 1350 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off | - |
| M70 | next_and | `(window_trip_SS && window_trip) |=> !run_active` | 23665 | already_checked | a_ss_to_hiccup, a_run_to_hiccup, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_run_active_decode | - |
| M71 | next_and | `(window_trip_SS && ss_active) |=> !ss_active` | 8374 | already_checked | a_ss_to_hiccup, a_hard_fault_to_off, a_ss_active_decode | - |
| M72 | next_and | `(window_trip && run_active) |=> !run_active` | 2388 | already_checked | a_run_to_hiccup, a_hard_fault_to_off, a_run_active_decode | - |
| M73 | next_and | `(SS_done && ss_active) |=> !ss_active` | 5868 | already_checked | a_ss_to_run, a_ss_to_hiccup, a_hard_fault_to_off, a_ss_active_decode | - |
| M74 | next_and | `(!en && ss_active) |=> !ss_active` | 1350 | already_checked | a_en_high_when_allowed, a_hard_fault_to_off, a_ss_active_decode | - |
| M75 | cond_load | `!run_active |=> state_out == $past(next_state)` | 310506 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds, a_hiccup_to_ss, a_hiccup_holds | - |
| M76 | cond_load | `!en |=> state_out == $past(next_state)` | 250182 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_ss_to_hiccup, a_ss_to_run, a_ss_holds, a_run_to_hiccup, a_run_holds, a_hiccup_to_ss, a_hiccup_holds | - |
| M77 | change_follows | `en_from_state changes only 0 clocks after a change of state_out` | 24952 | already_checked | a_en_only_in_ss_or_run, a_en_high_when_allowed | - |
| M78 | cond_step | `(!run_active && (next_state == 2'd2)) |=> state_out == $past(state_out) + 1` | 3294 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_to_ss, a_hiccup_holds, a_ss_to_run | - |
| M79 | cond_step | `!g_en |=> next_state == $past(next_state) + 1 or 0` | 136188 | already_checked | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss | - |

Verdicts: intended 0, already_checked 79, coincidence 0, looks_wrong 0

## Already checked

- M1 `OTP -> (next_state == 2'd0)` (support 23471): OTP is a hard-fault cause (fault_cause in the checker). A hard fault means S_OFF on the next edge: group 6 from S_SS, S_RUN and S_HICCUP, group 7's hold row from S_OFF. The drafted property is next_state restated as state_out one clock later; next_state's only observable effect is that next value of state_out, which groups 6 to 10 pin for every state and input combination. (A reset pulse between the two edges disarms those rows through out_of_reset, but it lands in S_OFF too; see the property proposed for N5.)
- M2 `UVLO -> (next_state == 2'd0)` (support 17650): UVLO is a hard-fault cause (fault_cause in the checker). A hard fault means S_OFF on the next edge: group 6 from S_SS, S_RUN and S_HICCUP, group 7's hold row from S_OFF. The drafted property is next_state restated as state_out one clock later; next_state's only observable effect is that next value of state_out, which groups 6 to 10 pin for every state and input combination. (A reset pulse between the two edges disarms those rows through out_of_reset, but it lands in S_OFF too; see the property proposed for N5.)
- M3 `latch_state -> (next_state == 2'd0)` (support 22324): latch_state is a hard-fault cause (fault_cause in the checker). A hard fault means S_OFF on the next edge: group 6 from S_SS, S_RUN and S_HICCUP, group 7's hold row from S_OFF. The drafted property is next_state restated as state_out one clock later; next_state's only observable effect is that next value of state_out, which groups 6 to 10 pin for every state and input combination. (A reset pulse between the two edges disarms those rows through out_of_reset, but it lands in S_OFF too; see the property proposed for N5.)
- M4 `latch_assert -> (next_state == 2'd0)` (support 21542): latch_assert is a hard-fault cause (fault_cause in the checker). A hard fault means S_OFF on the next edge: group 6 from S_SS, S_RUN and S_HICCUP, group 7's hold row from S_OFF. The drafted property is next_state restated as state_out one clock later; next_state's only observable effect is that next value of state_out, which groups 6 to 10 pin for every state and input combination. (A reset pulse between the two edges disarms those rows through out_of_reset, but it lands in S_OFF too; see the property proposed for N5.)
- M5 `(state_out == 2'd0) -> !en_from_state` (support 182034): en_from_state is the internal state decode behind en, and the drafted property with its definition substituted is true by itself. Over the original signal: en_from_state low in S_OFF is what groups 3 and 5 pin through en - en_from_state wrong there would drive en high in a state that holds the gate low.
- M6 `(state_out == 2'd1) -> en_from_state` (support 63083): en_from_state is the internal state decode behind en, and the drafted property with its definition substituted is true by itself. Over the original signal: en_from_state high in S_SS is what groups 3 and 5 pin through en - en_from_state wrong there would drive en low in an enabled state with no hard fault.
- M7 `(state_out == 2'd2) -> en_from_state` (support 69738): en_from_state is the internal state decode behind en, and the drafted property with its definition substituted is true by itself. Over the original signal: en_from_state high in S_RUN is what groups 3 and 5 pin through en - en_from_state wrong there would drive en low in an enabled state with no hard fault.
- M8 `(state_out == 2'd3) -> !en_from_state` (support 65713): en_from_state is the internal state decode behind en, and the drafted property with its definition substituted is true by itself. Over the original signal: en_from_state low in S_HICCUP is what groups 3 and 5 pin through en - en_from_state wrong there would drive en high in a state that holds the gate low.
- M9 `g_en -> en_SW` (support 244246): g_en is the internal AND of the two enables, and the drafted property with g_en's definition substituted is true by itself. Over the original signal: a g_en high with en_SW low would let en rise, or the FSM stay out of or leave S_OFF, with an enable lost, which the checker counts as a hard fault: group 4 (en low) and groups 6 and 7 (to or stay in S_OFF) fail.
- M10 `g_en -> spi_enable` (support 244246): g_en is the internal AND of the two enables, and the drafted property with g_en's definition substituted is true by itself. Over the original signal: a g_en high with spi_enable low would let en rise, or the FSM stay out of or leave S_OFF, with an enable lost, which the checker counts as a hard fault: group 4 (en low) and groups 6 and 7 (to or stay in S_OFF) fail.
- M11 `(next_state == 2'd0) -> !en` (support 181830): Restated: S_OFF on this edge means en was low on the edge before. en high means S_SS or S_RUN (group 3) with no hard fault (group 4), and the no-fault rows of groups 8 and 9 never lead to S_OFF. The drafted property is next_state restated as state_out one clock later; next_state's only observable effect is that next value of state_out, which groups 6 to 10 pin for every state and input combination. Note the restated draft is not the mined rule across an unsampled reset pulse: E1 (testbench clock 165) has en high at -1 and S_OFF at *0 by the asynchronous reset, so the draft as written would fail there.
- M12 `(next_state == 2'd1) -> !run_active` (support 63144): S_SS is never entered from S_RUN: S_RUN leads only to S_OFF (group 6), S_HICCUP or S_RUN (group 9).
- M13 `(next_state == 2'd2) -> en` (support 69803): S_RUN on this edge means en high on the edge before: S_RUN is entered only from S_SS with no hard fault, or kept from S_RUN with no hard fault, and group 5 makes en high in both; S_OFF and S_HICCUP never lead to S_RUN (groups 7 and 10), and a hard fault leads to S_OFF (group 6).
- M14 `!g_en -> (next_state == 2'd0)` (support 136322): g_en low (an enable lost, a hard-fault cause in the checker) means S_OFF on the next edge: groups 6 and 7.
- M15 `!en |=> !run_active` (support 250182): en low in S_SS or S_RUN means a hard fault (group 5), which sends the FSM to S_OFF (group 6); en low in S_OFF or S_HICCUP leaves the next state in S_OFF, S_SS or S_HICCUP (groups 7 and 10). S_RUN is never next.
- M16 `run_active |=> !ss_active` (support 69673): From S_RUN the next state is S_OFF (group 6), S_HICCUP or S_RUN (group 9), never S_SS; with the decodes this is the rule.
- M17 `(state_out == 2'd0) |=> !hiccup_active` (support 181851): Group 7's two rows take S_OFF only to S_OFF or S_SS, never S_HICCUP.
- M18 `(state_out == 2'd2) |=> !ss_active` (support 69673): M16 in state_out terms: S_RUN never steps to S_SS (groups 6 and 9).
- M19 `(next_state == 2'd0) |=> (state_out == 2'd0)` (support 181644): The rule says the state register loads next_state = S_OFF. Restated one clock later the draft is true by itself (both sides read the same state_out). Over the original signal, a register that failed to load S_OFF would show as a wrong step of state_out against the rows of groups 6 to 10 that lead to S_OFF.
- M20 `(next_state == 2'd1) |=> (state_out == 2'd1)` (support 63083): The rule says the state register loads next_state = S_SS. Restated one clock later the draft is true by itself (both sides read the same state_out). Over the original signal, a register that failed to load S_SS would show as a wrong step of state_out against the rows of groups 6 to 10 that lead to S_SS.
- M21 `(next_state == 2'd3) |=> (state_out == 2'd3)` (support 65713): The rule says the state register loads next_state = S_HICCUP. Restated one clock later the draft is true by itself (both sides read the same state_out). Over the original signal, a register that failed to load S_HICCUP would show as a wrong step of state_out against the rows of groups 6 to 10 that lead to S_HICCUP.
- M22 `!en, once true, ends only on the clock after (next_state == 2'd1)` (support 250448): Restated: en rises only on the clock the FSM has just entered S_SS. en low in S_SS or S_RUN is a hard fault (group 5) and S_OFF next (group 6), where en stays low (group 3); a rise of en therefore comes from S_OFF or S_HICCUP, whose rows lead to S_SS alone among the enabled states (groups 7 and 10) - the header's 'a retry always re-ramps'.
- M23 `!en, once true, ends only on the clock after !en_from_state` (support 250448): en low in S_SS or S_RUN is a hard fault (group 5), which sends the FSM to S_OFF (group 6) where en stays low (group 3).
- M24 `!ss_active, once true, ends only on the clock after !en_from_state` (support 317485): S_SS is entered only from S_OFF or S_HICCUP, never from S_SS (it is already in it) or S_RUN, which leads only to S_OFF, S_HICCUP or S_RUN (groups 6 and 9).
- M25 `!run_active, once true, ends only on the clock after ss_active` (support 310830): S_RUN is reached only through S_SS - the header's headline promise, which follows from groups 6 to 10: S_OFF leads only to S_OFF or S_SS (group 7), S_HICCUP only to S_OFF, S_SS or S_HICCUP (groups 6 and 10).
- M26 `!hiccup_active, once true, ends only on the clock after en` (support 314855): S_HICCUP is entered only from S_SS or S_RUN with no hard fault on a trip (groups 8 and 9), where en is high (group 5); S_OFF never leads to S_HICCUP (group 7) and a fault leads to S_OFF (group 6).
- M27 `!en_from_state, once true, ends only on the clock after (next_state == 2'd1)` (support 247747): en_from_state is high in S_SS and S_RUN; restated, the state enters S_SS or S_RUN from S_OFF or S_HICCUP only through S_SS (groups 7 and 10).
- M28 `en changes only on the clock after g_en` (support 22777): g_en low is a hard fault: en is low on that edge (group 4), the FSM is in S_OFF on the next (groups 6 and 7) where en stays low (group 3), so en does not change.
- M29 `ss_active changes only on the clock after !run_active` (support 25017): In S_RUN ss_active is low, and S_RUN leads only to S_OFF, S_HICCUP or S_RUN (groups 6 and 9), where it stays low.
- M30 `run_active changes only on the clock after en_from_state` (support 6523): Outside S_SS and S_RUN run_active is low, and S_OFF and S_HICCUP never lead to S_RUN (groups 6, 7 and 10).
- M31 `run_active changes only on a clock where !ss_active` (support 6523): A rise of run_active means S_RUN now, where ss_active is low; a fall means S_RUN left to S_OFF or S_HICCUP (groups 6 and 9), never S_SS.
- M32 `hiccup_active changes only on a clock where !run_active` (support 19344): A rise of hiccup_active means S_HICCUP now; a fall means S_HICCUP left to S_OFF or S_SS (groups 6 and 10), never S_RUN.
- M33 `g_en changes only on a clock where !en` (support 8661): g_en falling means en low on the same edge (group 4); g_en rising means it was low on the edge before, so the FSM is in S_OFF now (groups 6 and 7), where en is low (group 3).
- M34 `en_from_state changes only on a clock where !run_active` (support 24952): en_from_state rises only into S_SS (S_OFF and S_HICCUP lead to S_SS, never S_RUN: groups 7 and 10) and falls into S_OFF or S_HICCUP; run_active is low in both.
- M35 `g_en changes only within 0 clocks of a change of an input` (support 8661): g_en is the internal AND of en_SW and spi_enable, so with the definition substituted the draft is true by itself. Over the original signal: a g_en that moved with no input moving would differ from the two enables, and the checker reads the enables directly as hard-fault causes, so group 4, group 5 or group 7 fails.
- M36 `run_active stays low at least 2 clocks between pulses` (support 2982): run_active falls into S_OFF or S_HICCUP and can only rise again from S_SS (groups 7 and 10 lead to S_SS, never S_RUN), so at least two clocks low between pulses.
- M37 `state_out steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->3, 3->0, 3->1` (support 29629): Groups 6 to 10 pin the next state for every state and input combination; every step they allow is in the list (a reset pulse between edges lands in S_OFF, also listed).
- M38 `next_state steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->1, 2->3, 3->0, 3->1` (support 29447): Restated over state_out it is M37 with one more step allowed (S_RUN to S_SS), so weaker than what groups 6 to 10 pin. The one next_state step 2->1 seen is the testbench's unsampled reset pulse at clock 165 (E1).
- M39 `(window_trip_SS && (next_state == 2'd1)) -> !en` (support 6696): S_SS now with window_trip_SS on the edge before: S_SS with the trip and no fault goes to S_HICCUP and with a fault to S_OFF, S_RUN never leads to S_SS, so the edge before was S_OFF or S_HICCUP, where en is low.
- M40 `(!hiccup_done && (next_state == 2'd1)) -> !hiccup_active` (support 31822): S_HICCUP leads to S_SS only on hiccup_done (group 10's hold row).
- M41 `(!en && (next_state == 2'd3)) -> !run_active` (support 56070): S_RUN with en low is a hard fault (group 5), which goes to S_OFF (group 6), not S_HICCUP.
- M42 `(!en && (next_state inside {2'd1, 2'd3})) -> !ss_active` (support 68618): S_SS with en low is a hard fault (group 5), which goes to S_OFF (group 6), never S_SS or S_HICCUP.
- M43 `(hiccup_done && (next_state == 2'd3)) -> en` (support 7866): S_HICCUP now with hiccup_done before: S_HICCUP with hiccup_done goes to S_SS or S_OFF, S_OFF never to S_HICCUP, so the edge before was S_SS or S_RUN with a trip and no fault, where en is high.
- M44 `(!en && (next_state == 2'd3)) -> hiccup_active` (support 56070): S_HICCUP now with en low before: S_SS or S_RUN with en low is a hard fault and goes to S_OFF (groups 5 and 6), S_OFF never goes to S_HICCUP (group 7), so the edge before was S_HICCUP.
- M45 `(!ss_active && (next_state == 2'd2)) -> run_active` (support 66507): S_RUN is entered only from S_SS and kept only from S_RUN: S_OFF and S_HICCUP never lead to S_RUN (groups 6, 7 and 10).
- M46 `(en && (next_state == 2'd1)) -> ss_active` (support 50596): en high means S_SS or S_RUN (group 3); S_RUN never leads to S_SS (groups 6 and 9), so S_SS now came from S_SS.
- M47 `(!en && run_active) -> (next_state == 2'd0)` (support 1351): S_RUN with en low is a hard fault (group 5), so S_OFF next (group 6).
- M48 `(SS_done && (next_state == 2'd1)) -> !en` (support 3867): S_SS with SS_done goes to S_RUN, S_HICCUP or S_OFF, never stays (group 8, group 6), S_RUN never to S_SS, so S_SS now came from S_OFF or S_HICCUP, where en is low.
- M49 `(hiccup_done && (next_state == 2'd3)) -> !hiccup_active` (support 7866): Same reasoning as M43: S_HICCUP with hiccup_done does not stay in S_HICCUP (group 10, group 6).
- M50 `(!window_trip && (next_state == 2'd3)) -> !run_active` (support 39372): S_RUN goes to S_HICCUP only on window_trip (group 9's hold row), or to S_OFF on a fault.
- M51 `(!window_trip_SS && (next_state == 2'd3)) -> !ss_active` (support 35313): S_SS goes to S_HICCUP only on window_trip_SS (group 8's other rows), or to S_OFF on a fault.
- M52 `(!SS_done && (next_state == 2'd2)) -> run_active` (support 34019): S_SS goes to S_RUN only on SS_done (group 8's hold row); S_OFF and S_HICCUP never go to S_RUN, so S_RUN now without SS_done before came from S_RUN.
- M53 `(window_trip && (next_state == 2'd2)) -> ss_active` (support 1577): S_RUN with window_trip and no fault goes to S_HICCUP (group 9), and S_OFF and S_HICCUP never lead to S_RUN, so S_RUN now came from S_SS.
- M54 `(!en && ss_active) -> (next_state == 2'd0)` (support 1350): S_SS with en low is a hard fault (group 5), so S_OFF next (group 6).
- M55 `(window_trip && (next_state == 2'd2)) -> !run_active` (support 1577): Same as M53: S_RUN with window_trip leaves S_RUN.
- M56 `(!SS_done && (next_state == 2'd2)) -> !ss_active` (support 34019): Same as M52: S_SS without SS_done does not go to S_RUN.
- M57 `(window_trip_SS && (next_state == 2'd2)) -> run_active` (support 11457): S_SS with window_trip_SS goes to S_HICCUP or S_OFF (groups 8 and 6), and S_OFF and S_HICCUP never lead to S_RUN, so S_RUN now came from S_RUN.
- M58 `(window_trip_SS && (next_state inside {2'd1, 2'd2})) -> !ss_active` (support 18153): S_SS with window_trip_SS goes to S_HICCUP or S_OFF (groups 8 and 6), never S_SS or S_RUN.
- M59 `(SS_done && (next_state == 2'd1)) -> !ss_active` (support 3867): S_SS with SS_done goes to S_RUN, S_HICCUP or S_OFF (groups 8 and 6), never stays in S_SS.
- M60 `(window_trip_SS && ss_active) |=> !en` (support 8374): S_SS with window_trip_SS goes to S_HICCUP or S_OFF, where en is low.
- M61 `(hiccup_done && !en) |=> !hiccup_active` (support 69522): en low means S_OFF, S_HICCUP, or S_SS/S_RUN with a hard fault (group 5); S_OFF never goes to S_HICCUP, S_HICCUP with hiccup_done leaves it, a fault goes to S_OFF.
- M62 `(window_trip && !ss_active) |=> !run_active` (support 72637): Outside S_SS only S_RUN can lead to S_RUN, and S_RUN with window_trip goes to S_HICCUP or S_OFF.
- M63 `(SS_done && en) |=> !ss_active` (support 39471): en high means S_SS or S_RUN with no fault; S_SS with SS_done goes to S_RUN or S_HICCUP, S_RUN never to S_SS.
- M64 `(!en && run_active) |=> (state_out == 2'd0)` (support 1350): S_RUN with en low is a hard fault (group 5), so S_OFF next (group 6).
- M65 `(window_trip && run_active) |=> !en` (support 2388): S_RUN with window_trip goes to S_HICCUP or S_OFF, where en is low.
- M66 `(hiccup_done && hiccup_active) |=> !hiccup_active` (support 8793): S_HICCUP with hiccup_done goes to S_SS or S_OFF.
- M67 `(!SS_done && window_trip) |=> !run_active` (support 62439): S_RUN with window_trip leaves S_RUN; S_SS without SS_done does not go to S_RUN; S_OFF and S_HICCUP never do.
- M68 `(window_trip_SS && en) |=> !ss_active` (support 19352): en high means S_SS or S_RUN with no fault; S_SS with window_trip_SS goes to S_HICCUP, S_RUN never to S_SS.
- M69 `(!en && ss_active) |=> (state_out == 2'd0)` (support 1350): S_SS with en low is a hard fault (group 5), so S_OFF next (group 6).
- M70 `(window_trip_SS && window_trip) |=> !run_active` (support 23665): With both trips high, S_SS and S_RUN go to S_HICCUP or S_OFF, and S_OFF and S_HICCUP never lead to S_RUN.
- M71 `(window_trip_SS && ss_active) |=> !ss_active` (support 8374): S_SS with window_trip_SS goes to S_HICCUP or S_OFF.
- M72 `(window_trip && run_active) |=> !run_active` (support 2388): S_RUN with window_trip goes to S_HICCUP or S_OFF.
- M73 `(SS_done && ss_active) |=> !ss_active` (support 5868): S_SS with SS_done goes to S_RUN, S_HICCUP or S_OFF.
- M74 `(!en && ss_active) |=> !ss_active` (support 1350): S_SS with en low is a hard fault, so S_OFF next.
- M75 `!run_active |=> state_out == $past(next_state)` (support 310506): The state register loads next_state on every clock out of reset; the restated draft compares state_out with itself and is true by itself. Over the original signal, a register that failed to load next_state would show as a wrong step of state_out against groups 6 to 10.
- M76 `!en |=> state_out == $past(next_state)` (support 250182): The state register loads next_state on every clock out of reset; the restated draft compares state_out with itself and is true by itself. Over the original signal, a register that failed to load next_state would show as a wrong step of state_out against groups 6 to 10.
- M77 `en_from_state changes only 0 clocks after a change of state_out` (support 24952): en_from_state is a decode of the state; with its definition substituted the draft is true by itself. A decode that moved with the state held would change en with no state or fault change, failing group 3 or group 5.
- M78 `(!run_active && (next_state == 2'd2)) |=> state_out == $past(state_out) + 1` (support 3294): S_RUN is entered only from S_SS (value 1 to 2): S_OFF and S_HICCUP never lead to S_RUN (groups 7 and 10, group 6).
- M79 `!g_en |=> next_state == $past(next_state) + 1 or 0` (support 136188): g_en low means S_OFF on the next edge (groups 6 and 7), and S_OFF goes only to S_OFF or S_SS (group 7) - the values 0 and 0+1 the rule allows.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | change_follows | `state_out changes only 1 clock after a change of next_state` | 29629 | E1 (after an unsampled pulse) | legal_corner_case | - | - |
| N2 | past | `state_out == $past(next_state)` | 380179 | E1 (after an unsampled pulse) | legal_corner_case | - | - |
| N3 | transitions | `next_state never steps 2 -> 1` | 29447 | E1 (after an unsampled pulse) | legal_corner_case | - | - |
| N4 | next | `(next_state == 2'd2) |=> run_active` | 69739 | E1 (after an unsampled pulse) | legal_corner_case | - | - |
| N5 | next | `(next_state == 2'd2) |=> (state_out == 2'd2)` | 69739 | E1 (after an unsampled pulse) | unchecked_property | - | kept: a_reset_pulse_lands_off |
| N6 | next | `(next_state == 2'd2) |=> en_from_state` | 69739 | E1 (after an unsampled pulse) | legal_corner_case | - | - |

Anomaly verdicts: legal_corner_case 5, unchecked_property 1, bug_candidate 0

### Unchecked properties the breaks show

- N5 `(next_state == 2'd2) |=> (state_out == 2'd2)` (support 69739, broken 1 time): next_state S_RUN at -1 was not loaded: state_out reads S_OFF at *0. E1 (testbench clock 165): the testbench pulses rst_n low between the edges at -1 and *0 (VCD 3295000-3300100), a quarter-period after an edge on purpose. The state register resets asynchronously, so state_out goes from S_RUN to S_OFF with next_state S_RUN and no sampled cause; next_state then reads S_SS (S_OFF with no fault). This is the module's documented reset ('Reset puts the converter in S_OFF'), not a fault; the checker's out_of_reset helper exists for exactly this pulse. What the break shows is a promise no assertion checks: every transition row is disarmed by out_of_reset on the first edge after a reset (sampled or not), and group 1 checks S_OFF only on edges where rst_n is sampled low, so a DUT whose asynchronous reset did not reach the state register (or reset it to another state) passes the whole checker on that edge. The property: on an edge where out_of_reset reads low - a reset seen since the edge before, including a pulse no edge sampled - and rst_n is high, the state is S_OFF. It holds on every first edge after a release and at E1; en low there then follows from group 3.

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `state_out changes only 1 clock after a change of next_state` (support 29629, broken 1 time): The rule is the register loading next_state; restated it is true by itself. E1 (testbench clock 165): the testbench pulses rst_n low between the edges at -1 and *0 (VCD 3295000-3300100), a quarter-period after an edge on purpose. The state register resets asynchronously, so state_out goes from S_RUN to S_OFF with next_state S_RUN and no sampled cause; next_state then reads S_SS (S_OFF with no fault). This is the module's documented reset ('Reset puts the converter in S_OFF'), not a fault; the checker's out_of_reset helper exists for exactly this pulse.
- N2 `state_out == $past(next_state)` (support 380179, broken 1 time): state_out is the registered next_state everywhere but the one edge an asynchronous reset pulse sits under. E1 (testbench clock 165): the testbench pulses rst_n low between the edges at -1 and *0 (VCD 3295000-3300100), a quarter-period after an edge on purpose. The state register resets asynchronously, so state_out goes from S_RUN to S_OFF with next_state S_RUN and no sampled cause; next_state then reads S_SS (S_OFF with no fault). This is the module's documented reset ('Reset puts the converter in S_OFF'), not a fault; the checker's out_of_reset helper exists for exactly this pulse.
- N3 `next_state never steps 2 -> 1` (support 29447, broken 1 time): next_state stepped from S_RUN to S_SS because the asynchronous reset moved the state to S_OFF between edges, and S_OFF with no fault has next state S_SS. E1 (testbench clock 165): the testbench pulses rst_n low between the edges at -1 and *0 (VCD 3295000-3300100), a quarter-period after an edge on purpose. The state register resets asynchronously, so state_out goes from S_RUN to S_OFF with next_state S_RUN and no sampled cause; next_state then reads S_SS (S_OFF with no fault). This is the module's documented reset ('Reset puts the converter in S_OFF'), not a fault; the checker's out_of_reset helper exists for exactly this pulse.
- N4 `(next_state == 2'd2) |=> run_active` (support 69739, broken 1 time): next_state S_RUN at -1 did not give run_active at *0 because the reset pulse put the state in S_OFF. E1 (testbench clock 165): the testbench pulses rst_n low between the edges at -1 and *0 (VCD 3295000-3300100), a quarter-period after an edge on purpose. The state register resets asynchronously, so state_out goes from S_RUN to S_OFF with next_state S_RUN and no sampled cause; next_state then reads S_SS (S_OFF with no fault). This is the module's documented reset ('Reset puts the converter in S_OFF'), not a fault; the checker's out_of_reset helper exists for exactly this pulse.
- N6 `(next_state == 2'd2) |=> en_from_state` (support 69739, broken 1 time): next_state S_RUN at -1 did not give en_from_state at *0, for the same reset pulse. E1 (testbench clock 165): the testbench pulses rst_n low between the edges at -1 and *0 (VCD 3295000-3300100), a quarter-period after an edge on purpose. The state register resets asynchronously, so state_out goes from S_RUN to S_OFF with next_state S_RUN and no sampled cause; next_state then reads S_SS (S_OFF with no fault). This is the module's documented reset ('Reset puts the converter in S_OFF'), not a fault; the checker's out_of_reset helper exists for exactly this pulse.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_reset_pulse_lands_off | 1 |

Assertions armed: 17 before, 18 after. Covers hit: 34 of 34 before, 35 of 35 after. Testbench verdict: PASS (was PASS).

Warning: new cover c_reset_pulse_lands_off is thin: 1 hits (under 10)

## Surviving mutants against the new checker

Killed by a kept property: 0 of 12; by a kept property alone: 0. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| supervisor.135.SDL.1 | 8f848e6354#1 | equivalent | survived | - | - |
| supervisor.148.SDL.1 | c41ead1510#1 | equivalent | survived | - | - |
| supervisor.173.SDL.1 | 33113e2769#2 | equivalent | survived | - | - |
| supervisor.193.SDL.1 | 2f6d59e3bc#2 | equivalent | survived | - | - |
| supervisor.213.SDL.1 | 89301349bb#3 | equivalent | survived | - | - |
| supervisor.220.ENM.1 | 3889725fb0#1 | equivalent | survived | - | - |
| supervisor.220.SDL.1 | fd16c1ebd0#1 | equivalent | survived | - | - |
| supervisor.237.CID.1 | 76ca944f88#1 | equivalent | survived | - | - |
| supervisor.238.CIS.1 | ae095c34ee#1 | equivalent | survived | - | - |
| supervisor.240.CID.1 | 8b85972637#1 | equivalent | survived | - | - |
| supervisor.241.CST.1 | edd3739a97#1 | equivalent | survived | - | - |
| supervisor.241.SDL.1 | 2a3ba3b3c1#1 | equivalent | survived | - | - |

## Checker additions

```diff
--- a/sva/top/supervisor_sva.sv
+++ b/sva/top/supervisor_sva.sv
@@ -672,2 +672,54 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From anomaly N5 (the property each break shows) of the supervisor
+         trace-mining run (make mine), by the mine_traces task, passed by its
+         gate: lint clean, the module's testbench passing on the real RTL,
+         every cover hit. Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 11 (trace-mined anomaly N5):
+         RESET LANDS IN S_OFF, EVEN UNSEEN. On the first edge after a reset -
+         out_of_reset still low, so a reset was seen since the edge before -
+         the state is S_OFF, the reset value the RTL header promises. This
+         includes a reset pulse that falls entirely between two edges, which
+         rst_n sampled at an edge misses: group 1 cannot see it, and groups 6
+         to 10 are disarmed on that edge by out_of_reset, so without this group
+         a state register the asynchronous reset did not reach would pass every
+         check. The cover is the unsampled pulse itself: rst_n high on the edge
+         before and out_of_reset low on this one.
+*/
+
+// mined: near-rule next `(next_state == 2'd2) |=> (state_out == 2'd2)`,
+// support 69739, broken at E1 (testbench clock 165); unchecked property: this
+// is the property the break shows, not the mined rule
+
+property p_reset_pulse_lands_off;
+
+  @(posedge clk) disable iff (!rst_n)
+    !out_of_reset |-> (state_out == pmic_types_pkg::S_OFF);
+
+endproperty
+
+a_reset_pulse_lands_off: assert property (p_reset_pulse_lands_off)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_reset_pulse_lands_off: state_out not S_OFF on the first edge after a reset, including a reset pulse no edge sampled"));
+
+  end
+
+c_reset_pulse_lands_off: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && !out_of_reset);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: Every candidate follows from groups 1 to 10, which pin en and the next state for every state and input combination; none is a coincidence. The six anomalies are one event, the testbench's deliberate rst_n pulse between two edges (clock 165), and they show the one gap: nothing checks where a reset pulse no edge sampled leaves the FSM, because out_of_reset disarms every transition row on that edge - N5 proposes reset_pulse_lands_off. Drafts to read with care: the restated next_state-one-clock-later drafts of M19 to M21, M75, M76 and N1, and the definition-substituted drafts of M5 to M10, M35 and M77, are true by themselves; and the restated M11 is not the mined rule across an unsampled reset pulse (E1 has en high at -1 and S_OFF at *0), so it would fail as drafted. Test-weakness notes: the 'input combinations never reached' (a hard fault while next_state is S_SS, S_RUN or S_HICCUP) are impossible by design, not a gap - next_state is S_OFF under any hard fault. The differential's testbench-only rules (a fault |=> next_state S_OFF, short pulse widths of ss_active, run_active, hiccup_active) reflect the testbench's fast directed pace; the shadow stimulus breaks them. The shadow stimulus never pulses the reset between edges, so E1 is reached by the testbench alone.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
