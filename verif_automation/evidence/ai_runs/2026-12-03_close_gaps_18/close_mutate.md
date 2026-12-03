# Gap mutants against the new checkers (scratch) - spi_slave - 2026-12-03_193202_close_gaps

Closed in scratch: 36; still alive: 14

| Mutant | Result | Detail |
|---|---|---|
| spi_slave.170.CSK.1 | survived |  |
| spi_slave.170.BDL.1 | killed | test reset_mid_transaction |
| spi_slave.172.SDL.1 | survived |  |
| spi_slave.172.CST.1 | survived |  |
| spi_slave.173.SDL.1 | killed | test reset_mid_transaction |
| spi_slave.214.CSK.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.216.SDL.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.412.SDL.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.413.SDL.1 | killed | test reset_mid_transaction |
| spi_slave.413.CST.1 | killed | test reset_mid_transaction +1 |
| spi_slave.544.CSK.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.544.BDL.1 | killed | assertion a_outputs_idle_in_reset +1, test reset_mid_transaction +1 |
| spi_slave.547.SDL.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.547.SIB.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.548.SDL.1 | killed | assertion a_outputs_idle_in_reset +1, test reset_mid_transaction +1 |
| spi_slave.548.SIB.1 | killed | assertion a_outputs_idle_in_reset +1, test reset_mid_transaction +1 |
| spi_slave.680.CSK.1 | survived |  |
| spi_slave.680.BDL.1 | survived |  |
| spi_slave.682.SDL.1 | survived |  |
| spi_slave.682.CST.1 | survived |  |
| spi_slave.761.CSK.1 | killed | test reset_mid_transaction |
| spi_slave.761.SIB.1 | killed | test reset_mid_transaction |
| spi_slave.761.BDL.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.763.SDL.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.764.SDL.1 | killed | assertion a_outputs_idle_in_reset, test reset_mid_transaction +1 |
| spi_slave.344.SIB.1 | survived |  |
| spi_slave.344.SIB.2 | killed | assertion a_addr_holds_otherwise +5, test framing_corners |
| spi_slave.355.CTD.2 | killed | test framing_corners |
| spi_slave.431.SIB.1 | survived |  |
| spi_slave.431.SIB.2 | survived |  |
| spi_slave.477.EDG.1 | survived |  |
| spi_slave.502.SIB.1 | survived |  |
| spi_slave.502.SIB.2 | killed | test framing_corners |
| spi_slave.624.AIM.18 | survived |  |
| spi_slave.691.DLY.1 | killed | assertion a_silence_forces_dead +1, test framing_corners |
| spi_slave.691.SIB.1 | killed | assertion a_silence_forces_dead +1, test framing_corners |
| spi_slave.693.CST.1 | killed | assertion a_dead_entered_at_boundary, test framing_corners |
| spi_slave.697.AIM.51 | killed | assertion a_silence_forces_dead, test framing_corners |
| spi_slave.697.SIB.1 | killed | assertion a_silence_forces_dead, test framing_corners |
| spi_slave.697.SIB.3 | killed | assertion a_silence_forces_dead, test framing_corners |
| spi_slave.450.AIM.24 | survived |  |
| spi_slave.576.AIM.63 | killed | test miso_first_bit_and_wdata |
| spi_slave.573.CSK.1 | killed | test miso_first_bit_and_wdata |
| spi_slave.573.BDL.1 | killed | test miso_first_bit_and_wdata |
| spi_slave.576.SDL.1 | killed | test miso_first_bit_and_wdata |
| spi_slave.576.STK.1 | killed | test miso_first_bit_and_wdata |
| spi_slave.576.STK.2 | killed | test miso_first_bit_and_wdata |
| spi_slave.576.VNG.1 | killed | test miso_first_bit_and_wdata |
| spi_slave.576.BSL.1 | killed | test miso_first_bit_and_wdata |
| spi_slave.779.AIM.16 | killed | test crc_remainder_top_bit |
