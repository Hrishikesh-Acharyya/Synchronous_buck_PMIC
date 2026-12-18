# Shadow model of `reg_file` - 2026-12-18 - commit 2765ce3

Scratch run: `2026-12-18_150503_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 8000 clocks each, 72444 values compared, 247706 left undefined (None), 15.0 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | not_modelled |
| C2 | description | left_undefined |
| C3 | param:PMIC_ID | left_undefined |
| C4 | param:VERSION_ID | left_undefined |
| C5 | param:VERSION_ID | not_modelled |
| C6 | param:DISABLE_KEY_ID | left_undefined |
| C7 | param:WRITE_ACCESS_KEY_ID | left_undefined |
| C8 | param:ARM_TIMEOUT_W | left_undefined |
| C9 | param:ARM_TIMEOUT_W | not_modelled |
| C10 | port:wr_en | modelled |
| C11 | port:wdata | left_undefined |
| C12 | port:rdata | left_undefined |
| C13 | port:rd_first | left_undefined |
| C14 | port:rd_byte_done | left_undefined |
| C15 | port:integrity_OK | modelled |
| C16 | port:txn_abort | modelled |
| C17 | port:sup_state | left_undefined |
| C18 | port:sup_state | left_undefined |
| C19 | port:timestamp_ms | left_undefined |
| C20 | port:spi_enable | modelled |
| C21 | port:hiccup_base | modelled |
| C22 | port:cycles_per_step | modelled |
| C23 | port:clean_run_target | modelled |
| C24 | port:fault_reg_read_done | left_undefined |

- C1: "Register map for the PMIC supervisor." - A title; no behaviour of its own.

- C2: "Presents a byte-addressable view of supervisor status to a host, and holds the writable control bits and protection thresholds.." - The contract gives no address of any register, so rdata is None on every clock. The registers are their reset values (max_strikes 3 = MAX_STRIKES_DEFAULT, hiccup_base 250000 = HICCUP_BASE_DEFAULT_CLKS, cycles_per_step 16 = CYCLES_PER_STEP_DEFAULT, clean_run_target 450000 = CLEAN_RUN_CYCLES, from the package) during reset and until the first integrity_OK; None from then on.

- C3: "PMIC_ID: fixed identifier byte; lets the host confirm it is talking to this device rather than another slave answering on the same select" - Its address and the read timing are never stated; rdata is None.

- C4: "VERSION_ID: {major[3:0], minor[3:0]} revision of the REGISTER MAP, not the RTL." - Its address and the read timing are never stated; rdata is None.

- C5: "Bump it when an address changes meaning, so firmware can refuse a map it does not understand" - A rule for the designer, not visible at the ports.

- C6: "DISABLE_KEY_ID: magic byte arming a host-commanded disable" - The key's address and what the disable drives (spi_enable or another) are never stated; spi_enable is None.

- C7: "WRITE_ACCESS_KEY_ID: magic byte unlocking the threshold bank" - The key's address and which registers form the threshold bank are never stated; the thresholds are None after the first integrity_OK in any case.

- C8: "ARM_TIMEOUT_W: width of the arm expiry counter." - What the arm unlocks and its expiry count are not stated beyond the width; the outputs it could affect are None once a write is validated.

- C9: "At 50 MHz, 16 bits is about 1.3 ms - far longer than any legal transaction, far shorter than a human notices." - Rationale.

- C10: "wr_en: Indicates write command" - A write alone (wr_en with no integrity_OK yet) is held in the temporary flops of the txn_abort clause and changes no register, so the reset values stay predicted through any number of wr_en pulses.

- C11: "wdata: host -> supervisor. Data that is to be written into supervisor by MCU" - The register each address writes is never stated; every register is None after the first integrity_OK.

- C12: "rdata: supervisor -> host. Data that supervisor gives" - None on every clock: no address map and no read timing.

- C13: "rd_first : first data byte of a read -> triggers snapshot" - What the snapshot holds and when it shows on rdata are never stated; rdata is None.

- C14: "rd_byte_done : the read data byte at addr has just been clocked out to the host" - Its effect (fault_reg_read_done among others) depends on the fault register's address, never stated; fault_reg_read_done is None.

- C15: "integrity_OK : write transaction passed length check and CRC" - The first clock that samples integrity_OK high after reset ends the prediction of the register values: from it on max_strikes, hiccup_base, cycles_per_step and clean_run_target are None.

- C16: "txn_abort : transaction ended unvalidated -> discard temporary flop data." - Writes go to temporary flops and reach a register only on validation, so txn_abort changes no output; the reset values stay predicted across it.

- C17: "sup_state: supervisor FSM state." - The encoding of state_t is not in the contract, so sup_state is read only as telemetry, whose address is unknown.

- C18: "Telemetry, and ALSO the gate on hiccup_base, cycles_per_step and clean_run_target - those never change outside S_OFF (writing back their present value is allowed in any state)" - S_OFF's encoding on the 2-bit sup_state is never given, so the gate cannot be applied: after the first integrity_OK the three registers are None in every state. Before it they hold their reset values in every state.

- C19: "timestamp_ms: free-running millisecond counter; timestamp source for the fault log" - Read back only through rdata, at an unknown address.

- C20: "What registers the MCU can write" - spi_enable, trip_run, trip_ss, max_strikes and max_on_limit are host-writable registers; of these only max_strikes has a reset value stated (MAX_STRIKES_DEFAULT), so it is predicted as in the description clause and the others are None.

- C21: "hiccup_base: strike-level-0 cool-down in clk counts, not milliseconds" - Reset value HICCUP_BASE_DEFAULT_CLKS = ms_to_clks(5) = 250000 clocks, until the first integrity_OK.

- C22: "cycles_per_step: switching cycles per soft-start ramp step" - Reset value CYCLES_PER_STEP_DEFAULT = 16, until the first integrity_OK.

- C23: "clean_run_target: fault-free switching cycles in S_RUN that clear the strike count" - Reset value CLEAN_RUN_CYCLES = ms_to_sw_cycles(1000) = 450000, until the first integrity_OK.

- C24: "fault_reg_read_done: Indicated that the fault_register was read" - The fault register's address and the pulse timing are never stated; None on every clock.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. The contract has no register map (no addresses for the registers, identifier bytes or keys) and no encoding of state_t, so neither reads nor the S_OFF write gate can be modelled. Readings taken: writes are held in temporary flops and reach a register only when the transaction is validated by integrity_OK (txn_abort discards them); the package's DEFAULT constants for max_strikes, hiccup_base, cycles_per_step and clean_run_target are their reset values. So those four outputs are their reset values in reset and until the first integrity_OK after it, and None from then on; every other output is always None.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
