#
# Filename:         soft_start_model.py
#
# File Description: Shadow model of soft_start, written from the module's
#                   contract alone (its header, parameter and port
#                   descriptions), the harness API and the stimulus profile -
#                   without the RTL, its checker or its testbench.
#
#                   The model is the contract's ramp: in S_SS a step count of
#                   pwm_sync falling edges, counted from the first clock of
#                   S_SS, widens max_on_counts by one on every
#                   cycles_per_step-th fall, from MIN_ON_COUNTS up to
#                   max_on_limit, and SS_done rises when the ceiling reaches
#                   the limit; a limit lowered below the ceiling in S_SS
#                   clamps it and ends the ramp. Ceiling and SS_done are held
#                   through S_RUN; in reset and in every other state SS_done
#                   is 0, the ceiling MIN_ON_COUNTS and the step count 0.
#
#                   Where the contract leaves a choice open the model keeps
#                   every reading as a separate candidate state and returns
#                   an output only where all candidates agree, None
#                   elsewhere:
#                     - the clock of a widening: the edge of the
#                       cycles_per_step-th fall, or one edge later;
#                     - the clock SS_done follows the ceiling: from the
#                       ceiling after this edge, or the one before it;
#                     - the clock a lowered limit clamps the ceiling: the
#                       edge that samples it, or one edge later;
#                     - SS_done in S_SS once set: held (the ramp is over),
#                       or recomputed, the ramp going on if the limit is
#                       raised again (the step count is then not known);
#                     - a fall on the very first clock of S_SS: counted or
#                       not (the delayed copy may be cleared outside S_SS);
#                     - pwm_sync's delayed copy after a reset (not stated):
#                       both values are tried.
#                   S_RUN follows a completed ramp: SS_done is "held with the
#                   ceiling through S_RUN", and the supervisor enters S_RUN
#                   only once the ramp is done (the stimulus profile), so on
#                   the first clock of S_RUN a candidate whose SS_done is
#                   still 0 is a reading the ramp could not have taken there
#                   and is dropped, unless no candidate has SS_done 1. A
#                   reading dropped so is dropped for that ramp only: every
#                   reading is taken up again on the next clock outside S_SS
#                   and S_RUN, and after a reset.
#
# Global variables: READINGS - every combination of the reading choices

import itertools

# READINGS: (wlag, dlag, clag, done_mode, first)
#   wlag      - 0: widen at the cycles_per_step-th fall's edge; 1: one later
#   dlag      - 0: SS_done from the ceiling after the edge; 1: from before it
#   clag      - 0: a lowered limit clamps at the edge that samples it; 1: one later
#   done_mode - "held": SS_done set in S_SS stays; "live": recomputed each clock
#   first     - 1: a fall on the first clock of S_SS counts; 0: it does not
READINGS = list(itertools.product((0, 1), (0, 1), (0, 1), ("held", "live"), (1, 0)))


class ShadowModel():

    """
    Purpose: Predict soft_start's outputs clock by clock from its contract,
             keeping a set of candidate states for the readings the
             contract leaves open.
             A candidate is a tuple:
               (reading,       - one entry of READINGS
                pd,            - pwm_sync's previous sample (None: try both)
                in_ss,         - S_SS was seen on the previous edge
                cnt,           - falls counted toward the next step (None:
                                 not known, every value is tried)
                pw,            - wlag 1: a widening due on this edge
                pl,            - clag 1: the limit sampled on the last edge
                ceil, done)    - max_on_counts, SS_done
    """

    def __init__(self, params):

        """Purpose: Keep the floor MIN_ON_COUNTS and the bus width."""
        self.floor = int(params.get("MIN_ON_COUNTS") or 12)
        w = params.get("ON_TIME_W")
        self.top = (1 << int(w)) - 1 if w is not None else 127
        self.cands = set()

    def _idle(self, reading, pd):

        """Purpose: The state of reset and of any state but S_SS and S_RUN."""
        return (reading, pd, 0, 0, 0, None, self.floor, 0)

    def reset(self):

        """Purpose: Power-up: every reading, state as after a reset."""
        self.cands = set(self._idle(r, None) for r in READINGS)

    def _next(self, c, i):

        """Purpose: Every successor of candidate c for the inputs i."""
        reading, pd, in_ss, cnt, pw, pl, ceil, done = c
        wlag, dlag, clag, mode, first = reading
        pwm, lim, cps = i["pwm_sync"], i["max_on_limit"], i["cycles_per_step"]
        if not i["ss_active"] and not i["run_active"]:
            # any other state: floor, SS_done 0, step count cleared
            return [self._idle(reading, pwm)]
        if i["run_active"]:
            # S_RUN: ceiling and SS_done held
            return [(reading, pwm, 0, 0, 0, None, ceil, done)]
        out = []
        for pd0 in ((0, 1) if pd is None else (pd,)):
            for cnt0 in (range(max(cps, 1)) if cnt is None else (cnt,)):
                fall = pd0 == 1 and pwm == 0 and (in_ss or first)
                ramping = not (mode == "held" and done)
                ncnt, step = cnt0, False
                if fall:
                    ncnt = cnt0 + 1
                    if ncnt >= cps:
                        ncnt, step = 0, True
                widen = step if wlag == 0 else pw == 1
                npw = 1 if (wlag == 1 and step) else 0
                nceil = ceil
                if widen and ramping and ceil < lim:
                    nceil = min(ceil + 1, self.top)
                # a limit lowered below the ceiling clamps it
                cl = lim if clag == 0 else pl
                if cl is not None and nceil > cl:
                    nceil = cl
                if mode == "held":
                    ndone = 1 if done else int((nceil if dlag == 0 else ceil) >= lim)
                else:
                    ndone = int((nceil if dlag == 0 else ceil) >= lim)
                    if ndone:
                        ncnt = None
                out.append((reading, pwm, 1, ncnt, npw, lim, nceil, ndone))
        return out

    def step(self, inputs):

        """
        Purpose: One rising clock edge: in reset SS_done is 0 and the
                 ceiling MIN_ON_COUNTS; otherwise every candidate steps and
                 an output is returned where all agree.
        """
        if inputs["rst_n"] == 0:
            self.cands = set(self._idle(r, None) for r in READINGS)
            return {"max_on_counts": self.floor, "SS_done": 0}
        nxt = set()
        for c in self.cands:
            nxt.update(self._next(c, inputs))
        if inputs["ss_active"] == 0 and inputs["run_active"] == 0:
            # outside S_SS and S_RUN every reading is taken up again
            nxt = set(self._idle(r, inputs["pwm_sync"]) for r in READINGS)
        if inputs["run_active"] == 1 and any(c[2] == 1 for c in self.cands):
            # first clock of S_RUN (S_SS on the edge before): only a
            # completed ramp is held (C3, C7)
            kept = set(n for n in nxt if n[7] == 1)
            if kept:
                nxt = kept
        self.cands = nxt
        mc = set(c[6] for c in nxt)
        sd = set(c[7] for c in nxt)
        return {"max_on_counts": mc.pop() if len(mc) == 1 else None,
                "SS_done": sd.pop() if len(sd) == 1 else None}
