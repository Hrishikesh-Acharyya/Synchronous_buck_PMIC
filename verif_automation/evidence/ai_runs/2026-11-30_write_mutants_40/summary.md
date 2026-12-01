# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 12; accepted by the gate: 11; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 7 proposed, 6 accepted, 1 rejected |  |
| 001_reg_file_2 | 20 | ok | 2 proposed, 2 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 3 proposed, 3 accepted, 0 rejected |  |

## Rejected by the gate

- `reg_file`: A write to DISABLE_KEY also cancels a pending SCRATCH write staged earlier in the transact - **the lines it replaces are not in the file**
