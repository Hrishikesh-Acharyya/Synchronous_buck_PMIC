#
# Filename:         timestamp_model.py
#
# File Description: Shadow model of timestamp, written from the module's
#                   extracted contract alone (its description, parameters
#                   and ports), without the RTL, its checker or its
#                   testbench. Predicts timestamp_ms after every rising
#                   clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - one tick is PRESCALE_VAL clocks; the prescaler starts
#                     from zero when the reset releases, so the first tick
#                     lands on the PRESCALE_VAL-th edge that samples rst_n
#                     high and every PRESCALE_VAL-th edge after it;
#                   - the counter is 0 while rst_n is sampled low ("cleared
#                     only by rst_n") and wraps from 2**TIMESTAMP_W - 1 to 0;
#                   - the value at power-up, before the first reset, is never
#                     stated, so the model returns None until it has seen
#                     rst_n low.
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: The free-running millisecond counter of the contract: a
             prescaler of PRESCALE_VAL clocks and a TIMESTAMP_W-bit counter
             that advances once a tick, wraps, and is cleared by rst_n.
    """

    def __init__(self, params):

        """Purpose: Keep the tick length and the counter's width (C5, C6)."""
        # prescale: clocks per tick (C5)
        self.prescale = int(params.get("PRESCALE_VAL") or 1)
        # mask: the counter wraps at 2**TIMESTAMP_W (C3, C6)
        self.mask = (1 << int(params.get("TIMESTAMP_W") or 1)) - 1
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: unknown until the first reset (C3)."""
        # known: False until rst_n has been sampled low (C3)
        self.known = False
        # pre: clocks counted toward the next tick (C1, C5)
        self.pre = 0
        # count: the millisecond counter (C1, C3, C7)
        self.count = 0

    def step(self, inputs):

        """Purpose: Advance one rising edge and return timestamp_ms."""
        if not inputs["rst_n"]:
            # cleared only by rst_n (C3)
            self.known = True
            self.pre = 0
            self.count = 0
            return {"timestamp_ms": 0}
        if not self.known:
            return {"timestamp_ms": None}
        # one tick every PRESCALE_VAL clocks (C5), free-running and wrapping (C3)
        self.pre += 1
        if self.pre >= self.prescale:
            self.pre = 0
            self.count = (self.count + 1) & self.mask
        return {"timestamp_ms": self.count}
