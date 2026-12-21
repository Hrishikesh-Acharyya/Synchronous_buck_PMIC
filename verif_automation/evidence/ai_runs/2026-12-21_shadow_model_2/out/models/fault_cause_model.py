#
# Filename:         fault_cause_model.py
#
# File Description: Shadow model of fault_cause, written from the module's
#                   extracted contract alone (its description, the package's
#                   constants and its ports), without the RTL, its checker
#                   or its testbench. Predicts fault_reg and fault_time
#                   after every rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - fault_reg is a register: a cause sampled at an edge
#                     shows just after that edge, OR-accumulated;
#                   - an episode of converter operation is ss_active or
#                     run_active high; a cause sampled while neither is high
#                     is not captured ("faults that interrupted operation");
#                   - the bits are OVP (bit 4) for latch_state high with
#                     latch_assert low, LATCH_ASSERT (bit 3) for
#                     latch_assert, OTP (bit 2) for otp_state, UVLO (bit 1)
#                     for uvlo_state and OVERCURRENT (bit 0) for window_trip
#                     or window_trip_SS;
#                   - fault_reg_read_done clears fault_reg and fault_time on
#                     the edge that samples it, and a cause sampled on that
#                     same edge is lost with the read;
#                   - fault_time takes timestamp_ms sampled on the edge that
#                     takes fault_reg from empty to non-empty, and holds it;
#                   - the values in reset are never stated: both outputs are
#                     None while rst_n is sampled low, and the register reads
#                     as empty from the reset (before the first reset both
#                     are None).
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: The fault-cause history register of the contract: a one-hot,
             OR-accumulated record of the causes that interrupted operation,
             with the time the episode began, cleared by a host read.
    """

    def __init__(self, params):

        """Purpose: No parameters; the widths come from the package's constants."""
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: unknown until the first reset."""
        # known: False until rst_n has been sampled low (outputs in reset never stated)
        self.known = False
        # reg: the accumulated fault_reg
        self.reg = 0
        # ftime: the latched fault_time
        self.ftime = 0

    def step(self, inputs):

        """Purpose: Advance one rising edge and return fault_reg and fault_time."""
        if not inputs["rst_n"]:
            self.known = True
            self.reg = 0
            self.ftime = 0
            return {"fault_reg": None, "fault_time": None}
        if not self.known:
            return {"fault_reg": None, "fault_time": None}
        new = 0
        if inputs["ss_active"] or inputs["run_active"]:
            if inputs["latch_state"] and not inputs["latch_assert"]:
                new |= 0b10000
            if inputs["latch_assert"]:
                new |= 0b01000
            if inputs["otp_state"]:
                new |= 0b00100
            if inputs["uvlo_state"]:
                new |= 0b00010
            if inputs["window_trip"] or inputs["window_trip_SS"]:
                new |= 0b00001
        if inputs["fault_reg_read_done"]:
            self.reg = 0
            self.ftime = 0
        elif new:
            if self.reg == 0:
                self.ftime = inputs["timestamp_ms"]
            self.reg |= new
        return {"fault_reg": self.reg, "fault_time": self.ftime}
