# hiccup_timer

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model (11 clauses). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| hiccup_timer.R001 | assertion | active | Cool-down timer for the hiccup state. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| hiccup_timer.R002 | assertion | active | Holds the gate driver off for a duration that doubles with each strike | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| hiccup_timer.R003 | none | active | so a fault that keeps recurring is given progressively longer to clear before the next ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| hiccup_timer.R004 | assertion | active | Asserts hiccup_done when the interval has elapsed | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| hiccup_timer.R005 | cross_module | active | which is what releases the supervisor from S_HICCUP back to S_SS. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| hiccup_timer.R006 | static | active | width of the strike level input | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| hiccup_timer.R007 | static | active | width of the cool-down counter, sized for the longest interval | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| hiccup_timer.R008 | assertion | active | high only while the supervisor is in S_HICCUP | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| hiccup_timer.R009 | assertion | active | strikes accumulated so far | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| hiccup_timer.R010 | assertion | active | cool-down for strike level 0 | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| hiccup_timer.R011 | assertion | active | cool-down interval has elapsed | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |

## Requirement detail

### hiccup_timer.R001

`description` - functional, verify by assertion (shadow status modelled)

> Cool-down timer for the hiccup state.

Aliases: `shadow:2026-12-21_shadow_model:C1`, `shadow:2026-12-17_shadow_model_2:C1`
Shadow model: 2026-12-21_shadow_model - modelled; contract at 85a4325; 4 seeds x 4000 clocks, 14221 values compared; 0 divergences

### hiccup_timer.R002

`description` - functional, verify by assertion (shadow status modelled)

> Holds the gate driver off for a duration that doubles with each strike

Aliases: `shadow:2026-12-21_shadow_model:C2`, `shadow:2026-12-17_shadow_model_2:C2`
Shadow model: 2026-12-21_shadow_model - modelled; contract at 85a4325; 4 seeds x 4000 clocks, 14221 values compared; 0 divergences

### hiccup_timer.R003

`description` - informative, verify by none (shadow not_modelled: The reason for the doubling; nothing further at the ports.)

> so a fault that keeps recurring is given progressively longer to clear before the next retry.

Aliases: `shadow:2026-12-21_shadow_model:C3`, `shadow:2026-12-17_shadow_model_2:C3`

### hiccup_timer.R004

`description` - functional, verify by assertion (shadow status modelled)

> Asserts hiccup_done when the interval has elapsed

Aliases: `shadow:2026-12-21_shadow_model:C4`, `shadow:2026-12-17_shadow_model_2:C4`
Shadow model: 2026-12-21_shadow_model - modelled; contract at 85a4325; 4 seeds x 4000 clocks, 14221 values compared; 0 divergences

### hiccup_timer.R005

`description` - functional, verify by cross_module (shadow not_modelled: What the supervisor does with hiccup_done; outside this module.)

> which is what releases the supervisor from S_HICCUP back to S_SS.

Aliases: `shadow:2026-12-21_shadow_model:C5`, `shadow:2026-12-17_shadow_model_2:C5`

### hiccup_timer.R006

`param:STRIKE_W` - parameter, verify by static (shadow not_modelled: An elaboration fact; the model takes strike_level as the number the harness give)

> width of the strike level input

Aliases: `shadow:2026-12-21_shadow_model:C6`, `shadow:2026-12-17_shadow_model_2:C6`

### hiccup_timer.R007

`param:TIMER_W` - parameter, verify by static (shadow not_modelled: An elaboration fact; the model's count is unbounded, which agrees with a counter)

> width of the cool-down counter, sized for the longest interval

Aliases: `shadow:2026-12-21_shadow_model:C7`, `shadow:2026-12-17_shadow_model_2:C7`

### hiccup_timer.R008

`port:hiccup_active` - interface, verify by assertion (shadow status modelled)

> high only while the supervisor is in S_HICCUP

Aliases: `shadow:2026-12-21_shadow_model:C8`, `shadow:2026-12-17_shadow_model_2:C8`
Shadow model: 2026-12-21_shadow_model - modelled; contract at 85a4325; 4 seeds x 4000 clocks, 14221 values compared; 0 divergences

### hiccup_timer.R009

`port:strike_level` - interface, verify by assertion (shadow status modelled)

> strikes accumulated so far

Aliases: `shadow:2026-12-21_shadow_model:C9`, `shadow:2026-12-17_shadow_model_2:C9`
Shadow model: 2026-12-21_shadow_model - modelled; contract at 85a4325; 4 seeds x 4000 clocks, 14221 values compared; 0 divergences

### hiccup_timer.R010

`port:base_clks` - interface, verify by assertion (shadow status modelled)

> cool-down for strike level 0

Aliases: `shadow:2026-12-21_shadow_model:C10`, `shadow:2026-12-17_shadow_model_2:C10`
Shadow model: 2026-12-21_shadow_model - modelled; contract at 85a4325; 4 seeds x 4000 clocks, 14221 values compared; 0 divergences

### hiccup_timer.R011

`port:hiccup_done` - interface, verify by assertion (shadow status modelled)

> cool-down interval has elapsed

Aliases: `shadow:2026-12-21_shadow_model:C11`, `shadow:2026-12-17_shadow_model_2:C11`
Shadow model: 2026-12-21_shadow_model - modelled; contract at 85a4325; 4 seeds x 4000 clocks, 14221 values compared; 0 divergences

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_contract_base_legal` | assertion | handwritten |  | 0 | **none** |
| `a_contract_interval_fits` | assertion | handwritten |  | 1 | **none** |
| `a_contract_strike_settles` | assertion | handwritten |  | 3 | **none** |
| `a_done_cleared_outside` | assertion | handwritten |  | 7 | **none** |
| `a_done_held` | assertion | handwritten |  | 2 | **none** |
| `a_done_not_early` | assertion | handwritten |  | 26 | **none** |
| `a_done_on_time` | assertion | handwritten |  | 20 | **none** |
| `a_reset_done_low` | assertion | handwritten |  | 4 | **none** |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 4 | **none** |
| `c_done_cleared_outside` | cover | handwritten | 9 |  | **none** |
| `c_done_held` | cover | handwritten | 100001 |  | **none** |
| `c_done_on_time` | cover | handwritten | 10 |  | **none** |
| `c_done_rises_level0` | cover | handwritten | 2 |  | **none** |
| `c_done_rises_level1` | cover | handwritten | 4 |  | **none** |
| `c_done_rises_level2` | cover | handwritten | 1 |  | **none** |
| `c_done_rises_level3` | cover | handwritten | 2 |  | **none** |
| `c_interval_at_top` | cover | handwritten | 69 |  | **none** |
| `c_left_before_done` | cover | handwritten | 11 |  | **none** |
| `c_one_clock_hiccup` | cover | handwritten | 1 |  | **none** |
| `c_quick_reentry` | cover | handwritten | 1 |  | **none** |
| `c_reset_done_low` | cover | handwritten | 9 |  | **none** |
| `c_reset_mid_cooldown` | cover | handwritten | 6 |  | **none** |
| `c_reset_values_after_pulse` | cover | trace_mined | 3 |  | **none** |
