# Mutants written by the AI step - 2026-11-30 - commit 8845535

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 10; accepted by the gate: 7; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 4 proposed, 2 accepted, 2 rejected |  |
| 001_reg_file_2 | 20 | ok | 2 proposed, 2 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 4 proposed, 3 accepted, 1 rejected |  |

## Rejected by the gate

- `reg_file`: Staged-threshold dirty bits are consumed only on integrity_OK and survive a txn_abort - **the same edit as reg_file.636.CTD.1**
- `reg_file`: Staged-threshold dirty bits are discarded only on txn_abort and are not consumed by a succ - **the same edit as reg_file.636.CTD.2**
- `reg_file`: The arm-expiry timer runs only for an armed host disable, so an armed threshold unlock nev - **the same edit as reg_file.920.CTD.2**
