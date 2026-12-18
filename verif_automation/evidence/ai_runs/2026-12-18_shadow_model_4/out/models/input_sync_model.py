#
# Filename:         input_sync_model.py
#
# File Description: Shadow model of input_sync, written from the module's
#                   extracted contract alone (its description, parameter
#                   and ports), without the RTL, its checker or its
#                   testbench. Predicts sync_out after every rising clock
#                   edge.
#
#                   Readings taken where the contract is not exact:
#                   - two flops in a chain: each edge the first samples
#                     async_in and the second takes the first, and sync_out
#                     is the second, so sync_out shows async_in as sampled
#                     one edge earlier;
#                   - rst_n low clears both flops to RESET_VALUE at once
#                     (async clear), so sync_out is RESET_VALUE on every edge
#                     that samples rst_n low and on the first edge after the
#                     release, before a real sample has passed both flops;
#                   - the value at power-up, before the first reset, is never
#                     stated, so sync_out is None until rst_n has been low.
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: The two-flop data synchronizer of the contract, cleared
             asynchronously to RESET_VALUE by rst_n.
    """

    def __init__(self, params):

        """Purpose: Keep the reset value (C4)."""
        # reset_value: the safe value both flops take in reset (C4)
        self.reset_value = int(params.get("RESET_VALUE") or 0) & 1
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: unknown until the first reset (C2)."""
        # known: False until rst_n has been sampled low (C2)
        self.known = False
        # ff1, ff2: the two flops of the chain (C1)
        self.ff1 = self.reset_value
        self.ff2 = self.reset_value

    def step(self, inputs):

        """Purpose: Advance one rising edge and return sync_out."""
        if not inputs["rst_n"]:
            # async clear of both flops to RESET_VALUE (C2, C3, C4)
            self.known = True
            self.ff1 = self.reset_value
            self.ff2 = self.reset_value
            return {"sync_out": self.reset_value}
        # two-flop chain (C1)
        self.ff2 = self.ff1
        self.ff1 = 1 if inputs["async_in"] else 0
        return {"sync_out": self.ff2 if self.known else None}
