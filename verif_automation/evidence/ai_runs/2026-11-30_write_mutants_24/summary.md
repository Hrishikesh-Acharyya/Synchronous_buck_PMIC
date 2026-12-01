# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 9; accepted by the gate: 7; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 3 proposed, 2 accepted, 1 rejected |  |
| 001_reg_file_2 | 20 | ok | 3 proposed, 3 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 3 proposed, 2 accepted, 1 rejected |  |

## Rejected by the gate

- `reg_file`: The VERSION register returns the PMIC identity byte instead of the version byte - **the same edit as reg_file.531.SIB.1**
- `reg_file`: wd_restored is cleared by any committing CONTROL change, including an enable, not only a h - **the same edit as reg_file.1012.CTD.3**
