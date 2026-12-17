#
# Filename:         hiccup_timer_model.py
#
# File Description: Shadow model of hiccup_timer, written from the module's
#                   extracted contract alone (its description, parameters
#                   and ports), without the RTL, its checker or its
#                   testbench. Predicts hiccup_done after every rising clock
#                   edge.
#
#                   Readings taken where the contract is not exact:
#                   - the interval is base_clks clocks at strike level 0 and
#                     doubles with each strike: base_clks << strike_level;
#                   - it is timed from the first clock that samples
#                     hiccup_active high (the entry into S_HICCUP), and has
#                     elapsed once that many clocks have passed since then;
#                   - outside S_HICCUP no cool-down is running, so
#                     hiccup_done is 0;
#                   - the contract does not say whether a strike_level or
#                     base_clks that changes during a cool-down is taken up,
#                     so hiccup_done is None for the rest of that cool-down;
#                   - the reset value of hiccup_done is never stated, so it
#                     is None while the reset is asserted.
#
# Global variables: None
#


class ShadowModel():

    """
    Purpose: Cycle model of hiccup_timer at its ports: hiccup_done rises
             once base_clks << strike_level clocks have passed since the
             entry into S_HICCUP.
    """

    def __init__(self, params):

        """Purpose: Keep the built parameters; the model needs none of them to compute."""
        # params: kept for reference only (C6, C7 are elaboration facts)
        self.params = dict(params)
        self.reset()

    def reset(self):

        """Purpose: The state before any clock: no cool-down running."""
        # active: a cool-down is running - hiccup_active was high at the last edge (C8)
        self.active = False
        # elapsed: clocks passed since the entry into S_HICCUP (C4, C8)
        self.elapsed = 0
        # setting: (strike_level, base_clks) at the entry, to see a change during the cool-down (C2, C9, C10)
        self.setting = None
        # unsure: the setting changed during this cool-down, which the contract does not cover
        self.unsure = False

    def step(self, inputs):

        """Purpose: One rising edge: advance the cool-down and return hiccup_done."""
        if inputs["rst_n"] == 0:
            # the contract never states hiccup_done in reset (see the note)
            self.reset()
            return {"hiccup_done": None}
        if inputs["hiccup_active"] != 1:
            # C4, C8: no cool-down outside S_HICCUP
            self.reset()
            return {"hiccup_done": 0}
        setting = (inputs["strike_level"], inputs["base_clks"])
        if not self.active:
            # C8: entry into S_HICCUP - the interval starts at this clock
            self.active = True
            self.elapsed = 0
            self.setting = setting
            self.unsure = False
        else:
            self.elapsed += 1
            if setting != self.setting:
                self.unsure = True
        if self.unsure:
            return {"hiccup_done": None}
        # C2, C10: base_clks for strike level 0, doubled for each strike
        interval = self.setting[1] << self.setting[0]
        # C4: done once the interval has elapsed
        return {"hiccup_done": 1 if self.elapsed >= interval else 0}
