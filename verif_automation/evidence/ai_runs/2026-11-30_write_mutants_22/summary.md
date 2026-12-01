# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 8; accepted by the gate: 5; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 3 proposed, 0 accepted, 3 rejected |  |
| 001_reg_file_2 | 20 | ok | 4 proposed, 4 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 1 proposed, 1 accepted, 0 rejected |  |

## Rejected by the gate

- `reg_file`: TRIP_RUN clamp tests the value truncated to the register width instead of the full written - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `reg_file`: MAX_STRIKES clamp tests the value truncated to the 2-bit strike width instead of the full  - **make lint already catches it: make lint: CMPCONST, UNUSEDSIGNAL**
- `reg_file`: TRIP_SS clamp tests the value truncated to the register width instead of the full written  - **make lint already catches it: make lint: UNUSEDSIGNAL**
