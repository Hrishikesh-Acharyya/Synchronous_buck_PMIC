# pgood_gen

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_7 (11 clauses); evidence/ai_runs/2026-12-17_expand_checkers_2 (6 clauses); 1 mine_traces runs (1 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- expand_checkers: 2026-12-17_expand_checkers_2 (contract at 8bb66f8): rtl-systemverilog/status/pgood_gen.sv, sva/status/pgood_gen_sva.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| pgood_gen.R001 | none | active | Power-good indicator. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pgood_gen.R002 | assertion | active | Asserts PGOOD once the output comparator has reported a good rail continuously for a qu... | 0 (5) | 0/0 (6/6) | 0 (1) | 0/0 (76/1) | 0 (0) | - (100%) | - (yes) |
| pgood_gen.R003 | assertion | active | PGOOD drives the changeover that moves the secondary analog circuitry off the input LDO... | 0 (2) | 0/0 (2/2) | 0 (1) | 0/0 (48/0) | 0 (0) | - (100%) | - (yes) |
| pgood_gen.R004 | assertion | active | PGOOD_DELAY_CYCLES: switching cycles the rail must be continuously good before PGOOD as... | 0 (4) | 0/0 (4/4) | 0 (1) | 0/0 (70/0) | 0 (0) | - (100%) | - (yes) |
| pgood_gen.R005 | static | active | Overridden far below the default in simulation. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pgood_gen.R006 | assertion | active | PGOOD rises on the PGOOD_DELAY_CYCLES-th pwm_sync falling edge of an unbroken run with ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pgood_gen.R007 | static | active | PGOOD_DELAY_W: width of the qualifying counter, derived so a call-site override cannot ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pgood_gen.R008 | assertion | active | synchronised raw PWM, for the cycle boundary | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pgood_gen.R009 | assertion | active | synchronised output comparator, high when the rail is above threshold | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pgood_gen.R010 | cross_module | active | high only while the supervisor is in S_RUN | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pgood_gen.R011 | assertion | active | power good, to the supply changeover and telemetry | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pgood_gen.D001 | assertion | active | pwm_fall, the module's cycle-boundary pulse, is high on exactly the clocks where pwm_sy... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (18/1) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### pgood_gen.R001

`description` - informative, verify by none (shadow not_modelled: A title.)

> Power-good indicator.

Aliases: `shadow:2026-12-21_shadow_model_7:C1`

### pgood_gen.R002

`description` - functional, verify by assertion (expand_checkers status already_checked)

> Asserts PGOOD once the output comparator has reported a good rail continuously for a qualifying period while the supervisor is regulating, and drops it immediately when either condition fails.

Aliases: `shadow:2026-12-21_shadow_model_7:C2`, `expand:2026-12-17_expand_checkers_2:C1`, `expand:2026-12-17_expand_checkers_2:C2`
Assertions (imported, unconfirmed unless marked): `pgood_gen_sva:a_pgood_assertion`, `pgood_gen_sva:a_pgood_asserts_when_qualified`, `pgood_gen_sva:a_pgood_drops_immediately`, `pgood_gen_sva:a_pgood_low_until_timed_qualified`, `pgood_gen_sva:a_qualify_counter_matches_pwm_sync_falls`
Covers: `pgood_gen_sva:c_buck_is_not_in_smooth_run` 21, `pgood_gen_sva:c_first_edge_after_reset_good` 1, `pgood_gen_sva:c_pgood_assertion` 55, `pgood_gen_sva:c_pgood_asserts_when_qualified` 55, `pgood_gen_sva:c_qualify_counter_midcount` 208, `pgood_gen_sva:c_timed_count_short_rail_good` 277
Tests: tb:pgood_gen_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.R003

`description` - functional, verify by assertion (expand_checkers status already_checked)

> PGOOD drives the changeover that moves the secondary analog circuitry off the input LDO and onto the converter's own output, so assertion is deliberately slow and deassertion deliberately immediate: a load must be handed back to the LDO before the rail collapses, not after.

Aliases: `shadow:2026-12-21_shadow_model_7:C3`, `expand:2026-12-17_expand_checkers_2:C3`
Assertions (imported, unconfirmed unless marked): `pgood_gen_sva:a_pgood_drops_immediately`, `pgood_gen_sva:a_pgood_low_until_timed_qualified`
Covers: `pgood_gen_sva:c_buck_is_not_in_smooth_run` 21, `pgood_gen_sva:c_timed_count_short_rail_good` 277
Tests: tb:pgood_gen_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.R004

`param:PGOOD_DELAY_CYCLES` - parameter, verify by assertion (expand_checkers status already_checked)

> PGOOD_DELAY_CYCLES: switching cycles the rail must be continuously good before PGOOD asserts.

Aliases: `shadow:2026-12-21_shadow_model_7:C4`, `expand:2026-12-17_expand_checkers_2:C4`
Assertions (imported, unconfirmed unless marked): `pgood_gen_sva:a_pgood_low_until_timed_qualified`, `pgood_gen_sva:a_qualify_counter_matches_pwm_sync_falls`, `pgood_gen_sva:a_qualify_counter_resets`, `pgood_gen_sva:a_run_counter_advances_on_pwm_fall`
Covers: `pgood_gen_sva:c_first_edge_after_reset_good` 1, `pgood_gen_sva:c_qualify_counter_midcount` 208, `pgood_gen_sva:c_run_counter_advances_on_pwm_fall` 42, `pgood_gen_sva:c_timed_count_short_rail_good` 277
Tests: tb:pgood_gen_tb; through kills: 0 cocotb tests
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.R005

`param:PGOOD_DELAY_CYCLES` - parameter, verify by static (shadow not_modelled: Elaboration fact; the value is taken from the parameters.)

> Overridden far below the default in simulation.

Aliases: `shadow:2026-12-21_shadow_model_7:C5`, `shadow:2026-12-17_shadow_model:C6`

### pgood_gen.R006

`param:PGOOD_DELAY_CYCLES` - parameter, verify by assertion (shadow status modelled)

> PGOOD rises on the PGOOD_DELAY_CYCLES-th pwm_sync falling edge of an unbroken run with pgood_comp and run_active high, so the partial cycle in which the run began counts as the first (intended; up to one cycle short).

Aliases: `shadow:2026-12-21_shadow_model_7:C6`
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.R007

`param:PGOOD_DELAY_W` - parameter, verify by static (expand_checkers status static)

> PGOOD_DELAY_W: width of the qualifying counter, derived so a call-site override cannot truncate it

Aliases: `shadow:2026-12-21_shadow_model_7:C7`, `expand:2026-12-17_expand_checkers_2:C5`

### pgood_gen.R008

`port:pwm_sync` - interface, verify by assertion (shadow status modelled)

> synchronised raw PWM, for the cycle boundary

Aliases: `shadow:2026-12-21_shadow_model_7:C8`, `shadow:2026-12-17_shadow_model:C8`
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.R009

`port:pgood_comp` - interface, verify by assertion (shadow status modelled)

> synchronised output comparator, high when the rail is above threshold

Aliases: `shadow:2026-12-21_shadow_model_7:C9`, `shadow:2026-12-17_shadow_model:C9`
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.R010

`port:run_active` - interface, verify by cross_module (expand_checkers status cross_module)

> high only while the supervisor is in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_7:C10`, `shadow:2026-12-17_shadow_model:C10`, `expand:2026-12-17_expand_checkers_2:C6`, `expand:2026-12-17_expand_checkers:C6`
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.R011

`port:PGOOD` - interface, verify by assertion (shadow status modelled)

> power good, to the supply changeover and telemetry

Aliases: `shadow:2026-12-21_shadow_model_7:C11`
Shadow model: 2026-12-21_shadow_model_7 - modelled; contract at b86e6a6; 4 seeds x 2000 clocks, 7931 values compared; 0 divergences

### pgood_gen.D001

`mined:2026-12-18_mine_traces:M3` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> pwm_fall, the module's cycle-boundary pulse, is high on exactly the clocks where pwm_sync has just fallen - one clock per switching cycle, never otherwise - on every clock after the first out of reset. Group 5 takes the pulse as the witness for a counter step and group 7 checks the counter against falling edges seen from outside, so a wrong pulse shows only while the counter is counting; a pulse that fires spuriously, or not at all, while the counter is cleared or saturated passed both. Trace mining found the relation on every counted clock pair of five traces (119,958).

Aliases: `mined:2026-12-18_mine_traces:M3`
Assertions (imported, unconfirmed unless marked): `pgood_gen_sva:a_pwm_fall_is_pwm_sync_falling_edge`
Covers: `pgood_gen_sva:c_pwm_fall_is_pwm_sync_falling_edge` 49
Tests: tb:pgood_gen_tb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_dip_on_cycle_boundary_restarts` | assertion | gap_closure |  | 12 | **none** |
| `a_pgood_assertion` | assertion | handwritten |  | 13 |  (pgood_gen.R002) |
| `a_pgood_asserts_when_qualified` | assertion | contract_extracted |  | 34 |  (pgood_gen.R002) |
| `a_pgood_drops_immediately` | assertion | handwritten |  | 9 |  (pgood_gen.R002, pgood_gen.R003) |
| `a_pgood_low_until_timed_qualified` | assertion | gap_closure |  | 43 |  (pgood_gen.R002, pgood_gen.R003, pgood_gen.R004) |
| `a_pwm_fall_is_pwm_sync_falling_edge` | assertion | trace_mined |  | 18 |  (pgood_gen.D001) |
| `a_qualify_counter_matches_pwm_sync_falls` | assertion | gap_closure |  | 59 |  (pgood_gen.R002, pgood_gen.R004) |
| `a_qualify_counter_resets` | assertion | handwritten |  | 14 |  (pgood_gen.R004) |
| `a_qualify_counter_saturates` | assertion | handwritten |  | 7 | **none** |
| `a_rst_n_mean_pgood_low` | assertion | handwritten |  | 7 | **none** |
| `a_run_counter_advances_on_pwm_fall` | assertion | handwritten |  | 3 |  (pgood_gen.R004) |
| `c_buck_is_not_in_smooth_run` | cover | handwritten | 21 |  |  (pgood_gen.R002, pgood_gen.R003) |
| `c_dip_on_cycle_boundary` | cover | gap_closure | 2 |  | **none** |
| `c_first_edge_after_reset_good` | cover | gap_closure | 1 |  |  (pgood_gen.R002, pgood_gen.R004) |
| `c_pgood_assertion` | cover | handwritten | 55 |  |  (pgood_gen.R002) |
| `c_pgood_asserts_when_qualified` | cover | contract_extracted | 55 |  |  (pgood_gen.R002) |
| `c_pwm_fall_is_pwm_sync_falling_edge` | cover | trace_mined | 49 |  |  (pgood_gen.D001) |
| `c_qualify_counter_midcount` | cover | gap_closure | 208 |  |  (pgood_gen.R002, pgood_gen.R004) |
| `c_qualify_counter_saturates` | cover | handwritten | 61 |  | **none** |
| `c_rst_n_mean_pgood_low` | cover | handwritten | 6 |  | **none** |
| `c_run_counter_advances_on_pwm_fall` | cover | handwritten | 42 |  |  (pgood_gen.R004) |
| `c_timed_count_short_rail_good` | cover | gap_closure | 277 |  |  (pgood_gen.R002, pgood_gen.R003, pgood_gen.R004) |
