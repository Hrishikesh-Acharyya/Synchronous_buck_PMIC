# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 26; accepted by the gate: 23; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 11 proposed, 9 accepted, 2 rejected |  |
| 001_reg_file_2 | 20 | ok | 11 proposed, 10 accepted, 1 rejected |  |
| 001_reg_file_3 | 10 | ok | 4 proposed, 4 accepted, 0 rejected |  |

## Rejected by the gate

- `reg_file`: A disable via CONTROL is honoured when the threshold unlock is armed rather than when the  - **the same edit as reg_file.964.SIB.1**
- `reg_file`: Partial-write rule for clean_run_target tests the hiccup completeness flag instead of the  - **the same edit as reg_file.805.SIB.4**
- `reg_file`: SCRATCH readback returns the staged scratch_temp rather than the committed scratch_r - **the same edit as reg_file.533.SIB.1**
