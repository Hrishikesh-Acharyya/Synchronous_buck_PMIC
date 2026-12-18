#
# Filename:         reset_sync_model.py
#
# File Description: Shadow model of reset_sync, written from the module's
#                   extracted contract alone (its description and ports),
#                   without the RTL, its checker or its testbench. Predicts
#                   rst_n_exit after every rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - rst_n_exit is an active-low reset, low while asserted;
#                   - asserting asynchronously the instant rst_n_enter falls
#                     means rst_n_exit is 0 on every edge that samples
#                     rst_n_enter low, and a fall clears the whole release
#                     in progress;
#                   - releasing two clocks after rst_n_enter rises means
#                     rst_n_exit goes high on the second consecutive edge
#                     that samples rst_n_enter high and stays high while it
#                     stays high;
#                   - the value at power-up, before rst_n_enter has first
#                     been low, is never stated, so rst_n_exit is None until
#                     then.
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: The two-flop reset synchronizer of the contract: asynchronous
             assertion, synchronous release two clocks after rst_n_enter
             rises.
    """

    def __init__(self, params):

        """Purpose: No parameters; start from power-up."""
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: unknown until rst_n_enter has been low (C1)."""
        # known: False until rst_n_enter has been sampled low (C2)
        self.known = False
        # highs: consecutive edges that sampled rst_n_enter high since it was last low (C3)
        self.highs = 0

    def step(self, inputs):

        """Purpose: Advance one rising edge and return rst_n_exit."""
        if not inputs["rst_n_enter"]:
            # asserts asynchronously the instant rst_n_enter falls (C2)
            self.known = True
            self.highs = 0
            return {"rst_n_exit": 0}
        if not self.known:
            return {"rst_n_exit": None}
        # releases synchronously two clocks after rst_n_enter rises (C3)
        self.highs += 1
        return {"rst_n_exit": 1 if self.highs >= 2 else 0}
