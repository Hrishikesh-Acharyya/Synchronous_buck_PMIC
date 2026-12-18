#
# Filename:         supervisor_model.py
#
# File Description: Shadow model of supervisor, written from the module's
#                   extracted contract alone (its description and ports),
#                   without the RTL, its checker or its testbench. Predicts
#                   en, ss_active, run_active and hiccup_active after every
#                   rising clock edge; state_out is never predicted.
#
#                   Readings taken where the contract is not exact:
#                   - the model keeps the set of states the machine may be
#                     in; an output is predicted when every state in the set
#                     gives the same value, and is None otherwise;
#                   - the state registers on each rising edge from the
#                     inputs sampled there, and ss_active, run_active and
#                     hiccup_active show the state just registered;
#                   - enabled is en_SW and spi_enable both high (spi_enable
#                     is tied high when there is no host);
#                   - a hard fault is OTP, UVLO, latch_state or latch_assert
#                     high; a hard fault or losing the enable sends every
#                     state to S_OFF on that edge; the fault S_OFF waits on
#                     is the same set (the window trips are defined only in
#                     S_SS and S_RUN);
#                   - otherwise S_OFF goes to S_SS, S_SS to S_RUN on SS_done
#                     and to S_HICCUP on window_trip_SS, S_RUN to S_HICCUP on
#                     window_trip and S_HICCUP to S_SS on hiccup_done; a
#                     state stays where none of its exits is high; S_SS with
#                     SS_done and window_trip_SS both high may go to either;
#                   - en is high in S_SS and S_RUN and low in S_OFF and
#                     S_HICCUP, gated by the hard faults on the same clock;
#                     the contract does not say whether a window trip
#                     sampled in the other state (window_trip in S_SS,
#                     window_trip_SS in S_RUN) gates en, so en is None there;
#                   - the reset state is never stated: every output is None
#                     while the reset is asserted, and the machine may be in
#                     any state after it until a forced S_OFF;
#                   - the encoding of state_out is not in the contract, so
#                     state_out is always None.
#
# Global variables: OFF, SS, RUN, HICCUP, ALL
#

# OFF, SS, RUN, HICCUP: the four states of the description (C3 to C6); names, not the RTL's encoding
OFF, SS, RUN, HICCUP = "S_OFF", "S_SS", "S_RUN", "S_HICCUP"
# ALL: every state, the set after a reset (the reset state is never stated)
ALL = frozenset((OFF, SS, RUN, HICCUP))


class ShadowModel():

    """
    Purpose: Cycle model of supervisor at its ports: the four-state machine
             of the description, tracked as the set of states it may be in.
    """

    def __init__(self, params):

        """Purpose: No parameters; start from an unknown state."""
        self.reset()

    def reset(self):

        """Purpose: The state before any clock: unknown, so every state is possible."""
        # states: the states the machine may be in after the last edge (C3 to C7)
        self.states = ALL

    def next_states(self, s, inputs):

        """Purpose: The states S may move to on this edge, absent a forced S_OFF (C3 to C6)."""
        if s == OFF:
            # leaves only when enabled and no fault is present (C3); the caller has checked both
            return {SS}
        if s == SS:
            out = set()
            if inputs["SS_done"]:
                out.add(RUN)
            if inputs["window_trip_SS"]:
                out.add(HICCUP)
            # to S_RUN on SS_done, to S_HICCUP on window_trip_SS (C4); both high: either
            return out or {SS}
        if s == RUN:
            # to S_HICCUP on window_trip (C5)
            return {HICCUP} if inputs["window_trip"] else {RUN}
        # back to S_SS on hiccup_done (C6)
        return {SS} if inputs["hiccup_done"] else {HICCUP}

    def step(self, inputs):

        """Purpose: One rising edge: register the next state, return every output."""
        none = {"en": None, "ss_active": None, "run_active": None, "hiccup_active": None, "state_out": None}
        if inputs["rst_n"] == 0:
            # the contract never states the outputs in reset (see the note)
            self.reset()
            return none
        enabled = inputs["en_SW"] == 1 and inputs["spi_enable"] == 1
        hard = any(inputs[f] for f in ("OTP", "UVLO", "latch_state", "latch_assert"))
        if hard or not enabled:
            # force S_OFF from every state (C7)
            self.states = frozenset((OFF,))
        else:
            nxt = set()
            for s in self.states:
                nxt |= self.next_states(s, inputs)
            self.states = frozenset(nxt)
        out = {"state_out": None}
        # high only in S_SS / S_RUN / S_HICCUP (C15, C16, C17)
        for port, st in (("ss_active", SS), ("run_active", RUN), ("hiccup_active", HICCUP)):
            vals = {1 if s == st else 0 for s in self.states}
            out[port] = vals.pop() if len(vals) == 1 else None
        # en: enabled in S_SS and S_RUN, gated by the faults on the same clock (C3 to C6, C9, C14)
        vals = set()
        for s in self.states:
            if hard or s in (OFF, HICCUP):
                vals.add(0)
            elif (s == SS and inputs["window_trip"]) or (s == RUN and inputs["window_trip_SS"]):
                vals.add(None)
            else:
                vals.add(1)
        out["en"] = vals.pop() if len(vals) == 1 else None
        return out
