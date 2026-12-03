# Requests from the spi_slave gap closure (group 3)

No change to `sva_pkg.sv` is requested. Two `dut_` ports would let the checker
close the value-side mutants of group 3; each needs a new line in
`bind_sva.sv`. Neither is used in the delivered checker.

## dut_rdata  (logic [7:0], spi_slave's rdata input)

What it would check: after the last falling SCK edge of the turnaround byte,
`sdio_out == dut_rdata[7]` (the first read bit comes from the freshly loaded
byte, not the old shift register), and on each later fall of S_READ the next
bit of the byte latched at rd_first / the previous byte boundary.

Closes: 576.SDL.1, 576.STK.1/2, 576.VNG.1, 576.BSL.1, 576.AIM.63,
573.CSK.1, 573.BDL.1 (the load never happens, so the first bit is stale).
Nothing in the existing ports shows the register value, so no checker can
replace this.

## dut_wdata  (logic [7:0], spi_slave's wdata output)

What it would check: wdata is not changed except as a strobe's byte is
released (stable whenever `wr_en` is low and no data byte has completed),
and holds the byte just before each strobe.

Closes: 450.AIM.24 (wdata loaded on the first data byte completion when
nothing valid is held). Not visible from wr_en alone.
