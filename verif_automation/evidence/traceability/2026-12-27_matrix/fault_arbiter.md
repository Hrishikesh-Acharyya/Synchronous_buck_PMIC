# fault_arbiter

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_4 (20 clauses); evidence/ai_runs/2026-12-17_expand_checkers_3 (13 clauses). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- expand_checkers: 2026-12-17_expand_checkers_3 (contract at 8bb66f8): rtl-systemverilog/protect/fault_arbiter.sv, sva/protect/fault_arbiter_sva.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| fault_arbiter.R001 | assertion | active | Rolling-window overcurrent detector. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R002 | assertion | active | Samples the current-protection flag at the valley, one sample per switching cycle taken... | 0 (6) | 0/0 (8/8) | 0 (2) | 0/0 (172/9) | 0 (0) | - (100%) | - (yes) |
| fault_arbiter.R003 | assertion | active | Two thresholds are used because elevated current during soft start is expected as the o... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R004 | assertion | active | Each trip is asserted only while its own state is active: window_trip only in S_RUN, wi... | 0 (4) | 0/0 (8/8) | 0 (2) | 0/0 (54/0) | 0 (0) | - (100%) | - (yes) |
| fault_arbiter.R005 | assertion | active | The soft-start count is not cleared on the S_SS -> S_RUN transition - it holds through ... | 0 (3) | 0/0 (10/10) | 0 (2) | 0/0 (67/0) | 0 (0) | - (100%) | - (yes) |
| fault_arbiter.R006 | assertion | active | WINDOW_RUN: trailing switching cycles examined while in S_RUN | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (68/7) | 0 (0) | - (100%) | - (yes) |
| fault_arbiter.R007 | assertion | active | A window entered from idle (neither state active) starts on the cleared cp_delay, so a ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R008 | assertion | active | The supervisor enters S_RUN only from S_SS on the same edge, so cp_delay is not cleared... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R009 | assertion | active | WINDOW_SS: trailing switching cycles examined while in S_SS | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (71/8) | 0 (0) | - (100%) | - (yes) |
| fault_arbiter.R010 | assertion | active | BLANK_CLKS: clocks of lookback applied to cp_sync, so the sample taken at pwm_rise read... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R011 | static | active | Must be >= 2; the shift concatenation below is malformed at 1. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_arbiter.R012 | assertion | active | synchronised raw PWM, for the cycle boundary | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R013 | cross_module | active | high only while the supervisor is in S_SS | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R014 | cross_module | active | high only while the supervisor is in S_RUN | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R015 | assertion | active | TRIP_RUN: faulted cycles within WINDOW_RUN that assert window_trip | 0 (1) | 0/0 (4/4) | 0 (2) | 0/0 (26/0) | 0 (0) | - (100%) | - (yes) |
| fault_arbiter.R016 | assertion | active | TRIP_SS: faulted cycles within WINDOW_SS that assert window_trip_SS | 0 (1) | 0/0 (4/4) | 0 (2) | 0/0 (28/0) | 0 (0) | - (100%) | - (yes) |
| fault_arbiter.R017 | assertion | active | fault window exceeded while running | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R018 | assertion | active | fault window exceeded during soft start | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R019 | assertion | active | telemetry output | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_arbiter.R020 | assertion | active | telemetry output | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |

## Requirement detail

### fault_arbiter.R001

`description` - functional, verify by assertion (shadow status modelled)

> Rolling-window overcurrent detector.

Aliases: `shadow:2026-12-21_shadow_model_4:C1`, `shadow:2026-12-18_shadow_model_7:C1`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R002

`description` - functional, verify by assertion (expand_checkers status already_checked)

> Samples the current-protection flag at the valley, one sample per switching cycle taken at the rising edge of pwm_sync, and asserts window_trip / window_trip_SS when the number of faulted cycles within the trailing window reaches the threshold for the present state.

Aliases: `shadow:2026-12-21_shadow_model_4:C2`, `shadow:2026-12-18_shadow_model_7:C2`, `expand:2026-12-17_expand_checkers_3:C1`, `expand:2026-12-17_expand_checkers_3:C2`
Assertions (imported, unconfirmed unless marked): `fault_arbiter_sva:a_run_count_holds`, `fault_arbiter_sva:a_run_count_step`, `fault_arbiter_sva:a_ss_count_holds`, `fault_arbiter_sva:a_ss_count_step`, `fault_arbiter_sva:a_window_trip_decode`, `fault_arbiter_sva:a_window_trip_ss_decode`
Covers: `fault_arbiter_sva:c_run_count_down` 418, `fault_arbiter_sva:c_run_count_up` 462, `fault_arbiter_sva:c_ss_count_down` 576, `fault_arbiter_sva:c_ss_count_up` 642, `fault_arbiter_sva:c_window_trip_at_thr` 1678, `fault_arbiter_sva:c_window_trip_high` 9032, `fault_arbiter_sva:c_window_trip_ss_at_thr` 1444, `fault_arbiter_sva:c_window_trip_ss_high` 3504
Tests: split/fault_arbiter_tb, tb:fault_arbiter_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R003

`description` - functional, verify by assertion (shadow status modelled)

> Two thresholds are used because elevated current during soft start is expected as the output capacitor charges, whereas sustained overcurrent in S_RUN is a real load fault.

Aliases: `shadow:2026-12-21_shadow_model_4:C3`, `shadow:2026-12-18_shadow_model_7:C3`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R004

`description` - functional, verify by assertion (expand_checkers status already_checked)

> Each trip is asserted only while its own state is active: window_trip only in S_RUN, window_trip_SS only in S_SS.

Aliases: `shadow:2026-12-21_shadow_model_4:C4`, `shadow:2026-12-18_shadow_model_7:C4`, `expand:2026-12-17_expand_checkers_3:C3`
Assertions (imported, unconfirmed unless marked): `fault_arbiter_sva:a_trip_run_confined`, `fault_arbiter_sva:a_trip_ss_confined`, `fault_arbiter_sva:a_window_trip_decode`, `fault_arbiter_sva:a_window_trip_ss_decode`
Covers: `fault_arbiter_sva:c_run_trip_at_window` 50, `fault_arbiter_sva:c_ss_count_at_trip_in_run` 94, `fault_arbiter_sva:c_trip_run_gated` 4, `fault_arbiter_sva:c_trip_ss_gated` 98, `fault_arbiter_sva:c_window_trip_at_thr` 1678, `fault_arbiter_sva:c_window_trip_high` 9032, `fault_arbiter_sva:c_window_trip_ss_at_thr` 1444, `fault_arbiter_sva:c_window_trip_ss_high` 3504
Tests: split/fault_arbiter_tb, tb:fault_arbiter_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R005

`description` - functional, verify by assertion (expand_checkers status already_checked)

> The soft-start count is not cleared on the S_SS -> S_RUN transition - it holds through S_RUN for telemetry - so without the gate a count that reached trip_ss on the very edge the FSM left S_SS (or a TRIP_SS lowered during S_RUN) would hold window_trip_SS high through the whole run, and fault_cause would log an overcurrent that never happened.

Aliases: `shadow:2026-12-21_shadow_model_4:C5`, `expand:2026-12-17_expand_checkers_3:C8`, `expand:2026-12-17_expand_checkers_3:C9`
Assertions (imported, unconfirmed unless marked): `fault_arbiter_sva:a_ss_count_holds`, `fault_arbiter_sva:a_trip_ss_confined`, `fault_arbiter_sva:a_window_trip_ss_decode`
Covers: `fault_arbiter_sva:c_run_trip_at_window` 50, `fault_arbiter_sva:c_ss_count_at_trip_in_run` 94, `fault_arbiter_sva:c_ss_count_down` 576, `fault_arbiter_sva:c_ss_count_up` 642, `fault_arbiter_sva:c_trip_run_gated` 4, `fault_arbiter_sva:c_trip_ss_gated` 98, `fault_arbiter_sva:c_window_trip_at_thr` 1678, `fault_arbiter_sva:c_window_trip_high` 9032, `fault_arbiter_sva:c_window_trip_ss_at_thr` 1444, `fault_arbiter_sva:c_window_trip_ss_high` 3504
Tests: split/fault_arbiter_tb, tb:fault_arbiter_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R006

`param:WINDOW_RUN` - parameter, verify by assertion (expand_checkers status added)

> WINDOW_RUN: trailing switching cycles examined while in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_4:C6`, `shadow:2026-12-18_shadow_model_7:C7`, `expand:2026-12-17_expand_checkers_3:C4`
Assertions (imported, unconfirmed unless marked): `fault_arbiter_sva:a_run_window_slides`
Covers: `fault_arbiter_sva:c_run_window_slides` 1034
Tests: split/fault_arbiter_tb, tb:fault_arbiter_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R007

`param:WINDOW_RUN` - parameter, verify by assertion (shadow status modelled)

> A window entered from idle (neither state active) starts on the cleared cp_delay, so a pwm_rise within BLANK_CLKS clocks of the entry takes an unfaulted sample whatever cp_sync was.

Aliases: `shadow:2026-12-21_shadow_model_4:C7`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R008

`param:WINDOW_RUN` - parameter, verify by assertion (shadow status modelled)

> The supervisor enters S_RUN only from S_SS on the same edge, so cp_delay is not cleared there and the first S_RUN sample reads the live comparator; only S_SS entry from S_OFF or S_HICCUP sees this, and loses at most one sample.

Aliases: `shadow:2026-12-21_shadow_model_4:C8`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R009

`param:WINDOW_SS` - parameter, verify by assertion (expand_checkers status added)

> WINDOW_SS: trailing switching cycles examined while in S_SS

Aliases: `shadow:2026-12-21_shadow_model_4:C9`, `shadow:2026-12-18_shadow_model_7:C8`, `expand:2026-12-17_expand_checkers_3:C5`
Assertions (imported, unconfirmed unless marked): `fault_arbiter_sva:a_ss_window_slides`
Covers: `fault_arbiter_sva:c_ss_window_slides` 1068
Tests: split/fault_arbiter_tb, tb:fault_arbiter_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R010

`param:BLANK_CLKS` - parameter, verify by assertion (expand_checkers status needs_dut_port)

> BLANK_CLKS: clocks of lookback applied to cp_sync, so the sample taken at pwm_rise reads the comparator as it was before high-side turn-on rather than during the switch-node slew.

Aliases: `shadow:2026-12-21_shadow_model_4:C10`, `shadow:2026-12-18_shadow_model_7:C6`, `expand:2026-12-17_expand_checkers_3:C6`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R011

`param:BLANK_CLKS` - parameter, verify by static (expand_checkers status static)

> Must be >= 2; the shift concatenation below is malformed at 1.

Aliases: `shadow:2026-12-21_shadow_model_4:C11`, `expand:2026-12-17_expand_checkers_3:C7`

### fault_arbiter.R012

`port:pwm_sync` - interface, verify by assertion (shadow status modelled)

> synchronised raw PWM, for the cycle boundary

Aliases: `shadow:2026-12-21_shadow_model_4:C12`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R013

`port:ss_active` - interface, verify by cross_module (expand_checkers status cross_module)

> high only while the supervisor is in S_SS

Aliases: `shadow:2026-12-21_shadow_model_4:C13`, `shadow:2026-12-18_shadow_model_7:C9`, `expand:2026-12-17_expand_checkers_3:C12`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R014

`port:run_active` - interface, verify by cross_module (expand_checkers status cross_module)

> high only while the supervisor is in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_4:C14`, `shadow:2026-12-18_shadow_model_7:C10`, `expand:2026-12-17_expand_checkers_3:C13`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R015

`port:trip_run` - interface, verify by assertion (expand_checkers status already_checked)

> TRIP_RUN: faulted cycles within WINDOW_RUN that assert window_trip

Aliases: `shadow:2026-12-21_shadow_model_4:C15`, `shadow:2026-12-18_shadow_model_7:C11`, `expand:2026-12-17_expand_checkers_3:C10`
Assertions (imported, unconfirmed unless marked): `fault_arbiter_sva:a_window_trip_decode`
Covers: `fault_arbiter_sva:c_window_trip_at_thr` 1678, `fault_arbiter_sva:c_window_trip_high` 9032, `fault_arbiter_sva:c_window_trip_ss_at_thr` 1444, `fault_arbiter_sva:c_window_trip_ss_high` 3504
Tests: split/fault_arbiter_tb, tb:fault_arbiter_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R016

`port:trip_ss` - interface, verify by assertion (expand_checkers status already_checked)

> TRIP_SS: faulted cycles within WINDOW_SS that assert window_trip_SS

Aliases: `shadow:2026-12-21_shadow_model_4:C16`, `shadow:2026-12-18_shadow_model_7:C12`, `expand:2026-12-17_expand_checkers_3:C11`
Assertions (imported, unconfirmed unless marked): `fault_arbiter_sva:a_window_trip_ss_decode`
Covers: `fault_arbiter_sva:c_window_trip_at_thr` 1678, `fault_arbiter_sva:c_window_trip_high` 9032, `fault_arbiter_sva:c_window_trip_ss_at_thr` 1444, `fault_arbiter_sva:c_window_trip_ss_high` 3504
Tests: split/fault_arbiter_tb, tb:fault_arbiter_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R017

`port:window_trip` - interface, verify by assertion (shadow status modelled)

> fault window exceeded while running

Aliases: `shadow:2026-12-21_shadow_model_4:C17`, `shadow:2026-12-18_shadow_model_7:C13`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R018

`port:window_trip_SS` - interface, verify by assertion (shadow status modelled)

> fault window exceeded during soft start

Aliases: `shadow:2026-12-21_shadow_model_4:C18`, `shadow:2026-12-18_shadow_model_7:C14`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R019

`port:fault_count_run_out` - interface, verify by assertion (shadow status modelled)

> telemetry output

Aliases: `shadow:2026-12-21_shadow_model_4:C19`, `shadow:2026-12-18_shadow_model_7:C15`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

### fault_arbiter.R020

`port:fault_count_ss_out` - interface, verify by assertion (shadow status modelled)

> telemetry output

Aliases: `shadow:2026-12-21_shadow_model_4:C20`, `shadow:2026-12-18_shadow_model_7:C16`
Shadow model: 2026-12-21_shadow_model_4 - modelled; contract at adc064c; 4 seeds x 8000 clocks, 100428 values compared; 0 divergences

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_active_signals_mutually_exclusive` | assertion | handwritten |  | 1 | **none** |
| `a_inactive_clears` | assertion | handwritten |  | 23 | **none** |
| `a_reset_clears` | assertion | handwritten |  | 8 | **none** |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 8 | **none** |
| `a_run_count_bounded` | assertion | handwritten |  | 39 | **none** |
| `a_run_count_holds` | assertion | handwritten |  | 40 |  (fault_arbiter.R002) |
| `a_run_count_step` | assertion | handwritten |  | 33 |  (fault_arbiter.R002) |
| `a_run_window_slides` | assertion | contract_extracted |  | 68 |  (fault_arbiter.R006) |
| `a_ss_count_bounded` | assertion | handwritten |  | 39 | **none** |
| `a_ss_count_holds` | assertion | handwritten |  | 40 |  (fault_arbiter.R002, fault_arbiter.R005) |
| `a_ss_count_step` | assertion | handwritten |  | 37 |  (fault_arbiter.R002) |
| `a_ss_window_slides` | assertion | contract_extracted |  | 71 |  (fault_arbiter.R009) |
| `a_trip_run_confined` | assertion | handwritten |  | 8 |  (fault_arbiter.R004) |
| `a_trip_signals_within_bounds` | assertion | handwritten |  | 0 | **none** |
| `a_trip_ss_confined` | assertion | handwritten |  | 10 |  (fault_arbiter.R004, fault_arbiter.R005) |
| `a_window_trip_decode` | assertion | handwritten |  | 26 |  (fault_arbiter.R002, fault_arbiter.R004, fault_arbiter.R015) |
| `a_window_trip_ss_decode` | assertion | handwritten |  | 28 |  (fault_arbiter.R002, fault_arbiter.R004, fault_arbiter.R005, fault_arbiter.R016) |
| `c_clear_run_nonzero` | cover | handwritten | 8 |  | **none** |
| `c_clear_ss_nonzero` | cover | handwritten | 8 |  | **none** |
| `c_reset_clears` | cover | handwritten | 6 |  | **none** |
| `c_reset_values_after_pulse` | cover | trace_mined | 2 |  | **none** |
| `c_run_active_and_not_ss_active` | cover | handwritten | 23712 |  | **none** |
| `c_run_count_down` | cover | handwritten | 418 |  |  (fault_arbiter.R002) |
| `c_run_count_full` | cover | handwritten | 1540 |  | **none** |
| `c_run_count_up` | cover | handwritten | 462 |  |  (fault_arbiter.R002) |
| `c_run_trip_at_window` | cover | handwritten | 50 |  |  (fault_arbiter.R004, fault_arbiter.R005) |
| `c_run_window_slides` | cover | contract_extracted | 1034 |  |  (fault_arbiter.R006) |
| `c_ss_active_and_not_run_active` | cover | handwritten | 24504 |  | **none** |
| `c_ss_count_at_trip_in_run` | cover | handwritten | 94 |  |  (fault_arbiter.R004, fault_arbiter.R005) |
| `c_ss_count_down` | cover | handwritten | 576 |  |  (fault_arbiter.R002, fault_arbiter.R005) |
| `c_ss_count_full` | cover | handwritten | 264 |  | **none** |
| `c_ss_count_up` | cover | handwritten | 642 |  |  (fault_arbiter.R002, fault_arbiter.R005) |
| `c_ss_window_slides` | cover | contract_extracted | 1068 |  |  (fault_arbiter.R009) |
| `c_trip_run_at_max` | cover | handwritten | 3348 |  | **none** |
| `c_trip_run_at_min` | cover | handwritten | 356 |  | **none** |
| `c_trip_run_gated` | cover | handwritten | 4 |  |  (fault_arbiter.R004, fault_arbiter.R005) |
| `c_trip_ss_at_max` | cover | handwritten | 2102 |  | **none** |
| `c_trip_ss_at_min` | cover | handwritten | 886 |  | **none** |
| `c_trip_ss_gated` | cover | handwritten | 98 |  |  (fault_arbiter.R004, fault_arbiter.R005) |
| `c_window_trip_at_thr` | cover | handwritten | 1678 |  |  (fault_arbiter.R002, fault_arbiter.R004, fault_arbiter.R005, fault_arbiter.R015, fault_arbiter.R016) |
| `c_window_trip_high` | cover | handwritten | 9032 |  |  (fault_arbiter.R002, fault_arbiter.R004, fault_arbiter.R005, fault_arbiter.R015, fault_arbiter.R016) |
| `c_window_trip_ss_at_thr` | cover | handwritten | 1444 |  |  (fault_arbiter.R002, fault_arbiter.R004, fault_arbiter.R005, fault_arbiter.R015, fault_arbiter.R016) |
| `c_window_trip_ss_high` | cover | handwritten | 3504 |  |  (fault_arbiter.R002, fault_arbiter.R004, fault_arbiter.R005, fault_arbiter.R015, fault_arbiter.R016) |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `fault_arbiter.100.CST.1` | accepted | **none** |
| `fault_arbiter.100.SDL.1` | accepted | **none** |
| `fault_arbiter.104.AIM.118` | accepted | **none** |
| `fault_arbiter.104.AIM.71` | accepted | **none** |
| `fault_arbiter.151.CSK.1` | accepted | **none** |
| `fault_arbiter.153.CST.1` | accepted | **none** |
| `fault_arbiter.153.SDL.1` | accepted | **none** |
| `fault_arbiter.157.AIM.97` | accepted | **none** |
| `fault_arbiter.163.AIM.43` | accepted | **none** |
| `fault_arbiter.165.AIM.81` | accepted | **none** |
| `fault_arbiter.202.BDL.1` | accepted | **none** |
| `fault_arbiter.202.CSK.1` | accepted | **none** |
| `fault_arbiter.204.AIM.117` | accepted | **none** |
| `fault_arbiter.204.CST.1` | accepted | **none** |
| `fault_arbiter.204.SDL.1` | accepted | **none** |
| `fault_arbiter.205.CST.1` | accepted | **none** |
| `fault_arbiter.205.SDL.1` | accepted | **none** |
| `fault_arbiter.206.AIM.84` | accepted | **none** |
| `fault_arbiter.206.SDL.1` | accepted | **none** |
| `fault_arbiter.207.SDL.1` | accepted | **none** |
| `fault_arbiter.220.CTD.2` | accepted | **none** |
| `fault_arbiter.247.AIM.128` | accepted | **none** |
| `fault_arbiter.247.AIM.22` | accepted | **none** |
| `fault_arbiter.247.AIM.45` | accepted | **none** |
| `fault_arbiter.247.AIM.68` | accepted | **none** |
| `fault_arbiter.248.AIM.32` | accepted | **none** |
| `fault_arbiter.248.AIM.46` | accepted | **none** |
| `fault_arbiter.98.CSK.1` | accepted | **none** |
