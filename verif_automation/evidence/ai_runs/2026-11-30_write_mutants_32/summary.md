# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 11; accepted by the gate: 10; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 5 proposed, 5 accepted, 0 rejected |  |
| 001_reg_file_2 | 20 | ok | 5 proposed, 4 accepted, 1 rejected |  |
| 001_reg_file_3 | 10 | ok | 1 proposed, 1 accepted, 0 rejected |  |

## Rejected by the gate

- `reg_file`: FCOUNT_RUN and FCOUNT_SS return each other's counter via a different pair edit shape - **the same edit as reg_file.552.AIM.59**
