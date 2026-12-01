# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 11; accepted by the gate: 9; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 5 proposed, 4 accepted, 1 rejected |  |
| 001_reg_file_2 | 20 | ok | 4 proposed, 3 accepted, 1 rejected |  |
| 001_reg_file_3 | 10 | ok | 2 proposed, 2 accepted, 0 rejected |  |

## Rejected by the gate

- `reg_file`: TRIP_SS and MAX_STRIKES writes are staged into each other's temp register (non-adjacent pa - **the lines it replaces are not in the file**
- `reg_file`: The fault record is cleared when the live timestamp's top byte (0x1A) is read, instead of  - **the same edit as reg_file.260.SIB.2**
