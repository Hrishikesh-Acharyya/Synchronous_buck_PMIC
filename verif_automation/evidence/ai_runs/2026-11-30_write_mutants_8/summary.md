# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 16; accepted by the gate: 14; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_pmic_top_1 | 20 | ok | 3 proposed, 3 accepted, 0 rejected |  |
| 001_pmic_top_2 | 20 | ok | 9 proposed, 7 accepted, 2 rejected |  |
| 001_pmic_top_3 | 10 | ok | 4 proposed, 4 accepted, 0 rejected |  |

## Rejected by the gate

- `pmic_top`: A host-written ramp step of zero cycles is silently raised to one cycle at soft_start - **the lines it replaces stand in 2 places and 'line' picks none of them**
- `pmic_top`: The host MAX_ON limit is capped at the 75% default ceiling before soft_start, so it can be - **the lines it replaces stand in 2 places and 'line' picks none of them**
