# Mutants written by the AI step - 2026-12-01 - commit f47e81d

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 6; accepted by the gate: 5; rejected: 1

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_spi_slave_1 | 20 | ok | 2 proposed, 2 accepted, 0 rejected |  |
| 001_spi_slave_2 | 20 | ok | 2 proposed, 1 accepted, 1 rejected |  |
| 001_spi_slave_3 | 10 | ok | 2 proposed, 2 accepted, 0 rejected |  |

## Rejected by the gate

- `spi_slave`: An SCK idle timeout drops the FSM to S_IDLE instead of poisoning it to S_DEAD - **the same edit as spi_slave.267.ENM.1**
