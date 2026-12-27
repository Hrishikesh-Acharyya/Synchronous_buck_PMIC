# fault_LED

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_6 (21 clauses); 1 mine_traces runs (1 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| fault_LED.R001 | assertion | active | Drives the front-panel indicators. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R002 | assertion | active | Shows what is wrong RIGHT NOW, which is a different question from the one fault_cause a... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R003 | assertion | active | Green_LED solid while the converter is running unfaulted | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R004 | assertion | active | Note: running means S_SS or S_RUN (ss_active or run_active), with no OTP, UVLO, latch_s... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R005 | assertion | active | pgood_LED follows the power-good comparator | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R006 | assertion | active | Red_LED1 solid on a latched trip, blinking while strikes are outstanding | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R007 | assertion | active | Note: the blink timebase is free-running from reset and starts low; the blink on Red_LE... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R008 | assertion | active | Red_LED2 over-temperature | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R009 | assertion | active | Red_LED3 input undervoltage | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R010 | assertion | active | Green and Red_LED1 are both lit during the clean-run window: the board genuinely is run... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R011 | cross_module | active | Status only. Drives no control path and takes no part in any protection decision; remov... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_LED.R012 | assertion | active | LED_BLINK_HALF_CLKS: half the blink period, giving a 4 Hz blink. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R013 | none | active | Sized against the clean-run window rather than chosen for looks: strikes clear after cl... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_LED.R014 | static | active | A parameter rather than a localparam so simulation can override it: at 6.25 M clocks on... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_LED.R015 | static | active | BLINK_W: derived from the half-period rather than taken independently, so an override c... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_LED.R016 | assertion | active | strike_level: hiccup strikes outstanding; non-zero from the first hiccup entry until cl... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R017 | assertion | active | running, no fault present | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R018 | assertion | active | output rail in regulation | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R019 | assertion | active | latched trip (solid) or strikes outstanding (blink) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R020 | assertion | active | over-temperature | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.R021 | assertion | active | input undervoltage | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_LED.D001 | assertion | active | BLINK TIMEBASE, FIRST STEP OUT OF RESET. On the edge after the first edge that samples ... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (14/14) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### fault_LED.R001

`description` - functional, verify by assertion (shadow status modelled)

> Drives the front-panel indicators.

Aliases: `shadow:2026-12-21_shadow_model_6:C1`, `shadow:2026-12-18_shadow_model_2:C1`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R002

`description` - functional, verify by assertion (shadow status modelled)

> Shows what is wrong RIGHT NOW, which is a different question from the one fault_cause answers.

Aliases: `shadow:2026-12-21_shadow_model_6:C2`, `shadow:2026-12-18_shadow_model_2:C2`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R003

`description` - functional, verify by assertion (shadow status modelled)

> Green_LED solid while the converter is running unfaulted

Aliases: `shadow:2026-12-21_shadow_model_6:C3`, `shadow:2026-12-18_shadow_model_2:C3`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R004

`description` - functional, verify by assertion (shadow status modelled)

> Note: running means S_SS or S_RUN (ss_active or run_active), with no OTP, UVLO, latch_state or latch_assert.

Aliases: `shadow:2026-12-21_shadow_model_6:C4`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R005

`description` - functional, verify by assertion (shadow status modelled)

> pgood_LED follows the power-good comparator

Aliases: `shadow:2026-12-21_shadow_model_6:C5`, `shadow:2026-12-18_shadow_model_2:C4`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R006

`description` - functional, verify by assertion (shadow status modelled)

> Red_LED1 solid on a latched trip, blinking while strikes are outstanding

Aliases: `shadow:2026-12-21_shadow_model_6:C6`, `shadow:2026-12-18_shadow_model_2:C5`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R007

`description` - functional, verify by assertion (shadow status modelled)

> Note: the blink timebase is free-running from reset and starts low; the blink on Red_LED1 rises on the (LED_BLINK_HALF_CLKS+1)-th clock edge that samples rst_n high, then toggles every LED_BLINK_HALF_CLKS clocks.

Aliases: `shadow:2026-12-21_shadow_model_6:C7`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R008

`description` - functional, verify by assertion (shadow status modelled)

> Red_LED2 over-temperature

Aliases: `shadow:2026-12-21_shadow_model_6:C8`, `shadow:2026-12-18_shadow_model_2:C6`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R009

`description` - functional, verify by assertion (shadow status modelled)

> Red_LED3 input undervoltage

Aliases: `shadow:2026-12-21_shadow_model_6:C9`, `shadow:2026-12-18_shadow_model_2:C7`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R010

`description` - functional, verify by assertion (shadow status modelled)

> Green and Red_LED1 are both lit during the clean-run window: the board genuinely is running while strikes are still outstanding, and showing both is more informative than suppressing either.

Aliases: `shadow:2026-12-21_shadow_model_6:C10`, `shadow:2026-12-18_shadow_model_2:C8`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R011

`description` - functional, verify by cross_module (shadow not_modelled: A system-level statement; the module has only LED outputs.)

> Status only. Drives no control path and takes no part in any protection decision; removing this module leaves the converter functionally identical.

Aliases: `shadow:2026-12-21_shadow_model_6:C11`, `shadow:2026-12-18_shadow_model_2:C9`

### fault_LED.R012

`param:LED_BLINK_HALF_CLKS` - parameter, verify by assertion (shadow status modelled)

> LED_BLINK_HALF_CLKS: half the blink period, giving a 4 Hz blink.

Aliases: `shadow:2026-12-21_shadow_model_6:C12`, `shadow:2026-12-18_shadow_model_2:C10`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R013

`param:LED_BLINK_HALF_CLKS` - informative, verify by none (shadow not_modelled: Rationale for the value.)

> Sized against the clean-run window rather than chosen for looks: strikes clear after clean_run_target cycles, about 1 s at the switching frequency, so a slower blink would show only one or two cycles on a board that recovers - which reads as a glitch rather than a pattern.

Aliases: `shadow:2026-12-21_shadow_model_6:C13`

### fault_LED.R014

`param:LED_BLINK_HALF_CLKS` - parameter, verify by static (shadow not_modelled: Elaboration fact; the override is taken from the parameters.)

> A parameter rather than a localparam so simulation can override it: at 6.25 M clocks one blink edge is 125 ms of simulated time and no property about the timebase is reachable.

Aliases: `shadow:2026-12-21_shadow_model_6:C14`

### fault_LED.R015

`param:BLINK_W` - parameter, verify by static (shadow not_modelled: Elaboration fact: a counter width, not visible at the ports.)

> BLINK_W: derived from the half-period rather than taken independently, so an override cannot leave the two disagreeing.

Aliases: `shadow:2026-12-21_shadow_model_6:C15`, `shadow:2026-12-18_shadow_model_2:C11`

### fault_LED.R016

`port:strike_level` - interface, verify by assertion (shadow status modelled)

> strike_level: hiccup strikes outstanding; non-zero from the first hiccup entry until clean_run_target fault-free cycles clear it

Aliases: `shadow:2026-12-21_shadow_model_6:C16`, `shadow:2026-12-18_shadow_model_2:C12`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R017

`port:Green_LED` - interface, verify by assertion (shadow status modelled)

> running, no fault present

Aliases: `shadow:2026-12-21_shadow_model_6:C17`, `shadow:2026-12-18_shadow_model_2:C13`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R018

`port:pgood_LED` - interface, verify by assertion (shadow status modelled)

> output rail in regulation

Aliases: `shadow:2026-12-21_shadow_model_6:C18`, `shadow:2026-12-18_shadow_model_2:C14`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R019

`port:Red_LED1` - interface, verify by assertion (shadow status modelled)

> latched trip (solid) or strikes outstanding (blink)

Aliases: `shadow:2026-12-21_shadow_model_6:C19`, `shadow:2026-12-18_shadow_model_2:C15`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R020

`port:Red_LED2` - interface, verify by assertion (shadow status modelled)

> over-temperature

Aliases: `shadow:2026-12-21_shadow_model_6:C20`, `shadow:2026-12-18_shadow_model_2:C16`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.R021

`port:Red_LED3` - interface, verify by assertion (shadow status modelled)

> input undervoltage

Aliases: `shadow:2026-12-21_shadow_model_6:C21`, `shadow:2026-12-18_shadow_model_2:C17`
Shadow model: 2026-12-21_shadow_model_6 - modelled; contract at 6863876; 4 seeds x 4000 clocks, 78595 values compared; 0 divergences

### fault_LED.D001

`mined:2026-12-21_mine_traces_16:M13` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> BLINK TIMEBASE, FIRST STEP OUT OF RESET. On the edge after the first edge that samples rst_n high, the counter and blink have moved exactly as groups 7 and 8 require of every other step: the counter by one below BLINK_MAX and to zero at it, blink held below BLINK_MAX and inverted at it. Groups 7 and 8 start their antecedents with $past(rst_n), so the attempt on the first edge after a release never fires and this one step was checked by nothing. With group 9 (counter and blink clear in reset) it gives the header's promise that the blink starts low and rises on the (LED_BLINK_HALF_CLKS+1)-th edge that samples rst_n high, for any LED_BLINK_HALF_CLKS.

Aliases: `mined:2026-12-21_mine_traces_16:M13`
Assertions (imported, unconfirmed unless marked): `fault_LED_sva:a_blink_first_step_after_release`
Covers: `fault_LED_sva:c_blink_first_step_after_release` 4
Tests: tb:fault_LED_tb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_all_leds_dark_in_reset` | assertion | handwritten |  | 19 | **none** |
| `a_blink_counter_advances` | assertion | handwritten |  | 18 | **none** |
| `a_blink_counter_in_range` | assertion | handwritten |  | 10 | **none** |
| `a_blink_counter_wraps` | assertion | handwritten |  | 9 | **none** |
| `a_blink_first_step_after_release` | assertion | trace_mined |  | 14 |  (fault_LED.D001) |
| `a_blink_stable_otherwise` | assertion | handwritten |  | 10 | **none** |
| `a_blink_timebase_clear_in_reset` | assertion | gap_closure |  | 7 | **none** |
| `a_blink_toggles_on_wrap` | assertion | handwritten |  | 11 | **none** |
| `a_green_shows_healthy_running` | assertion | handwritten |  | 47 | **none** |
| `a_pgood_led_follows_pgood` | assertion | handwritten |  | 14 | **none** |
| `a_red1_blinks_on_strikes` | assertion | handwritten |  | 31 | **none** |
| `a_red1_dark_when_clean` | assertion | handwritten |  | 17 | **none** |
| `a_red1_solid_on_latch` | assertion | handwritten |  | 21 | **none** |
| `a_red2_follows_otp` | assertion | handwritten |  | 21 | **none** |
| `a_red3_follows_uvlo` | assertion | handwritten |  | 21 | **none** |
| `c_all_leds_dark_in_reset` | cover | handwritten | 12 |  | **none** |
| `c_blink_counter_at_max` | cover | handwritten | 107 |  | **none** |
| `c_blink_first_step_after_release` | cover | trace_mined | 4 |  |  (fault_LED.D001) |
| `c_blink_high` | cover | handwritten | 214 |  | **none** |
| `c_blink_low` | cover | handwritten | 220 |  | **none** |
| `c_blink_timebase_clear_in_reset` | cover | gap_closure | 3 |  | **none** |
| `c_green_dark_on_fault` | cover | handwritten | 125 |  | **none** |
| `c_green_lit` | cover | handwritten | 198 |  | **none** |
| `c_pgood_led_lit` | cover | handwritten | 265 |  | **none** |
| `c_red1_blinks_on_strikes` | cover | handwritten | 155 |  | **none** |
| `c_red1_dark_when_clean` | cover | handwritten | 214 |  | **none** |
| `c_red1_solid_on_latch` | cover | handwritten | 24 |  | **none** |
| `c_red2_lit` | cover | handwritten | 82 |  | **none** |
| `c_red3_lit` | cover | handwritten | 66 |  | **none** |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `fault_LED.95.EDG.1` | accepted | **none** |
