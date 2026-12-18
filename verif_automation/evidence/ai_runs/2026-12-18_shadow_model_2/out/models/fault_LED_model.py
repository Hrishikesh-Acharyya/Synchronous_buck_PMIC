#
# Filename:         fault_LED_model.py
#
# File Description: Shadow model of fault_LED, written from the module's
#                   extracted contract alone (its description, parameters
#                   and ports), without the RTL, its checker or its
#                   testbench. Predicts Green_LED, pgood_LED, Red_LED1,
#                   Red_LED2 and Red_LED3 after every rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - every indicator shows the inputs sampled at this edge
#                     ("what is wrong RIGHT NOW", "follows the power-good
#                     comparator"), combinationally, with no added delay;
#                   - "running" is run_active (S_RUN); a fault is any of
#                     otp_state, uvlo_state, latch_state or latch_assert;
#                     outstanding strikes are not a fault, since Green and
#                     Red_LED1 are both lit in the clean-run window;
#                   - a latched trip is latch_state or latch_assert high;
#                   - the blink is a free-running square wave of
#                     LED_BLINK_HALF_CLKS clocks high and as many low; it
#                     starts low when the reset releases and first goes high
#                     on the LED_BLINK_HALF_CLKS-th edge that samples rst_n
#                     high;
#                   - the outputs in reset are never stated: every output is
#                     None while rst_n is sampled low, and before the first
#                     reset Red_LED1 is None wherever it would blink.
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: The front-panel indicator map of the contract: Green while
             running unfaulted, pgood_LED following pgood, Red_LED1 solid on
             a latched trip and blinking while strikes are outstanding,
             Red_LED2 on over-temperature and Red_LED3 on input undervoltage.
    """

    def __init__(self, params):

        """Purpose: Keep the blink's half period (C10)."""
        # half: clocks per half blink period (C10)
        self.half = int(params.get("LED_BLINK_HALF_CLKS") or 1)
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: the blink phase unknown until the first reset."""
        # known: False until rst_n has been sampled low, so the blink phase is known (C5, C10)
        self.known = False
        # cnt: clocks counted in the present half period (C10)
        self.cnt = 0
        # blink: the blink level, 1 for lit (C5, C10)
        self.blink = 0

    def step(self, inputs):

        """Purpose: Advance one rising edge and return every indicator."""
        none = {"Green_LED": None, "pgood_LED": None, "Red_LED1": None,
                "Red_LED2": None, "Red_LED3": None}
        if not inputs["rst_n"]:
            # outputs in reset never stated; the blink restarts low (C10)
            self.known = True
            self.cnt = 0
            self.blink = 0
            return none
        if self.known:
            # free-running blink, toggling every LED_BLINK_HALF_CLKS clocks (C10)
            self.cnt += 1
            if self.cnt >= self.half:
                self.cnt = 0
                self.blink ^= 1
        otp = inputs["otp_state"]
        uvlo = inputs["uvlo_state"]
        latched = inputs["latch_state"] or inputs["latch_assert"]
        fault = otp or uvlo or latched
        strikes = inputs["strike_level"] != 0
        # Green solid while running unfaulted (C3, C13); strikes are not a fault (C8)
        green = 1 if (inputs["run_active"] and not fault) else 0
        # Red_LED1 solid on a latched trip, blinking while strikes are outstanding (C5, C15)
        if latched:
            red1 = 1
        elif strikes:
            red1 = self.blink if self.known else None
        else:
            red1 = 0
        return {"Green_LED": green,
                "pgood_LED": 1 if inputs["pgood"] else 0,
                "Red_LED1": red1,
                "Red_LED2": 1 if otp else 0,
                "Red_LED3": 1 if uvlo else 0}
