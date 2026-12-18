#
# Filename:         reg_file_model.py
#
# File Description: Shadow model of reg_file, written from the module's
#                   extracted contract alone (its description, parameters,
#                   the package's constants and its ports), without the RTL,
#                   its checker or its testbench.
#
#                   The contract gives no register map (which address holds
#                   which register, the identifier bytes or the keys), no
#                   encoding of state_t (so S_OFF cannot be recognised on
#                   sup_state), and no snapshot or read-back timing. What it
#                   does give, with the package's constants:
#                   - the reset values of four writable registers:
#                     max_strikes = MAX_STRIKES_DEFAULT (3),
#                     hiccup_base = HICCUP_BASE_DEFAULT_CLKS
#                     (ms_to_clks(5) = 250000), cycles_per_step =
#                     CYCLES_PER_STEP_DEFAULT (16), clean_run_target =
#                     CLEAN_RUN_CYCLES (ms_to_sw_cycles(1000) = 450000);
#                   - a write is held in temporary flops until its
#                     transaction is validated (integrity_OK) or discarded
#                     (txn_abort), so no register changes before the first
#                     integrity_OK after a reset.
#                   So these four outputs are their reset values from reset
#                   until the first integrity_OK, and None from that clock
#                   on (the value written and its address are unknown).
#                   Every other output is None on every clock.
#
# Global variables: RESET_VALUES - see below

# RESET_VALUES: reset value of each writable register the package states
RESET_VALUES = {
    "max_strikes": 3,           # MAX_STRIKES_DEFAULT
    "hiccup_base": 5 * 50000,   # HICCUP_BASE_DEFAULT_CLKS = ms_to_clks(HICCUP_BASE_MS) at CLK_HZ 50 MHz
    "cycles_per_step": 16,      # CYCLES_PER_STEP_DEFAULT
    "clean_run_target": 450 * 1000,  # CLEAN_RUN_CYCLES = ms_to_sw_cycles(1000) at 450 kHz
}
# OUTPUTS: every output of the unit
OUTPUTS = ("rdata", "spi_enable", "trip_run", "trip_ss", "max_strikes", "max_on_limit",
           "hiccup_base", "cycles_per_step", "clean_run_target", "fault_reg_read_done")


class ShadowModel():

    """Purpose: Clock-by-clock prediction of reg_file's outputs from its contract."""

    def __init__(self, params):

        """Purpose: Keep the parameters (none is needed for the predicted outputs) and clear the state."""
        self.params = params
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: the registers at their reset values."""
        # integrity_OK / txn_abort clauses: True once a validated write may have changed a register
        self.committed = False

    def step(self, inputs):

        """Purpose: Advance one clock with the sampled inputs and return every output."""
        out = {k: None for k in OUTPUTS}
        if inputs["rst_n"] == 0:
            self.committed = False
        elif inputs["integrity_OK"] == 1:
            self.committed = True
        if not self.committed:
            out.update(RESET_VALUES)
        return out
