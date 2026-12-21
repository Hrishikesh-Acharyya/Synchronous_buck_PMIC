#
# Filename:         pgood_gen_model.py
#
# File Description: Shadow model of pgood_gen, written from the module's
#                   contract alone (its header, parameter and port
#                   descriptions), the harness API and the stimulus profile -
#                   without the RTL, its checker or its testbench.
#
#                   PGOOD is 0 on every clock where pgood_comp or run_active
#                   is low, and rises on the PGOOD_DELAY_CYCLES-th pwm_sync
#                   falling edge of an unbroken run with both high, the
#                   partial cycle in which the run began counting as the
#                   first. A falling edge is seen at the clock edge that
#                   first samples pwm_sync low after a high sample. Where
#                   the contract leaves a reading open the model keeps every
#                   reading as a candidate and returns PGOOD only where all
#                   candidates agree, None elsewhere:
#                     - the previous pwm_sync sample after a reset (0 or 1),
#                       so a low first sample may or may not be a fall;
#                     - whether PGOOD rises at the clock edge that sees the
#                       qualifying fall, or one clock later;
#                     - whether a fall seen on the same clock as the run
#                       begins belongs to the run.
#                   PGOOD's value in reset is not stated (None in reset).
#
# Global variables: none
#


class ShadowModel():

    """
    Purpose: Predict PGOOD clock by clock from the contract, keeping the
             readings it leaves open as separate candidate states.
    """

    def __init__(self, params):

        """
        Purpose: Keep the qualifying count (PGOOD_DELAY_CYCLES) the unit was
                 built with.
        """
        n = params.get("PGOOD_DELAY_CYCLES")
        self.n = n if n else 1
        # cands: set of (lat, coin, prev, good_d, count, pg) - lat and coin
        # name the reading (C6), prev is the last pwm_sync sample for
        # the falling-edge test (C6), good_d the run condition on the clock
        # before (run start, C6), count the falls counted in this run (C2,
        # C6), pg the PGOOD just shown (C2, C3)
        self.cands = set()
        self.reset()

    def reset(self):

        """
        Purpose: The state at power-up: no run, no falls counted, the
                 previous pwm_sync sample either value.
        """
        self.cands = set()
        for lat in (0, 1):
            for coin in (0, 1):
                for prev in (0, 1):
                    self.cands.add((lat, coin, prev, 0, 0, 0))

    def step(self, inputs):

        """
        Purpose: Advance every candidate one clock edge and return PGOOD
                 where they agree.
        """
        if inputs.get("rst_n", 1) == 0:
            self.reset()
            return {"PGOOD": None}
        cur = inputs["pwm_sync"] & 1
        good = (inputs["pgood_comp"] & 1) & (inputs["run_active"] & 1)
        new = set()
        outs = set()
        for (lat, coin, prev, good_d, count, pg) in self.cands:
            fall = prev == 1 and cur == 0
            if not good:
                # C2, C3: dropped immediately when either condition fails;
                # the qualifying run is broken and starts over
                ncount, npg = 0, 0
            else:
                starting = good_d == 0
                ncount = count
                if fall and (coin or not starting):
                    ncount = min(count + 1, self.n)
                if lat == 0:
                    npg = 1 if ncount >= self.n else 0
                else:
                    npg = 1 if count >= self.n else 0
            new.add((lat, coin, cur, good, ncount, npg))
            outs.add(npg)
        self.cands = new
        return {"PGOOD": outs.pop() if len(outs) == 1 else None}
