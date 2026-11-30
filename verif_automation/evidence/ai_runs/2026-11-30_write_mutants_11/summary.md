# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 15; accepted by the gate: 14; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_pmic_top_1 | 20 | ok | 2 proposed, 2 accepted, 0 rejected |  |
| 001_pmic_top_2 | 20 | ok | 8 proposed, 8 accepted, 0 rejected |  |
| 001_pmic_top_3 | 10 | ok | 5 proposed, 4 accepted, 1 rejected |  |

## Rejected by the gate

- `pmic_top`: Supervisor ignores the CPLD's own strike latch while in S_HICCUP - **the lines it replaces stand in 3 places and 'line' picks none of them**
