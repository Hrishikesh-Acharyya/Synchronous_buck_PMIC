#
# Filename:         pgood_gen_model.py
#
# File Description: Shadow model of pgood_gen, written from the module's
#                   extracted contract alone (its description, parameters
#                   and ports), without the RTL, its checker or its
#                   testbench. Predicts PGOOD after every rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - "the cycle boundary" is the falling edge of pwm_sync
#                     (the package says every counter re-references to
#                     pwm_fall), seen as pwm_sync 1 at one edge and 0 at the
#                     next;
#                   - "regulating" is run_active high, "good rail" is
#                     pgood_comp high;
#                   - the qualifying period is PGOOD_DELAY_CYCLES complete
#                     switching cycles: counted boundary to boundary, so the
#                     partial cycle in which the condition starts does not
#                     count;
#                   - the reset value of PGOOD is never stated, so PGOOD is
#                     None while the reset is asserted.
#
# Global variables: None
#


class ShadowModel():

    """
    Purpose: Cycle model of pgood_gen at its ports: PGOOD asserts after the
             rail has been good, with the supervisor in S_RUN, for
             PGOOD_DELAY_CYCLES whole switching cycles, and drops on the
             first clock either condition fails.
    """

    def __init__(self, params):

        """Purpose: Keep the qualifying period (C1, C5) from the built parameters."""
        delay = params.get("PGOOD_DELAY_CYCLES")
        # delay: switching cycles the rail must be good before PGOOD (C5)
        self.delay = int(delay) if delay is not None else None
        self.reset()

    def reset(self):

        """Purpose: The state before any clock: nothing qualified, no previous PWM sample."""
        # prev_pwm: pwm_sync at the previous edge, for the cycle boundary (C8); None when unknown
        self.prev_pwm = None
        # bounds: cycle boundaries seen while the condition has held continuously (C1, C5)
        self.bounds = 0
        # pgood: the output (C1, C2)
        self.pgood = 0

    def step(self, inputs):

        """Purpose: One rising edge: update the qualifying count and return PGOOD."""
        pwm = inputs["pwm_sync"]
        if inputs["rst_n"] == 0:
            # the contract never states the value in reset (see the note)
            self.prev_pwm = None
            self.bounds = 0
            self.pgood = 0
            return {"PGOOD": None}
        boundary = self.prev_pwm == 1 and pwm == 0
        self.prev_pwm = pwm
        cond = inputs["pgood_comp"] == 1 and inputs["run_active"] == 1
        if not cond:
            # C2: drops immediately when either condition fails
            self.bounds = 0
            self.pgood = 0
            return {"PGOOD": 0}
        if boundary:
            self.bounds += 1
        if self.delay is None:
            return {"PGOOD": None}
        # C1, C5: bounds - 1 whole cycles have completed since the first boundary
        if self.bounds - 1 >= self.delay:
            self.pgood = 1
        return {"PGOOD": self.pgood}
