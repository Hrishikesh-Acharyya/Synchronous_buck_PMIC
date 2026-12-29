# supervisor

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_14 (18 clauses); 1 mine_traces runs (1 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| supervisor.R001 | assertion | active | Supervisory state machine for the buck converter. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R002 | assertion | active | Decides when the power stage may run, sequences soft start into regulation, sends a fau... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R003 | assertion | active | S_OFF disabled; leaves only when enabled and no fault is present | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R004 | assertion | active | S_SS enabled, ramping the duty ceiling; to S_RUN on SS_done, to S_HICCUP on window_trip_SS | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R005 | assertion | active | S_RUN enabled, regulating; to S_HICCUP on window_trip | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R006 | assertion | active | S_HICCUP disabled for the cool-down; back to S_SS on hiccup_done - a retry always re-ra... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R007 | assertion | active | OTP, UVLO, the latch read-back, latch_assert and losing the enable force S_OFF from eve... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R008 | assertion | active | The analog OVP comparator needs no input here: it trips the shared protection latch dir... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| supervisor.R009 | assertion | active | en, the Gate Driver enable, is gated combinationally by the fault inputs as well as by ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R010 | assertion | active | physical on/off switch, synchronised and debounced | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R011 | assertion | active | host enable over SPI (tied high without telemetry) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R012 | assertion | active | fault_arbiter: overcurrent window exceeded in S_SS | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R013 | assertion | active | fault_arbiter: overcurrent window exceeded in S_RUN | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R014 | assertion | active | LM5106 enable | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R015 | assertion | active | high only in S_SS | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R016 | assertion | active | high only in S_RUN | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R017 | assertion | active | high only in S_HICCUP | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.R018 | assertion | active | present state, for telemetry | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| supervisor.D001 | assertion | active | RESET LANDS IN S_OFF, EVEN UNSEEN. On the first edge after a reset - out_of_reset still... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (5/5) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### supervisor.R001

`description` - functional, verify by assertion (shadow status modelled)

> Supervisory state machine for the buck converter.

Aliases: `shadow:2026-12-21_shadow_model_14:C1`, `shadow:2026-12-17_shadow_model_7:C1`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R002

`description` - functional, verify by assertion (shadow status modelled)

> Decides when the power stage may run, sequences soft start into regulation, sends a faulting converter into a hiccup cool-down, and shuts it off on any hard fault.

Aliases: `shadow:2026-12-21_shadow_model_14:C2`, `shadow:2026-12-17_shadow_model_7:C2`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R003

`description` - functional, verify by assertion (shadow status modelled)

> S_OFF disabled; leaves only when enabled and no fault is present

Aliases: `shadow:2026-12-21_shadow_model_14:C3`, `shadow:2026-12-17_shadow_model_7:C3`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R004

`description` - functional, verify by assertion (shadow status modelled)

> S_SS enabled, ramping the duty ceiling; to S_RUN on SS_done, to S_HICCUP on window_trip_SS

Aliases: `shadow:2026-12-21_shadow_model_14:C4`, `shadow:2026-12-17_shadow_model_7:C4`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R005

`description` - functional, verify by assertion (shadow status modelled)

> S_RUN enabled, regulating; to S_HICCUP on window_trip

Aliases: `shadow:2026-12-21_shadow_model_14:C5`, `shadow:2026-12-17_shadow_model_7:C5`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R006

`description` - functional, verify by assertion (shadow status modelled)

> S_HICCUP disabled for the cool-down; back to S_SS on hiccup_done - a retry always re-ramps, never re-enables straight into S_RUN

Aliases: `shadow:2026-12-21_shadow_model_14:C6`, `shadow:2026-12-17_shadow_model_7:C6`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R007

`description` - functional, verify by assertion (shadow status modelled)

> OTP, UVLO, the latch read-back, latch_assert and losing the enable force S_OFF from every state.

Aliases: `shadow:2026-12-21_shadow_model_14:C7`, `shadow:2026-12-17_shadow_model_7:C7`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R008

`description` - functional, verify by assertion (shadow not_modelled: OVP reaches this module only as latch_state, modelled in C7.)

> The analog OVP comparator needs no input here: it trips the shared protection latch directly, and the latch is seen on latch_state at once.

Aliases: `shadow:2026-12-21_shadow_model_14:C8`, `shadow:2026-12-17_shadow_model_7:C8`

### supervisor.R009

`description` - functional, verify by assertion (shadow status modelled)

> en, the Gate Driver enable, is gated combinationally by the fault inputs as well as by the state, so a trip pulls the gate drive low on the same clock rather than waiting for the next state to register.

Aliases: `shadow:2026-12-21_shadow_model_14:C9`, `shadow:2026-12-17_shadow_model_7:C9`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R010

`port:en_SW` - interface, verify by assertion (shadow status modelled)

> physical on/off switch, synchronised and debounced

Aliases: `shadow:2026-12-21_shadow_model_14:C10`, `shadow:2026-12-17_shadow_model_7:C10`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R011

`port:spi_enable` - interface, verify by assertion (shadow status modelled)

> host enable over SPI (tied high without telemetry)

Aliases: `shadow:2026-12-21_shadow_model_14:C11`, `shadow:2026-12-17_shadow_model_7:C11`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R012

`port:window_trip_SS` - interface, verify by assertion (shadow status modelled)

> fault_arbiter: overcurrent window exceeded in S_SS

Aliases: `shadow:2026-12-21_shadow_model_14:C12`, `shadow:2026-12-17_shadow_model_7:C12`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R013

`port:window_trip` - interface, verify by assertion (shadow status modelled)

> fault_arbiter: overcurrent window exceeded in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_14:C13`, `shadow:2026-12-17_shadow_model_7:C13`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R014

`port:en` - interface, verify by assertion (shadow status modelled)

> LM5106 enable

Aliases: `shadow:2026-12-21_shadow_model_14:C14`, `shadow:2026-12-17_shadow_model_7:C14`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R015

`port:ss_active` - interface, verify by assertion (shadow status modelled)

> high only in S_SS

Aliases: `shadow:2026-12-21_shadow_model_14:C15`, `shadow:2026-12-17_shadow_model_7:C15`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R016

`port:run_active` - interface, verify by assertion (shadow status modelled)

> high only in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_14:C16`, `shadow:2026-12-17_shadow_model_7:C16`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R017

`port:hiccup_active` - interface, verify by assertion (shadow status modelled)

> high only in S_HICCUP

Aliases: `shadow:2026-12-21_shadow_model_14:C17`, `shadow:2026-12-17_shadow_model_7:C17`
Shadow model: 2026-12-21_shadow_model_14 - modelled; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.R018

`port:state_out` - interface, verify by assertion (shadow status left_undefined)

> present state, for telemetry

Aliases: `shadow:2026-12-21_shadow_model_14:C18`, `shadow:2026-12-17_shadow_model_7:C18`
Shadow model: 2026-12-21_shadow_model_14 - left_undefined; contract at 5a3e064; 4 seeds x 4000 clocks, 58736 values compared; 0 divergences

### supervisor.D001

`mined:2026-12-21_mine_traces:N5` - derived, verify by assertion (mine_traces verdict unchecked_property, kept by its gate)

> RESET LANDS IN S_OFF, EVEN UNSEEN. On the first edge after a reset - out_of_reset still low, so a reset was seen since the edge before - the state is S_OFF, the reset value the RTL header promises. This includes a reset pulse that falls entirely between two edges, which rst_n sampled at an edge misses: group 1 cannot see it, and groups 6 to 10 are disarmed on that edge by out_of_reset, so without this group a state register the asynchronous reset did not reach would pass every check. The cover is the unsampled pulse itself: rst_n high on the edge before and out_of_reset low on this one.

Aliases: `mined:2026-12-21_mine_traces:N5`
Assertions (imported, unconfirmed unless marked): `supervisor_sva:a_reset_pulse_lands_off`
Covers: `supervisor_sva:c_reset_pulse_lands_off` 1
Tests: tb:supervisor_tb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_en_high_when_allowed` | assertion | handwritten |  | 22 | **none** |
| `a_en_only_in_ss_or_run` | assertion | handwritten |  | 16 | **none** |
| `a_hard_fault_holds_en_low` | assertion | handwritten |  | 27 | **none** |
| `a_hard_fault_to_off` | assertion | handwritten |  | 90 | **none** |
| `a_hiccup_active_decode` | assertion | handwritten |  | 14 | **none** |
| `a_hiccup_holds` | assertion | handwritten |  | 13 | **none** |
| `a_hiccup_to_ss` | assertion | handwritten |  | 16 | **none** |
| `a_off_holds_on_fault` | assertion | handwritten |  | 30 | **none** |
| `a_off_to_ss` | assertion | handwritten |  | 25 | **none** |
| `a_reset_means_off` | assertion | handwritten |  | 7 | **none** |
| `a_reset_pulse_lands_off` | assertion | trace_mined |  | 5 |  (supervisor.D001) |
| `a_run_active_decode` | assertion | handwritten |  | 12 | **none** |
| `a_run_holds` | assertion | handwritten |  | 19 | **none** |
| `a_run_to_hiccup` | assertion | handwritten |  | 16 | **none** |
| `a_ss_active_decode` | assertion | handwritten |  | 14 | **none** |
| `a_ss_holds` | assertion | handwritten |  | 19 | **none** |
| `a_ss_to_hiccup` | assertion | handwritten |  | 19 | **none** |
| `a_ss_to_run` | assertion | handwritten |  | 16 | **none** |
| `c_allowed_in_run` | cover | handwritten | 28 |  | **none** |
| `c_allowed_in_ss` | cover | handwritten | 2097 |  | **none** |
| `c_cause_in_hiccup` | cover | handwritten | 129 |  | **none** |
| `c_cause_in_off` | cover | handwritten | 4185 |  | **none** |
| `c_cause_in_run` | cover | handwritten | 117 |  | **none** |
| `c_cause_in_ss` | cover | handwritten | 135 |  | **none** |
| `c_en_in_run` | cover | handwritten | 28 |  | **none** |
| `c_en_in_ss` | cover | handwritten | 2097 |  | **none** |
| `c_fault_beats_hiccup_done` | cover | handwritten | 505 |  | **none** |
| `c_fault_beats_ss_done` | cover | handwritten | 505 |  | **none** |
| `c_fault_beats_trip_run` | cover | handwritten | 505 |  | **none** |
| `c_fault_beats_trip_ss` | cover | handwritten | 505 |  | **none** |
| `c_fault_before_exit_hiccup` | cover | handwritten | 1041 |  | **none** |
| `c_fault_before_exit_run` | cover | handwritten | 1029 |  | **none** |
| `c_fault_before_exit_ss` | cover | handwritten | 1047 |  | **none** |
| `c_hiccup_holds` | cover | handwritten | 13 |  | **none** |
| `c_hiccup_ignores_trips` | cover | handwritten | 10 |  | **none** |
| `c_hiccup_to_ss` | cover | handwritten | 9 |  | **none** |
| `c_off_to_ss` | cover | handwritten | 3118 |  | **none** |
| `c_off_to_ss_with_stale_ss_done` | cover | handwritten | 9 |  | **none** |
| `c_reset_means_off` | cover | handwritten | 3 |  | **none** |
| `c_reset_pulse_lands_off` | cover | trace_mined | 1 |  |  (supervisor.D001) |
| `c_retry_with_stale_ss_done` | cover | handwritten | 5 |  | **none** |
| `c_run_holds` | cover | handwritten | 19 |  | **none** |
| `c_run_ignores_trip_ss` | cover | handwritten | 8 |  | **none** |
| `c_run_to_hiccup` | cover | handwritten | 9 |  | **none** |
| `c_ss_holds` | cover | handwritten | 17 |  | **none** |
| `c_ss_ignores_trip_run` | cover | handwritten | 6 |  | **none** |
| `c_ss_to_hiccup` | cover | handwritten | 1041 |  | **none** |
| `c_ss_to_run` | cover | handwritten | 1039 |  | **none** |
| `c_ss_trip_beats_done` | cover | handwritten | 5 |  | **none** |
| `c_state_hiccup` | cover | handwritten | 1063 |  | **none** |
| `c_state_off` | cover | handwritten | 8215 |  | **none** |
| `c_state_run` | cover | handwritten | 1057 |  | **none** |
| `c_state_ss` | cover | handwritten | 3144 |  | **none** |
