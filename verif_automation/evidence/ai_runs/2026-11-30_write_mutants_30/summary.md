# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 7; accepted by the gate: 4; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 3 proposed, 0 accepted, 3 rejected |  |
| 001_reg_file_2 | 20 | ok | 4 proposed, 4 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 0 proposed, 0 accepted, 0 rejected |  |

## Rejected by the gate

- `reg_file`: trip_ss is committed on the TRIP_RUN dirty bit instead of its own TRIP_SS dirty bit - **the same edit as reg_file.869.BSL.1**
- `reg_file`: max_strikes is committed on the MAX_ON dirty bit instead of the MAX_STRIKES dirty bit - **the same edit as reg_file.870.BSL.2**
- `reg_file`: clean_run_target is committed when hiccup_base bytes were written rather than when clean-r - **the same edit as reg_file.874.SIB.2**
