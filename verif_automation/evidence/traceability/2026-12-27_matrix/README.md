# Traceability matrix at commit f2371ea, recorded 2026-12-27

`make trace_matrix RECORD=1` (`tools/traceability/trace_matrix.py --record`) at commit f2371ea: the build of `build/trace_matrix/` copied here unchanged, with the self-check's output (`trace_check.txt`). Built from the requirement tables and the recorded evidence at that commit, and the regression results under `$TBBUILD` on the machine it ran on (their hashes are in `matrix.json`, `inputs`). No simulation was run for it.

Start at [index.md](index.md); the gaps with every id are in [gaps.md](gaps.md).

- Requirements: 449 in 18 tables, 375 calling for dynamic evidence; 0 stale, 0 waived.
- Links: 485 stored, 0 confirmed by the designer.
- Evidence: 17 checkers, 345 assertions / 485 covers; 4059 killed mutants in 17 mutation records; 18 regression builds; no formal run.
- Headline gaps, confirmed links only (with the imported links in brackets): no assertion, cover or test 375 (297); assertions killed nothing 0 (21); untested 375 (297); orphan assertions / covers 345 / 485 (250 / 376); live survivors mapped to no requirement 62 (62) of 62. Only imported links: 352.
- Stale or missing inputs: 10 (gaps.md section 8). Self-check: trace_check at f2371ea: 0 errors, 10 warnings - pass
