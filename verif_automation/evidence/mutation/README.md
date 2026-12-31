# Mutation records

One record per module, added to by every step run on it and never cut: the AI writing mutants (`make ai_mutants`), a mutation run (`make mutate`), the AI judging survivors (`make judge`), and the designer's decisions (`make decide`). `<module>.json` is the record; `<module>.md` is the same record written out to be read. This table is each module's present state, rewritten from the records.

| Module | Mutants | AI-written | Killed | Lint | Covers | Timeout | Survived | Not run | Score | Survivors not decided | Score, explained survivors out | Steps: AI wrote / mutation / AI judged | Last step |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| [`fault_LED`](fault_LED.md) | 224 | 86 | 206 | 18 | 0 | 0 | 0 | 0 | 100.0% | 0 | 100.0% | 7 / 5 / 1 | 2026-12-28 7eecbc8 |
| [`fault_arbiter`](fault_arbiter.md) | 321 | 128 | 257 | 31 | 0 | 0 | 33 | 0 | 89.7% | 0 | 100.0% | 10 / 4 / 1 | 2026-12-21 b5badcd |
| [`fault_cause`](fault_cause.md) | 246 | 110 | 222 | 22 | 0 | 0 | 2 | 0 | 99.2% | 0 | 100.0% | 13 / 3 / 1 | 2026-12-21 c8d89d0 |
| [`hiccup_timer`](hiccup_timer.md) | 55 | 12 | 39 | 11 | 0 | 0 | 5 | 0 | 90.9% | 0 | 100.0% | 6 / 3 / 1 | 2026-12-21 4a7780a |
| [`input_debounce`](input_debounce.md) | 85 | 16 | 79 | 3 | 0 | 0 | 3 | 0 | 96.5% | 0 | 100.0% | 4 / 4 / 1 | 2026-12-28 055a6c9 |
| [`input_sync`](input_sync.md) | 27 | 5 | 20 | 7 | 0 | 0 | 0 | 0 | 100.0% | 0 | 100.0% | 3 / 2 / 0 | 2026-12-21 9aa2883 |
| [`pgood_gen`](pgood_gen.md) | 90 | 18 | 77 | 12 | 0 | 0 | 1 | 0 | 98.9% | 0 | 100.0% | 8 / 4 / 1 | 2026-12-28 26b109f |
| [`pmic_top`](pmic_top.md) | 533 | 380 | 483 | 14 | 2 | 0 | 34 | 0 | 93.6% | 0 | 100.0% | 32 / 27 / 1 | 2026-12-31 3e85303 |
| [`pwm_mask`](pwm_mask.md) | 71 | 11 | 57 | 10 | 0 | 0 | 4 | 0 | 94.4% | 0 | 100.0% | 3 / 4 / 1 | 2026-12-28 53e1d9f |
| [`pwm_stats`](pwm_stats.md) | 123 | 23 | 112 | 10 | 0 | 0 | 1 | 0 | 99.2% | 0 | 100.0% | 6 / 4 / 1 | 2026-12-28 26e6ee6 |
| [`reg_file`](reg_file.md) | 1705 | 531 | 1383 | 229 | 0 | 0 | 93 | 0 | 94.5% | 0 | 100.0% | 57 / 60 / 11 | 2026-12-27 d4ff3c2 |
| [`reset_sync`](reset_sync.md) | 22 | 2 | 17 | 5 | 0 | 0 | 0 | 0 | 100.0% | 0 | 100.0% | 3 / 2 / 0 | 2026-12-21 82aa2e6 |
| [`soft_start`](soft_start.md) | 173 | 50 | 151 | 17 | 0 | 0 | 5 | 0 | 97.1% | 0 | 100.0% | 12 / 4 / 1 | 2026-12-21 369cd37 |
| [`spi_slave`](spi_slave.md) | 657 | 67 | 565 | 49 | 0 | 0 | 43 | 0 | 93.5% | 0 | 100.0% | 8 / 8 / 1 | 2026-12-29 a681b0b |
| [`strike_counter`](strike_counter.md) | 151 | 33 | 117 | 28 | 0 | 0 | 6 | 0 | 96.0% | 0 | 100.0% | 5 / 7 / 1 | 2026-12-21 c1bb1bb |
| [`supervisor`](supervisor.md) | 285 | 76 | 232 | 41 | 0 | 0 | 12 | 0 | 95.8% | 0 | 100.0% | 6 / 3 / 1 | 2026-12-21 0e8a690 |
| [`timestamp`](timestamp.md) | 46 | 5 | 44 | 0 | 0 | 0 | 2 | 0 | 95.7% | 0 | 100.0% | 2 / 4 / 1 | 2026-12-28 5c6fdb5 |

Score = (killed + lint + covers + timeout) / (those + survived), over each mutant's newest outcome. The aim is no undecided survivor, not 100% - see `tools/mutation/README.md`.
