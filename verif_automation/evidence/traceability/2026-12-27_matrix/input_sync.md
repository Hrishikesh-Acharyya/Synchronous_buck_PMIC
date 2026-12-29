# input_sync

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_9 (5 clauses); evidence/ai_runs/2026-12-17_expand_checkers_6 (6 clauses). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- expand_checkers: 2026-12-17_expand_checkers_6 (contract at 8bb66f8): sva/inputs/input_sync_sva.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| input_sync.R001 | assertion | active | Two-flop synchronizer for a single asynchronous data input. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_sync.R002 | assertion | active | rst_n gives both flops a known, defined value at power-up -- it does not represent or o... | 0 (3) | 0/0 (4/4) | 0 (2) | 0/0 (20/3) | 0 (0) | - (100%) | - (yes) |
| input_sync.R003 | untestable | active | Async clear is used (rather than a synchronous reset) so both flops reach a known state... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (9/0) | 0 (0) | - (100%) | - (yes) |
| input_sync.R004 | assertion | active | RESET_VALUE: Safe value on sync_out before a real sample has propagated through. | 0 (2) | 0/0 (2/2) | 0 (2) | 0/0 (17/0) | 0 (0) | - (100%) | - (yes) |
| input_sync.R005 | cross_module | active | For a fault input, set this to the value that means "fault asserted" -- assume the wors... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |

## Requirement detail

### input_sync.R001

`description` - functional, verify by assertion (shadow status modelled)

> Two-flop synchronizer for a single asynchronous data input.

Aliases: `shadow:2026-12-21_shadow_model_9:C1`, `shadow:2026-12-18_shadow_model_4:C1`
Shadow model: 2026-12-21_shadow_model_9 - modelled; contract at ea16e22; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### input_sync.R002

`description` - functional, verify by assertion (expand_checkers status already_checked)

> rst_n gives both flops a known, defined value at power-up -- it does not represent or override the real state of async_in.

Aliases: `shadow:2026-12-21_shadow_model_9:C2`, `shadow:2026-12-18_shadow_model_4:C2`, `expand:2026-12-17_expand_checkers_6:C1`, `expand:2026-12-17_expand_checkers_6:C2`
Assertions (imported, unconfirmed unless marked): `input_sync_sva:a_one_clock_after_release`, `input_sync_sva:a_sync_out_reads_RESET`, `input_sync_sva:a_two_clock_latency`
Covers: `input_sync_sva:c_one_clock_after_release` 247, `input_sync_sva:c_reset_active` 1257, `input_sync_sva:c_two_clock_latency_and_input_fell` 315104, `input_sync_sva:c_two_clock_latency_and_input_rose` 315110
Tests: suite:host_if, tb:input_sync_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_9 - modelled; contract at ea16e22; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### input_sync.R003

`description` - functional, verify by untestable (expand_checkers status untestable)

> Async clear is used (rather than a synchronous reset) so both flops reach a known state immediately, without waiting for a first clock edge that may be arbitrarily far away after power-on.

Aliases: `shadow:2026-12-21_shadow_model_9:C3`, `shadow:2026-12-18_shadow_model_4:C3`, `expand:2026-12-17_expand_checkers_6:C3`, `expand:2026-12-17_expand_checkers_6:C4`
Assertions (imported, unconfirmed unless marked): `input_sync_sva:a_sync_out_reads_RESET`
Covers: `input_sync_sva:c_reset_active` 1257
Tests: suite:host_if, tb:input_sync_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_9 - modelled; contract at ea16e22; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### input_sync.R004

`param:RESET_VALUE` - parameter, verify by assertion (expand_checkers status already_checked)

> RESET_VALUE: Safe value on sync_out before a real sample has propagated through.

Aliases: `shadow:2026-12-21_shadow_model_9:C4`, `shadow:2026-12-18_shadow_model_4:C4`, `expand:2026-12-17_expand_checkers_6:C5`
Assertions (imported, unconfirmed unless marked): `input_sync_sva:a_one_clock_after_release`, `input_sync_sva:a_sync_out_reads_RESET`
Covers: `input_sync_sva:c_one_clock_after_release` 247, `input_sync_sva:c_reset_active` 1257
Tests: suite:host_if, tb:input_sync_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_9 - modelled; contract at ea16e22; 4 seeds x 4000 clocks, 16011 values compared; 0 divergences

### input_sync.R005

`param:RESET_VALUE` - parameter, verify by cross_module (expand_checkers status cross_module)

> For a fault input, set this to the value that means "fault asserted" -- assume the worst until a real reading proves otherwise.

Aliases: `shadow:2026-12-21_shadow_model_9:C5`, `shadow:2026-12-18_shadow_model_4:C5`, `expand:2026-12-17_expand_checkers_6:C6`

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_one_clock_after_release` | assertion | handwritten |  | 10 |  (input_sync.R002, input_sync.R004) |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 8 | **none** |
| `a_sync_out_reads_RESET` | assertion | handwritten |  | 9 |  (input_sync.R002, input_sync.R003, input_sync.R004) |
| `a_two_clock_latency` | assertion | handwritten |  | 7 |  (input_sync.R002) |
| `c_one_clock_after_release` | cover | handwritten | 247 |  |  (input_sync.R002, input_sync.R004) |
| `c_reset_active` | cover | handwritten | 1257 |  |  (input_sync.R002, input_sync.R003, input_sync.R004) |
| `c_reset_values_after_pulse` | cover | trace_mined | 247 |  | **none** |
| `c_two_clock_latency_and_input_fell` | cover | handwritten | 315104 |  |  (input_sync.R002) |
| `c_two_clock_latency_and_input_rose` | cover | handwritten | 315110 |  |  (input_sync.R002) |
