#
# Filename:         strike_counter_model.py
#
# File Description: Shadow model of strike_counter, written from the module's
#                   contract alone (its header, parameter and port
#                   descriptions), the harness API and the stimulus profile -
#                   without the RTL, its checker or its testbench.
#
#                   The model counts hiccup entries (rising hiccup_active) as
#                   strikes, sets the set-only latch_assert when the count
#                   reaches max_strikes, and clears the strikes when a clean
#                   run - pwm_sync falling edges counted from the first clock
#                   of a fault-free stretch in S_RUN, the partial first cycle
#                   included - equals clean_run_target.
#
#                   Where the contract leaves a choice open the model keeps
#                   every reading as a separate candidate state and returns
#                   an output only where all candidates agree, None
#                   elsewhere:
#                     - the clock a strike lands: at the edge that first sees
#                       hiccup_active high, or one clock later;
#                     - the clock the clean run clears the strikes: at the
#                       edge where the count becomes equal to the target, or
#                       one edge later from the registered count (gated by
#                       the fault-free condition or not);
#                     - "reaching MAX_STRIKES": >= or ==, compared at a strike
#                       only, on the registered level, or on the next level;
#                     - a level that would pass 2**STRIKE_W - 1: saturating
#                       or wrapping;
#                     - a strike and a clear on the same edge: which wins;
#                     - the delayed copies of hiccup_active and pwm_sync after
#                       a reset (not stated): both values are tried.
#                   strike_level is None during reset (its reset value is not
#                   stated) and 0 after it; latch_assert is 0 in reset, as it
#                   clears with rst_n.
#
# Global variables: S_LAGS, CLEARS, LATCHES, OVERFLOWS - the reading choices

import itertools

# S_LAGS: clocks from the edge that sees hiccup_active rise to the strike
S_LAGS = (0, 1)
# CLEARS: when the clean run clears the strikes - "new": at the edge where the
# count becomes equal; "old_g": one edge later from the registered count,
# only while still fault-free in S_RUN; "old_u": one edge later, ungated
CLEARS = ("new", "old_g", "old_u")
# LATCHES: how "reaching MAX_STRIKES" sets latch_assert - "inc_*": checked
# only at a strike, on the new level; "reg_*": every edge, on the registered
# level; "new_*": every edge, on the next level; *_ge: >=, *_eq: ==
LATCHES = ("inc_ge", "inc_eq", "reg_ge", "reg_eq", "new_ge", "new_eq")
# OVERFLOWS: a level past the bus's top - saturate or wrap
OVERFLOWS = ("sat", "wrap")


class ShadowModel():

    """
    Purpose: Predict strike_counter's outputs clock by clock from its
             contract, keeping a set of candidate states for the readings the
             contract leaves open.
             A candidate is a tuple:
               (s_lag, clear, latch_rule, overflow,   - the readings
                hd, pd,       - delayed copies of hiccup_active, pwm_sync
                              (None right after a reset: both are tried)
                pend,         - a strike seen, landing next clock (s_lag 1)
                cnt,          - clean-run count of pwm_sync falls
                strike,       - strike_level
                latch)        - latch_assert
    """

    def __init__(self, params):

        """Purpose: Keep the strike bus width STRIKE_W."""
        w = params.get("STRIKE_W")
        self.top = (1 << int(w)) - 1 if w is not None else 3
        self.cands = set()

    def reset(self):

        """Purpose: Power-up: every reading, state as after a reset."""
        self.cands = set(self._after_reset(v) for v in itertools.product(S_LAGS, CLEARS, LATCHES, OVERFLOWS))
        self.in_reset_seen = True

    def _after_reset(self, v):

        """Purpose: The state a reset leaves (strikes, count, latch cleared; copies unknown)."""
        return v + (None, None, 0, 0, 0, 0)

    def _bump(self, strike, overflow):

        """Purpose: One strike more, saturating or wrapping past the bus's top."""
        s = strike + 1
        if s > self.top:
            s = self.top if overflow == "sat" else 0
        return s

    def _met(self, level, mx, rule):

        """Purpose: True when level reaches max_strikes under the rule's compare."""
        return level >= mx if rule.endswith("ge") else level == mx

    def _next(self, c, i):

        """Purpose: Every successor of candidate c for the inputs i."""
        s_lag, clear, rule, ovf, hd, pd, pend, cnt, strike, latch = c
        ha, ra, wt, pwm = i["hiccup_active"], i["run_active"], i["window_trip"], i["pwm_sync"]
        mx, tgt = i["max_strikes"], i["clean_run_target"]
        out = []
        for hd0 in ((0, 1) if hd is None else (hd,)):
            for pd0 in ((0, 1) if pd is None else (pd,)):
                entry = ha == 1 and hd0 == 0
                # a strike lands at this edge
                inc = entry if s_lag == 0 else pend == 1
                npend = 1 if (s_lag == 1 and entry) else 0
                # clean-run count: held at 0 outside a fault-free stretch in S_RUN
                cond = ra == 1 and wt == 0
                fall = pd0 == 1 and pwm == 0
                ncnt = cnt + (1 if fall else 0) if cond else 0
                if clear == "new":
                    clr = cond and ncnt == tgt
                elif clear == "old_g":
                    clr = cond and cnt == tgt
                else:
                    clr = cnt == tgt
                # the strike level: both a strike and a clear try each order
                if inc and clr:
                    levels = {0, self._bump(strike, ovf), 1}
                elif inc:
                    levels = {self._bump(strike, ovf)}
                elif clr:
                    levels = {0}
                else:
                    levels = {strike}
                for ns in levels:
                    nl = latch
                    if rule.startswith("inc"):
                        if inc and ns != 0 and self._met(ns, mx, rule):
                            nl = 1
                    elif rule.startswith("reg"):
                        if self._met(strike, mx, rule):
                            nl = 1
                    else:
                        if self._met(ns, mx, rule):
                            nl = 1
                    out.append((s_lag, clear, rule, ovf, ha, pwm, npend, ncnt, ns, nl))
        return out

    def step(self, inputs):

        """
        Purpose: One rising clock edge: in reset the counts and the latch
                 clear (latch_assert 0, strike_level None); otherwise every
                 candidate steps and an output is returned where all agree.
        """
        if inputs["rst_n"] == 0:
            self.cands = set(self._after_reset(c[:4]) for c in self.cands)
            return {"strike_level": None, "latch_assert": 0}
        nxt = set()
        for c in self.cands:
            nxt.update(self._next(c, inputs))
        self.cands = nxt
        sl = set(c[8] for c in nxt)
        la = set(c[9] for c in nxt)
        return {"strike_level": sl.pop() if len(sl) == 1 else None,
                "latch_assert": la.pop() if len(la) == 1 else None}
