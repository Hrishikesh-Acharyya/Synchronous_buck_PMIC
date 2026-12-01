# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 18; accepted by the gate: 15; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 5 proposed, 4 accepted, 1 rejected |  |
| 001_reg_file_2 | 20 | ok | 8 proposed, 7 accepted, 1 rejected |  |
| 001_reg_file_3 | 10 | ok | 5 proposed, 4 accepted, 1 rejected |  |

## Rejected by the gate

- `reg_file`: A CONTROL enable write drops the threshold unlock instead of the disable arming - **the same edit as reg_file.960.SIB.1**
- `reg_file`: MAX_STRIKES commit takes its value from the MAX_ON staging register - **the same edit as reg_file.870.SIB.1**
- `reg_file`: STRIKE_LEVEL telemetry returns the committed strike limit instead of the live strike level - **make lint already catches it: make lint: UNUSEDSIGNAL**
