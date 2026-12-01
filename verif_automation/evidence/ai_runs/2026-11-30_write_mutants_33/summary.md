# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 17; accepted by the gate: 14; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 6 proposed, 6 accepted, 0 rejected |  |
| 001_reg_file_2 | 20 | ok | 7 proposed, 7 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 4 proposed, 1 accepted, 3 rejected |  |

## Rejected by the gate

- `reg_file`: A HICCUP_0 write sets the HICCUP_1 dirty bit, so byte 0 is never recorded as written - **the same edit as reg_file.677.BSL.2**
- `reg_file`: A CLEAN_RUN_2 write sets the CLEAN_RUN_1 dirty bit, so the top byte is never recorded as w - **the same edit as reg_file.719.BSL.2**
- `reg_file`: A CLEAN_RUN_0 write sets the CYC_PER_STEP dirty bit instead of the CLEAN_RUN byte-0 bit - **the same edit as reg_file.705.BSL.1**
