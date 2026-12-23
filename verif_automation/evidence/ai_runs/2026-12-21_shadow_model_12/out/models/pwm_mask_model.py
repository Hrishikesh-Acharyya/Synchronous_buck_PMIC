#
# Filename:         pwm_mask_model.py
#
# File Description: Shadow model of pwm_mask, written from the module's
#                   extracted contract alone (its description, parameters
#                   and ports), without the RTL, its checker or its
#                   testbench. Predicts pwm_out after every rising clock
#                   edge.
#
#                   Readings taken where the contract is not exact:
#                   - a pulse is a run of clocks that sample pwm_sync high;
#                     its count of clk ticks starts at 0 on its first clock;
#                   - pwm_out follows pwm_sync on the same clock while the
#                     pulse is allowed (the block can only shorten a pulse,
#                     never extend one, so pwm_out is never high on a clock
#                     that samples pwm_sync low, nor before it);
#                   - a pulse is allowed for its first max_on_counts + 1
#                     clocks and cut from the clock after, until pwm_sync is
#                     sampled low, which re-arms the block;
#                   - the contract does not say what a max_on_counts changed
#                     during a pulse does to it, so pwm_out is None from such
#                     a clock until pwm_sync is sampled low;
#                   - pwm_out in reset is never stated, so it is None while
#                     the reset is asserted, and a pulse already high on the
#                     first clock after the reset is None until pwm_sync is
#                     sampled low (its start was not seen).
#
# Global variables: None
#


class ShadowModel():

    """
    Purpose: Cycle model of pwm_mask at its ports: pwm_sync passed through,
             each pulse cut after max_on_counts + 1 clocks, re-armed when
             pwm_sync is low.
    """

    def __init__(self, params):

        """Purpose: Keep the ceiling bus width (C8)."""
        width = params.get("ON_TIME_W")
        # top: the largest ceiling the bus can carry (C8)
        self.top = (1 << int(width)) - 1 if width is not None else None
        self.reset()

    def reset(self):

        """Purpose: The state before any clock: no pulse under way, start unseen."""
        # ticks: clocks of the present pulse before this one (C2, C5); None outside a pulse
        self.ticks = None
        # ceiling: max_on_counts when the present pulse began (C5, C10)
        self.ceiling = None
        # lost: the contract does not cover the present pulse (C5, C10); cleared by a low sample (C3)
        self.lost = True

    def step(self, inputs):

        """Purpose: One rising edge: count the pulse, return pwm_out."""
        if inputs["rst_n"] == 0:
            # the contract never states pwm_out in reset (see the note)
            self.reset()
            return {"pwm_out": None}
        pwm, ceil = inputs["pwm_sync"], inputs["max_on_counts"]
        if pwm == 0:
            # re-arming on the low phase (C3); never extend a pulse (C4)
            self.ticks, self.ceiling, self.lost = None, None, False
            return {"pwm_out": 0}
        if self.lost:
            return {"pwm_out": None}
        if self.ticks is None:
            # the first clock of a pulse (C2)
            self.ticks, self.ceiling = 0, ceil
        elif ceil != self.ceiling:
            # a ceiling changed under the pulse: not covered
            self.lost = True
            return {"pwm_out": None}
        else:
            self.ticks += 1
        # on-time is max_on_counts + 1 clk (C5); cleared one clock after the ceiling is reached (C6)
        allowed = self.ticks <= self.ceiling
        return {"pwm_out": 1 if allowed else 0}
