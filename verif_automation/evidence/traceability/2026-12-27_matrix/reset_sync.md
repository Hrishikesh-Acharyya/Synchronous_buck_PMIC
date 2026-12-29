# reset_sync

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_10 (4 clauses); evidence/ai_runs/2026-12-17_expand_checkers_5 (5 clauses). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| reset_sync.R001 | assertion | active | Two-flop synchronizer for the supervisor clock domain. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| reset_sync.R002 | untestable | active | Reset asserts asynchronously the instant rst_n_enter falls, | 0 (2) | 0/0 (3/3) | 0 (1) | 0/0 (13/1) | 0 (0) | - (100%) | - (yes) |
| reset_sync.R003 | assertion | active | and releases synchronously two clocks after rst_n_enter rises, | 0 (2) | 0/0 (6/6) | 0 (1) | 0/0 (16/4) | 0 (0) | - (100%) | - (yes) |
| reset_sync.R004 | cross_module | active | so every flop clocked by clk comes out of reset on the same edge. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |

## Requirement detail

### reset_sync.R001

`description` - functional, verify by assertion (shadow status modelled)

> Two-flop synchronizer for the supervisor clock domain.

Aliases: `shadow:2026-12-21_shadow_model_10:C1`, `shadow:2026-12-18_shadow_model_3:C1`
Shadow model: 2026-12-21_shadow_model_10 - modelled; contract at cf1f475; 4 seeds x 4000 clocks, 15931 values compared; 0 divergences

### reset_sync.R002

`description` - functional, verify by untestable (expand_checkers status untestable)

> Reset asserts asynchronously the instant rst_n_enter falls,

Aliases: `shadow:2026-12-21_shadow_model_10:C2`, `shadow:2026-12-18_shadow_model_3:C2`, `expand:2026-12-17_expand_checkers_5:C1`, `expand:2026-12-17_expand_checkers_5:C2`
Assertions (imported, unconfirmed unless marked): `reset_sync_sva:a_exit_low_in_reset`, `reset_sync_sva:a_no_early_release`
Covers: `reset_sync_sva:c_first_edge_after_release` 7, `reset_sync_sva:c_reset_held` 23, `reset_sync_sva:c_second_edge_after_release` 6
Tests: tb:reset_sync_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_10 - modelled; contract at cf1f475; 4 seeds x 4000 clocks, 15931 values compared; 0 divergences

### reset_sync.R003

`description` - functional, verify by assertion (expand_checkers status already_checked)

> and releases synchronously two clocks after rst_n_enter rises,

Aliases: `shadow:2026-12-21_shadow_model_10:C3`, `shadow:2026-12-18_shadow_model_3:C3`, `expand:2026-12-17_expand_checkers_5:C3`, `expand:2026-12-17_expand_checkers_5:C4`
Assertions (imported, unconfirmed unless marked): `reset_sync_sva:a_no_early_release`, `reset_sync_sva:a_release_on_time`
Covers: `reset_sync_sva:c_first_edge_after_release` 7, `reset_sync_sva:c_narrow_glitch` 1, `reset_sync_sva:c_release_edge` 6, `reset_sync_sva:c_release_held` 6, `reset_sync_sva:c_release_pulse_too_short` 1, `reset_sync_sva:c_second_edge_after_release` 6
Tests: tb:reset_sync_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_10 - modelled; contract at cf1f475; 4 seeds x 4000 clocks, 15931 values compared; 0 divergences

### reset_sync.R004

`description` - functional, verify by cross_module (expand_checkers status cross_module)

> so every flop clocked by clk comes out of reset on the same edge.

Aliases: `shadow:2026-12-21_shadow_model_10:C4`, `shadow:2026-12-18_shadow_model_3:C4`, `expand:2026-12-17_expand_checkers_5:C5`

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_exit_low_in_reset` | assertion | handwritten |  | 5 |  (reset_sync.R002) |
| `a_no_early_release` | assertion | handwritten |  | 12 |  (reset_sync.R002, reset_sync.R003) |
| `a_release_on_time` | assertion | handwritten |  | 7 |  (reset_sync.R003) |
| `c_first_edge_after_release` | cover | handwritten | 7 |  |  (reset_sync.R002, reset_sync.R003) |
| `c_narrow_glitch` | cover | handwritten | 1 |  |  (reset_sync.R003) |
| `c_release_edge` | cover | handwritten | 6 |  |  (reset_sync.R003) |
| `c_release_held` | cover | handwritten | 6 |  |  (reset_sync.R003) |
| `c_release_pulse_too_short` | cover | handwritten | 1 |  |  (reset_sync.R003) |
| `c_reset_held` | cover | handwritten | 23 |  |  (reset_sync.R002) |
| `c_second_edge_after_release` | cover | handwritten | 6 |  |  (reset_sync.R002, reset_sync.R003) |
