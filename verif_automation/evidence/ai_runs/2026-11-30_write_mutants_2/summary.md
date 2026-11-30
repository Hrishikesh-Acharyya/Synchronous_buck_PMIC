# Mutants written by the AI step - 2026-11-30 - commit c2e2e8a

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 12; accepted by the gate: 9; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_pmic_top_1 | 20 | ok | 4 proposed, 1 accepted, 3 rejected |  |
| 001_pmic_top_2 | 20 | ok | 4 proposed, 4 accepted, 0 rejected |  |
| 001_pmic_top_3 | 10 | ok | 4 proposed, 4 accepted, 0 rejected |  |

## Rejected by the gate

- `pmic_top`: The 20 ms enable-switch debouncer resets to 'switch on' instead of off. - **the same edit as pmic_top.134.CST.1**
- `pmic_top`: The CS_n glitch filter resets to the selected (low) level instead of the idle-high level. - **the same edit as pmic_top.162.CST.1**
- `pmic_top`: The SCK glitch filter resets high, though Mode 0 SCK idles low. - **the same edit as pmic_top.159.CST.1**
