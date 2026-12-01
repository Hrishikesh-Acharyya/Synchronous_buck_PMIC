# Mutants written by the AI step - 2026-12-01 - commit f47e81d

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 21; accepted by the gate: 18; rejected: 3

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_spi_slave_1 | 20 | ok | 13 proposed, 11 accepted, 2 rejected |  |
| 001_spi_slave_2 | 20 | ok | 4 proposed, 3 accepted, 1 rejected |  |
| 001_spi_slave_3 | 10 | ok | 4 proposed, 4 accepted, 0 rejected |  |

## Rejected by the gate

- `spi_slave`: Released write data taken from the byte just completing instead of the delayed byte held i - **make lint already catches it: make lint: UNUSEDSIGNAL**
- `spi_slave`: First read byte loaded one falling edge early, on the seventh turnaround falling edge - **the same edit as spi_slave.573.CST.1**
- `spi_slave`: CRC is cleared at the end of a transaction instead of at its start - **the same edit as spi_slave.502.SIB.2**
