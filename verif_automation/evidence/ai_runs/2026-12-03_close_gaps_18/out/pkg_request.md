# Request: two more ports on spi_slave_sva (no sva_pkg helper needed)

Not required by the tests added in this run, which close groups 1 to 4 from the
testbench side. Written so a checker can later see the same faults every cycle.

- `input wire logic [7:0] rdata` and `input wire logic [7:0] wdata` on
  `spi_slave_sva`. Both are spi_slave ports of the same name, so the existing
  `.*` in the `bind spi_slave spi_slave_sva` line in `bind_sva.sv` connects them;
  no bind line changes, only the checker's port list.
- `rdata` would let a checker compare `sdio_out` with `rdata[7]` in the window
  between the turnaround's last fall and the first S_READ reload (group 3, the
  576 mutants). `wdata` would let it check that `wdata` holds its value unless
  `wr_en` pulses (group 3, mutant 450.AIM.24).
- Nothing existing will do: the checker reads only the ports it declares.
