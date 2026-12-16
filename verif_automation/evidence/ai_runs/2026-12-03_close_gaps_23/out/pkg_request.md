# Request: observation ports for four input-conditioning outputs (gap group 1)

No sva_pkg helper is needed. Four blocks reset to a value that no existing
checker port shows, so their reset value cannot be checked from the checker side.
Each needs one `dut_` port in the `bind pmic_top pmic_top_sva` line of
`bind_sva.sv`, wired to the output net of the instance named below. I could not
see the RTL, so the net names on the pmic_top side are for the designer to fill in.

| Gap mutant | Instance | Reset value | Port to add to pmic_top_sva |
|---|---|---|---|
| pmic_top.97.CST.1  | u_cp_sync   | 1 | `dut_cp_sync`   (synchronised CP_trig) |
| pmic_top.159.CST.1 | u_sck_filt  | 0 | `dut_sck_filt`  (filtered SCK) |
| pmic_top.165.CST.1 | u_mosi_filt | 0 | `dut_mosi_filt` (filtered MOSI) |
| pmic_top.114.CST.1 | u_cs_sync   | 1 | `dut_cs_sync`   (synchronised CS_n, optional: also covered by the stimulus described in the answer) |

With these ports the closure section would add, for each, an assertion
`(!rst_n && $past(!rst_n)) |-> (dut_x == <reset value>)` with a cover on the
antecedent, the same form as the six assertions already written in group 1.
The `dut_` ports are only read, nothing else changes in the bind. In a build
without telemetry the SCK, MOSI and CS nets are undriven, so the three SPI
assertions would be guarded with `!TELEMETRY_EN ||`.
