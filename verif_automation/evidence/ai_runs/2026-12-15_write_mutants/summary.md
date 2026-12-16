# Mutants written by the AI step - 2026-12-15 - commit 20a0f17

Agent: a cloud agent session standing in for the repo agent command (see command.txt), read-only
Modules: 1; mutants asked for: 12; proposed: 12; accepted by the gate: 8; rejected: 4

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_pmic_top_1 | 12 | ok | 12 proposed, 8 accepted, 4 rejected |  |

## Rejected by the gate

- `pmic_top`: fault_arbiter's soft-start window is given the RUN trip threshold instead of TRIP_SS, as i - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `pmic_top`: fault_arbiter's run window is given the soft-start trip threshold instead of TRIP_RUN - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `pmic_top`: pwm_stats' two results are crossed at reg_file: DUTY_COUNT shows the period and PREV_PERIO - **the same edit as pmic_top.393.ICS.1**
- `pmic_top`: The two window counts are crossed at reg_file: FCOUNT_RUN shows the soft-start window and  - **make lint already catches it: make lint: UNUSEDSIGNAL, WIDTHTRUNC**
