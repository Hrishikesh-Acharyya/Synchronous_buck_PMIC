#
# Filename:         fault_arbiter_model.py
#
# File Description: Shadow model of fault_arbiter, written from the module's
#                   contract alone (its header, parameter and port
#                   descriptions), the harness API and the stimulus profile -
#                   without the RTL, its checker or its testbench.
#
#                   The model is the contract's detector: a BLANK_CLKS deep
#                   lookback of cp_sync (cp_delay), cleared while neither
#                   state is active; one sample per switching cycle, taken at
#                   each pwm_sync rise from the lookback; a trailing window
#                   of WINDOW_RUN samples taken in S_RUN and one of WINDOW_SS
#                   samples taken in S_SS, each counted (the telemetry
#                   outputs); window_trip when the run count reaches trip_run
#                   and only in S_RUN, window_trip_SS when the soft-start
#                   count reaches trip_ss and only in S_SS. The soft-start
#                   count holds through S_RUN.
#
#                   Where the contract leaves a choice open the model keeps
#                   every reading as a separate candidate state and returns
#                   an output only where all candidates agree, None
#                   elsewhere:
#                     - the lookback's depth: the sample reads cp_sync as it
#                       was BLANK_CLKS edges before the rise (the register's
#                       old last stage), or BLANK_CLKS - 1 (its new last
#                       stage);
#                     - the clock a sample reaches its window: at the rise's
#                       edge, or one edge later (then into the window of the
#                       state at the rise, or of the state at that edge);
#                     - the clock a trip follows the count: the count after
#                       this edge, or the registered count before it;
#                     - when a window is emptied: the soft-start window
#                       whenever neither state is active, or on entry to
#                       S_SS; the run window whenever neither state is
#                       active, on entry to S_RUN, or whenever not in S_RUN;
#                       a clear and a sample on one edge try both orders;
#                     - pwm_sync's delayed copy after a reset (not stated):
#                       both values are tried.
#                   Every output is None during reset (no reset value is
#                   stated); after a reset the lookback and the windows are
#                   empty.
#
# Global variables: IDLE, SS, RUN - the supervisor states the unit sees;
#                   READINGS - every combination of the reading choices

import itertools

IDLE, SS, RUN = 0, 1, 2

# READINGS: (lag, cls, trip_lag, look, ss_clear, run_clear)
#   lag      - 0: a sample counts at its rise's edge; 1: one edge later
#   cls      - with lag 1, "rise": the window of the state at the rise;
#              "apply": the window of the state at the later edge
#   trip_lag - 0: trip from the count after the edge; 1: from the count before
#   look     - 0: lookback BLANK_CLKS (old last stage); 1: BLANK_CLKS - 1
#   ss_clear - "idle": emptied while neither state is active; "entry": on S_SS entry
#   run_clear- "idle", "entry" (on S_RUN entry) or "notown" (while not in S_RUN)
READINGS = [(0, "rise") + r for r in itertools.product((0, 1), (0, 1), ("idle", "entry"), ("idle", "entry", "notown"))] + \
           [(1, c) + r for c in ("rise", "apply") for r in itertools.product((0, 1), (0, 1), ("idle", "entry"),
                                                                              ("idle", "entry", "notown"))]


def shift_in(win, bit):

    """Purpose: A trailing window with a new sample in front, the oldest dropped."""
    return (bit,) + win[:-1]


class ShadowModel():

    """
    Purpose: Predict fault_arbiter's outputs clock by clock from its
             contract, keeping a set of candidate states for the readings
             the contract leaves open.
             A candidate is a tuple:
               (reading,      - one entry of READINGS
                pd,           - pwm_sync's previous sample (None: try both)
                prev,         - the state seen on the previous edge
                cpd,          - the cp_sync lookback, newest first
                pend,         - lag 1: (state at the rise, sample) or None
                wrun, wss)    - the trailing windows, newest first
    """

    def __init__(self, params):

        """Purpose: Keep the window lengths and the lookback depth."""
        self.wr = int(params.get("WINDOW_RUN") or 16)
        self.ws = int(params.get("WINDOW_SS") or 32)
        self.b = int(params.get("BLANK_CLKS") or 5)
        self.cands = set()

    def _cleared(self, reading):

        """Purpose: The state a reset leaves: empty lookback and windows."""
        return (reading, None, IDLE, (0,) * self.b, None, (0,) * self.wr, (0,) * self.ws)

    def reset(self):

        """Purpose: Power-up: every reading, state as after a reset."""
        self.cands = set(self._cleared(r) for r in READINGS)

    def _window(self, win, clear, sample):

        """
        Purpose: Every value a window can take on an edge: emptied (clear),
                 a sample shifted in (sample is 0/1, or None for none), or
                 both on one edge (both orders).
        """
        empty = (0,) * len(win)
        if clear and sample is not None:
            return {empty, shift_in(empty, sample)}
        if clear:
            return {empty}
        if sample is not None:
            return {shift_in(win, sample)}
        return {win}

    def _next(self, c, i):

        """Purpose: Every successor of candidate c for the inputs i."""
        reading, pd, prev, cpd, pend, wrun, wss = c
        lag, cls, trip_lag, look, ss_clear, run_clear = reading
        st = SS if i["ss_active"] else RUN if i["run_active"] else IDLE
        pwm, cp = i["pwm_sync"], i["cp_sync"]
        # the lookback: emptied while neither state is active, else shifted
        ncpd = (0,) * self.b if st == IDLE else shift_in(cpd, cp)
        out = []
        for pd0 in ((0, 1) if pd is None else (pd,)):
            rise = pd0 == 0 and pwm == 1
            smp = None
            if rise and st != IDLE:
                smp = (st, cpd[-1] if look == 0 else ncpd[-1])
            # the sample that reaches a window on this edge
            if lag == 0:
                land, npend = smp, None
            else:
                land, npend = pend, smp
                if land is not None and cls == "apply":
                    land = (st, land[1]) if st != IDLE else None
            s_ss = land[1] if land is not None and land[0] == SS else None
            s_run = land[1] if land is not None and land[0] == RUN else None
            clr_ss = st == IDLE if ss_clear == "idle" else (st == SS and prev != SS)
            if run_clear == "idle":
                clr_run = st == IDLE
            elif run_clear == "entry":
                clr_run = st == RUN and prev != RUN
            else:
                clr_run = st != RUN
            for nss in self._window(wss, clr_ss, s_ss):
                for nrun in self._window(wrun, clr_run, s_run):
                    out.append(((reading, pwm, st, ncpd, npend, nrun, nss), (wrun, wss)))
        return out

    def step(self, inputs):

        """
        Purpose: One rising clock edge: in reset every output is None and
                 the state empties; otherwise every candidate steps and an
                 output is returned where all agree.
        """
        none = {"window_trip": None, "window_trip_SS": None, "fault_count_run_out": None, "fault_count_ss_out": None}
        if inputs["rst_n"] == 0:
            self.cands = set(self._cleared(c[0]) for c in self.cands)
            return none
        nxt = set()
        vals = {p: set() for p in none}
        for c in self.cands:
            for n, (owrun, owss) in self._next(c, inputs):
                nxt.add(n)
                trip_lag = n[0][2]
                crun, css = sum(n[5]), sum(n[6])
                orun, oss = sum(owrun), sum(owss)
                vals["fault_count_run_out"].add(crun)
                vals["fault_count_ss_out"].add(css)
                # each trip only while its own state is active
                vals["window_trip"].add(int(inputs["run_active"] == 1 and
                                            (orun if trip_lag else crun) >= inputs["trip_run"]))
                vals["window_trip_SS"].add(int(inputs["ss_active"] == 1 and
                                               (oss if trip_lag else css) >= inputs["trip_ss"]))
        self.cands = nxt
        return {p: (v.pop() if len(v) == 1 else None) for p, v in vals.items()}
