# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 24; accepted by the gate: 23; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 9 proposed, 9 accepted, 0 rejected |  |
| 001_reg_file_2 | 20 | ok | 8 proposed, 8 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 7 proposed, 6 accepted, 1 rejected |  |

## Rejected by the gate

- `reg_file`: A physical enable-switch rise clears wd_restored as if the host had re-commanded the state - **the same edit as reg_file.1013.AIM.34**
