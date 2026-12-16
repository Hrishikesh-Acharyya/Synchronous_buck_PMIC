# Request: two `dut_` ports for pmic_top_sva (gap group 6, mutant pmic_top.385.AIM.139)

No new `sva_pkg.sv` helper is needed. This asks for two ports on `pmic_top_sva`
and the matching lines in the `bind pmic_top` block of `bind_sva.sv`.

The STATUS power-good bit is fed fault_LED's registered `pgood_LED` copy instead
of `PGOOD`. The two differ for one clock around a PGOOD change. A read over SPI
only sees that if the STATUS byte is loaded in that clock, and the testbench
cannot place a PGOOD edge on a given load clock. The checker can compare the
wires on every edge, but it needs the net that pmic_top connects to reg_file.
I cannot see the RTL, so I cannot name those nets.

1. `dut_rf_pgood` (input, 1 bit): the pmic_top net on reg_file's STATUS
   power-good input.
   - Claim: `dut_rf_pgood == PGOOD` on every edge, with no disable beyond
     `!rst_n`.
   - Bind line: `.dut_rf_pgood(<that net>)` in the `bind pmic_top` block.
2. `dut_rf_state_off` (input, 1 bit): the pmic_top net that tells reg_file the
   supervisor is in S_OFF.
   - Claim: `dut_rf_state_off == !(ss_active || run_active || hiccup_active)`.
   - This is the wiring check behind mutant pmic_top.384.AIM.183. That mutant
     is also covered by the `status_in_hiccup` test, so this port is optional.
