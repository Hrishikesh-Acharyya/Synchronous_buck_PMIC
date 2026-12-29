# fault_cause

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_2 (20 clauses); 1 mine_traces runs (2 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- shadow model: 2026-12-21_shadow_model_2 (contract at 8725b2a): rtl-systemverilog/telemetry/fault_cause.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| fault_cause.R001 | assertion | active | Records WHICH fault conditions occurred during an episode of converter operation, as a ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R002 | cross_module | active | Every fault input in this design is transient. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_cause.R003 | assertion | active | This module stores history to tell what went wrong after the fact. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R004 | assertion | active | Priority is encoded in bit position, MSB highest. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R005 | assertion | active | So latch_assert is always already high on a CPLD-originated trip, and latch_state high ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R006 | assertion | active | No ordering or repetition is preserved. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R007 | assertion | active | A fault asserting while the converter is already stopped is not captured. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R008 | assertion | active | The register means "faults that interrupted operation", not "conditions that were ever ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R009 | cross_module | active | Telemetry only. Drives no control path and takes no part in any protection decision; re... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_cause.R010 | assertion | active | ---- episode scoping ---- | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R011 | assertion | active | ---- episode scoping ---- | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R012 | assertion | active | fault_time: timestamp_ms latched at the instant this episode began - the empty-to-non-e... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R013 | assertion | active | fault_reg: Keeps state of the faults that have occured, 1- hot encoded and OR-accumulat... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R014 | assertion | active | one-clk pulse from reg_file | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R015 | assertion | active | free-running ms counter | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R016 | assertion | active | debounced OTP comparator | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R017 | assertion | active | debounced input UVLO comparator | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R018 | assertion | active | CPLD's own trip into the latch | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R019 | assertion | active | overcurrent window exceeded in S_RUN | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.R020 | assertion | active | overcurrent window exceeded in S_SS | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| fault_cause.D001 | assertion | active | INPUT CONTRACT. The OVP inference reads latch_state high with latch_assert low as an an... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| fault_cause.D002 | assertion | active | INPUT CONTRACT. On the clock after latch_assert is high, the OVP reading (latch_state w... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |

## Requirement detail

### fault_cause.R001

`description` - functional, verify by assertion (shadow status modelled)

> Records WHICH fault conditions occurred during an episode of converter operation, as a one-hot vector that accumulates until the host reads it.

Aliases: `shadow:2026-12-21_shadow_model_2:C1`, `shadow:2026-12-18_shadow_model_5:C1`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R002

`description` - functional, verify by cross_module (shadow not_modelled: A statement about the inputs' sources; the stimulus drives them freely.)

> Every fault input in this design is transient.

Aliases: `shadow:2026-12-21_shadow_model_2:C2`, `shadow:2026-12-18_shadow_model_5:C2`

### fault_cause.R003

`description` - functional, verify by assertion (shadow status modelled)

> This module stores history to tell what went wrong after the fact.

Aliases: `shadow:2026-12-21_shadow_model_2:C3`, `shadow:2026-12-18_shadow_model_5:C3`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R004

`description` - functional, verify by assertion (shadow status modelled)

> Priority is encoded in bit position, MSB highest.

Aliases: `shadow:2026-12-21_shadow_model_2:C4`, `shadow:2026-12-18_shadow_model_5:C4`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R005

`description` - functional, verify by assertion (shadow status modelled)

> So latch_assert is always already high on a CPLD-originated trip, and latch_state high with latch_assert low isolates an analog-origin trip.

Aliases: `shadow:2026-12-21_shadow_model_2:C5`, `shadow:2026-12-18_shadow_model_5:C5`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R006

`description` - functional, verify by assertion (shadow status modelled)

> No ordering or repetition is preserved.

Aliases: `shadow:2026-12-21_shadow_model_2:C6`, `shadow:2026-12-18_shadow_model_5:C6`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R007

`description` - functional, verify by assertion (shadow status modelled)

> A fault asserting while the converter is already stopped is not captured.

Aliases: `shadow:2026-12-21_shadow_model_2:C7`, `shadow:2026-12-18_shadow_model_5:C7`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R008

`description` - functional, verify by assertion (shadow status modelled)

> The register means "faults that interrupted operation", not "conditions that were ever true".

Aliases: `shadow:2026-12-21_shadow_model_2:C8`, `shadow:2026-12-18_shadow_model_5:C8`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R009

`description` - functional, verify by cross_module (shadow not_modelled: A statement about the system around the unit, not visible at its ports.)

> Telemetry only. Drives no control path and takes no part in any protection decision; removing this module leaves the converter functionally identical.

Aliases: `shadow:2026-12-21_shadow_model_2:C9`, `shadow:2026-12-18_shadow_model_5:C9`

### fault_cause.R010

`port:ss_active` - interface, verify by assertion (shadow status modelled)

> ---- episode scoping ----

Aliases: `shadow:2026-12-21_shadow_model_2:C10`, `shadow:2026-12-18_shadow_model_5:C10`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R011

`port:run_active` - interface, verify by assertion (shadow status modelled)

> ---- episode scoping ----

Aliases: `shadow:2026-12-21_shadow_model_2:C11`, `shadow:2026-12-18_shadow_model_5:C11`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R012

`port:fault_time` - interface, verify by assertion (shadow status modelled)

> fault_time: timestamp_ms latched at the instant this episode began - the empty-to-non-empty transition of fault_reg. Held while further causes accumulate, cleared with the bits on a host read.

Aliases: `shadow:2026-12-21_shadow_model_2:C12`, `shadow:2026-12-18_shadow_model_5:C12`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R013

`port:fault_reg` - interface, verify by assertion (shadow status modelled)

> fault_reg: Keeps state of the faults that have occured, 1- hot encoded and OR-accumulated. [10000] - OVP [01000] - LATCH_ASSERT (OCP/SCP) [00100] - OTP [00010] - UVLO [00001] - OVERCURRENT -> WINDOW_TRIP/WINDOW_SS FIRED

Aliases: `shadow:2026-12-21_shadow_model_2:C13`, `shadow:2026-12-18_shadow_model_5:C13`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R014

`port:fault_reg_read_done` - interface, verify by assertion (shadow status modelled)

> one-clk pulse from reg_file

Aliases: `shadow:2026-12-21_shadow_model_2:C14`, `shadow:2026-12-18_shadow_model_5:C14`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R015

`port:timestamp_ms` - interface, verify by assertion (shadow status modelled)

> free-running ms counter

Aliases: `shadow:2026-12-21_shadow_model_2:C15`, `shadow:2026-12-18_shadow_model_5:C15`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R016

`port:otp_state` - interface, verify by assertion (shadow status modelled)

> debounced OTP comparator

Aliases: `shadow:2026-12-21_shadow_model_2:C16`, `shadow:2026-12-18_shadow_model_5:C16`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R017

`port:uvlo_state` - interface, verify by assertion (shadow status modelled)

> debounced input UVLO comparator

Aliases: `shadow:2026-12-21_shadow_model_2:C17`, `shadow:2026-12-18_shadow_model_5:C17`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R018

`port:latch_assert` - interface, verify by assertion (shadow status modelled)

> CPLD's own trip into the latch

Aliases: `shadow:2026-12-21_shadow_model_2:C18`, `shadow:2026-12-18_shadow_model_5:C18`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R019

`port:window_trip` - interface, verify by assertion (shadow status modelled)

> overcurrent window exceeded in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_2:C19`, `shadow:2026-12-18_shadow_model_5:C19`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.R020

`port:window_trip_SS` - interface, verify by assertion (shadow status modelled)

> overcurrent window exceeded in S_SS

Aliases: `shadow:2026-12-21_shadow_model_2:C20`, `shadow:2026-12-18_shadow_model_5:C20`
Shadow model: 2026-12-21_shadow_model_2 - modelled; contract at 8725b2a; 4 seeds x 4000 clocks, 31614 values compared; 0 divergences

### fault_cause.D001

`mined:2026-12-21_mine_traces_11:M10` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> INPUT CONTRACT. The OVP inference reads latch_state high with latch_assert low as an analog trip. That is sound only because a CPLD trip raises latch_assert first and the latch and latch_assert clear together (rst_n is the drain button): so on the clock after latch_assert was high the latch never reads set with latch_assert low. A violation would log a CPLD trip as OVP; this points at strike_counter or the latch read-back, not at fault_cause.

Aliases: `mined:2026-12-21_mine_traces_11:M10`
Assertions (imported, unconfirmed unless marked): `fault_cause_sva:a_contract_latch_clears_with_trip`
Covers: `fault_cause_sva:c_contract_latch_clears_with_trip` 27
Tests: tb:fault_cause_tb; through kills: 0 cocotb tests

### fault_cause.D002

`mined:2026-12-21_mine_traces_11:M17` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> INPUT CONTRACT. On the clock after latch_assert is high, the OVP reading (latch_state with latch_assert low) does not change: a CPLD trip and the latch it sets clear together, by reset alone, so latch_assert never falls while the latch reads set. The same condition as the trip contract above, stated as stability; both point at the neighbours, not at fault_cause.

Aliases: `mined:2026-12-21_mine_traces_11:M17`
Assertions (imported, unconfirmed unless marked): `fault_cause_sva:a_contract_no_ovp_after_trip`
Covers: `fault_cause_sva:c_contract_no_ovp_after_trip` 10
Tests: tb:fault_cause_tb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_capture_while_running` | assertion | handwritten |  | 113 | **none** |
| `a_contract_latch_clears_with_trip` | assertion | trace_mined |  | 0 |  (fault_cause.D001) |
| `a_contract_no_ovp_after_trip` | assertion | trace_mined |  | 0 |  (fault_cause.D002) |
| `a_contract_states_exclusive` | assertion | handwritten |  | 2 | **none** |
| `a_hold_when_stopped` | assertion | handwritten |  | 19 | **none** |
| `a_read_clears` | assertion | handwritten |  | 30 | **none** |
| `a_reset_clears` | assertion | handwritten |  | 6 | **none** |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 6 | **none** |
| `a_time_at_episode_start` | assertion | handwritten |  | 67 | **none** |
| `a_time_moves_by_known_path` | assertion | handwritten |  | 55 | **none** |
| `c_capture_in_ss` | cover | handwritten | 14 |  | **none** |
| `c_capture_latch` | cover | handwritten | 20 |  | **none** |
| `c_capture_oc` | cover | handwritten | 22 |  | **none** |
| `c_capture_otp` | cover | handwritten | 32 |  | **none** |
| `c_capture_ovp` | cover | handwritten | 20 |  | **none** |
| `c_capture_uvlo` | cover | handwritten | 21 |  | **none** |
| `c_contract_latch_clears_with_trip` | cover | trace_mined | 27 |  |  (fault_cause.D001) |
| `c_contract_no_ovp_after_trip` | cover | trace_mined | 10 |  |  (fault_cause.D002) |
| `c_hold_when_stopped` | cover | handwritten | 35 |  | **none** |
| `c_merge_after_quiet` | cover | handwritten | 1 |  | **none** |
| `c_ovp_vs_latch` | cover | handwritten | 19 |  | **none** |
| `c_read_beats_capture` | cover | handwritten | 6 |  | **none** |
| `c_read_clears` | cover | handwritten | 64 |  | **none** |
| `c_reset_clears` | cover | handwritten | 6 |  | **none** |
| `c_reset_mid_episode` | cover | handwritten | 1 |  | **none** |
| `c_reset_values_after_pulse` | cover | trace_mined | 2 |  | **none** |
| `c_time_at_episode_start` | cover | handwritten | 55 |  | **none** |
| `c_time_held_as_causes_add` | cover | handwritten | 26 |  | **none** |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `fault_cause.112.AIM.86` | accepted | **none** |
| `fault_cause.146.AIM.4` | accepted | **none** |
