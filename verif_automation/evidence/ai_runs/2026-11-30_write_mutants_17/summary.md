# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 19; accepted by the gate: 17; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 7 proposed, 5 accepted, 2 rejected |  |
| 001_reg_file_2 | 20 | ok | 10 proposed, 10 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 2 proposed, 2 accepted, 0 rejected |  |

## Rejected by the gate

- `reg_file`: STATUS bit 6 reports the threshold unlock armed flag instead of the disable armed flag - **the same edit as reg_file.541.SIB.1**
- `reg_file`: Fault record timestamp byte 0 is read from the millisecond snapshot instead of the frozen  - **make lint already catches it: make lint: UNUSEDSIGNAL**
