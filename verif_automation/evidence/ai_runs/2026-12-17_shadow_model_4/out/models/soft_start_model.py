#
# Filename:         soft_start_model.py
#
# File Description: Shadow model of soft_start, written from the module's
#                   extracted contract alone (its description, parameters
#                   and ports), without the RTL, its checker or its
#                   testbench. Predicts max_on_counts and SS_done after every
#                   rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - a switching cycle runs from one pwm_sync falling edge
#                     to the next (the package says every counter
#                     re-references to pwm_fall); a fall is a clock that
#                     samples pwm_sync 0 after one that sampled it 1, and no
#                     fall is seen on the first clock after a reset;
#                   - the ceiling is held for cycles_per_step whole switching
#                     cycles at each level: the first fall in S_SS starts the
#                     first whole cycle, and the fall that completes
#                     cycles_per_step whole cycles at a level widens the
#                     ceiling by one on that clock; a level already held for
#                     at least cycles_per_step cycles (after cycles_per_step
#                     is lowered) widens at the next fall;
#                   - the ramp stops at max_on_limit, and SS_done is 1 in
#                     S_SS once the ceiling has reached max_on_limit, 0 in
#                     S_SS before that;
#                   - in any state other than S_SS and S_RUN the ceiling
#                     shows MIN_ON_COUNTS on that clock; the contract never
#                     says what SS_done shows outside S_SS, so SS_done is
#                     None there;
#                   - in S_RUN the ceiling holds the value it had on the
#                     clock before; it is None when that value is unknown;
#                   - a ramp starts from MIN_ON_COUNTS on the first clock in
#                     S_SS after a clock in another state, or after a reset;
#                   - the contract does not say what a max_on_limit changed
#                     during S_SS does to the ramp, nor what S_SS entered
#                     straight from S_RUN does, so both outputs are None from
#                     such a clock until a clock in another state;
#                   - ss_active and run_active are never both high (the
#                     supervisor is in one state at a time), so from a clock
#                     where the stimulus raises both, both outputs are None
#                     until a clock in another state;
#                   - the reset values are never stated, so both outputs are
#                     None while the reset is asserted, and the ceiling held
#                     in S_RUN entered straight from reset is unknown.
#
# Global variables: None
#


class ShadowModel():

    """
    Purpose: Cycle model of soft_start at its ports: a ceiling that ramps one
             count every cycles_per_step switching cycles in S_SS from
             MIN_ON_COUNTS to max_on_limit, is held in S_RUN and drops to the
             floor in any other state.
    """

    def __init__(self, params):

        """Purpose: Keep the floor (C2, C7) and the bus width (C8)."""
        # floor: the starting ceiling, MIN_ON_COUNTS (C2, C7)
        self.floor = params.get("MIN_ON_COUNTS")
        # top: the largest value the ceiling bus can show (C8)
        width = params.get("ON_TIME_W")
        self.top = (1 << int(width)) - 1 if width is not None else None
        self.reset()

    def reset(self):

        """Purpose: The state before any clock: ceiling unknown, no ramp under way."""
        # ceiling: max_on_counts (C1, C2, C4, C14); None while unknown
        self.ceiling = None
        # prev_pwm: pwm_sync at the previous edge, for the cycle boundary (C9); None when unknown
        self.prev_pwm = None
        # prev_state: 'ss', 'run', 'other', 'both' or None (after reset) at the previous edge (C10, C11)
        self.prev_state = None
        # prev_limit: max_on_limit at the previous edge, to see a change during the ramp (C13)
        self.prev_limit = None
        # started: a fall has been seen in this ramp, so whole cycles are being counted (C2, C12)
        self.started = False
        # held: whole switching cycles completed at the present ceiling (C2, C12)
        self.held = 0
        # lost: the contract does not cover what has happened since the last clock in another state
        self.lost = False

    def step(self, inputs):

        """Purpose: One rising edge: advance the ramp, return both outputs."""
        pwm = inputs["pwm_sync"]
        limit = inputs["max_on_limit"]
        if inputs["rst_n"] == 0:
            # the contract never states the outputs in reset (see the note)
            self.reset()
            return {"max_on_counts": None, "SS_done": None}
        fall = self.prev_pwm == 1 and pwm == 0
        self.prev_pwm = pwm
        ss, run = inputs["ss_active"], inputs["run_active"]
        state = "both" if (ss and run) else "ss" if ss else "run" if run else "other"
        prev_state, prev_limit = self.prev_state, self.prev_limit
        self.prev_state, self.prev_limit = state, limit
        if state == "both":
            # no supervisor state has both high (C10, C11)
            self.lost = True
            self.ceiling = None
            return {"max_on_counts": None, "SS_done": None}
        if state == "other":
            # resets to the floor in any other state (C4)
            self.lost = False
            self.ceiling = self.floor
            self.started, self.held = False, 0
            return {"max_on_counts": self.ceiling, "SS_done": None}
        if state == "run":
            # held through S_RUN (C3, C5)
            if self.lost:
                return {"max_on_counts": None, "SS_done": None}
            return {"max_on_counts": self.ceiling, "SS_done": None}
        # state == "ss"
        if prev_state != "ss":
            if prev_state in ("other", None):
                # a ramp starts from the floor (C2, C4)
                self.ceiling = self.floor
                self.started, self.held = False, 0
            else:
                # S_SS straight from S_RUN, or from a clock with both high: not covered
                self.lost = True
        elif limit != prev_limit:
            # a target changed under the ramp: not covered
            self.lost = True
        if self.lost or self.ceiling is None or self.floor is None:
            self.lost = True
            return {"max_on_counts": None, "SS_done": None}
        if fall:
            if not self.started:
                # the first boundary in S_SS starts the first whole cycle (C2, C12)
                self.started, self.held = True, 0
            else:
                self.held += 1
                if self.ceiling < limit and self.held >= inputs["cycles_per_step"]:
                    # widen by one clk count every cycles_per_step cycles (C2, C12)
                    self.ceiling += 1
                    self.held = 0
        done = 1 if self.ceiling >= limit else 0
        # then asserts SS_done (C2, C15)
        return {"max_on_counts": self.ceiling, "SS_done": done}
