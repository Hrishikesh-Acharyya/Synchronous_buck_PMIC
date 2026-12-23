# Mutation record: fault_LED

`rtl-systemverilog/status/fault_LED.sv`. Written by `tools/mutation/record.py` from `fault_LED.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 138 | 119 | 18 | 0 | 0 | 1 | 0 | 0 | 99.3% |
| AI-written | 86 | 86 | 0 | 0 | 0 | 0 | 0 | 0 | 100.0% |
| all | 224 | 205 | 18 | 0 | 0 | 1 | 0 | 0 | 99.6% |

Survivors: 1 - 0 decided equivalent, 1 accepted, 0 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 100.0%.
1 earlier mutants are not in these numbers: 1 AI-written ones the designer withdrew, 0 the generator no longer makes because the RTL changed. Their history is kept below.

## Survivors (1)

### `fault_LED.95.EDG.1` - posedge clk -> negedge clk

- before: `always_ff @ (posedge clk or negedge rst_n) begin`
- after: `always_ff @ (negedge clk or negedge rst_n) begin`
- AI judgement (step 10): **plausible**, high confidence - Moving the blink timebase at line 87 to negedge clk shifts when blink toggles by half a cycle relative to the posedge Red_LED1 register (line 193), so Red_LED1 can change on a different edge.
- designer's decision (step 13): **accepted** - moves the 4 Hz blink by half a clock (50 ns in a 125 ms half-period); no indicator depends on that phase

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-11-27 09:12 | 530f87d | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 25, accepted 24, rejected 1; `ai_runs/2026-11-27_write_mutants_9` |
| 2 | 2026-11-27 09:17 | 530f87d | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 17, accepted 17, rejected 0; `ai_runs/2026-11-27_write_mutants_10` |
| 3 | 2026-11-27 09:21 | 530f87d | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 13, accepted 13, rejected 0; `ai_runs/2026-11-27_write_mutants_11` |
| 4 | 2026-11-27 09:25 | 530f87d | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 9, accepted 9, rejected 0; `ai_runs/2026-11-27_write_mutants_12` |
| 5 | 2026-11-27 09:30 | 530f87d | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 10, accepted 10, rejected 0; `ai_runs/2026-11-27_write_mutants_13` |
| 6 | 2026-11-27 09:33 | 530f87d | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 4, accepted 4, rejected 0; `ai_runs/2026-11-27_write_mutants_14` |
| 7 | 2026-11-27 09:38 | 530f87d | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 11, accepted 10, rejected 1; `ai_runs/2026-11-27_write_mutants_15` |
| 8 | 2026-11-27 09:40 | 530f87d | designer withdrew AI-written mutants | fault_LED.111.AIM.73 - equivalent on the board: while the latch is set Red_LED1 is solid whatever blink does, and the latch (SCR and latch_assert) clears only through the drain button wired to rst_n, which also resets the blink timebase, so the frozen count never reaches an output |
| 9 | 2026-11-27 09:42 | 530f87d | mutation run - every mutant of the module | 224 mutants: 162 killed, 18 lint, 44 survived; score 80.4% |
| 10 | 2026-11-27 09:43 | 530f87d | AI judged survivors (claude-opus-5-5) | 44 judged, 0 called equivalent with high confidence; `ai_runs/2026-11-27_judge_survivors_2` |
| 11 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.97.BDL.1, fault_LED.97.CSK.1, fault_LED.99.SDL.1, fault_LED.100.SDL.1, fault_LED.189.CSK.1, fault_LED.189.SDL.1, fault_LED.209.CSK.1, fault_LED.209.SDL.1, fault_LED.224.CSK.1, fault_LED.224.SDL.1 - reset values of the blink timebase and the red LEDs untested: reset only at time zero, where a two-state simulator holds 0; needs a reset applied mid-run with the LEDs lit |
| 12 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.100.CST.1 - the blink phase after reset is not checked: no test looks at whether Red_LED1 starts on a dark or a lit half-period |
| 13 | 2026-11-27 09:44 | 530f87d | designer's decision: accepted | fault_LED.87.EDG.1 - moves the 4 Hz blink by half a clock (50 ns in a 125 ms half-period); no indicator depends on that phase |
| 14 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.195.SDL.1, fault_LED.195.AIM.7, fault_LED.195.AIM.62, fault_LED.191.AIM.70 - Red_LED1 is never checked to go dark again: no test clears the strikes (or the latch) while Red_LED1 is lit and checks it falls on the next clock |
| 15 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.191.AIM.55, fault_LED.191.AIM.82, fault_LED.191.AIM.14 - the solid latch indication is tested only with strikes outstanding and no other fault: a latch with strike_level 0 (an analog OVP trip), a latch with OTP live, and strike_level 3 under a raised MAX_STRIKES with no latch are untested |
| 16 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.193.AIM.15, fault_LED.193.AIM.30, fault_LED.193.AIM.60, fault_LED.193.AIM.76 - the strike blink is checked in one state with one strike: blink during the hiccup off-time and in S_SS/S_RUN, with strike_level 2 or 3, and with OTP or UVLO live are untested |
| 17 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.133.AIM.57, fault_LED.149.AIM.35, fault_LED.149.AIM.42, fault_LED.149.AIM.63, fault_LED.149.AIM.75 - Green_LED is checked only in S_RUN: a fault live during soft start, a retry soft start with strikes outstanding, the hiccup off-time with strikes, and Green going dark when the converter stops are untested |
| 18 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.162.AIM.58, fault_LED.163.AIM.10, fault_LED.163.AIM.28, fault_LED.163.AIM.54, fault_LED.163.AIM.59, fault_LED.163.AIM.85 - pgood_LED must follow pgood in every state, but no test drops pgood in S_RUN, raises it in S_OFF or S_SS, or toggles it after it was lit |
| 19 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.209.AIM.49, fault_LED.210.AIM.45, fault_LED.210.AIM.48, fault_LED.210.AIM.71, fault_LED.210.AIM.84, fault_LED.210.AIM.86 - Red_LED2 is checked only with the converter running and OTP alone: OTP while stopped, OTP with the latch set or strikes outstanding, OTP clearing while stopped, and a change between blink terminal counts are untested |
| 20 | 2026-11-27 09:44 | 530f87d | designer's decision: gap | fault_LED.225.AIM.24, fault_LED.225.AIM.27, fault_LED.225.AIM.33, fault_LED.225.AIM.41 - Red_LED3 is checked only in one state with UVLO alone: UVLO in S_OFF, in S_SS, with the latch set, and UVLO clearing while stopped are untested |
| 21 | 2026-12-03 18:20 | 2813742 | AI wrote checkers for the gaps (claude-sonnet-5-5) | scratch run 2026-12-03_181637_close_gaps: 9 gap groups, 9 with a checker, 0 needing stimulus; gate passed; `ai_runs/2026-12-03_close_gaps_14` |
| 22 | 2026-12-03 18:25 | 2813742 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_181637_close_gaps: killed fault_LED.97.BDL.1, fault_LED.97.CSK.1, fault_LED.99.SDL.1, fault_LED.100.SDL.1, fault_LED.189.CSK.1, fault_LED.189.SDL.1, fault_LED.209.CSK.1, fault_LED.209.SDL.1, fault_LED.224.CSK.1, fault_LED.224.SDL.1, fault_LED.100.CST.1, fault_LED.195.SDL.1, fault_LED.195.AIM.7, fault_LED.195.AIM.62, fault_LED.191.AIM.70, fault_LED.191.AIM.55, fault_LED.191.AIM.82, fault_LED.191.AIM.14, fault_LED.193.AIM.15, fault_LED.193.AIM.30, fault_LED.193.AIM.60, fault_LED.193.AIM.76, fault_LED.133.AIM.57, fault_LED.149.AIM.35, fault_LED.149.AIM.42, fault_LED.149.AIM.63, fault_LED.149.AIM.75, fault_LED.162.AIM.58, fault_LED.163.AIM.10, fault_LED.163.AIM.28, fault_LED.163.AIM.54, fault_LED.163.AIM.59, fault_LED.163.AIM.85, fault_LED.209.AIM.49, fault_LED.210.AIM.45, fault_LED.210.AIM.48, fault_LED.210.AIM.71, fault_LED.210.AIM.84, fault_LED.210.AIM.86, fault_LED.225.AIM.24, fault_LED.225.AIM.27, fault_LED.225.AIM.33, fault_LED.225.AIM.41; still alive none |
| 23 | 2026-12-03 18:31 | 2813742 | gap mutants run against the new checkers (scratch) | scratch run 2026-12-03_181637_close_gaps: killed fault_LED.97.BDL.1, fault_LED.97.CSK.1, fault_LED.99.SDL.1, fault_LED.100.SDL.1, fault_LED.189.CSK.1, fault_LED.189.SDL.1, fault_LED.209.CSK.1, fault_LED.209.SDL.1, fault_LED.224.CSK.1, fault_LED.224.SDL.1, fault_LED.100.CST.1, fault_LED.195.SDL.1, fault_LED.195.AIM.7, fault_LED.195.AIM.62, fault_LED.191.AIM.70, fault_LED.191.AIM.55, fault_LED.191.AIM.82, fault_LED.191.AIM.14, fault_LED.193.AIM.15, fault_LED.193.AIM.30, fault_LED.193.AIM.60, fault_LED.193.AIM.76, fault_LED.133.AIM.57, fault_LED.149.AIM.35, fault_LED.149.AIM.42, fault_LED.149.AIM.63, fault_LED.149.AIM.75, fault_LED.162.AIM.58, fault_LED.163.AIM.10, fault_LED.163.AIM.28, fault_LED.163.AIM.54, fault_LED.163.AIM.59, fault_LED.163.AIM.85, fault_LED.209.AIM.49, fault_LED.210.AIM.45, fault_LED.210.AIM.48, fault_LED.210.AIM.71, fault_LED.210.AIM.84, fault_LED.210.AIM.86, fault_LED.225.AIM.24, fault_LED.225.AIM.27, fault_LED.225.AIM.33, fault_LED.225.AIM.41; still alive none |
| 24 | 2026-12-03 18:31 | 2813742 + | designer promoted the new checkers | scratch run 2026-12-03_181637_close_gaps: sva/status/fault_LED_sva.sv, tb/status/fault_LED_tb.sv |
| 25 | 2026-12-03 18:34 | 2813742 + | mutation run - ids fault_LED.100.CST.1,fault_LED.100.SDL.1,fault_LED.133.AIM.57,fault_LED.149.AIM.35,fault_LED.149.AIM.42,fault_LED.149.AIM.63,fault_LED.149.AIM.75,fault_LED.162.AIM.58,fault_LED.163.AIM.10,fault_LED.163.AIM.28,fault_LED.163.AIM.54,fault_LED.163.AIM.59,fault_LED.163.AIM.85,fault_LED.189.CSK.1,fault_LED.189.SDL.1,fault_LED.191.AIM.14,fault_LED.191.AIM.55,fault_LED.191.AIM.70,fault_LED.191.AIM.82,fault_LED.193.AIM.15,fault_LED.193.AIM.30,fault_LED.193.AIM.60,fault_LED.193.AIM.76,fault_LED.195.AIM.62,fault_LED.195.AIM.7,fault_LED.195.SDL.1,fault_LED.209.AIM.49,fault_LED.209.CSK.1,fault_LED.209.SDL.1,fault_LED.210.AIM.45,fault_LED.210.AIM.48,fault_LED.210.AIM.71,fault_LED.210.AIM.84,fault_LED.210.AIM.86,fault_LED.224.CSK.1,fault_LED.224.SDL.1,fault_LED.225.AIM.24,fault_LED.225.AIM.27,fault_LED.225.AIM.33,fault_LED.225.AIM.41,fault_LED.97.BDL.1,fault_LED.97.CSK.1,fault_LED.99.SDL.1 | 43 mutants: 43 killed; score 100.0% |
| 26 | 2026-12-03 18:36 | 2813742 + | mutation run - ids fault_LED.97.BDL.1,fault_LED.225.AIM.24 | 2 mutants: 2 killed; score 100.0% |
| 27 | 2026-12-21 22:53 | 5a64cb6 | mutation run - every mutant of the module | 224 mutants: 205 killed, 18 lint, 1 survived; score 99.6% |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (87)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | wrong_event | Blink timebase is held in reset while no strikes are outstanding, so it is started by the first strike instead of running freely | killed | a_blink_first_step_after_release, a_blink_counter_advances |
| 2 | 1 | boundary | Blink counter is not reloaded at the half-period terminal count and wraps at 2^BLINK_W, so only the first half-period is the right length | killed | a_blink_counter_in_range, a_blink_counter_wraps |
| 3 | 1 | missing_case | Loss of power-good is treated as a live fault, which puts out the running indicator | killed | a_green_shows_healthy_running |
| 4 | 1 | other | Green LED is turned off while strikes are outstanding, against the rule that Green and Red_LED1 are both lit during the clean-run window | killed | a_green_shows_healthy_running |
| 5 | 1 | priority | Strike blink outranks the latched-trip solid indication | killed | a_red1_solid_on_latch |
| 6 | 1 | wrong_event | Strike blink is shown only while the converter is not switching, not for the whole time strikes are outstanding | killed | a_red1_blinks_on_strikes |
| 7 | 1 | reset_init | Red_LED1 holds its last value when neither a latch nor strikes are present, instead of being cleared | killed | a_red1_dark_when_clean |
| 8 | 1 | other | Over-temperature indicator is made sticky until reset, like a fault_cause history bit, instead of showing the live condition | killed | a_red2_follows_otp |
| 9 | 1 | priority | Undervoltage indicator is chained after over-temperature and suppressed while OTP is live, instead of being independent | killed | a_red3_follows_uvlo |
| 10 | 1 | missing_case | Power-good LED is gated by run_active, so it ignores the comparator in every state except S_RUN | killed | a_pgood_led_follows_pgood |
| 11 | 1 | boundary | Blink terminal count is taken from the full blink period instead of the half-period, so each half of the square wave lasts the whole period | killed | a_blink_counter_in_range, a_blink_counter_wraps +2 |
| 12 | 1 | boundary | Blink counter is reloaded to 1 instead of 0 at the half-period terminal count, so every half-period after the first is one clock short | killed | a_blink_counter_wraps |
| 13 | 1 | wrong_event | Red_LED1 solid indication is driven by any live fault instead of only a latched trip | killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes |
| 14 | 1 | other | Strike level at its maximum is treated as a latched trip and shown solid instead of blinking | killed | a_red1_blinks_on_strikes |
| 15 | 1 | missing_case | Strike blink is suppressed while an OTP or UVLO fault is live, though strikes are still outstanding | killed | a_red1_blinks_on_strikes |
| 16 | 1 | missing_case | Running indication additionally requires power-good, conflating 'switching' with 'in regulation', so Green stays dark through soft-start | killed | a_green_shows_healthy_running |
| 17 | 1 | other | Power-good LED is masked by any live fault instead of following the comparator directly | killed | a_pgood_led_follows_pgood |
| 18 | 1 | missing_case | Over-temperature indicator is shown only once the converter has left S_RUN, not for the whole time OTP is live | killed | a_red2_follows_otp |
| 19 | 1 | field | Undervoltage indicator is driven by the coarse any-fault summary instead of the UVLO condition alone | killed | a_red3_follows_uvlo |
| 20 | 1 | sequencing | Green's fault summary reads the registered over-temperature and undervoltage indicators instead of the live OTP/UVLO conditions, so it uses values one clock old | killed | a_green_shows_healthy_running |
| 21 | 1 | boundary | Strike blink starts only from the second outstanding strike, as if strike_level counted from one hiccup before the first | killed | a_red1_blinks_on_strikes |
| 22 | 1 | wrong_event | Strike blink is also shown during every soft-start, treating a normal start-up like recovery from a fault | killed | a_red1_dark_when_clean |
| 23 | 1 | other | Over-temperature indicator is also lit by the SCR latch readback, as if every latched trip were thermal | killed | a_red2_follows_otp |
| 24 | 1 | priority | Undervoltage indicator is suppressed while the latch is set, as if the latched-trip display outranked it the way it outranks the strike blink | killed | a_red3_follows_uvlo |
| 25 | 2 | field | Red_LED1 patterns swapped: a latched trip blinks and outstanding strikes show solid, the indicator map misremembered | killed | a_red1_blinks_on_strikes, a_red1_solid_on_latch |
| 26 | 2 | field | Green's fault summary takes the latch term from the Red_LED1 indicator instead of the live latch_state/latch_assert inputs | killed | a_green_shows_healthy_running |
| 27 | 2 | missing_case | Undervoltage indicator is masked during soft-start, as if an input sag during start-up inrush were expected and not worth showing | killed | a_red3_follows_uvlo |
| 28 | 2 | reset_init | Power-good LED latches on once regulation is first reached and is cleared only by reset, instead of following the comparator | killed | a_pgood_led_follows_pgood |
| 29 | 2 | other | Blink is made a one-clock tick at each half-period terminal count instead of a square wave toggled there | killed | a_blink_stable_otherwise |
| 30 | 2 | missing_case | Strike blink is shown only while the converter is switching, so Red_LED1 goes dark during the hiccup off-time though strikes are outstanding | killed | a_red1_blinks_on_strikes |
| 31 | 2 | wrong_event | Strike blink stops once the rail is back in regulation, as if power-good meant the strikes were resolved, instead of lasting until clean_run_target clears them | killed | a_red1_blinks_on_strikes |
| 32 | 2 | missing_case | Power-good LED is held off while strikes are outstanding, as if regulation did not count until the board had earned its clear | killed | a_pgood_led_follows_pgood |
| 33 | 2 | missing_case | Undervoltage indicator is shown only while the converter is soft-starting or running, so the case UVLO most often produces - a converter held off in S_OFF - is left dark | killed | a_red3_follows_uvlo |
| 34 | 2 | other | Undervoltage indicator is also lit by loss of output power-good, confusing input undervoltage with an output rail out of regulation | killed | a_red3_follows_uvlo |
| 35 | 2 | missing_case | Running indication treats outstanding strikes as an active state, so Green stays lit through the hiccup off-time instead of going dark in S_HICCUP | killed | a_green_shows_healthy_running |
| 36 | 2 | field | Over-temperature indicator blinks with the strike timebase instead of being lit solid, the indicator map misremembered | killed | a_red2_follows_otp |
| 37 | 2 | priority | The CPLD's own trip into the latch is shown blinking until the SCR readback confirms it, instead of solid from the moment latch_assert rises | killed | a_red1_solid_on_latch |
| 38 | 2 | wrong_event | Blink timebase is held in reset through every soft-start so the retry's pattern 'starts on a fresh period', which freezes the blink phase for the whole of S_SS | killed | a_blink_toggles_on_wrap, a_blink_counter_advances |
| 39 | 2 | reset_init | Blink phase is cleared to dark while no strikes are outstanding, so the timebase is no longer a free-running square wave and the first strike always starts on a dark half | killed | a_blink_stable_otherwise |
| 40 | 2 | priority | Over-temperature indicator is suppressed while input undervoltage is live, as if UVLO outranked OTP on the panel, when the two indicators are meant to be independent | killed | a_red2_follows_otp |
| 41 | 2 | other | Undervoltage indicator is stretched until the converter is running again, as though the UVLO comparator needed stretching, instead of showing the live condition | killed | a_red3_follows_uvlo |
| 42 | 3 | priority | Parentheses lost around the active-state term, so the live-fault mask applies only to S_RUN and Green stays lit through soft-start whatever fault is live | killed | a_green_shows_healthy_running |
| 43 | 3 | missing_case | Green's fault summary leaves out OTP and UVLO, misapplying the window-trip argument that the supervisor leaves S_RUN on its own | killed | a_green_shows_healthy_running |
| 44 | 3 | missing_case | Green's fault summary leaves out the latch terms, as if Red_LED1 showing the latch made masking Green unnecessary | killed | a_green_shows_healthy_running |
| 45 | 3 | priority | Over-temperature indicator is suppressed while the latch is set, as if the latched-trip display outranked every other red indicator | killed | a_red2_follows_otp |
| 46 | 3 | boundary | The half-period is halved a second time (as if LED_BLINK_HALF_CLKS were the full period), so the blink square wave toggles every quarter of the intended period and runs at 8 Hz | killed | a_blink_counter_advances, a_blink_stable_otherwise |
| 47 | 3 | wrong_event | Blink timebase only advances while strikes are outstanding and is frozen (not cleared) otherwise, so it is no longer free-running and keeps its phase from one strike episode to the next | killed | a_blink_first_step_after_release, a_blink_counter_advances |
| 48 | 3 | missing_case | Over-temperature indicator is shown only while the converter is soft-starting or running, so an OTP that holds the converter off in S_OFF or S_HICCUP leaves Red_LED2 dark | killed | a_red2_follows_otp |
| 49 | 3 | wrong_event | Over-temperature indicator is cleared only when the converter is back in S_RUN, treating it as a thermal-shutdown history to keep until restart, instead of showing the live OTP condition | killed | a_red2_follows_otp |
| 50 | 3 | reset_init | Undervoltage indicator is made a brown-out history bit, set by UVLO and cleared only by reset, instead of following the live input-undervoltage condition | killed | a_red3_follows_uvlo |
| 51 | 3 | field | Strike blink is taken from the half-period counter's MSB instead of from the toggled blink square wave, so the pattern repeats every half-period with an uneven duty cycle | killed | a_red1_blinks_on_strikes |
| 52 | 3 | sequencing | Blink is toggled as the counter leaves zero, at the start of each half-period instead of at its terminal count, so the first half-period after reset lasts one clock | killed | a_blink_first_step_after_release, a_blink_toggles_on_wrap +1 |
| 53 | 3 | wrong_event | Blink timebase only counts while the converter is switching (S_SS or S_RUN), as if it shared the converter's enable, so it stops in S_OFF and S_HICCUP instead of running freely | killed | a_blink_first_step_after_release, a_blink_counter_advances |
| 54 | 3 | missing_case | Power-good LED is held dark during soft-start, as if the comparator could not be trusted until the ramp finishes, instead of following it in every state | killed | a_pgood_led_follows_pgood |
| 55 | 4 | missing_case | Latched-trip solid indication is shown only while strikes are outstanding, misreading 'after a latch strike_level stays non-zero' as 'every latch comes with strikes', so a latch tripped by the hardware OVP path with no hiccup history is not shown | killed | a_red1_solid_on_latch |
| 56 | 4 | other | Green_LED blinks with the strike timebase during soft-start instead of being lit solid whenever the converter is switching unfaulted, the indicator map misremembered | killed | a_green_shows_healthy_running |
| 57 | 4 | missing_case | Green's fault summary ignores input undervoltage during soft-start, treating an input sag under start-up inrush as expected rather than a live fault | killed | a_green_shows_healthy_running |
| 58 | 4 | wrong_event | Power-good LED samples the comparator only while the converter is switching and holds its last reading otherwise, as if the comparator were meaningless with the converter off, instead of following it in every state | killed | a_pgood_led_follows_pgood |
| 59 | 4 | other | Power-good LED is also lit for the whole of S_RUN, on the belief that the supervisor only reaches S_RUN once the rail is in regulation, instead of following the comparator alone | killed | a_pgood_led_follows_pgood |
| 60 | 4 | missing_case | Outstanding strikes are shown solid while the converter is not switching (hiccup off-time, S_OFF) and blink only during the retry and run, so Red_LED1 looks like a latched trip during every hiccup | killed | a_red1_blinks_on_strikes |
| 61 | 4 | field | Undervoltage indicator blinks with the strike timebase instead of being lit solid while input UVLO is live, the indicator map misremembered | killed | a_red3_follows_uvlo |
| 62 | 4 | sequencing | When strikes clear, Red_LED1 stays lit to the end of the current lit blink half-period, to 'finish the pattern cleanly', instead of going dark on the next clock | killed | a_red1_dark_when_clean |
| 63 | 4 | missing_case | Running indication is held dark during a retry soft-start while strikes are outstanding, as if a retry were not yet 'running', though Green must be lit in S_SS and S_RUN whenever no fault is live | killed | a_green_shows_healthy_running |
| 64 | 5 | other | While strikes are outstanding, Green_LED flashes in antiphase with the Red_LED1 strike blink instead of staying solid, because the designer read 'show both' as 'alternate them' | killed | a_green_shows_healthy_running |
| 65 | 5 | missing_case | Over-temperature indicator is driven by the coarse any-fault summary instead of the OTP condition alone | killed | a_red2_follows_otp |
| 66 | 5 | missing_case | Undervoltage indicator is also lit by the SCR latch readback, as if a latched board had lost its input | killed | a_red3_follows_uvlo |
| 67 | 5 | wrong_event | Power-good LED samples the comparator only at each blink half-period terminal count, to hide chatter, instead of following it on every clock | killed | a_pgood_led_follows_pgood |
| 68 | 5 | wrong_event | Strike blink stops as soon as the supervisor re-enters S_RUN, as if a successful retry ended the strikes, instead of lasting through the clean-run window until clean_run_target clears strike_level | killed | a_red1_blinks_on_strikes |
| 69 | 5 | missing_case | Undervoltage indicator is suppressed while the output is in regulation, as if an input UVLO with the rail still good had to be a comparator glitch | killed | a_red3_follows_uvlo |
| 70 | 5 | reset_init | Latched-trip solid indication is made sticky until reset (the SCR 'cannot be un-tripped'), so once Red_LED1 is lit with no strikes outstanding it never clears from the latch inputs | killed | a_red1_dark_when_clean |
| 71 | 5 | sequencing | Over-temperature indicator is updated only at each blink half-period terminal count, to keep it in step with the panel blink, instead of following the live OTP condition on every clock | killed | a_red2_follows_otp |
| 72 | 5 | missing_case | Power-good LED is held dark while the latch is set or being asserted, as if a board that has given up could not be in regulation, instead of following the comparator straight through | killed | a_pgood_led_follows_pgood |
| 73 | 5 | wrong_event | Blink timebase is frozen while the latch is set, on the reasoning that the solid latched indication masks the blink anyway, so it no longer runs freely | withdrawn: equivalent on the board: while the latch is set Red_LED1 is solid whatever blink does, and the latch (SCR and latch_assert) clears only through the drain button wired to rst_n, which also resets the blink timebase, so the frozen count never reaches an output |  |
| 74 | 6 | missing_case | Outstanding strikes are shown solid while the converter is switching (the retry soft-start and the clean-run window) and blink only during the hiccup off-time, because the designer read 'working through a problem' as the hiccup itself | killed | a_red1_blinks_on_strikes |
| 75 | 6 | missing_case | Green_LED is updated only while the converter is switching and keeps its last value in S_OFF, S_HICCUP and S_LATCHED, instead of going dark whenever the converter is not switching | killed | a_green_shows_healthy_running |
| 76 | 6 | boundary | Strike blink is shown only while exactly one strike is outstanding, as if strike_level were a single strike flag rather than a count | killed | a_red1_blinks_on_strikes |
| 77 | 6 | sequencing | The strike blink takes the blink wave's next value (it looks ahead at the half-period terminal count) to 'make up for' Red_LED1's register stage, so the displayed pattern runs one clock ahead of the blink timebase | killed | a_red1_blinks_on_strikes |
| 78 | 7 | sequencing | Latched-trip solid indication waits until the supervisor has left the switching states, as if a latch only counted once the converter had stopped, so the CPLD's own trip in S_SS/S_RUN is not shown solid at once | killed | a_red1_solid_on_latch |
| 79 | 7 | missing_case | Undervoltage indicator is shown only while the converter is not switching, as if input UVLO only mattered once it was holding the converter off | killed | a_red3_follows_uvlo |
| 80 | 7 | missing_case | Live-fault mask on Green is applied only during soft-start, because the designer stretched the window-trip argument ('a fault takes the supervisor out of S_RUN on the next edge') to cover every fault in S_RUN | killed | a_green_shows_healthy_running |
| 81 | 7 | missing_case | Over-temperature is treated as a terminal latched trip and lights Red_LED1 solid, as if a thermal shutdown always fired the SCR | killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes |
| 82 | 7 | priority | The latched-trip solid indication gives way to a live over-temperature, as if a thermal latch were already explained by Red_LED2, so Red_LED1 is not solid while OTP is live | killed | a_red1_solid_on_latch |
| 83 | 7 | reset_init | Green_LED, once dark in S_RUN, is relit only by a new soft-start, as if 'running unfaulted' meant 'unfaulted since the last start' instead of 'no fault live now' | killed | a_green_shows_healthy_running |
| 84 | 7 | field | Over-temperature indicator is held lit after the board cools for as long as the SCR readback is set, to keep a thermal latch's cause on the panel, which mixes up the fault_cause history with the live condition | killed | a_red2_follows_otp |
| 85 | 7 | wrong_event | Once pgood_LED is lit, it stays lit through comparator dropouts for as long as the supervisor is in S_RUN. The designer assumed the supervisor's window trip would catch a real loss of regulation, so the LED goes dark only on leaving S_RUN instead of following the comparator. | killed | a_pgood_led_follows_pgood |
| 86 | 7 | reset_init | Red_LED2 (over-temperature) stays lit after OTP clears for as long as hiccup strikes are outstanding. The 'recently troubled' persistence meant for the Red_LED1 strike blink is applied to the thermal indicator as well, instead of showing only the live OTP condition. | killed | a_red2_follows_otp |
| 87 | 7 | missing_case | The strike blink is turned off whenever Green_LED is lit, so a board that is visibly running shows only one indicator. This breaks the header rule that Green and Red_LED1 are both lit during the clean-run window. | killed | a_red1_blinks_on_strikes |

Rejected by the gate in step 1 (1):

- Outstanding strikes are detected from the LSB of strike_level alone, so a level of 2 counts as no strikes - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 7 (1):

- Running indication takes 'running' from the power-good comparator instead of run_active, mixing up 'output in regulation' with 'converter switching' - **make lint already catches it: make lint: UNUSEDSIGNAL**

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `fault_LED.95.EDG.1` | posedge clk -> negedge clk | 9:survived 27:survived |  |
| `fault_LED.105.BDL.1` | empty the 2-statement body of the if at line 105 | 9:survived 25:killed 26:killed 27:killed | a_blink_timebase_clear_in_reset |
| `fault_LED.105.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 25:killed 27:killed | a_blink_timebase_clear_in_reset |
| `fault_LED.105.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances |
| `fault_LED.105.UOD.1` | drop the '!' before rst_n | 9:killed 27:killed | a_blink_timebase_clear_in_reset, a_blink_first_step_after_release +1 |
| `fault_LED.107.CST.1` | '0 -> '1 | 9:killed 27:killed | a_blink_timebase_clear_in_reset, a_blink_counter_in_range |
| `fault_LED.107.SDL.1` | delete 'blink_counter <= '0;' | 9:survived 25:killed 27:killed | a_blink_timebase_clear_in_reset |
| `fault_LED.108.CST.1` | 1'b0 -> 1'b1 | 9:survived 25:killed 27:killed | a_blink_timebase_clear_in_reset |
| `fault_LED.108.SDL.1` | delete 'blink <= 1'b0;' | 9:survived 25:killed 27:killed | a_blink_timebase_clear_in_reset |
| `fault_LED.112.AIM.11` | Blink terminal count is taken from the full blink period instead of the half-period, so each half of the square wave lasts the whole period | 9:killed 27:killed | a_blink_counter_in_range, a_blink_counter_wraps +2 |
| `fault_LED.112.AIM.38` | Blink timebase is held in reset through every soft-start so the retry's pattern 'starts on a fresh period', which freezes the blink phase for the whole of S_SS | 9:killed 27:killed | a_blink_toggles_on_wrap, a_blink_counter_advances |
| `fault_LED.112.AIM.46` | The half-period is halved a second time (as if LED_BLINK_HALF_CLKS were the full period), so the blink square wave toggles every quarter of the intended period and runs at 8 Hz | 9:killed 27:killed | a_blink_counter_advances, a_blink_stable_otherwise |
| `fault_LED.112.AOR.1` | - -> + | 9:killed 27:killed | a_blink_counter_in_range, a_blink_counter_wraps +3 |
| `fault_LED.112.BDL.1` | empty the 2-statement body of the if at line 112 | 9:killed 27:killed | a_blink_counter_wraps, a_blink_toggles_on_wrap |
| `fault_LED.112.CSK.1` | if (blink_counter == BLINK_W'(LED_BLINK_HALF_CLKS-1)) -> if (1'b0): never taken | 9:killed 27:killed | a_blink_counter_in_range, a_blink_counter_wraps +1 |
| `fault_LED.112.CSK.2` | if (blink_counter == BLINK_W'(LED_BLINK_HALF_CLKS-1)) -> if (1'b1): always taken | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances +1 |
| `fault_LED.112.CST.1` | 1 -> 0 | 9:killed 27:killed | a_blink_counter_in_range, a_blink_counter_wraps +3 |
| `fault_LED.112.CST.2` | 1 -> 2 | 9:killed 27:killed | a_blink_counter_advances, a_blink_stable_otherwise |
| `fault_LED.112.EDL.1` | delete the else branch at line 112 | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.112.ROR.1` | == -> != | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances +1 |
| `fault_LED.114.AIM.12` | Blink counter is reloaded to 1 instead of 0 at the half-period terminal count, so every half-period after the first is one clock short | 9:killed 27:killed | a_blink_counter_wraps |
| `fault_LED.114.AIM.2` | Blink counter is not reloaded at the half-period terminal count and wraps at 2^BLINK_W, so only the first half-period is the right length | 9:killed 27:killed | a_blink_counter_in_range, a_blink_counter_wraps |
| `fault_LED.114.CST.1` | '0 -> '1 | 9:killed 27:killed | a_blink_counter_in_range, a_blink_counter_wraps |
| `fault_LED.114.SDL.1` | delete 'blink_counter <= '0;' | 9:killed 27:killed | a_blink_counter_wraps |
| `fault_LED.115.AIM.29` | Blink is made a one-clock tick at each half-period terminal count instead of a square wave toggled there | 9:killed 27:killed | a_blink_stable_otherwise |
| `fault_LED.115.AIM.52` | Blink is toggled as the counter leaves zero, at the start of each half-period instead of at its terminal count, so the first half-period after reset lasts one clock | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_toggles_on_wrap +1 |
| `fault_LED.115.SDL.1` | delete 'blink <= ~blink;' | 9:killed 27:killed | a_blink_toggles_on_wrap |
| `fault_LED.115.STK.1` | blink stuck at all-zeros (was '~blink') | 9:killed 27:killed | a_blink_toggles_on_wrap |
| `fault_LED.115.STK.2` | blink stuck at all-ones (was '~blink') | 9:killed 27:killed | a_blink_toggles_on_wrap |
| `fault_LED.115.UOD.1` | drop the '~' before blink | 9:killed 27:killed | a_blink_toggles_on_wrap |
| `fault_LED.119.AIM.1` | Blink timebase is held in reset while no strikes are outstanding, so it is started by the first strike instead of running freely | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances |
| `fault_LED.119.AIM.39` | Blink phase is cleared to dark while no strikes are outstanding, so the timebase is no longer a free-running square wave and the first strike always starts on a dark half | 9:killed 27:killed | a_blink_stable_otherwise |
| `fault_LED.119.AIM.47` | Blink timebase only advances while strikes are outstanding and is frozen (not cleared) otherwise, so it is no longer free-running and keeps its phase from one strike episode to the next | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances |
| `fault_LED.119.AIM.53` | Blink timebase only counts while the converter is switching (S_SS or S_RUN), as if it shared the converter's enable, so it stops in S_OFF and S_HICCUP instead of running freely | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances |
| `fault_LED.119.AOR.1` | + -> - | 9:killed 27:killed | a_blink_counter_in_range, a_blink_first_step_after_release +1 |
| `fault_LED.119.CST.1` | 1'b1 -> 1'b0 | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances |
| `fault_LED.119.SDL.1` | delete 'blink_counter <= blink_counter + 1'b1;' | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances |
| `fault_LED.119.STK.1` | blink_counter stuck at all-zeros (was 'blink_counter + 1'b1') | 9:killed 27:killed | a_blink_first_step_after_release, a_blink_counter_advances |
| `fault_LED.119.STK.2` | blink_counter stuck at all-ones (was 'blink_counter + 1'b1') | 9:killed 27:killed | a_blink_counter_in_range, a_blink_first_step_after_release +1 |
| `fault_LED.119.VNG.1` | blink_counter inverted (was 'blink_counter + 1'b1') | 9:killed 27:killed | a_blink_counter_in_range, a_blink_first_step_after_release +1 |
| `fault_LED.141.AIM.20` | Green's fault summary reads the registered over-temperature and undervoltage indicators instead of the live OTP/UVLO conditions, so it uses values one clock old | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.AIM.26` | Green's fault summary takes the latch term from the Red_LED1 indicator instead of the live latch_state/latch_assert inputs | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.AIM.3` | Loss of power-good is treated as a live fault, which puts out the running indicator | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.AIM.43` | Green's fault summary leaves out OTP and UVLO, misapplying the window-trip argument that the supervisor leaves S_RUN on its own | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.AIM.44` | Green's fault summary leaves out the latch terms, as if Red_LED1 showing the latch made masking Green unnecessary | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.AIM.57` | Green's fault summary ignores input undervoltage during soft-start, treating an input sag under start-up inrush as expected rather than a live fault | 9:survived 25:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTD.1` | drop the term 'otp_state' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTD.2` | drop the term 'uvlo_state' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTD.3` | drop the term 'latch_state' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTD.4` | drop the term 'latch_assert' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTN.1` | negate the term 'otp_state' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTN.2` | negate the term 'uvlo_state' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTN.3` | negate the term 'latch_state' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.CTN.4` | negate the term 'latch_assert' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.LCR.1` | \|\| -> && | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.LCR.2` | \|\| -> && | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.LCR.3` | \|\| -> && | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.SDL.1` | delete 'currently_faulted = (otp_state \|\| uvlo_state \|\| latch_state ' | 9:lint 27:lint | make lint: UNDRIVEN |
| `fault_LED.141.SIB.1` | otp_state -> latch_state | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.SIB.2` | otp_state -> uvlo_state | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.SIB.3` | uvlo_state -> latch_state | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.SIB.4` | uvlo_state -> otp_state | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.SIB.5` | latch_state -> otp_state | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.SIB.6` | latch_state -> uvlo_state | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.SIB.7` | latch_assert -> latch_state | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.STK.1` | currently_faulted stuck at all-zeros (was '(otp_state \|\| uvlo_state \|\| latch_state ') | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.STK.2` | currently_faulted stuck at all-ones (was '(otp_state \|\| uvlo_state \|\| latch_state ') | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.141.VNG.1` | currently_faulted inverted (was '(otp_state \|\| uvlo_state \|\| latch_state ') | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.146.EDG.1` | posedge clk -> negedge clk | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.156.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.156.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.156.CST.1` | 1'b0 -> 1'b1 | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.156.SDL.1` | delete 'Green_LED <= 1'b0;' | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.156.UOD.1` | drop the '!' before rst_n | 9:killed 27:killed | a_green_shows_healthy_running, a_all_leds_dark_in_reset |
| `fault_LED.157.AIM.16` | Running indication additionally requires power-good, conflating 'switching' with 'in regulation', so Green stays dark through soft-start | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.35` | Running indication treats outstanding strikes as an active state, so Green stays lit through the hiccup off-time instead of going dark in S_HICCUP | 9:survived 25:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.4` | Green LED is turned off while strikes are outstanding, against the rule that Green and Red_LED1 are both lit during the clean-run window | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.42` | Parentheses lost around the active-state term, so the live-fault mask applies only to S_RUN and Green stays lit through soft-start whatever fault is live | 9:survived 25:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.56` | Green_LED blinks with the strike timebase during soft-start instead of being lit solid whenever the converter is switching unfaulted, the indicator map misremembered | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.63` | Running indication is held dark during a retry soft-start while strikes are outstanding, as if a retry were not yet 'running', though Green must be lit in S_SS and S_RUN whenever no fault is live | 9:survived 25:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.64` | While strikes are outstanding, Green_LED flashes in antiphase with the Red_LED1 strike blink instead of staying solid, because the designer read 'show both' as 'alternate them' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.75` | Green_LED is updated only while the converter is switching and keeps its last value in S_OFF, S_HICCUP and S_LATCHED, instead of going dark whenever the converter is not switching | 9:survived 25:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.80` | Live-fault mask on Green is applied only during soft-start, because the designer stretched the window-trip argument ('a fault takes the supervisor out of S_RUN on the next edge') to cover every fault in S_RUN | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.AIM.83` | Green_LED, once dark in S_RUN, is relit only by a new soft-start, as if 'running unfaulted' meant 'unfaulted since the last start' instead of 'no fault live now' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.CTD.1` | drop the term '(ss_active \|\| run_active)' | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.CTD.2` | drop the term 'ss_active' | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.CTD.3` | drop the term 'run_active' | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.CTD.4` | drop the term '!currently_faulted' | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.CTN.1` | negate the term '(ss_active \|\| run_active)' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.CTN.2` | negate the term 'ss_active' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.CTN.3` | negate the term 'run_active' | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.LCR.1` | \|\| -> && | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.LCR.2` | && -> \|\| | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.SDL.1` | delete 'Green_LED <= (ss_active \|\| run_active) && !currently_faulted' | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.SIB.1` | ss_active -> run_active | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.SIB.2` | run_active -> ss_active | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.STK.1` | Green_LED stuck at all-zeros (was '(ss_active \|\| run_active) && !currently_') | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.STK.2` | Green_LED stuck at all-ones (was '(ss_active \|\| run_active) && !currently_') | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.157.UOD.1` | drop the '!' before currently_faulted | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.157.VNG.1` | Green_LED inverted (was '(ss_active \|\| run_active) && !currently_') | 9:killed 27:killed | a_green_shows_healthy_running |
| `fault_LED.162.EDG.1` | posedge clk -> negedge clk | 9:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.170.AIM.58` | Power-good LED samples the comparator only while the converter is switching and holds its last reading otherwise, as if the comparator were meaningless with the converter off, instead of following it in every state | 9:survived 25:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.170.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.170.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.170.CST.1` | 1'b0 -> 1'b1 | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.170.SDL.1` | delete 'pgood_LED <= 1'b0;' | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.170.UOD.1` | drop the '!' before rst_n | 9:killed 27:killed | a_pgood_led_follows_pgood, a_all_leds_dark_in_reset |
| `fault_LED.171.AIM.10` | Power-good LED is gated by run_active, so it ignores the comparator in every state except S_RUN | 9:survived 25:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.17` | Power-good LED is masked by any live fault instead of following the comparator directly | 9:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.28` | Power-good LED latches on once regulation is first reached and is cleared only by reset, instead of following the comparator | 9:survived 25:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.32` | Power-good LED is held off while strikes are outstanding, as if regulation did not count until the board had earned its clear | 9:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.54` | Power-good LED is held dark during soft-start, as if the comparator could not be trusted until the ramp finishes, instead of following it in every state | 9:survived 25:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.59` | Power-good LED is also lit for the whole of S_RUN, on the belief that the supervisor only reaches S_RUN once the rail is in regulation, instead of following the comparator alone | 9:survived 25:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.67` | Power-good LED samples the comparator only at each blink half-period terminal count, to hide chatter, instead of following it on every clock | 9:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.72` | Power-good LED is held dark while the latch is set or being asserted, as if a board that has given up could not be in regulation, instead of following the comparator straight through | 9:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.AIM.85` | Once pgood_LED is lit, it stays lit through comparator dropouts for as long as the supervisor is in S_RUN. The designer assumed the supervisor's window trip would catch a real loss of regulation, so the LED goes dark only on leaving S_RUN instead of following the comparator. | 9:survived 25:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.171.SDL.1` | delete 'pgood_LED <= pgood;' | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.171.STK.1` | pgood_LED stuck at all-zeros (was 'pgood') | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.171.STK.2` | pgood_LED stuck at all-ones (was 'pgood') | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.171.VNG.1` | pgood_LED inverted (was 'pgood') | 9:killed 27:killed | a_pgood_led_follows_pgood |
| `fault_LED.176.EDG.1` | posedge clk -> negedge clk | 9:killed 27:killed | a_red1_blinks_on_strikes, a_red1_solid_on_latch +1 |
| `fault_LED.197.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 25:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.197.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 27:killed | a_red1_blinks_on_strikes, a_red1_solid_on_latch |
| `fault_LED.197.CST.1` | 1'b0 -> 1'b1 | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.197.SDL.1` | delete 'Red_LED1 <= 1'b0;' | 9:survived 25:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.197.UOD.1` | drop the '!' before rst_n | 9:killed 27:killed | a_red1_blinks_on_strikes, a_red1_solid_on_latch |
| `fault_LED.199.AIM.13` | Red_LED1 solid indication is driven by any live fault instead of only a latched trip | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes |
| `fault_LED.199.AIM.14` | Strike level at its maximum is treated as a latched trip and shown solid instead of blinking | 9:survived 25:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.199.AIM.25` | Red_LED1 patterns swapped: a latched trip blinks and outstanding strikes show solid, the indicator map misremembered | 9:killed 27:killed | a_red1_blinks_on_strikes, a_red1_solid_on_latch |
| `fault_LED.199.AIM.37` | The CPLD's own trip into the latch is shown blinking until the SCR readback confirms it, instead of solid from the moment latch_assert rises | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.AIM.5` | Strike blink outranks the latched-trip solid indication | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.AIM.55` | Latched-trip solid indication is shown only while strikes are outstanding, misreading 'after a latch strike_level stays non-zero' as 'every latch comes with strikes', so a latch tripped by the hardware OVP path with no hiccup history is not shown | 9:survived 25:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.AIM.70` | Latched-trip solid indication is made sticky until reset (the SCR 'cannot be un-tripped'), so once Red_LED1 is lit with no strikes outstanding it never clears from the latch inputs | 9:survived 25:killed 27:killed | a_red1_dark_when_clean |
| `fault_LED.199.AIM.78` | Latched-trip solid indication waits until the supervisor has left the switching states, as if a latch only counted once the converter had stopped, so the CPLD's own trip in S_SS/S_RUN is not shown solid at once | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.AIM.81` | Over-temperature is treated as a terminal latched trip and lights Red_LED1 solid, as if a thermal shutdown always fired the SCR | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes |
| `fault_LED.199.AIM.82` | The latched-trip solid indication gives way to a live over-temperature, as if a thermal latch were already explained by Red_LED2, so Red_LED1 is not solid while OTP is live | 9:survived 25:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.CND.1` | if (latch_state \|\| latch_assert) -> if (!(...)) | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes +1 |
| `fault_LED.199.CSK.1` | if (latch_state \|\| latch_assert) -> if (1'b0): never taken | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.CSK.2` | if (latch_state \|\| latch_assert) -> if (1'b1): always taken | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes |
| `fault_LED.199.CST.1` | 1'b1 -> 1'b0 | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.CTD.1` | drop the term 'latch_state' | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.CTD.2` | drop the term 'latch_assert' | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.CTN.1` | negate the term 'latch_state' | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes +1 |
| `fault_LED.199.CTN.2` | negate the term 'latch_assert' | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes +1 |
| `fault_LED.199.EDL.1` | delete the else branch at line 199 | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.199.LCR.1` | \|\| -> && | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.SDL.1` | delete 'Red_LED1 <= 1'b1;' | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.199.SIB.1` | latch_state -> otp_state | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_solid_on_latch +1 |
| `fault_LED.199.SIB.2` | latch_state -> uvlo_state | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_solid_on_latch +1 |
| `fault_LED.199.SIB.3` | latch_assert -> latch_state | 9:killed 27:killed | a_red1_solid_on_latch |
| `fault_LED.201.AIM.15` | Strike blink is suppressed while an OTP or UVLO fault is live, though strikes are still outstanding | 9:survived 25:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.21` | Strike blink starts only from the second outstanding strike, as if strike_level counted from one hiccup before the first | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.22` | Strike blink is also shown during every soft-start, treating a normal start-up like recovery from a fault | 9:killed 27:killed | a_red1_dark_when_clean |
| `fault_LED.201.AIM.30` | Strike blink is shown only while the converter is switching, so Red_LED1 goes dark during the hiccup off-time though strikes are outstanding | 9:survived 25:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.31` | Strike blink stops once the rail is back in regulation, as if power-good meant the strikes were resolved, instead of lasting until clean_run_target clears them | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.51` | Strike blink is taken from the half-period counter's MSB instead of from the toggled blink square wave, so the pattern repeats every half-period with an uneven duty cycle | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.6` | Strike blink is shown only while the converter is not switching, not for the whole time strikes are outstanding | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.60` | Outstanding strikes are shown solid while the converter is not switching (hiccup off-time, S_OFF) and blink only during the retry and run, so Red_LED1 looks like a latched trip during every hiccup | 9:survived 25:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.68` | Strike blink stops as soon as the supervisor re-enters S_RUN, as if a successful retry ended the strikes, instead of lasting through the clean-run window until clean_run_target clears strike_level | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.74` | Outstanding strikes are shown solid while the converter is switching (the retry soft-start and the clean-run window) and blink only during the hiccup off-time, because the designer read 'working through a problem' as the hiccup itself | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.76` | Strike blink is shown only while exactly one strike is outstanding, as if strike_level were a single strike flag rather than a count | 9:survived 25:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.77` | The strike blink takes the blink wave's next value (it looks ahead at the half-period terminal count) to 'make up for' Red_LED1's register stage, so the displayed pattern runs one clock ahead of the blink timebase | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.AIM.87` | The strike blink is turned off whenever Green_LED is lit, so a board that is visibly running shows only one indicator. This breaks the header rule that Green and Red_LED1 are both lit during the clean-run window. | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.CSK.1` | if (strike_level != '0) -> if (1'b0): never taken | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.201.CSK.2` | if (strike_level != '0) -> if (1'b1): always taken | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.201.CST.1` | '0 -> '1 | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes |
| `fault_LED.201.EDL.1` | delete the else branch at line 201 | 9:lint 27:lint | make lint: UNUSEDSIGNAL |
| `fault_LED.201.ROR.1` | != -> == | 9:killed 27:killed | a_red1_dark_when_clean, a_red1_blinks_on_strikes |
| `fault_LED.201.SDL.1` | delete 'Red_LED1 <= blink;' | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.STK.1` | Red_LED1 stuck at all-zeros (was 'blink') | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.STK.2` | Red_LED1 stuck at all-ones (was 'blink') | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.201.VNG.1` | Red_LED1 inverted (was 'blink') | 9:killed 27:killed | a_red1_blinks_on_strikes |
| `fault_LED.203.AIM.62` | When strikes clear, Red_LED1 stays lit to the end of the current lit blink half-period, to 'finish the pattern cleanly', instead of going dark on the next clock | 9:survived 25:killed 27:killed | a_red1_dark_when_clean |
| `fault_LED.203.AIM.7` | Red_LED1 holds its last value when neither a latch nor strikes are present, instead of being cleared | 9:survived 25:killed 27:killed | a_red1_dark_when_clean |
| `fault_LED.203.CST.1` | 1'b0 -> 1'b1 | 9:killed 27:killed | a_red1_dark_when_clean |
| `fault_LED.203.SDL.1` | delete 'Red_LED1 <= 1'b0;' | 9:survived 25:killed 27:killed | a_red1_dark_when_clean |
| `fault_LED.208.EDG.1` | posedge clk -> negedge clk | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.217.AIM.49` | Over-temperature indicator is cleared only when the converter is back in S_RUN, treating it as a thermal-shutdown history to keep until restart, instead of showing the live OTP condition | 9:survived 25:killed 27:killed | a_red2_follows_otp |
| `fault_LED.217.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 25:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.217.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.217.CST.1` | 1'b0 -> 1'b1 | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.217.SDL.1` | delete 'Red_LED2 <= 1'b0;' | 9:survived 25:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.217.UOD.1` | drop the '!' before rst_n | 9:killed 27:killed | a_red2_follows_otp, a_all_leds_dark_in_reset |
| `fault_LED.218.AIM.18` | Over-temperature indicator is shown only once the converter has left S_RUN, not for the whole time OTP is live | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.23` | Over-temperature indicator is also lit by the SCR latch readback, as if every latched trip were thermal | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.36` | Over-temperature indicator blinks with the strike timebase instead of being lit solid, the indicator map misremembered | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.40` | Over-temperature indicator is suppressed while input undervoltage is live, as if UVLO outranked OTP on the panel, when the two indicators are meant to be independent | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.45` | Over-temperature indicator is suppressed while the latch is set, as if the latched-trip display outranked every other red indicator | 9:survived 25:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.48` | Over-temperature indicator is shown only while the converter is soft-starting or running, so an OTP that holds the converter off in S_OFF or S_HICCUP leaves Red_LED2 dark | 9:survived 25:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.65` | Over-temperature indicator is driven by the coarse any-fault summary instead of the OTP condition alone | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.71` | Over-temperature indicator is updated only at each blink half-period terminal count, to keep it in step with the panel blink, instead of following the live OTP condition on every clock | 9:survived 25:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.8` | Over-temperature indicator is made sticky until reset, like a fault_cause history bit, instead of showing the live condition | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.84` | Over-temperature indicator is held lit after the board cools for as long as the SCR readback is set, to keep a thermal latch's cause on the panel, which mixes up the fault_cause history with the live condition | 9:survived 25:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.AIM.86` | Red_LED2 (over-temperature) stays lit after OTP clears for as long as hiccup strikes are outstanding. The 'recently troubled' persistence meant for the Red_LED1 strike blink is applied to the thermal indicator as well, instead of showing only the live OTP condition. | 9:survived 25:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.SDL.1` | delete 'Red_LED2 <= otp_state;' | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.SIB.1` | otp_state -> latch_state | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.SIB.2` | otp_state -> uvlo_state | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.STK.1` | Red_LED2 stuck at all-zeros (was 'otp_state') | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.STK.2` | Red_LED2 stuck at all-ones (was 'otp_state') | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.218.VNG.1` | Red_LED2 inverted (was 'otp_state') | 9:killed 27:killed | a_red2_follows_otp |
| `fault_LED.223.EDG.1` | posedge clk -> negedge clk | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.232.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 9:survived 25:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.232.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.232.CST.1` | 1'b0 -> 1'b1 | 9:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.232.SDL.1` | delete 'Red_LED3 <= 1'b0;' | 9:survived 25:killed 27:killed | a_all_leds_dark_in_reset |
| `fault_LED.232.UOD.1` | drop the '!' before rst_n | 9:killed 27:killed | a_red3_follows_uvlo, a_all_leds_dark_in_reset |
| `fault_LED.233.AIM.19` | Undervoltage indicator is driven by the coarse any-fault summary instead of the UVLO condition alone | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.24` | Undervoltage indicator is suppressed while the latch is set, as if the latched-trip display outranked it the way it outranks the strike blink | 9:survived 25:killed 26:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.27` | Undervoltage indicator is masked during soft-start, as if an input sag during start-up inrush were expected and not worth showing | 9:survived 25:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.33` | Undervoltage indicator is shown only while the converter is soft-starting or running, so the case UVLO most often produces - a converter held off in S_OFF - is left dark | 9:survived 25:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.34` | Undervoltage indicator is also lit by loss of output power-good, confusing input undervoltage with an output rail out of regulation | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.41` | Undervoltage indicator is stretched until the converter is running again, as though the UVLO comparator needed stretching, instead of showing the live condition | 9:survived 25:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.50` | Undervoltage indicator is made a brown-out history bit, set by UVLO and cleared only by reset, instead of following the live input-undervoltage condition | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.61` | Undervoltage indicator blinks with the strike timebase instead of being lit solid while input UVLO is live, the indicator map misremembered | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.66` | Undervoltage indicator is also lit by the SCR latch readback, as if a latched board had lost its input | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.69` | Undervoltage indicator is suppressed while the output is in regulation, as if an input UVLO with the rail still good had to be a comparator glitch | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.79` | Undervoltage indicator is shown only while the converter is not switching, as if input UVLO only mattered once it was holding the converter off | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.AIM.9` | Undervoltage indicator is chained after over-temperature and suppressed while OTP is live, instead of being independent | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.SDL.1` | delete 'Red_LED3 <= uvlo_state;' | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.SIB.1` | uvlo_state -> latch_state | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.SIB.2` | uvlo_state -> otp_state | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.STK.1` | Red_LED3 stuck at all-zeros (was 'uvlo_state') | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.STK.2` | Red_LED3 stuck at all-ones (was 'uvlo_state') | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.233.VNG.1` | Red_LED3 inverted (was 'uvlo_state') | 9:killed 27:killed | a_red3_follows_uvlo |
| `fault_LED.111.AIM.73` | Blink timebase is frozen while the latch is set, on the reasoning that the solid latched indication masks the blink anyway, so it no longer runs freely | not run (withdrawn at step 8) |  |
