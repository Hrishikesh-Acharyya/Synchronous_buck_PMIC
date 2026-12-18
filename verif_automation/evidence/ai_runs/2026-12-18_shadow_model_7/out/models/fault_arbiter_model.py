#
# Filename:         fault_arbiter_model.py
#
# File Description: Shadow model of fault_arbiter, written from the module's
#                   extracted contract alone (its description, parameters,
#                   the package's constants and its ports), without the RTL,
#                   its checker or its testbench. Predicts window_trip,
#                   window_trip_SS, fault_count_run_out and
#                   fault_count_ss_out after every rising clock edge.
#
#                   Readings taken where the contract is not exact:
#                   - a rise of pwm_sync is seen on the edge that samples it
#                     high after it was sampled low on the edge before; on
#                     that edge one sample is taken: cp_sync as it was
#                     sampled BLANK_CLKS edges earlier (the lookback);
#                   - S_RUN is run_active high with ss_active low, S_SS the
#                     reverse; both high is a state the ports rule out, and
#                     there every output is None and both windows unknown;
#                   - the run window holds the last WINDOW_RUN samples taken
#                     in S_RUN, and fault_count_run_out counts the faulted
#                     ones; what it holds outside S_RUN is never stated, so
#                     it is unknown there until WINDOW_RUN new samples have
#                     been taken in S_RUN;
#                   - the soft-start window holds the last WINDOW_SS samples
#                     taken in S_SS and holds through S_RUN, as stated; what
#                     it holds when neither state is active is never stated,
#                     so it is unknown until refilled in S_SS;
#                   - each count is the registered value just after the
#                     edge; each trip is that count reaching (>=) its
#                     threshold sampled at this edge, gated by its own state
#                     at this edge, and 0 outside it;
#                   - a trip is None only where the unknown samples could
#                     decide it; a count is None while any sample is unknown;
#                   - the values in reset are never stated: every output is
#                     None while rst_n is sampled low, and the lookback and
#                     both windows are unknown after it.
#
# Global variables: none
#

import collections


class ShadowModel():

    """
    Purpose: The rolling-window overcurrent detector of the contract: one
             sample per switching cycle, counted over a trailing window for
             each state, tripping when the count reaches its threshold, each
             trip gated by its own state.
    """

    def __init__(self, params):

        """Purpose: Keep the window depths and the lookback."""
        # wr / ws: depth of the run and soft-start windows, in switching cycles
        self.wr = int(params.get("WINDOW_RUN") or 16)
        self.ws = int(params.get("WINDOW_SS") or 32)
        # blank: clocks of lookback applied to cp_sync
        self.blank = int(params.get("BLANK_CLKS") or 5)
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: everything unknown."""
        # prev: pwm_sync sampled on the edge before, None when unknown
        self.prev = None
        # hist: cp_sync sampled on the last BLANK_CLKS edges, oldest first, None when unknown
        self.hist = collections.deque([None] * self.blank, maxlen=self.blank)
        # run_win / ss_win: the samples in each trailing window, None when unknown
        self.run_win = collections.deque([None] * self.wr, maxlen=self.wr)
        self.ss_win = collections.deque([None] * self.ws, maxlen=self.ws)

    def poison(self, win, depth):

        """Purpose: Mark every sample of a window unknown."""
        win.clear()
        win.extend([None] * depth)

    def count(self, win):

        """Purpose: The faulted count of a window, None while any sample is unknown."""
        return None if None in win else sum(win)

    def trip(self, win, thr):

        """Purpose: Whether the window's count reaches thr, None if the unknown samples could decide it."""
        known = sum(1 for s in win if s)
        unk = sum(1 for s in win if s is None)
        if known >= thr:
            return 1
        if known + unk < thr:
            return 0
        return None

    def step(self, inputs):

        """Purpose: Advance one rising edge and return the trips and counts."""
        none = {"window_trip": None, "window_trip_SS": None,
                "fault_count_run_out": None, "fault_count_ss_out": None}
        if not inputs["rst_n"]:
            self.reset()
            return none
        p = 1 if inputs["pwm_sync"] else 0
        rise = self.prev == 0 and p == 1
        sample = self.hist[0]
        self.hist.append(1 if inputs["cp_sync"] else 0)
        self.prev = p
        ss = bool(inputs["ss_active"])
        run = bool(inputs["run_active"])
        if ss and run:
            self.poison(self.run_win, self.wr)
            self.poison(self.ss_win, self.ws)
            return none
        if run:
            if rise:
                self.run_win.append(sample)
        else:
            self.poison(self.run_win, self.wr)
        if ss:
            if rise:
                self.ss_win.append(sample)
        elif not run:
            self.poison(self.ss_win, self.ws)
        return {"window_trip": self.trip(self.run_win, inputs["trip_run"]) if run else 0,
                "window_trip_SS": self.trip(self.ss_win, inputs["trip_ss"]) if ss else 0,
                "fault_count_run_out": self.count(self.run_win),
                "fault_count_ss_out": self.count(self.ss_win)}
