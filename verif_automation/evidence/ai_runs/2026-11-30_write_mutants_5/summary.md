# Mutants written by the AI step - 2026-11-30 - commit c2e2e8a

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 10; accepted by the gate: 8; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_pmic_top_1 | 20 | ok | 4 proposed, 3 accepted, 1 rejected |  |
| 001_pmic_top_2 | 20 | ok | 3 proposed, 3 accepted, 0 rejected |  |
| 001_pmic_top_3 | 10 | ok | 3 proposed, 2 accepted, 1 rejected |  |

## Rejected by the gate

- `pmic_top`: placeholder - **the lines are the same before and after**
- `pmic_top`: reg_file's register address has its least significant bit forced to 0, so odd registers al - **make lint already catches it: make lint: UNUSEDSIGNAL**
