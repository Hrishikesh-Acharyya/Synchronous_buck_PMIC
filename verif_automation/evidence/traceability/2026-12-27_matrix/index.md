# Requirements traceability matrix

Built by `tools/traceability/trace_matrix.py` at commit f2371ea from `requirements/*.json` (449 requirements in 18 tables) and the records in `evidence/` and `$TBBUILD`. No simulation was run for it.

Headline numbers count **confirmed links only**. The figure in brackets also counts the imported links - read from gated AI records and **not yet confirmed** by the designer. Inferred links are never counted (`suggestions.md`).

Of a module's requirements, the percentages are over those whose `verify_by` calls for dynamic evidence (assertion, test, scoreboard); informative, static, cross-module and untestable ones are counted apart.

| Module | R | D | Needs evidence | Informative | Stale | Waived | With an assertion | Exercised (cover hit) | With a kill | Score median / min | Shadow-modelled | Orphan assertions / covers |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---|---|---|
| [SYS](SYS.md) | 51 | 0 | 26 | 19 | 0 | 0 | 0% (0%) | 0% (0%) | 0% (0%) | - / - (- / -) | 0% (0%) | 0 / 0 (0 / 0) |
| [fault_LED](fault_LED.md) | 21 | 1 | 18 | 1 | 0 | 0 | 0% (6%) | 0% (6%) | 0% (6%) | - / - (100% / 100%) | 0% (77%) | 15 / 14 (14 / 13) |
| [fault_arbiter](fault_arbiter.md) | 20 | 0 | 17 | 0 | 0 | 0 | 0% (41%) | 0% (41%) | 0% (41%) | - / - (100% / 100%) | 0% (95%) | 17 / 26 (7 / 12) |
| [fault_cause](fault_cause.md) | 20 | 2 | 20 | 0 | 0 | 0 | 0% (10%) | 0% (10%) | 0% (0%) | - / - (- / -) | 0% (82%) | 10 / 18 (8 / 16) |
| [hiccup_timer](hiccup_timer.md) | 11 | 0 | 7 | 1 | 0 | 0 | 0% (0%) | 0% (0%) | 0% (0%) | - / - (- / -) | 0% (64%) | 9 / 14 (9 / 14) |
| [input_debounce](input_debounce.md) | 11 | 10 | 18 | 0 | 0 | 0 | 0% (56%) | 0% (56%) | 0% (56%) | - / - (100% / 100%) | 0% (38%) | 17 / 18 (7 / 8) |
| [input_sync](input_sync.md) | 5 | 0 | 3 | 0 | 0 | 0 | 0% (67%) | 0% (67%) | 0% (67%) | - / - (100% / 100%) | 0% (80%) | 4 / 5 (1 / 1) |
| [pgood_gen](pgood_gen.md) | 11 | 1 | 8 | 1 | 0 | 0 | 0% (50%) | 0% (50%) | 0% (50%) | - / - (100% / 100%) | 0% (67%) | 11 / 11 (3 / 3) |
| [pmic_top](pmic_top.md) | 21 | 7 | 21 | 0 | 0 | 0 | 0% (71%) | 0% (71%) | 0% (10%) | - / - (100% / 100%) | 0% (0%) | 15 / 22 (0 / 0) |
| [pwm_mask](pwm_mask.md) | 11 | 4 | 13 | 1 | 0 | 0 | 0% (31%) | 0% (31%) | 0% (31%) | - / - (100% / 100%) | 0% (60%) | 19 / 21 (15 / 17) |
| [pwm_stats](pwm_stats.md) | 12 | 0 | 10 | 1 | 0 | 0 | 0% (80%) | 0% (80%) | 0% (80%) | - / - (100% / 100%) | 0% (83%) | 22 / 17 (11 / 8) |
| [reg_file](reg_file.md) | 76 | 9 | 84 | 1 | 0 | 0 | 0% (11%) | 0% (11%) | 0% (7%) | - / - (100% / 100%) | 0% (88%) | 98 / 173 (89 / 164) |
| [reset_sync](reset_sync.md) | 4 | 0 | 2 | 0 | 0 | 0 | 0% (50%) | 0% (50%) | 0% (50%) | - / - (100% / 100%) | 0% (75%) | 3 / 7 (0 / 0) |
| [soft_start](soft_start.md) | 17 | 0 | 17 | 0 | 0 | 0 | 0% (0%) | 0% (0%) | 0% (0%) | - / - (- / -) | 0% (100%) | 16 / 24 (16 / 24) |
| [spi_slave](spi_slave.md) | 64 | 8 | 68 | 3 | 0 | 0 | 0% (12%) | 0% (12%) | 0% (12%) | - / - (100% / 100%) | 0% (83%) | 42 / 42 (34 / 34) |
| [strike_counter](strike_counter.md) | 17 | 4 | 20 | 0 | 0 | 0 | 0% (20%) | 0% (20%) | 0% (20%) | - / - (100% / 100%) | 0% (76%) | 22 / 31 (18 / 27) |
| [supervisor](supervisor.md) | 18 | 1 | 19 | 0 | 0 | 0 | 0% (5%) | 0% (5%) | 0% (5%) | - / - (100% / 100%) | 0% (89%) | 18 / 35 (17 / 34) |
| [timestamp](timestamp.md) | 12 | 0 | 4 | 0 | 0 | 0 | 0% (50%) | 0% (50%) | 0% (50%) | - / - (100% / 100%) | 0% (50%) | 7 / 7 (1 / 1) |

Totals: 402 contract and system requirements, 47 derived; 375 call for dynamic evidence, 28 are informative, 0 stale, 0 waived.

Mutation scores: of 62 live survivors (not decided equivalent), 0 sit in a gap-closure group whose checks link to a requirement; the rest count against no requirement, so a score reads 100% wherever none is mapped. Read the scores with gap 7.

## Gaps

Each is a section of [gaps.md](gaps.md), with every id.

| # | Gap | Confirmed (headline) | With imported links (unconfirmed) |
|---|---|---:|---:|
| 1 | requirements that call for evidence with no assertion, cover or test | 375 | 297 |
| 2 | requirements whose only links are imported (unconfirmed) | 352 | - |
| 3 | assertions whose paired covers never hit / with no cover / covers at zero | 0 / 2 / 0 | - |
| 4 | requirements whose assertions killed no mutant | 0 | 21 |
| 5 | requirements no test exercises (no cover hit) | 375 | 297 |
| 6 | assertions / covers tracing to no requirement | 345 / 485 | 250 / 376 |
| 6 | tests / functional bins tracing to no requirement | 206 / 195 | 166 / 195 |
| 7 | live survivors mapped to no requirement (of 62 live) | 62 | 62 |
| 8 | stale requirements / stale or missing inputs / modules with contract text no requirement quotes | 0 / 10 / 11 | - |
| 9 | dangling links / labels cited in records that no longer exist / undefined ids | 0 / 35 / 25 | - |
| 10 | static or untestable requirements with no static evidence and no reason | 30 | - |
| 11 | waived requirements / waiver candidates / change requests | 0 / 2 / 6 | - |
| 12 | SYS requirements unallocated / allocated but unconfirmed; module requirements with no parent | 22 / 10; 388 | - |

## Evidence

- Checkers: 17; PAC groups 253; assertions 345, covers 485. By where they came from: contract_extracted 7 / 8; gap_closure 76 / 165; handwritten 194 / 245; trace_mined 68 / 67 (assertions / covers; handwritten is everything outside a gap-closure, contract-extracted or trace-mined section, which the AI steps wrote and their gates passed).
- Mutation records: 17 modules, covers 2, killed 4059, lint 506, survived 247, withdrawn 32. Bare labels read as more than one checker's: 2 kill attributions.
- Regression builds read: 18 under $TBBUILD; tests 204 (189 cocotb).
- Functional coverage bins: host_if 83, pmic_top_cocotb 112 (soak coverage XML).
- Shadow-model runs: 35; trace-mining runs 45; gap-closure runs (gate passed) 76; expand_checkers runs 8.
- Lint: `verif_automation/evidence/lint/2026-11-13_lint.txt`, 0 errors, 0 warnings at 473dabf.
- Formal: none.

## Stale and missing inputs

- shadow model, fault_cause: 2026-12-21_shadow_model_2 (contract at 8725b2a): rtl-systemverilog/telemetry/fault_cause.sv changed since
- shadow model, pwm_mask: 2026-12-21_shadow_model_12 (contract at fdc80f0): rtl-systemverilog/protect/pwm_mask.sv changed since
- shadow model, reg_file: 2026-12-21_shadow_model_15 (contract at 68c3366): rtl-systemverilog/telemetry/reg_file.sv changed since
- expand_checkers, fault_arbiter: 2026-12-17_expand_checkers_3 (contract at 8bb66f8): rtl-systemverilog/protect/fault_arbiter.sv, sva/protect/fault_arbiter_sva.sv changed since
- expand_checkers, input_sync: 2026-12-17_expand_checkers_6 (contract at 8bb66f8): sva/inputs/input_sync_sva.sv changed since
- expand_checkers, pgood_gen: 2026-12-17_expand_checkers_2 (contract at 8bb66f8): rtl-systemverilog/status/pgood_gen.sv, sva/status/pgood_gen_sva.sv changed since
- expand_checkers, pmic_top: 2026-12-17_expand_checkers_8 (contract at a7e630f): sva/top/pmic_top_sva.sv changed since
- expand_checkers, pwm_stats: 2026-12-17_expand_checkers_7 (contract at 8bb66f8): rtl-systemverilog/telemetry/pwm_stats.sv, sva/telemetry/pwm_stats_sva.sv changed since
- expand_checkers, timestamp: 2026-12-17_expand_checkers_4 (contract at 8bb66f8): sva/status/timestamp_sva.sv changed since
- mutation, pmic_top: newest mutation run at e5eacd6 (2026-12-16): sva/top/pmic_top_sva.sv changed since

## Known limits

- **No formal verification.** No property in this flow is proved: there is no SymbiYosys or other formal run anywhere in the repository. Every assertion is checked only on the clocks a simulation reached, so an assertion that never failed holds on those runs, not in general. The formal column is kept and is empty.
- **Imported links are unconfirmed.** Every link the seeding read from a gated AI record (expand_checkers clause tables, shadow-model runs, kept trace-mined properties) is shown beside the headline, never in it, until the designer sets confirmed: true. Inferred links (suggestions.md) are never counted at all.
- **The requirement tables are a seeded first draft.** The boundaries come from the shadow-model clause segmentation; the designer has not yet reviewed them.
- **Per-requirement mutation scores are kill-attributed.** A requirement's mutants are the ones its assertions caught plus the live survivors of gap groups its assertions close; they are not an independently sampled fault set per requirement, and a mutant caught by several requirements' assertions counts for each.
- **cocotb tests are credited at suite level and through kills.** A cocotb suite's regression is one run, so cover hits credit the suite, not a test; a test is credited to a requirement only when it failed on a mutant that one of the requirement's assertions also caught. No test was rerun alone.
- **Cover hits are those of the newest regression build on this machine** ($TBBUILD), which may be older than the checker; every such build is listed under stale inputs.

