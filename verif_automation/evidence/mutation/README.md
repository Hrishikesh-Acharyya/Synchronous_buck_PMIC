# Mutation records

One record per module, added to by every step run on it and never cut: the AI writing mutants (`make ai_mutants`), a mutation run (`make mutate`), the AI judging survivors (`make judge`), and the designer's decisions (`make decide`). `<module>.json` is the record; `<module>.md` is the same record written out to be read. This table is each module's present state, rewritten from the records.

| Module | Mutants | AI-written | Killed | Lint | Covers | Timeout | Survived | Not run | Score | Survivors not decided | Score, explained survivors out | Steps: AI wrote / mutation / AI judged | Last step |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| [`fault_LED`](fault_LED.md) | 224 | 86 | 205 | 18 | 0 | 0 | 1 | 0 | 99.6% | 0 | 100.0% | 7 / 3 / 1 | 2026-12-03 2813742 |
| [`fault_arbiter`](fault_arbiter.md) | 321 | 128 | 257 | 31 | 0 | 0 | 33 | 0 | 89.7% | 0 | 100.0% | 10 / 3 / 1 | 2026-12-03 dd43808 |
| [`fault_cause`](fault_cause.md) | 246 | 110 | 217 | 22 | 0 | 0 | 7 | 0 | 97.2% | 0 | 100.0% | 13 / 2 / 1 | 2026-12-03 2222a32 |
| [`hiccup_timer`](hiccup_timer.md) | 55 | 12 | 39 | 11 | 0 | 0 | 5 | 0 | 90.9% | 0 | 100.0% | 6 / 2 / 1 | 2026-12-03 d5dd4ad |
| [`input_debounce`](input_debounce.md) | 85 | 16 | 77 | 3 | 2 | 0 | 3 | 0 | 96.5% | 0 | 100.0% | 4 / 2 / 1 | 2026-12-03 22aeefb |
| [`input_sync`](input_sync.md) | 27 | 5 | 20 | 7 | 0 | 0 | 0 | 0 | 100.0% | 0 | 100.0% | 3 / 1 / 0 | 2026-11-14 f1ac829 |
| [`pgood_gen`](pgood_gen.md) | 90 | 18 | 53 | 12 | 21 | 0 | 4 | 0 | 95.6% | 0 | 100.0% | 8 / 2 / 1 | 2026-12-03 22aeefb |
| [`pmic_top`](pmic_top.md) | 533 | 380 | 473 | 13 | 2 | 0 | 35 | 10 | 93.3% | 0 | 97.6% | 32 / 21 / 1 | 2026-12-16 c7e552f |
| [`pwm_mask`](pwm_mask.md) | 71 | 11 | 55 | 10 | 0 | 0 | 6 | 0 | 91.5% | 0 | 100.0% | 3 / 2 / 1 | 2026-12-02 d653a56 |
| [`pwm_stats`](pwm_stats.md) | 123 | 23 | 112 | 10 | 0 | 0 | 1 | 0 | 99.2% | 0 | 100.0% | 6 / 2 / 1 | 2026-12-03 1a99e0f |
| [`reg_file`](reg_file.md) | 1705 | 531 | 1368 | 229 | 11 | 0 | 97 | 0 | 94.3% | 0 | 100.0% | 57 / 58 / 11 | 2026-12-15 09cbab4 |
| [`reset_sync`](reset_sync.md) | 22 | 2 | 17 | 5 | 0 | 0 | 0 | 0 | 100.0% | 0 | 100.0% | 3 / 1 / 0 | 2026-11-14 67e70aa |
| [`soft_start`](soft_start.md) | 173 | 50 | 151 | 17 | 0 | 0 | 5 | 0 | 97.1% | 0 | 100.0% | 12 / 3 / 1 | 2026-12-03 0a94c4d |
| [`spi_slave`](spi_slave.md) | 657 | 67 | 564 | 49 | 0 | 0 | 44 | 0 | 93.3% | 0 | 100.0% | 8 / 5 / 1 | 2026-12-03 e534548 |
| [`strike_counter`](strike_counter.md) | 151 | 33 | 112 | 28 | 0 | 0 | 11 | 0 | 92.7% | 0 | 100.0% | 5 / 6 / 1 | 2026-12-03 699609e |
| [`supervisor`](supervisor.md) | 285 | 76 | 232 | 41 | 0 | 0 | 12 | 0 | 95.8% | 0 | 100.0% | 6 / 2 / 1 | 2026-11-27 1845232 |
| [`timestamp`](timestamp.md) | 46 | 5 | 43 | 0 | 0 | 0 | 3 | 0 | 93.5% | 0 | 100.0% | 2 / 2 / 1 | 2026-12-03 8614145 |

Score = (killed + lint + covers + timeout) / (those + survived), over each mutant's newest outcome. The aim is no undecided survivor, not 100% - see `tools/mutation/README.md`.
