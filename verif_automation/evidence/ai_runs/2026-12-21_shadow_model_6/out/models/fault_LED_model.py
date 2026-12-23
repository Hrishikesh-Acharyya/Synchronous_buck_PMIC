#
# Filename:         fault_LED_model.py
#
# File Description: Shadow model of fault_LED, written from the module's
#                   contract alone (its header, parameter and port
#                   descriptions), the harness API and the stimulus profile -
#                   without the RTL, its checker or its testbench.
#
#                   Every indicator is a function of the inputs sampled at
#                   the edge, and Red_LED1's blink comes from a free-running
#                   timebase counted in clock edges that sample rst_n high.
#                   Where the contract leaves a reading open the model keeps
#                   both and returns an output only where they agree:
#                     - "a latched trip" for Red_LED1: the SCR readback
#                       (latch_state) alone, or latch_state or the CPLD's own
#                       trip (latch_assert);
#                   No indicator's value in reset is stated, so every output
#                   is None while rst_n is low.
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: Predict fault_LED's five indicators clock by clock from the
             contract: Green_LED running unfaulted, pgood_LED following
             pgood, Red_LED1 solid on a latched trip or blinking while
             strikes are outstanding, Red_LED2 over-temperature, Red_LED3
             input undervoltage.
    """

    def __init__(self, params):

        """
        Purpose: Keep the blink half period (LED_BLINK_HALF_CLKS) the unit
                 was built with.
        """
        half = params.get("LED_BLINK_HALF_CLKS")
        self.half = half if half else 1
        # edges: clock edges that have sampled rst_n high since the last
        # reset - the blink timebase is free-running from reset (C9, C10)
        self.edges = 0

    def reset(self):

        """
        Purpose: Power-up state: the timebase has counted no edge yet.
        """
        self.edges = 0

    def blink(self):

        """
        Purpose: The blink level after the current edge: low for the first
                 LED_BLINK_HALF_CLKS edges sampling rst_n high, rising on
                 the (LED_BLINK_HALF_CLKS+1)-th and toggling every
                 LED_BLINK_HALF_CLKS edges after that (C9, C10).
        """
        if self.edges <= 0:
            return 0
        return ((self.edges - 1) // self.half) % 2

    def step(self, inputs):

        """
        Purpose: Advance one clock edge and return every indicator as the
                 module shows it just after the edge.
        """
        if inputs.get("rst_n", 1) == 0:
            # timebase restarts with the reset (C9: free-running from reset,
            # starts low); no indicator's reset value is stated
            self.edges = 0
            return {"Green_LED": None, "pgood_LED": None, "Red_LED1": None,
                    "Red_LED2": None, "Red_LED3": None}
        self.edges += 1
        otp = inputs["otp_state"] & 1
        uvlo = inputs["uvlo_state"] & 1
        lst = inputs["latch_state"] & 1
        lass = inputs["latch_assert"] & 1
        strikes = inputs["strike_level"] != 0
        running = (inputs["ss_active"] & 1) | (inputs["run_active"] & 1)

        # C3/C4/C12/C14: running (S_SS or S_RUN) with no OTP, UVLO,
        # latch_state or latch_assert; strikes do not suppress it (C12)
        green = 1 if (running and not (otp or uvlo or lst or lass)) else 0
        # C5: follows the power-good comparator
        pgood_led = inputs["pgood"] & 1
        # C6/C10/C17: solid on a latched trip, blinking while strikes are
        # outstanding; "latched trip" read two ways (latch_state alone, or
        # latch_state or latch_assert)
        b = self.blink()
        cands = set()
        for trip in (lst, lst | lass):
            if trip:
                cands.add(1)
            elif strikes:
                cands.add(b)
            else:
                cands.add(0)
        red1 = cands.pop() if len(cands) == 1 else None
        # C11: over-temperature; C12: input undervoltage
        return {"Green_LED": green, "pgood_LED": pgood_led, "Red_LED1": red1,
                "Red_LED2": otp, "Red_LED3": uvlo}
