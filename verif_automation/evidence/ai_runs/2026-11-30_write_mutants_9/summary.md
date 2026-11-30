# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 10; accepted by the gate: 9; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_pmic_top_1 | 20 | ok | 6 proposed, 5 accepted, 1 rejected |  |
| 001_pmic_top_2 | 20 | ok | 2 proposed, 2 accepted, 0 rejected |  |
| 001_pmic_top_3 | 10 | ok | 2 proposed, 2 accepted, 0 rejected |  |

## Rejected by the gate

- `pmic_top`: pgood_gen's rail-in-window input is masked by the live valley-current comparator, as if an - **the same edit as pmic_top.472.AIM.201**
