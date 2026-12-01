# Mutants written by the AI step - 2026-12-01 - commit f47e81d

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Modules: 1; mutants asked for: 50; proposed: 11; accepted by the gate: 9; rejected: 2

| Request | Asked for | Outcome | Result | Note |
|---|---:|---|---|---|
| 001_spi_slave_1 | 20 | ok | 6 proposed, 4 accepted, 2 rejected |  |
| 001_spi_slave_2 | 20 | ok | 3 proposed, 3 accepted, 0 rejected |  |
| 001_spi_slave_3 | 10 | ok | 2 proposed, 2 accepted, 0 rejected |  |

## Rejected by the gate

- `spi_slave`: CRC-8 accumulates the MOSI bit on the falling SCK edge instead of the rising edge - **the same edit as spi_slave.507.SIB.2**
- `spi_slave`: Write/read decision at cs_rise is taken from the FSM state being S_READ instead of the lat - **make lint already catches it: make lint: UNUSEDSIGNAL**
