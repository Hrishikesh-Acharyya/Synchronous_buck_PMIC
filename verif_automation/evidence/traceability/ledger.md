# Traceability matrix ledger

One row per recorded run of `make trace_matrix RECORD=1`, oldest first. Each run's whole matrix - index, per-module tables, gap report, csv, json with every input's hash - and its self-check are in the folder named in its row. The matrix is deterministic: no AI, no simulation. Gap numbers are confirmed links only, with the imported (unconfirmed) links in brackets; the gap numbers are those of `gaps.md`.

| Run | Date | Commit | Folder | Requirements | Links confirmed | Evidence | Gap 1 no evidence | Gap 2 only imported | Gap 4 killed nothing | Gap 5 untested | Gap 6 orphan assertions / covers | Gap 7 unmapped survivors | Stale inputs | Self-check |
|---|---|---|---|---:|---:|---|---|---:|---|---|---|---|---:|---|
| T1 | 2026-12-27 | f2371ea | `2026-12-27_matrix/` | 449 (375 need evidence) | 0 of 485 | 345 assertions / 485 covers, 4059 killed mutants, 18 builds | 375 (297) | 352 | 0 (21) | 375 (297) | 345 / 485 (250 / 376) | 62 (62) of 62 | 10 | 0 errors, 10 warnings - pass |
