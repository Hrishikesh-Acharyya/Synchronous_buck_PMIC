#
# Filename:         input_debounce_model.py
#
# File Description: Shadow model of input_debounce, written from the
#                   module's extracted contract alone (its description,
#                   parameters and ports), without the RTL, its checker or
#                   its testbench. Predicts flag_out after every rising
#                   clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - a disagreement is a clock that samples flag_in at the
#                     level flag_out does not show; the counter counts
#                     consecutive disagreeing clocks and any agreeing clock
#                     clears it;
#                   - flag_out follows flag_in on the clock that samples the
#                     new level for the ASSERT_CLKS-th (rising) or
#                     RELEASE_CLKS-th (falling) clock in a row, and the
#                     count starts again from there;
#                   - flag_out shows RESET_VALUE on the first clock out of
#                     reset unless that clock itself completes a
#                     qualification, which only a threshold of 1 could;
#                     the counter starts empty there;
#                   - the contract never states flag_out on a clock that
#                     samples the reset asserted, so it is None there.
#
# Global variables: None
#


class ShadowModel():

    """
    Purpose: Cycle model of input_debounce at its ports: flag_out follows
             flag_in only after the new level has held for ASSERT_CLKS
             (rising) or RELEASE_CLKS (falling) clocks in a row.
    """

    def __init__(self, params):

        """Purpose: Keep the two thresholds (C7, C8) and the reset value (C9)."""
        # assert_clks / release_clks: clocks the new level must hold (C2, C7, C8)
        self.assert_clks = params.get("ASSERT_CLKS")
        self.release_clks = params.get("RELEASE_CLKS")
        # reset_value: flag_out out of reset (C9)
        self.reset_value = params.get("RESET_VALUE")
        self.reset()

    def reset(self):

        """Purpose: The state before any clock: output at its reset value, counter empty."""
        # out: flag_out as shown before this edge (C2, C9, C11)
        self.out = self.reset_value
        # count: consecutive clocks that disagreed with out (C2, C3)
        self.count = 0

    def step(self, inputs):

        """Purpose: One rising edge: count a disagreement, return flag_out."""
        if inputs["rst_n"] == 0:
            # the contract never states flag_out while the reset is asserted
            self.reset()
            return {"flag_out": None}
        if None in (self.assert_clks, self.release_clks, self.reset_value):
            return {"flag_out": None}
        level = inputs["flag_in"]
        if level == self.out:
            # clears the counter on any disagreement (C3): an agreeing clock ends the run
            self.count = 0
        else:
            self.count += 1
            need = self.assert_clks if level == 1 else self.release_clks
            if self.count >= need:
                # hold a new level for a parameterised number of clocks before the output follows it (C2)
                self.out = level
                self.count = 0
        return {"flag_out": self.out}
