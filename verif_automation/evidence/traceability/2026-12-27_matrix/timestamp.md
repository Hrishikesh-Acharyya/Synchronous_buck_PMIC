# timestamp

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_8 (9 clauses); evidence/ai_runs/2026-12-17_expand_checkers_4 (9 clauses). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- expand_checkers: 2026-12-17_expand_checkers_4 (contract at 8bb66f8): sva/status/timestamp_sva.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| timestamp.R001 | assertion | active | Free-running millisecond counter. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| timestamp.R002 | cross_module | active | Sole purpose is to supply a timestamp to the fault log, so an entry records WHEN a caus... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| timestamp.R003 | assertion | active | The counter free-runs in every supervisor state and wraps naturally; it is cleared only... | 0 (4) | 0/0 (4/4) | 0 (1) | 0/0 (43/0) | 0 (0) | - (100%) | - (yes) |
| timestamp.R004 | cross_module | active | Telemetry only. Drives no control path; removing this module leaves the converter funct... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| timestamp.R005 | assertion | active | PRESCALE_VAL: clocks per timestamp tick. | 0 (4) | 0/0 (4/4) | 0 (1) | 0/0 (44/1) | 0 (0) | - (100%) | - (yes) |
| timestamp.R006 | static | active | TIMESTAMP_W: width of the millisecond counter. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| timestamp.R007 | static | active | Also overridden down, so the natural wrap at 2**TIMESTAMP_W can be reached. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| timestamp.R008 | static | active | PRESCALAR_W: derived from PRESCALE_VAL rather than taken independently, so an override ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| timestamp.R009 | assertion | active | timestamp_ms: the free-running millisecond counter | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| timestamp.R010 | static | active | Counts milliseconds rather than switching cycles, which was the alternative. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| timestamp.R011 | static | active | It would also wrap in about 37 seconds at 450 kHz over TIMESTAMP_W bits, against 4.66 h... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| timestamp.R012 | untestable | active | A host reading a timestamp older than one wrap period cannot distinguish it from a rece... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |

## Requirement detail

### timestamp.R001

`description` - functional, verify by assertion (shadow status modelled)

> Free-running millisecond counter.

Aliases: `shadow:2026-12-21_shadow_model_8:C1`, `shadow:2026-12-18_shadow_model:C1`
Shadow model: 2026-12-21_shadow_model_8 - modelled; contract at 05c9830; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### timestamp.R002

`description` - functional, verify by cross_module (expand_checkers status cross_module)

> Sole purpose is to supply a timestamp to the fault log, so an entry records WHEN a cause occurred and not merely that it did.

Aliases: `shadow:2026-12-21_shadow_model_8:C2`, `shadow:2026-12-18_shadow_model:C2`, `expand:2026-12-17_expand_checkers_4:C1`

### timestamp.R003

`description` - functional, verify by assertion (expand_checkers status added)

> The counter free-runs in every supervisor state and wraps naturally; it is cleared only by rst_n.

Aliases: `shadow:2026-12-21_shadow_model_8:C3`, `shadow:2026-12-18_shadow_model:C3`, `expand:2026-12-17_expand_checkers_4:C5`
Assertions (imported, unconfirmed unless marked): `timestamp_sva:a_counters_zero_in_reset`, `timestamp_sva:a_timestamp_counts_elapsed_ticks`, `timestamp_sva:a_timestamp_increments_on_wrap`, `timestamp_sva:a_timestamp_stable_otherwise`
Covers: `timestamp_sva:c_counters_zero_in_reset` 9, `timestamp_sva:c_timestamp_counts_elapsed_ticks` 26, `timestamp_sva:c_timestamp_stable_otherwise` 119, `timestamp_sva:c_timestamp_wraps` 1
Tests: tb:timestamp_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_8 - modelled; contract at 05c9830; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### timestamp.R004

`description` - functional, verify by cross_module (expand_checkers status cross_module)

> Telemetry only. Drives no control path; removing this module leaves the converter functionally identical.

Aliases: `shadow:2026-12-21_shadow_model_8:C4`, `shadow:2026-12-18_shadow_model:C4`, `expand:2026-12-17_expand_checkers_4:C7`

### timestamp.R005

`param:PRESCALE_VAL` - parameter, verify by assertion (expand_checkers status added)

> PRESCALE_VAL: clocks per timestamp tick.

Aliases: `shadow:2026-12-21_shadow_model_8:C5`, `shadow:2026-12-18_shadow_model:C5`, `expand:2026-12-17_expand_checkers_4:C4`
Assertions (imported, unconfirmed unless marked): `timestamp_sva:a_prescalar_advances_by_one`, `timestamp_sva:a_prescalar_wraps_to_zero`, `timestamp_sva:a_timestamp_counts_elapsed_ticks`, `timestamp_sva:a_timestamp_increments_on_wrap`
Covers: `timestamp_sva:c_prescalar_advances_by_one` 119, `timestamp_sva:c_prescalar_wraps_to_zero` 28, `timestamp_sva:c_timestamp_counts_elapsed_ticks` 26, `timestamp_sva:c_timestamp_wraps` 1
Tests: tb:timestamp_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_8 - modelled; contract at 05c9830; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### timestamp.R006

`param:TIMESTAMP_W` - parameter, verify by static (expand_checkers status static)

> TIMESTAMP_W: width of the millisecond counter.

Aliases: `shadow:2026-12-21_shadow_model_8:C6`, `shadow:2026-12-18_shadow_model:C6`, `expand:2026-12-17_expand_checkers_4:C8`
Shadow model: 2026-12-21_shadow_model_8 - modelled; contract at 05c9830; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### timestamp.R007

`param:TIMESTAMP_W` - parameter, verify by static (expand_checkers status static)

> Also overridden down, so the natural wrap at 2**TIMESTAMP_W can be reached.

Aliases: `shadow:2026-12-21_shadow_model_8:C7`, `shadow:2026-12-18_shadow_model:C7`, `expand:2026-12-17_expand_checkers_4:C8`
Shadow model: 2026-12-21_shadow_model_8 - modelled; contract at 05c9830; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### timestamp.R008

`param:PRESCALAR_W` - parameter, verify by static (expand_checkers status static)

> PRESCALAR_W: derived from PRESCALE_VAL rather than taken independently, so an override cannot leave the two disagreeing.

Aliases: `shadow:2026-12-21_shadow_model_8:C8`, `shadow:2026-12-18_shadow_model:C8`, `expand:2026-12-17_expand_checkers_4:C9`

### timestamp.R009

`port:timestamp_ms` - interface, verify by assertion (shadow status modelled)

> timestamp_ms: the free-running millisecond counter

Aliases: `shadow:2026-12-21_shadow_model_8:C9`, `shadow:2026-12-18_shadow_model:C9`
Shadow model: 2026-12-21_shadow_model_8 - modelled; contract at 05c9830; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### timestamp.R010

`description` - functional, verify by static (expand_checkers status static)

> Counts milliseconds rather than switching cycles, which was the alternative.

Aliases: `expand:2026-12-17_expand_checkers_4:C2`

### timestamp.R011

`description` - functional, verify by static (expand_checkers status static)

> It would also wrap in about 37 seconds at 450 kHz over TIMESTAMP_W bits, against 4.66 hours here.

Aliases: `expand:2026-12-17_expand_checkers_4:C3`

### timestamp.R012

`description` - functional, verify by untestable (expand_checkers status untestable)

> A host reading a timestamp older than one wrap period cannot distinguish it from a recent one, which is a documented limitation rather than a bug - the fault log is read during a debug session, not weeks later.

Aliases: `expand:2026-12-17_expand_checkers_4:C6`

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_counters_zero_in_reset` | assertion | handwritten |  | 10 |  (timestamp.R003) |
| `a_prescalar_advances_by_one` | assertion | handwritten |  | 14 |  (timestamp.R005) |
| `a_prescalar_in_range` | assertion | handwritten |  | 8 | **none** |
| `a_prescalar_wraps_to_zero` | assertion | handwritten |  | 6 |  (timestamp.R005) |
| `a_timestamp_counts_elapsed_ticks` | assertion | contract_extracted |  | 43 |  (timestamp.R003, timestamp.R005) |
| `a_timestamp_increments_on_wrap` | assertion | handwritten |  | 16 |  (timestamp.R003, timestamp.R005) |
| `a_timestamp_stable_otherwise` | assertion | handwritten |  | 5 |  (timestamp.R003) |
| `c_counters_zero_in_reset` | cover | handwritten | 9 |  |  (timestamp.R003) |
| `c_prescalar_advances_by_one` | cover | handwritten | 119 |  |  (timestamp.R005) |
| `c_prescalar_at_max` | cover | handwritten | 28 |  | **none** |
| `c_prescalar_wraps_to_zero` | cover | handwritten | 28 |  |  (timestamp.R005) |
| `c_timestamp_counts_elapsed_ticks` | cover | contract_extracted | 26 |  |  (timestamp.R003, timestamp.R005) |
| `c_timestamp_stable_otherwise` | cover | handwritten | 119 |  |  (timestamp.R003) |
| `c_timestamp_wraps` | cover | handwritten | 1 |  |  (timestamp.R003, timestamp.R005) |
