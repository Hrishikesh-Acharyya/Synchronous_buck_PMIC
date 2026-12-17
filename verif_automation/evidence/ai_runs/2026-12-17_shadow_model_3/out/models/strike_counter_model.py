#
# Filename:         strike_counter_model.py
#
# File Description: Shadow model of strike_counter, written from the
#                   module's extracted contract alone (its description,
#                   parameters and ports), without the RTL, its checker or
#                   its testbench. Predicts strike_level and latch_assert
#                   after every rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - an entry into the hiccup state is a clock that samples
#                     hiccup_active high after one that sampled it low; the
#                     clock after a reset counts as coming from outside
#                     S_HICCUP;
#                   - the clean run counts whole switching cycles, boundary
#                     (pwm_sync falling) to boundary, with run_active high
#                     and window_trip low throughout; the boundary that
#                     completes clean_run_target whole cycles clears the
#                     strike level to 0 on that clock;
#                   - latch_assert is high while strike_level is at or above
#                     max_strikes;
#                   - the contract does not say what a strike past the top of
#                     the strike_level bus does, so both outputs are None
#                     from then until the count is cleared or reset;
#                   - the reset values are never stated, so both outputs are
#                     None while the reset is asserted;
#                   - hiccup_active and run_active are never both high (the
#                     supervisor is in one state at a time), so the contract
#                     says nothing about a clock where the stimulus raises
#                     both: from such a clock the strike count is unknown and
#                     both outputs are None, until a reset or a clean run
#                     completed after it clears the count to a known 0;
#                   - the contract does not say what a clean_run_target that
#                     changes during a clean run does to it, so a non-zero
#                     strike count is unknown from such a change, as above.
#
# Global variables: None
#


class ShadowModel():

    """
    Purpose: Cycle model of strike_counter at its ports: one strike per entry
             into S_HICCUP, cleared by a clean run of clean_run_target
             switching cycles in S_RUN, latch_assert once max_strikes is
             reached.
    """

    def __init__(self, params):

        """Purpose: Keep the strike bus width (C9), for the top of the count."""
        width = params.get("STRIKE_W")
        # top: largest strike_level the bus can show (C9)
        self.top = (1 << int(width)) - 1 if width is not None else None
        self.reset()

    def reset(self):

        """Purpose: The state before any clock: no strikes, no clean run, outside S_HICCUP."""
        # level: strikes accumulated (C1, C2, C15); None while unknown - past the top of the bus, or
        #        after a clock the contract does not cover - until a clean run or a reset
        self.level = 0
        # prev_hiccup: hiccup_active at the previous edge, to see an entry (C2, C10)
        self.prev_hiccup = 0
        # prev_pwm: pwm_sync at the previous edge, for the cycle boundary (C7); None when unknown
        self.prev_pwm = None
        # bounds: cycle boundaries seen during the present clean run (C5, C8, C14)
        self.bounds = 0
        # target: clean_run_target when the present clean run began (C14); None outside a clean run
        self.target = None

    def step(self, inputs):

        """Purpose: One rising edge: count a strike, advance the clean run, return both outputs."""
        pwm = inputs["pwm_sync"]
        if inputs["rst_n"] == 0:
            # the contract never states the outputs in reset (see the note)
            self.reset()
            return {"strike_level": None, "latch_assert": None}
        boundary = self.prev_pwm == 1 and pwm == 0
        self.prev_pwm = pwm
        hic, run = inputs["hiccup_active"], inputs["run_active"]
        entry = hic == 1 and self.prev_hiccup == 0
        self.prev_hiccup = hic
        if hic == 1 and run == 1:
            # C10, C11: no supervisor state has both high; the contract does not cover this clock
            self.level = None
            self.bounds = 0
        elif entry and self.level is not None:
            # C2: each entry into the hiccup state is one strike
            self.level = self.level + 1 if self.top is None or self.level < self.top else None
        if run != 1 or hic == 1 or inputs["window_trip"] != 0:
            # C5, C11, C12: the clean run must be sustained and fault-free in S_RUN
            self.bounds = 0
            self.target = None
        else:
            if self.target is None:
                self.target = inputs["clean_run_target"]
            elif inputs["clean_run_target"] != self.target:
                # C14: a target changed during the clean run is not covered; start the run again from here
                #      (a count already at 0 stays 0 whatever the run does)
                if self.level != 0:
                    self.level = None
                self.bounds = 0
                self.target = inputs["clean_run_target"]
            if boundary:
                self.bounds += 1
                # C5, C14: bounds - 1 whole switching cycles have passed fault-free
                if self.bounds - 1 >= self.target:
                    self.level = 0
                    self.bounds = 0
        if self.level is None:
            return {"strike_level": None, "latch_assert": None}
        # C3, C13, C16: latch once MAX_STRIKES is reached
        return {"strike_level": self.level, "latch_assert": 1 if self.level >= inputs["max_strikes"] else 0}
