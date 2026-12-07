# Mutants written by the AI step - 2026-12-07 - commit ef83b81

Agent: Claude Code (claude -p), read-only; model(s): claude-opus-5-5
Modules: 1; mutants asked for: 40; proposed: 12; accepted by the gate: 9; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 5 proposed, 5 accepted, 0 rejected |  |
| 001_reg_file_2 | 20 | ok | 7 proposed, 4 accepted, 3 rejected |  |

## Rejected by the gate

- `reg_file`: TRIP_RUN is committed straight from the staged byte, without going through the run-window  - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `reg_file`: TRIP_SS is committed straight from the staged byte, without going through the soft-start c - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `reg_file`: MAX_ON is committed straight from the staged byte, so the bootstrap-safe duty ceiling clam - **make lint already catches it: make lint: UNUSEDSIGNAL**
