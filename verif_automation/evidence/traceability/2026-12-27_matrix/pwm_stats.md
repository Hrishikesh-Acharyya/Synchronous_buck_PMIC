# pwm_stats

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_13 (12 clauses); evidence/ai_runs/2026-12-17_expand_checkers_7 (9 clauses). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- expand_checkers: 2026-12-17_expand_checkers_7 (contract at 8bb66f8): rtl-systemverilog/telemetry/pwm_stats.sv, sva/telemetry/pwm_stats_sva.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| pwm_stats.R001 | assertion | active | Measures the length of each switching period in clk counts and the length of the high p... | 0 (6) | 0/0 (7/7) | 0 (1) | 0/0 (92/1) | 0 (0) | - (100%) | - (yes) |
| pwm_stats.R002 | none | active | The period is measured rather than assumed because the analog oscillator drifts from it... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pwm_stats.R003 | assertion | active | Exports raw clock counts rather than a computed duty cycle. | 0 (2) | 0/0 (2/2) | 0 (1) | 0/0 (42/0) | 0 (0) | - (100%) | - (yes) |
| pwm_stats.R004 | assertion | active | Both outputs describe the previous complete period and are captured from the same count... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (33/0) | 0 (0) | - (100%) | - (yes) |
| pwm_stats.R005 | assertion | active | Data is therefore one switching cycle old: the period is only known once it has ended. | 0 (2) | 0/0 (1/1) | 0 (1) | 0/0 (34/0) | 0 (0) | - (100%) | - (yes) |
| pwm_stats.R006 | assertion | active | Note: both values read one count below the true clock counts, because the counter enter... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_stats.R007 | assertion | active | Note: they are a matched pair only from a pwm_sync rise to the next fall. From a fall t... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_stats.R008 | assertion | active | The period counter saturates at all-ones rather than wrapping. | 0 (3) | 0/0 (3/3) | 0 (1) | 0/0 (71/0) | 0 (0) | - (100%) | - (yes) |
| pwm_stats.R009 | assertion | active | All-ones is a value a correct period can never produce, so it reads as out-of-range ins... | 0 (2) | 0/0 (1/1) | 0 (1) | 0/0 (22/0) | 0 (0) | - (100%) | - (yes) |
| pwm_stats.R010 | cross_module | active | Telemetry only. Drives no control path and takes no part in any protection timing. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pwm_stats.R011 | assertion | active | duty_count: keeps track of number of clock ticks the PWM was high for | 0 (3) | 0/0 (2/2) | 0 (1) | 0/0 (76/4) | 0 (0) | - (100%) | - (yes) |
| pwm_stats.R012 | assertion | active | prev_period: Stores the previous period length for calculations | 0 (3) | 0/0 (3/3) | 0 (1) | 0/0 (73/0) | 0 (0) | - (100%) | - (yes) |

## Requirement detail

### pwm_stats.R001

`description` - functional, verify by assertion (expand_checkers status added)

> Measures the length of each switching period in clk counts and the length of the high phase within it, and exports both for the previous complete period.

Aliases: `shadow:2026-12-21_shadow_model_13:C1`, `shadow:2026-12-18_shadow_model_6:C1`, `expand:2026-12-17_expand_checkers_7:C1`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_counter_advances_otherwise`, `pwm_stats_sva:a_counter_clears_on_rise`, `pwm_stats_sva:a_duty_count_captures_on_fall`, `pwm_stats_sva:a_duty_count_measured_at_port`, `pwm_stats_sva:a_prev_period_captures_on_rise`, `pwm_stats_sva:a_prev_period_measured_at_port`
Covers: `pwm_stats_sva:c_counter_advances_on_fall` 15, `pwm_stats_sva:c_counter_clears_on_rise` 15, `pwm_stats_sva:c_duty_count_measured_at_port` 13, `pwm_stats_sva:c_duty_count_nonzero` 224, `pwm_stats_sva:c_prev_period_measured_at_port` 15, `pwm_stats_sva:c_prev_period_nonzero` 311, `pwm_stats_sva:c_prev_period_reads_saturated` 1
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R002

`description` - informative, verify by none (shadow not_modelled: Rationale; the model measures whatever period the stimulus gives.)

> The period is measured rather than assumed because the analog oscillator drifts from its nominal 111.1 clk ticks with temperature and component tolerance.

Aliases: `shadow:2026-12-21_shadow_model_13:C2`, `shadow:2026-12-18_shadow_model_6:C2`

### pwm_stats.R003

`description` - functional, verify by assertion (expand_checkers status already_checked)

> Exports raw clock counts rather than a computed duty cycle.

Aliases: `shadow:2026-12-21_shadow_model_13:C3`, `shadow:2026-12-18_shadow_model_6:C3`, `expand:2026-12-17_expand_checkers_7:C4`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_duty_count_captures_on_fall`, `pwm_stats_sva:a_prev_period_captures_on_rise`
Covers: `pwm_stats_sva:c_duty_count_nonzero` 224, `pwm_stats_sva:c_prev_period_nonzero` 311
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R004

`description` - functional, verify by assertion (expand_checkers status already_checked)

> Both outputs describe the previous complete period and are captured from the same counter run, so they are always consistent with each other.

Aliases: `shadow:2026-12-21_shadow_model_13:C4`, `shadow:2026-12-18_shadow_model_6:C4`, `expand:2026-12-17_expand_checkers_7:C5`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_duty_within_period`
Covers: `pwm_stats_sva:c_duty_within_period` 73
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R005

`description` - functional, verify by assertion (expand_checkers status already_checked)

> Data is therefore one switching cycle old: the period is only known once it has ended.

Aliases: `shadow:2026-12-21_shadow_model_13:C5`, `shadow:2026-12-18_shadow_model_6:C5`, `expand:2026-12-17_expand_checkers_7:C6`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_prev_period_captures_on_rise`, `pwm_stats_sva:a_prev_period_stable_otherwise`
Covers: `pwm_stats_sva:c_prev_period_nonzero` 311
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R006

`description` - functional, verify by assertion (shadow status modelled)

> Note: both values read one count below the true clock counts, because the counter enters each period at zero; the host can add one to each.

Aliases: `shadow:2026-12-21_shadow_model_13:C6`, `shadow:2026-12-18_shadow_model_6:C6`
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R007

`description` - functional, verify by assertion (shadow status modelled)

> Note: they are a matched pair only from a pwm_sync rise to the next fall. From a fall to the next rise duty_count already holds the period in progress while prev_period holds the one before; reg_file reads both live (DUTY_COUNT, PREV_PERIOD) with no snapshot, so a host read can pair values from different periods.

Aliases: `shadow:2026-12-21_shadow_model_13:C7`, `shadow:2026-12-18_shadow_model_6:C7`
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R008

`description` - functional, verify by assertion (expand_checkers status added)

> The period counter saturates at all-ones rather than wrapping.

Aliases: `shadow:2026-12-21_shadow_model_13:C8`, `shadow:2026-12-18_shadow_model_6:C8`, `expand:2026-12-17_expand_checkers_7:C7`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_counter_holds_at_ceiling`, `pwm_stats_sva:a_counter_never_wraps`, `pwm_stats_sva:a_prev_period_measured_at_port`
Covers: `pwm_stats_sva:c_counter_saturated` 15, `pwm_stats_sva:c_prev_period_measured_at_port` 15, `pwm_stats_sva:c_prev_period_reads_saturated` 1
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R009

`description` - functional, verify by assertion (expand_checkers status already_checked)

> All-ones is a value a correct period can never produce, so it reads as out-of-range instead.

Aliases: `shadow:2026-12-21_shadow_model_13:C9`, `shadow:2026-12-18_shadow_model_6:C9`, `expand:2026-12-17_expand_checkers_7:C8`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_counter_holds_at_ceiling`, `pwm_stats_sva:a_counter_never_wraps`
Covers: `pwm_stats_sva:c_counter_saturated` 15
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R010

`description` - functional, verify by cross_module (expand_checkers status cross_module)

> Telemetry only. Drives no control path and takes no part in any protection timing.

Aliases: `shadow:2026-12-21_shadow_model_13:C10`, `shadow:2026-12-18_shadow_model_6:C10`, `expand:2026-12-17_expand_checkers_7:C9`

### pwm_stats.R011

`port:duty_count` - interface, verify by assertion (expand_checkers status added)

> duty_count: keeps track of number of clock ticks the PWM was high for

Aliases: `shadow:2026-12-21_shadow_model_13:C11`, `shadow:2026-12-18_shadow_model_6:C11`, `expand:2026-12-17_expand_checkers_7:C3`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_duty_count_captures_on_fall`, `pwm_stats_sva:a_duty_count_measured_at_port`, `pwm_stats_sva:a_duty_count_stable_otherwise`
Covers: `pwm_stats_sva:c_duty_count_measured_at_port` 13, `pwm_stats_sva:c_duty_count_nonzero` 224
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

### pwm_stats.R012

`port:prev_period` - interface, verify by assertion (expand_checkers status added)

> prev_period: Stores the previous period length for calculations

Aliases: `shadow:2026-12-21_shadow_model_13:C12`, `shadow:2026-12-18_shadow_model_6:C12`, `expand:2026-12-17_expand_checkers_7:C2`
Assertions (imported, unconfirmed unless marked): `pwm_stats_sva:a_prev_period_captures_on_rise`, `pwm_stats_sva:a_prev_period_measured_at_port`, `pwm_stats_sva:a_prev_period_stable_otherwise`
Covers: `pwm_stats_sva:c_prev_period_measured_at_port` 15, `pwm_stats_sva:c_prev_period_nonzero` 311, `pwm_stats_sva:c_prev_period_reads_saturated` 1
Tests: tb:pwm_stats_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_13 - modelled; contract at 87355f9; 4 seeds x 4000 clocks, 30530 values compared; 0 divergences

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_counter_advances_otherwise` | assertion | handwritten |  | 42 |  (pwm_stats.R001) |
| `a_counter_advances_otherwise_across_reset` | assertion | trace_mined |  | 40 | **none** |
| `a_counter_clears_on_rise` | assertion | handwritten |  | 19 |  (pwm_stats.R001) |
| `a_counter_clears_on_rise_across_reset` | assertion | trace_mined |  | 18 | **none** |
| `a_counter_holds_at_ceiling` | assertion | handwritten |  | 5 |  (pwm_stats.R008, pwm_stats.R009) |
| `a_counter_holds_at_ceiling_across_reset` | assertion | trace_mined |  | 5 | **none** |
| `a_counter_never_wraps` | assertion | handwritten |  | 22 |  (pwm_stats.R008, pwm_stats.R009) |
| `a_counter_never_wraps_across_reset` | assertion | trace_mined |  | 21 | **none** |
| `a_duty_count_captures_on_fall` | assertion | handwritten |  | 24 |  (pwm_stats.R001, pwm_stats.R003, pwm_stats.R011) |
| `a_duty_count_captures_on_fall_across_reset` | assertion | trace_mined |  | 22 | **none** |
| `a_duty_count_measured_at_port` | assertion | contract_extracted |  | 61 |  (pwm_stats.R001, pwm_stats.R011) |
| `a_duty_count_stable_otherwise` | assertion | handwritten |  | 20 |  (pwm_stats.R011) |
| `a_duty_count_stable_otherwise_across_reset` | assertion | trace_mined |  | 20 | **none** |
| `a_duty_within_period` | assertion | handwritten |  | 33 |  (pwm_stats.R004) |
| `a_outputs_zero_in_reset` | assertion | handwritten |  | 9 | **none** |
| `a_prev_period_captures_on_rise` | assertion | handwritten |  | 19 |  (pwm_stats.R001, pwm_stats.R003, pwm_stats.R005, pwm_stats.R012) |
| `a_prev_period_captures_on_rise_across_reset` | assertion | trace_mined |  | 19 | **none** |
| `a_prev_period_measured_at_port` | assertion | contract_extracted |  | 68 |  (pwm_stats.R001, pwm_stats.R008, pwm_stats.R012) |
| `a_prev_period_stable_otherwise` | assertion | handwritten |  | 15 |  (pwm_stats.R005, pwm_stats.R012) |
| `a_prev_period_stable_otherwise_across_reset` | assertion | trace_mined |  | 13 | **none** |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 10 | **none** |
| `a_rise_after_reset_release` | assertion | gap_closure |  | 9 | **none** |
| `c_counter_advances_on_fall` | cover | handwritten | 15 |  |  (pwm_stats.R001) |
| `c_counter_advances_on_fall_across_reset` | cover | trace_mined | 15 |  | **none** |
| `c_counter_clears_on_rise` | cover | handwritten | 15 |  |  (pwm_stats.R001) |
| `c_counter_clears_on_rise_across_reset` | cover | trace_mined | 15 |  | **none** |
| `c_counter_saturated` | cover | handwritten | 15 |  |  (pwm_stats.R008, pwm_stats.R009) |
| `c_counter_saturated_across_reset` | cover | trace_mined | 15 |  | **none** |
| `c_duty_count_measured_at_port` | cover | contract_extracted | 13 |  |  (pwm_stats.R001, pwm_stats.R011) |
| `c_duty_count_nonzero` | cover | handwritten | 224 |  |  (pwm_stats.R001, pwm_stats.R003, pwm_stats.R011) |
| `c_duty_count_nonzero_across_reset` | cover | trace_mined | 224 |  | **none** |
| `c_duty_within_period` | cover | handwritten | 73 |  |  (pwm_stats.R004) |
| `c_outputs_zero_in_reset` | cover | handwritten | 6 |  | **none** |
| `c_prev_period_measured_at_port` | cover | contract_extracted | 15 |  |  (pwm_stats.R001, pwm_stats.R008, pwm_stats.R012) |
| `c_prev_period_nonzero` | cover | handwritten | 311 |  |  (pwm_stats.R001, pwm_stats.R003, pwm_stats.R005, pwm_stats.R012) |
| `c_prev_period_nonzero_across_reset` | cover | trace_mined | 311 |  | **none** |
| `c_prev_period_reads_saturated` | cover | contract_extracted | 1 |  |  (pwm_stats.R001, pwm_stats.R008, pwm_stats.R012) |
| `c_reset_values_after_pulse` | cover | trace_mined | 2 |  | **none** |
| `c_rise_after_reset_release` | cover | gap_closure | 1 |  | **none** |
