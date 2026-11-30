# Mutants written by the AI step - 2026-11-30 - commit c2e2e8a

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 12; accepted by the gate: 11; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_pmic_top_1 | 20 | ok | 4 proposed, 3 accepted, 1 rejected |  |
| 001_pmic_top_2 | 20 | ok | 5 proposed, 5 accepted, 0 rejected |  |
| 001_pmic_top_3 | 10 | ok | 3 proposed, 3 accepted, 0 rejected |  |

## Rejected by the gate

- `pmic_top`: The supervisor's latch input is the SCR read-back ORed with the CPLD's own trip drive, so  - **the lines it replaces stand in 4 places and 'line' picks none of them**
