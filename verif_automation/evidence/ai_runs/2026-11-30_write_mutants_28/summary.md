# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 10; accepted by the gate: 8; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 3 proposed, 2 accepted, 1 rejected |  |
| 001_reg_file_2 | 20 | ok | 3 proposed, 3 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 4 proposed, 3 accepted, 1 rejected |  |

## Rejected by the gate

- `reg_file`: Watchdog proof-of-life mark is taken from the read-transaction snapshot instead of the liv - **the same edit as reg_file.324.SIB.1**
- `reg_file`: The 'a threshold was written' test ignores the CLEAN_RUN dirty bits, so a CLEAN_RUN-only t - **the same edit as reg_file.854.AIM.26**
