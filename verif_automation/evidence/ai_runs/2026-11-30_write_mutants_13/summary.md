# Mutants written by the AI step - 2026-11-30 - commit dd69f2e

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 30; accepted by the gate: 27; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_reg_file_1 | 20 | ok | 10 proposed, 9 accepted, 1 rejected |  |
| 001_reg_file_2 | 20 | ok | 11 proposed, 11 accepted, 0 rejected |  |
| 001_reg_file_3 | 10 | ok | 9 proposed, 7 accepted, 2 rejected |  |

## Rejected by the gate

- `reg_file`: TIME_1 is read from the live millisecond counter instead of the read-transaction snapshot - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `reg_file`: STATUS bits 7 and 6 carry disable_armed and write_rejected in swapped positions - **the same edit as reg_file.540.CCS.1**
- `reg_file`: Watchdog elapsed time is measured from the read snapshot instead of the live millisecond c - **the same edit as reg_file.343.SIB.1**
