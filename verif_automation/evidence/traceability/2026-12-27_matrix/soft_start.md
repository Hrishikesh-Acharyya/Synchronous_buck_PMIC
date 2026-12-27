# soft_start

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_5 (17 clauses). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| soft_start.R001 | assertion | active | Generates the ramping on-time count ceiling used during soft start. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R002 | assertion | active | Counts switching cycles of the incoming PWM and widens max_on_counts by one clk count e... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R003 | assertion | active | The ceiling is held through S_RUN as a digital backstop sitting above the 70% analog du... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R004 | assertion | active | A max_on_limit lowered during S_RUN is therefore applied at the next ramp, not under th... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R005 | assertion | active | The ceiling widens on every cycles_per_step-th pwm_sync falling edge counted from the f... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R006 | assertion | active | cycles_per_step changes only in S_OFF (reg_file), and S_SS is entered only from S_OFF o... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R007 | assertion | active | SS_done is held with the ceiling through S_RUN; in reset and in any state other than S_... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R008 | assertion | active | A max_on_limit lowered below the ceiling during S_SS clamps it and ends the ramp. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R009 | assertion | active | MIN_ON_COUNTS: starting on-time ceiling in clk counts | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R010 | assertion | active | ON_TIME_W: width of the on-time ceiling bus | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R011 | assertion | active | synchronised raw PWM from the analog modulator | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R012 | assertion | active | high only while the supervisor is in S_SS | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R013 | assertion | active | high only while the supervisor is in S_RUN | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R014 | assertion | active | switching cycles held at each ceiling before widening | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R015 | assertion | active | final target, from reg_file | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R016 | assertion | active | on-time ceiling count handed to pwm_mask | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| soft_start.R017 | assertion | active | ramp has reached MAX_ON_COUNTS | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |

## Requirement detail

### soft_start.R001

`description` - functional, verify by assertion (shadow status modelled)

> Generates the ramping on-time count ceiling used during soft start.

Aliases: `shadow:2026-12-21_shadow_model_5:C1`, `shadow:2026-12-17_shadow_model_4:C1`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R002

`description` - functional, verify by assertion (shadow status modelled)

> Counts switching cycles of the incoming PWM and widens max_on_counts by one clk count every cycles_per_step cycles, from MIN_ON_COUNTS up to max_on_limit, then asserts SS_done.

Aliases: `shadow:2026-12-21_shadow_model_5:C2`, `shadow:2026-12-17_shadow_model_4:C2`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R003

`description` - functional, verify by assertion (shadow status modelled)

> The ceiling is held through S_RUN as a digital backstop sitting above the 70% analog duty clamp, and resets to the floor in any other state so that a hiccup retry always re-ramps.

Aliases: `shadow:2026-12-21_shadow_model_5:C3`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R004

`description` - functional, verify by assertion (shadow status modelled)

> A max_on_limit lowered during S_RUN is therefore applied at the next ramp, not under the running loop; the held ceiling passed reg_file's downward-only clamp when it was reached, so it is never above the safe maximum.

Aliases: `shadow:2026-12-21_shadow_model_5:C4`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R005

`description` - functional, verify by assertion (shadow status modelled)

> The ceiling widens on every cycles_per_step-th pwm_sync falling edge counted from the first clock of S_SS, so the partial first cycle counts toward the first step.

Aliases: `shadow:2026-12-21_shadow_model_5:C5`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R006

`description` - functional, verify by assertion (shadow status modelled)

> cycles_per_step changes only in S_OFF (reg_file), and S_SS is entered only from S_OFF or S_HICCUP, where the step count is cleared, so it is stable through a ramp.

Aliases: `shadow:2026-12-21_shadow_model_5:C6`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R007

`description` - functional, verify by assertion (shadow status modelled)

> SS_done is held with the ceiling through S_RUN; in reset and in any state other than S_SS and S_RUN it is 0 and the ceiling is MIN_ON_COUNTS.

Aliases: `shadow:2026-12-21_shadow_model_5:C7`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R008

`description` - functional, verify by assertion (shadow status modelled)

> A max_on_limit lowered below the ceiling during S_SS clamps it and ends the ramp.

Aliases: `shadow:2026-12-21_shadow_model_5:C8`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R009

`param:MIN_ON_COUNTS` - parameter, verify by assertion (shadow status modelled)

> MIN_ON_COUNTS: starting on-time ceiling in clk counts

Aliases: `shadow:2026-12-21_shadow_model_5:C9`, `shadow:2026-12-17_shadow_model_4:C7`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R010

`param:ON_TIME_W` - parameter, verify by assertion (shadow status modelled)

> ON_TIME_W: width of the on-time ceiling bus

Aliases: `shadow:2026-12-21_shadow_model_5:C10`, `shadow:2026-12-17_shadow_model_4:C8`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R011

`port:pwm_sync` - interface, verify by assertion (shadow status modelled)

> synchronised raw PWM from the analog modulator

Aliases: `shadow:2026-12-21_shadow_model_5:C11`, `shadow:2026-12-17_shadow_model_4:C9`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R012

`port:ss_active` - interface, verify by assertion (shadow status modelled)

> high only while the supervisor is in S_SS

Aliases: `shadow:2026-12-21_shadow_model_5:C12`, `shadow:2026-12-17_shadow_model_4:C10`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R013

`port:run_active` - interface, verify by assertion (shadow status modelled)

> high only while the supervisor is in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_5:C13`, `shadow:2026-12-17_shadow_model_4:C11`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R014

`port:cycles_per_step` - interface, verify by assertion (shadow status modelled)

> switching cycles held at each ceiling before widening

Aliases: `shadow:2026-12-21_shadow_model_5:C14`, `shadow:2026-12-17_shadow_model_4:C12`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R015

`port:max_on_limit` - interface, verify by assertion (shadow status modelled)

> final target, from reg_file

Aliases: `shadow:2026-12-21_shadow_model_5:C15`, `shadow:2026-12-17_shadow_model_4:C13`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R016

`port:max_on_counts` - interface, verify by assertion (shadow status modelled)

> on-time ceiling count handed to pwm_mask

Aliases: `shadow:2026-12-21_shadow_model_5:C16`, `shadow:2026-12-17_shadow_model_4:C14`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

### soft_start.R017

`port:SS_done` - interface, verify by assertion (shadow status modelled)

> ramp has reached MAX_ON_COUNTS

Aliases: `shadow:2026-12-21_shadow_model_5:C17`, `shadow:2026-12-17_shadow_model_4:C15`
Shadow model: 2026-12-21_shadow_model_5 - modelled; contract at 3cb891b; 4 seeds x 4000 clocks, 31813 values compared; 0 divergences

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_ceiling_moves_by_known_path` | assertion | handwritten |  | 84 | **none** |
| `a_ceiling_widens_only_after_low` | assertion | trace_mined |  | 15 | **none** |
| `a_ceiling_within_limit` | assertion | handwritten |  | 20 | **none** |
| `a_contract_inputs_legal` | assertion | handwritten |  | 0 | **none** |
| `a_contract_states_exclusive` | assertion | handwritten |  | 2 | **none** |
| `a_contract_step_stable` | assertion | handwritten |  | 0 | **none** |
| `a_done_falls_on_exit` | assertion | handwritten |  | 7 | **none** |
| `a_done_follows_target` | assertion | handwritten |  | 18 | **none** |
| `a_done_rises_at_target` | assertion | handwritten |  | 23 | **none** |
| `a_done_with_last_step` | assertion | handwritten |  | 7 | **none** |
| `a_floor_when_idle` | assertion | handwritten |  | 15 | **none** |
| `a_hold_in_run` | assertion | handwritten |  | 10 | **none** |
| `a_reset_floor` | assertion | handwritten |  | 9 | **none** |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 9 | **none** |
| `a_step_waits_whole_window` | assertion | gap_closure |  | 46 | **none** |
| `a_window_steps_ceiling` | assertion | handwritten |  | 69 | **none** |
| `c_ceiling_at_top` | cover | handwritten | 292 |  | **none** |
| `c_ceiling_clamp_lands` | cover | handwritten | 1 |  | **none** |
| `c_ceiling_clamped` | cover | handwritten | 1 |  | **none** |
| `c_ceiling_steps` | cover | handwritten | 105 |  | **none** |
| `c_ceiling_to_floor` | cover | handwritten | 9 |  | **none** |
| `c_ceiling_widens_only_after_low` | cover | trace_mined | 105 |  | **none** |
| `c_ceiling_within_limit` | cover | handwritten | 590 |  | **none** |
| `c_done_falls_on_exit` | cover | handwritten | 6 |  | **none** |
| `c_done_follows_target` | cover | handwritten | 308 |  | **none** |
| `c_done_rises` | cover | handwritten | 7 |  | **none** |
| `c_done_with_last_step` | cover | handwritten | 5 |  | **none** |
| `c_floor_when_idle` | cover | handwritten | 106 |  | **none** |
| `c_hold_in_run` | cover | handwritten | 38 |  | **none** |
| `c_limit_raised_mid_ramp` | cover | handwritten | 1 |  | **none** |
| `c_no_ramp_needed` | cover | handwritten | 1 |  | **none** |
| `c_one_cycle_steps` | cover | handwritten | 100 |  | **none** |
| `c_reset_floor` | cover | handwritten | 31 |  | **none** |
| `c_reset_mid_ramp` | cover | handwritten | 19 |  | **none** |
| `c_reset_values_after_pulse` | cover | trace_mined | 10 |  | **none** |
| `c_ss_left_unfinished` | cover | handwritten | 15 |  | **none** |
| `c_static_pwm_in_ss` | cover | handwritten | 74 |  | **none** |
| `c_step_lowered_between_ramps` | cover | gap_closure | 5 |  | **none** |
| `c_step_waits_whole_window` | cover | gap_closure | 105 |  | **none** |
| `c_window_steps_ceiling` | cover | handwritten | 105 |  | **none** |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `soft_start.138.AIM.52` | accepted | **none** |
| `soft_start.78.AIM.47` | accepted | **none** |
| `soft_start.78.AIM.6` | accepted | **none** |
