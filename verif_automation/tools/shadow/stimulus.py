#
# Filename:         stimulus.py
#
# File Description: The differential harness's stimulus: which port is the
#                   clock, which is the reset, and a seeded constrained-random
#                   value for every other input on every clock, derived from
#                   the unit's contract (its ports) and an optional stimulus
#                   profile, profiles/<unit>.json, that the designer writes to
#                   tune it. Standard library only, so the AI runner can read
#                   the same profile the harness uses.
#
#                   A profile is JSON; every key is optional:
#                     clock       the clock port (default: the one input
#                                 named clk, *_clk or clk_*)
#                     reset       {"port": name, "active": 0|1,
#                                  "cycles": [lo, hi]  - the reset at the start
#                                                        of every seed,
#                                  "rate": p           - chance per clock of a
#                                                        reset in mid-run,
#                                  "length": [lo, hi]  - its length in clocks}
#                     parameters  {name: value} - Verilator -G overrides, so a
#                                 qualifying count can be made short enough to
#                                 reach in a run
#                     seeds, cycles, first_seed - the run's default size
#                     inputs      {port: generator} - see GENERATORS below
#
#                   Every input without an entry gets the default generator:
#                   "hold", which keeps its value and changes it with
#                   probability DEFAULT_CHANGE per clock, the new value drawn
#                   from the corners (0, 1, max-1, max) a quarter of the time
#                   and uniformly otherwise.
#
# Global variables: CLOCK_NAME, RESET_LOW, RESET_HIGH, DEFAULT_CHANGE,
#                   DEFAULT_CORNERS, DEFAULT_SEEDS, DEFAULT_CYCLES,
#                   DEFAULT_RESET, GENERATORS - see below

import json
import pathlib
import random
import re

# CLOCK_NAME: how the clock port is recognised when the profile names none
CLOCK_NAME = re.compile(r"^(clk|\w+_clk|clk_\w+)$")
# RESET_LOW / RESET_HIGH: how an active-low / active-high reset is recognised
RESET_LOW = re.compile(r"^(rst_n|rstn|reset_n|arst_n|\w+_rst_n)$")
RESET_HIGH = re.compile(r"^(rst|reset|\w+_rst)$")
# DEFAULT_CHANGE: chance per clock that a "hold" input takes a new value
DEFAULT_CHANGE = 0.1
# DEFAULT_CORNERS: share of new values drawn from the corners
DEFAULT_CORNERS = 0.25
# DEFAULT_SEEDS / DEFAULT_CYCLES: the run's size when neither the profile nor
#                                 the command line gives one
DEFAULT_SEEDS = 4
DEFAULT_CYCLES = 2000
# DEFAULT_RESET: the reset when the profile gives none
DEFAULT_RESET = {"cycles": [2, 5], "rate": 0.001, "length": [1, 4]}
# GENERATORS: the kinds an input's entry in the profile may name
#   hold    {"change": p, "range": [lo, hi], "values": [...], "corners": q}
#           keep the value, change it with probability p per clock
#   random  {"range": [lo, hi], "values": [...]} - a new value every clock
#   const   {"value": v}
#   pwm     {"period": [lo, hi], "high": [lo, hi]} - a 1-bit square wave,
#           each period drawn from the range and its high share from "high"
GENERATORS = ("hold", "random", "const", "pwm")


def load_profile(path):

    """Purpose: The profile at path as a dict, or {} when there is none."""
    p = pathlib.Path(path) if path else None
    return json.loads(p.read_text()) if p and p.is_file() else {}


def clock_and_reset(contract, profile):

    """
    Purpose: The clock port, and the reset as {"port", "active", "cycles",
             "rate", "length"} (or None), from the profile, else by name from
             the contract's inputs. Raises ValueError when no single clock
             can be found: the harness drives exactly one.
    """
    inputs = [p["name"] for p in contract["ports"] if p["direction"] == "input"]
    clock = profile.get("clock")
    if not clock:
        found = [n for n in inputs if CLOCK_NAME.match(n)]
        if len(found) != 1:
            raise ValueError(f"{contract['unit']}: {len(found)} clock-like inputs ({', '.join(found) or 'none'}); "
                             "name the clock in the stimulus profile")
        clock = found[0]
    reset = dict(DEFAULT_RESET, **(profile.get("reset") or {}))
    if "port" not in reset:
        low = [n for n in inputs if RESET_LOW.match(n)]
        high = [n for n in inputs if RESET_HIGH.match(n)]
        if low:
            reset.update(port=low[0], active=0)
        elif high:
            reset.update(port=high[0], active=1)
        else:
            reset = None
    if reset is not None:
        reset.setdefault("active", 0)
    return clock, reset


class Stimulus():

    """
    Purpose: One seed's stimulus. widths maps each driven input (not the
             clock) to its width in bits. next() gives the values to apply
             for the next clock, reset included.
    """

    def __init__(self, seed, widths, profile, reset):

        """Purpose: The seed's random stream, every input at its first value, the reset asserted."""
        self.rng = random.Random(seed)
        self.widths = widths
        self.spec = profile.get("inputs") or {}
        self.reset = reset
        self.state = {}
        self.values = {}
        for name in widths:
            if reset and name == reset["port"]:
                continue
            self.values[name] = self._first(name)
        self.reset_left = self.rng.randint(*reset["cycles"]) if reset else 0
        self._apply_reset()

    def _gen(self, name):

        """Purpose: The input's generator entry, with its kind checked."""
        g = dict(self.spec.get(name) or {"kind": "hold"})
        g.setdefault("kind", "hold")
        if g["kind"] not in GENERATORS:
            raise ValueError(f"input {name}: unknown generator kind {g['kind']} (one of {', '.join(GENERATORS)})")
        if g["kind"] == "pwm" and self.widths[name] != 1:
            raise ValueError(f"input {name}: a pwm generator drives a 1-bit input only")
        return g

    def _draw(self, name, g):

        """Purpose: A new value for the input: from values, a range, the corners or uniform."""
        top = (1 << self.widths[name]) - 1
        if g.get("values"):
            return int(self.rng.choice(g["values"])) & top
        lo, hi = g.get("range") or (0, top)
        lo, hi = max(0, int(lo)), min(top, int(hi))
        if self.rng.random() < g.get("corners", DEFAULT_CORNERS):
            return self.rng.choice(sorted({lo, min(lo + 1, hi), max(hi - 1, lo), hi}))
        return self.rng.randint(lo, hi)

    def _first(self, name):

        """Purpose: The input's value for the first clock."""
        g = self._gen(name)
        if g["kind"] == "const":
            return int(g["value"])
        if g["kind"] == "pwm":
            self.state[name] = {"left": 0, "high": 0, "period": 0}
            return 0
        return self._draw(name, g)

    def _pwm(self, name, g):

        """Purpose: The next sample of a square wave whose period and high time are redrawn each period."""
        s = self.state[name]
        if s["left"] == 0:
            s["period"] = self.rng.randint(*g.get("period", [8, 32]))
            lo, hi = g.get("high", [0.2, 0.8])
            s["high"] = max(1, min(s["period"] - 1, round(s["period"] * self.rng.uniform(lo, hi))))
            s["left"] = s["period"]
        s["left"] -= 1
        return 1 if s["period"] - s["left"] <= s["high"] else 0

    def _apply_reset(self):

        """Purpose: The reset port's value from the reset still to run."""
        if self.reset:
            a = int(self.reset["active"])
            self.values[self.reset["port"]] = a if self.reset_left > 0 else 1 - a

    def next(self):

        """
        Purpose: Advance one clock and return every driven input's value.
                 A reset in progress counts down; a new one starts with the
                 profile's rate.
        """
        for name in self.values:
            if self.reset and name == self.reset["port"]:
                continue
            g = self._gen(name)
            if g["kind"] == "pwm":
                self.values[name] = self._pwm(name, g)
            elif g["kind"] == "random":
                self.values[name] = self._draw(name, g)
            elif g["kind"] == "hold" and self.rng.random() < g.get("change", DEFAULT_CHANGE):
                self.values[name] = self._draw(name, g)
        if self.reset:
            if self.reset_left > 0:
                self.reset_left -= 1
            elif self.rng.random() < self.reset.get("rate", 0):
                self.reset_left = self.rng.randint(*self.reset.get("length", [1, 4]))
            self._apply_reset()
        return dict(self.values)

    def in_reset(self):

        """Purpose: True while the reset is asserted."""
        return bool(self.reset) and self.reset_left > 0
