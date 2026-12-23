#
# Filename:         pwm_stats_model.py
#
# File Description: Shadow model of pwm_stats, written from the module's
#                   extracted contract alone (its description, the package's
#                   constants and its ports), without the RTL, its checker
#                   or its testbench. Predicts duty_count and prev_period
#                   after every rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - a switching period runs from one rise of pwm_sync to
#                     the next; a rise (or fall) is seen on the edge that
#                     samples pwm_sync high (low) after it was sampled low
#                     (high) on the edge before;
#                   - one counter counts clocks from the rise: it is zero
#                     just after the rise edge and adds one on every later
#                     edge, saturating at all-ones;
#                   - on a fall edge duty_count takes the counter as it was
#                     before that edge, and on a rise edge prev_period does;
#                     so a period of P clocks with H of them sampled high
#                     reads P-1 and H-1, one count below the true counts;
#                   - the values in reset, and the counter and edge history
#                     after it, are never stated: both outputs are None while
#                     rst_n is sampled low, and each stays None after the
#                     reset until it is first captured from a counter that
#                     started at a rise seen after the reset.
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: The PWM telemetry of the contract: the length of the previous
             complete period and of the high phase, in clock counts, one
             count below the true counts, from a saturating counter.
    """

    def __init__(self, params):

        """Purpose: Keep the counter's all-ones value from CNT_W."""
        # top: all-ones of a CNT_W-bit counter, where it saturates
        self.top = (1 << int(params.get("CNT_W") or 8)) - 1
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: everything unknown."""
        # prev: pwm_sync sampled on the edge before, None when unknown
        self.prev = None
        # cnt: clocks counted since the last rise, None when unknown
        self.cnt = None
        # duty / per: the exported duty_count / prev_period, None when unknown
        self.duty = None
        self.per = None

    def step(self, inputs):

        """Purpose: Advance one rising edge and return duty_count and prev_period."""
        if not inputs["rst_n"]:
            self.reset()
            return {"duty_count": None, "prev_period": None}
        p = 1 if inputs["pwm_sync"] else 0
        rise = self.prev == 0 and p == 1
        fall = self.prev == 1 and p == 0
        old = self.cnt
        if rise:
            # the period that ended is exported, and the counter re-enters at zero
            self.per = old
            self.cnt = 0
        elif old is not None:
            # saturates at all-ones rather than wrapping
            self.cnt = min(old + 1, self.top)
        if fall:
            # the high phase of the period in progress
            self.duty = old
        self.prev = p
        return {"duty_count": self.duty, "prev_period": self.per}
