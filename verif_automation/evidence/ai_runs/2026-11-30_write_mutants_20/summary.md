# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 14; accepted by the gate: 13; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 6 proposed, 6 accepted, 0 rejected |  |
| 001_reg_file_2 | 20 | ok | 8 proposed, 7 accepted, 1 rejected |  |
| 001_reg_file_3 | 10 | no answer |  | the run reported an error: You've hit your 5-hour limit · resets 9pm (UTC) |

## Rejected by the gate

- `reg_file`: An over-range hiccup base saturates to the minimum cool-down clocks instead of the maximum - **the same edit as reg_file.490.AIM.47**
