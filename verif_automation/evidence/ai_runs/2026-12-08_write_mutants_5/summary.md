# Mutants written by the AI step - 2026-12-08 - commit b4a23c2

Agent: Claude Code (claude -p), read-only; model(s): claude-opus-5-5
Modules: 1; mutants asked for: 40; proposed: 11; accepted by the gate: 9; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 8 proposed, 8 accepted, 0 rejected |  |
| 001_reg_file_2 | 20 | ok | 3 proposed, 1 accepted, 2 rejected |  |

## Rejected by the gate

- `reg_file`: STATUS bit 4 reports the one-clock enable-switch rising-edge pulse instead of the debounce - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `reg_file`: The fault-record clear is taken on the first byte of a read transaction at 0x20 instead of - **make lint already catches it: make lint: UNUSEDSIGNAL**
