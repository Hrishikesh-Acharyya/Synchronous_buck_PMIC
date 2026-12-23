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
#                   The SPI frame core at the end of the file (crc8,
#                   spi_settings, spi_frame, spi_schedule, SpiFrames) builds
#                   whole spi_slave frames - command, data, CRC-8 or
#                   turnaround - and turns each into one (sck, cs_n, MOSI)
#                   sample per clock. python3 stimulus.py runs its self-check.
#
#                   An input entry of kind "spi_frames" is a frame GROUP: it
#                   drives the three 1-bit ports its "ports" field names
#                   (sck, cs_n, mosi) together, one whole frame after another,
#                   from its own random stream. The entry sits under one of
#                   those ports; the other two must have no entry of their own.
#
#                   An input entry of kind "states" is a STATE group: one
#                   state machine, with the supervisor's states and its legal
#                   moves written in the profile, drives the 1-bit ports its
#                   "drive" field names, each high in the states listed for
#                   it, so a module that takes two of ss_active, run_active
#                   and hiccup_active never sees two of them high together. A
#                   move may wait for an input or an output of the module,
#                   one clock late as a registered consumer would see it -
#                   the harness hands next() the outputs it read after each
#                   edge. See StateGroup and STATE_DEFAULTS. Other inputs
#                   can then follow the group: "change_in" (change only while
#                   the group stays in the states listed), "live_in" (held
#                   at "idle" outside them), "on_entry" (a step on the n-th
#                   clock of a state); and, without a group, "glitch" (a
#                   one-clock inversion of a held 1-bit level) and "sticky"
#                   (a 1-bit level that, once high, stays high until the next
#                   reset). A profile that uses none of these gets the same
#                   stimulus as before they existed.
#
# Global variables: CLOCK_NAME, RESET_LOW, RESET_HIGH, DEFAULT_CHANGE,
#                   DEFAULT_CORNERS, DEFAULT_SEEDS, DEFAULT_CYCLES,
#                   DEFAULT_RESET, GENERATORS - see below
#                   SPI_ROLES, SPI_ERRORS, SPI_DEFAULTS - the SPI frame
#                   core's, see below
#                   STATE_DEFAULTS, FOLLOW_FIELDS - the state group's and
#                   the per-input conditions', see below

import collections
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
#   spi_frames {"ports": {"sck": port, "cs_n": port, "mosi": port}, and the
#              fields of SPI_DEFAULTS} - whole SPI frames on three 1-bit
#              ports; see SpiFrames
#   states  {"drive": {port: [states it is high in]}, and the fields of
#           STATE_DEFAULTS} - 1-bit ports driven from one state machine;
#           see StateGroup
GENERATORS = ("hold", "random", "const", "pwm", "spi_frames", "states")
# STATE_DEFAULTS: a state group's fields when its profile entry leaves them out.
#   start        the state at the first clock, and after a reset when reset
#                is "start"
#   dwell        {state: [lo, hi]} - every state of the machine, and the
#                clocks it stays in before an ordinary move may be taken
#   transitions  a list of moves, each {"from": [states] or "*", "to":
#                state, "weight": w (default 1), "when": {"inputs": {port:
#                value}, "outputs": {port: value}} (default: always),
#                "urgent": bool (default false)}. An urgent move is taken
#                on the first clock its "when" holds, whatever the dwell; an
#                ordinary one only once the dwell is over, drawn by weight
#                from those whose "when" holds (none: stay, look again next
#                clock). "when" reads an input as it was on the clock
#                before, and an output as read after the edge before that,
#                which is what a registered consumer of either acts on.
#   reset        "start" - the group is back in start from the clock after
#                a reset is seen, as the supervisor is held in S_OFF by the
#                same reset; "keep" - it runs on through resets
STATE_DEFAULTS = {"start": "OFF", "dwell": {"OFF": [1, 1]}, "transitions": [], "reset": "start"}
# FOLLOW_FIELDS: the per-input conditions a "hold" or "random" entry may add
#   change_in   [states] - a new value only on a clock where the state group
#               is in one of these states and was on the clock before
#   live_in     [states] - outside these states (this clock) the input is
#               "idle" (default 0), and its held value is put back to idle
#   on_entry    {"state": s, "clock": n (default 1), "add": a (default 1),
#               "max": m (default all ones)} - on the n-th clock after the
#               group enters s (the entry clock is 0) the value steps by a,
#               saturating at m
#   glitch      p - a 1-bit input is driven inverted for one clock with
#               chance p per clock, its held level unchanged
#   sticky      true - a 1-bit input, once high, stays high until a reset;
#               it is low from the clock after a reset is seen until the
#               generator raises it again
FOLLOW_FIELDS = ("change_in", "live_in", "idle", "on_entry", "glitch", "sticky")
# SPI_ROLES: the three 1-bit lines an SPI frame group drives together, in
#            the order of a SpiFrames sample
SPI_ROLES = ("sck", "cs_n", "mosi")
# SPI_ERRORS: the deliberate protocol errors a frame may carry
#   cs_mid_byte  CS rises 1 to 7 bits into a byte; the rest of the frame is dropped
#   stall        one SCK phase is held for "stall" clocks instead of a half period
#   extra_bit    one extra random bit inserted at a random place
#   missing_bit  one bit removed from a random place
SPI_ERRORS = ("cs_mid_byte", "stall", "extra_bit", "missing_bit")
# SPI_DEFAULTS: a frame group's fields when its profile entry leaves them out.
#   read         chance a frame is a read
#   length       data bytes per frame, [lo, hi]: written before the CRC, or
#                clocked out after the turnaround
#   bad_crc      chance a write's CRC byte is corrupted (a nonzero XOR mask)
#   address      start address range, [lo, hi], 0..127
#   data         write data byte range, [lo, hi]
#   half_period  SCK low and high time in clocks, [lo, hi], drawn per frame
#   gap          clocks with CS high before each frame, [lo, hi]
#   lead         clocks with CS low and SCK low before the first bit's own
#                low half period, [lo, hi]
#   errors       {"rate": chance a frame carries one error,
#                 "weights": {error: relative weight} - SPI_ERRORS,
#                 "stall": [lo, hi] clocks of a stalled SCK phase}
SPI_DEFAULTS = {"read": 0.5, "length": [1, 4], "bad_crc": 0.1, "address": [0, 127], "data": [0, 255],
                "half_period": [2, 6], "gap": [4, 40], "lead": [1, 4],
                "errors": {"rate": 0.05, "weights": {k: 1 for k in SPI_ERRORS}, "stall": [64, 128]}}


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
        self.seed = seed
        self.widths = widths
        self.spec = profile.get("inputs") or {}
        self.reset = reset
        self.state = {}
        self.values = {}
        # held: the generator's own level of each input with a glitch, the
        #       driven value being that level or, for one clock, its inverse
        self.held = {}
        # outputs_prev: the module's outputs handed to the previous next(),
        #               which a state group's "when" reads
        self.outputs_prev = None
        self.groups, self.members = self._groups()
        states = [grp for grp in self.groups.values() if isinstance(grp, StateGroup)]
        if len(states) > 1:
            raise ValueError("a profile may hold one states group only")
        # sgroup: the profile's state group, or None
        self.sgroup = states[0] if states else None
        for name in widths:
            if reset and name == reset["port"]:
                continue
            self.values[name] = self._first(name)
        self.reset_left = self.rng.randint(*reset["cycles"]) if reset else 0
        self._apply_reset()

    def _groups(self):

        """
        Purpose: The spi_frames groups: ({entry's port: SpiFrames},
                 {driven port: (entry's port, role index)}). Raises
                 ValueError on a port that is not a 1-bit input here, the
                 reset, a port in two groups or one with its own entry.
                 Uses no draw from the seed's main stream, so every other
                 input's values are the same with or without a group.
        """
        # Also the states groups: {entry's port: StateGroup} in the first
        # dict, {driven port: (entry's port, index in its drive)} in the
        # second; they too draw nothing from the main stream.
        groups, members = {}, {}
        for name, g in self.spec.items():
            if (g or {}).get("kind") == "states":
                drive = list((g.get("drive") or {}))
                if name not in drive:
                    raise ValueError(f"input {name}: a states entry must sit under one of the ports it drives")
                for i, port in enumerate(drive):
                    if port not in self.widths or (self.reset and port == self.reset["port"]):
                        raise ValueError(f"input {name}: states drives {port}, which is not a driven input")
                    if self.widths[port] != 1:
                        raise ValueError(f"input {name}: states drives {port}, which is not 1 bit wide")
                    if port in members or (port != name and port in self.spec):
                        raise ValueError(f"input {port}: driven by the states group under {name}; "
                                         "it can have no other entry")
                    members[port] = (name, i)
                groups[name] = StateGroup(self.seed, name, g, self.widths)
                continue
            if (g or {}).get("kind") != "spi_frames":
                continue
            s = spi_settings(g)
            if name not in s["ports"].values():
                raise ValueError(f"input {name}: an spi_frames entry must sit under one of the ports it drives")
            for i, role in enumerate(SPI_ROLES):
                port = s["ports"][role]
                if port not in self.widths or (self.reset and port == self.reset["port"]):
                    raise ValueError(f"input {name}: spi_frames {role} = {port} is not a driven input")
                if self.widths[port] != 1:
                    raise ValueError(f"input {name}: spi_frames {role} = {port} is not 1 bit wide")
                if port in members or (port != name and port in self.spec):
                    raise ValueError(f"input {port}: driven by the spi_frames group under {name}; "
                                     "it can have no other entry")
                members[port] = (name, i)
            groups[name] = SpiFrames(self.seed, name, g)
        return groups, members

    def _gen(self, name):

        """Purpose: The input's generator entry, with its kind checked."""
        g = dict(self.spec.get(name) or {"kind": "hold"})
        g.setdefault("kind", "hold")
        if g["kind"] not in GENERATORS:
            raise ValueError(f"input {name}: unknown generator kind {g['kind']} (one of {', '.join(GENERATORS)})")
        if g["kind"] == "pwm" and self.widths[name] != 1:
            raise ValueError(f"input {name}: a pwm generator drives a 1-bit input only")
        if any(k in g for k in ("change_in", "live_in", "on_entry")) and self.sgroup is None:
            raise ValueError(f"input {name}: change_in, live_in and on_entry need a states group in the profile")
        if any(k in g for k in ("glitch", "sticky")) and self.widths[name] != 1:
            raise ValueError(f"input {name}: glitch and sticky are for a 1-bit input only")
        for k in ("change_in", "live_in"):
            bad = [x for x in g.get(k) or [] if x not in self.sgroup.dwell_of]
            if bad:
                raise ValueError(f"input {name}: {k} names an unknown state {', '.join(bad)}")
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
        if name in self.members:
            leader, i = self.members[name]
            return self.groups[leader].sample[i]
        g = self._gen(name)
        if g["kind"] == "const":
            return int(g["value"])
        if g["kind"] == "pwm":
            self.state[name] = {"left": 0, "high": 0, "period": 0}
            return 0
        v = self._draw(name, g)
        if any(k in g for k in FOLLOW_FIELDS):
            # the first clock: the group is in its start state, no reset seen yet
            v = self._follow(name, g, v, v, False)
            self.held[name] = v
        return v

    def _may_change(self, g):

        """Purpose: False when the entry's change_in holds its value on this clock."""
        states = g.get("change_in")
        return not states or (self.sgroup.state in states and self.sgroup.prev_state in states)

    def _follow(self, name, g, old, v, prev_reset):

        """
        Purpose: The value after the entry's sticky, live_in and on_entry
                 (FOLLOW_FIELDS), from the generator's new value v and the
                 held value of the clock before, old. The glitch is applied
                 by the caller, to the driven value only.
        """
        if g.get("sticky"):
            v = 0 if prev_reset else (1 if old == 1 else v)
        if g.get("live_in") is not None and self.sgroup.state not in g["live_in"]:
            v = int(g.get("idle", 0))
        e = g.get("on_entry")
        if e and self.sgroup.state == e["state"] and self.sgroup.age == int(e.get("clock", 1)):
            top = (1 << self.widths[name]) - 1
            v = min(v + int(e.get("add", 1)), int(e.get("max", top)), top)
        return v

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

    def next(self, outputs=None):

        """
        Purpose: Advance one clock and return every driven input's value.
                 A reset in progress counts down; a new one starts with the
                 profile's rate.
                 outputs: the module's outputs read just after the last
                 rising edge ({port: value}), for a state group's "when";
                 None when the caller has none.
        """
        # prev_reset: the values last returned held the reset asserted
        prev_reset = bool(self.reset) and self.reset_left > 0
        for group in self.groups.values():
            if isinstance(group, StateGroup):
                group.next(self.values, self.outputs_prev, prev_reset)
            else:
                group.next()
        self.outputs_prev = outputs
        for name in self.values:
            if self.reset and name == self.reset["port"]:
                continue
            if name in self.members:
                leader, i = self.members[name]
                self.values[name] = self.groups[leader].sample[i]
                continue
            g = self._gen(name)
            follow = name in self.held
            if follow:
                self.values[name] = self.held[name]
            old = self.values[name]
            if g["kind"] == "pwm":
                self.values[name] = self._pwm(name, g)
            elif g["kind"] == "random" and (not follow or self._may_change(g)):
                self.values[name] = self._draw(name, g)
            elif g["kind"] == "random":
                self._draw(name, g)
            elif g["kind"] == "hold" and self.rng.random() < g.get("change", DEFAULT_CHANGE) \
                    and (not follow or self._may_change(g)):
                self.values[name] = self._draw(name, g)
            if follow:
                v = self._follow(name, g, old, self.values[name], prev_reset)
                self.held[name] = v
                if g.get("glitch") and self.rng.random() < g["glitch"]:
                    v ^= 1
                self.values[name] = v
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


# ==================================================================
# States - the state machine of the states generator
# ==================================================================

class StateGroup():

    """
    Purpose: A states group's machine: the state on every clock, from its
             own random stream, seeded from the seed and the group's name,
             so every other input's values are the same with or without it.
             next() moves it one clock; sample is the value of each port it
             drives, in the order of its "drive" field; state, prev_state
             and age (clocks already spent in the state, 0 on the entry
             clock) are what the per-input conditions read.
    """

    def __init__(self, seed, name, g, widths):

        """Purpose: The machine in its start state, its fields checked. Raises ValueError on a bad field."""
        self.rng = random.Random(f"states/{seed}/{name}")
        s = dict(STATE_DEFAULTS, **{k: v for k, v in g.items() if k != "kind"})
        self.name = name
        self.drive = [(port, set(states)) for port, states in (s.get("drive") or {}).items()]
        self.dwell_of = {st: [int(r[0]), int(r[1])] for st, r in s["dwell"].items()}
        self.start = s["start"]
        self.on_reset = s["reset"]
        if self.on_reset not in ("start", "keep"):
            raise ValueError(f"states {name}: reset must be start or keep, not {self.on_reset}")
        known = set(self.dwell_of)
        if self.start not in known:
            raise ValueError(f"states {name}: start {self.start} has no dwell")
        for port, states in self.drive:
            if states - known:
                raise ValueError(f"states {name}: {port} is high in unknown state(s) {', '.join(sorted(states - known))}")
        self.moves = []
        for t in s["transitions"]:
            frm = known if t.get("from", "*") == "*" else set(t["from"])
            if (frm | {t.get("to")}) - known:
                raise ValueError(f"states {name}: a move names an unknown state: {t}")
            when = t.get("when") or {}
            for port in when.get("inputs") or {}:
                if port not in widths:
                    raise ValueError(f"states {name}: a move waits on {port}, which is not an input")
            self.moves.append({"from": frm, "to": t["to"], "weight": float(t.get("weight", 1)),
                               "when": when, "urgent": bool(t.get("urgent", False))})
        self.prev_state = self.start
        self._enter(self.start)

    def _enter(self, state):

        """Purpose: Take the state, with its entry clock and a new dwell."""
        self.state = state
        self.age = 0
        self.dwell = self.rng.randint(*self.dwell_of[state])
        self.sample = tuple(int(state in states) for _, states in self.drive)

    def _holds(self, when, values, outputs):

        """
        Purpose: True when every input and output the move waits on has its
                 value: values are the inputs of the clock before, outputs
                 those read after the edge before that (None: no output
                 seen yet, so a move that waits on one cannot be taken).
        """
        for port, v in (when.get("inputs") or {}).items():
            if values.get(port) != v:
                return False
        outs = when.get("outputs") or {}
        if outs and outputs is None:
            return False
        for port, v in outs.items():
            if port not in outputs:
                raise ValueError(f"states {self.name}: a move waits on output {port}, which the module does not have")
            if outputs[port] != v:
                return False
        return True

    def next(self, values, outputs, prev_reset):

        """
        Purpose: Move one clock: back to start after a reset (reset
                 "start"), else the first urgent move whose "when" holds,
                 else - once the dwell is over - an ordinary move drawn by
                 weight from those whose "when" holds, else stay.
        """
        self.prev_state = self.state
        if prev_reset and self.on_reset == "start":
            self._enter(self.start)
            return self.sample
        here = [t for t in self.moves if self.state in t["from"] and t["to"] != self.state]
        for t in here:
            if t["urgent"] and self._holds(t["when"], values, outputs):
                self._enter(t["to"])
                return self.sample
        if self.age + 1 >= self.dwell:
            ok = [t for t in here if not t["urgent"] and self._holds(t["when"], values, outputs)]
            if ok:
                self._enter(self.rng.choices(ok, weights=[t["weight"] for t in ok])[0]["to"])
                return self.sample
        self.age += 1
        return self.sample


# ==================================================================
# SPI frames - the frame core of the spi_frames generator
# ==================================================================

def crc8(data, crc=0):

    """
    Purpose: CRC-8 of a byte sequence as spi_slave checks it: polynomial
             0x07, init 0x00, MSB first, no reflection, no final XOR (the
             parameters known as CRC-8/SMBUS). crc continues an earlier run.

    >>> hex(crc8(b"123456789"))
    '0xf4'
    >>> crc8([0x05, 0xA5, crc8([0x05, 0xA5])])
    0
    """
    for byte in data:
        for i in range(7, -1, -1):
            if (crc >> 7) ^ ((byte >> i) & 1):
                crc = ((crc << 1) ^ 0x07) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc


def spi_settings(g):

    """
    Purpose: A frame group's profile entry merged over SPI_DEFAULTS, errors
             merged field by field, with its ports and error names checked.
             Raises ValueError on a missing role or an unknown error.
    """
    s = dict(SPI_DEFAULTS, **{k: v for k, v in g.items() if k != "errors"})
    s["errors"] = dict(SPI_DEFAULTS["errors"], **(g.get("errors") or {}))
    ports = s.get("ports") or {}
    missing = [r for r in SPI_ROLES if r not in ports]
    if missing:
        raise ValueError(f"spi_frames: ports names no port for {', '.join(missing)} (needs {', '.join(SPI_ROLES)})")
    unknown = [k for k in s["errors"]["weights"] if k not in SPI_ERRORS]
    if unknown:
        raise ValueError(f"spi_frames: unknown error {', '.join(unknown)} (one of {', '.join(SPI_ERRORS)})")
    return s


def spi_frame(rng, s):

    """
    Purpose: One frame, drawn from rng with the settings s, as a dict:
             read (bool), bytes (the bytes on MOSI, MSB first: command, then
             data and CRC for a write, or the turnaround and read-time bytes
             for a read), crc_ok (a write's CRC is right; None for a read),
             error (one of SPI_ERRORS or None), bits (the bits clocked, after
             the error), and stall (bit index, phase 0 low / 1 high, clocks)
             or None.
    """
    read = rng.random() < s["read"]
    cmd = (0x80 if read else 0x00) | (rng.randint(*s["address"]) & 0x7F)
    n = rng.randint(*s["length"])
    if read:
        # turnaround and read-time MOSI: ignored by the slave, still clocked
        body, crc_ok = [cmd] + [rng.randint(0, 255) for _ in range(n + 1)], None
    else:
        data = [rng.randint(*s["data"]) & 0xFF for _ in range(n)]
        crc = crc8([cmd] + data)
        crc_ok = rng.random() >= s["bad_crc"]
        if not crc_ok:
            crc ^= rng.randint(1, 255)
        body = [cmd] + data + [crc]
    bits = [(b >> i) & 1 for b in body for i in range(7, -1, -1)]
    e, error, stall = s["errors"], None, None
    kinds = [k for k in SPI_ERRORS if e["weights"].get(k, 0) > 0]
    if kinds and rng.random() < e["rate"]:
        error = rng.choices(kinds, weights=[e["weights"][k] for k in kinds])[0]
    if error == "cs_mid_byte":
        del bits[8 * rng.randrange(len(body)) + rng.randint(1, 7):]
    elif error == "extra_bit":
        bits.insert(rng.randint(0, len(bits)), rng.randint(0, 1))
    elif error == "missing_bit":
        del bits[rng.randrange(len(bits))]
    elif error == "stall":
        stall = (rng.randrange(len(bits)), rng.randint(0, 1), rng.randint(*e["stall"]))
    return {"read": read, "bytes": body, "crc_ok": crc_ok, "error": error, "bits": bits, "stall": stall}


def spi_schedule(rng, s, frame):

    """
    Purpose: The frame as (sck, cs_n, mosi) samples, one per clock, Mode 0:
             a gap with CS high and SCK low, CS falling, a lead with SCK
             low, then per bit a low half period (MOSI takes the bit as SCK
             falls) and a high half period (SCK rises with MOSI stable),
             and one more low half period before CS rises. The half period
             is drawn once per frame; a stall stretches one phase.
    """
    h = rng.randint(*s["half_period"])
    idle = rng.randint(0, 1)
    bits = frame["bits"]
    out = [(0, 1, idle)] * rng.randint(*s["gap"])
    out += [(0, 0, bits[0] if bits else idle)] * rng.randint(*s["lead"])
    for i, b in enumerate(bits):
        lo = hi = h
        if frame["stall"] and frame["stall"][0] == i:
            if frame["stall"][1]:
                hi = frame["stall"][2]
            else:
                lo = frame["stall"][2]
        out += [(0, 0, b)] * lo + [(1, 0, b)] * hi
    out += [(0, 0, bits[-1] if bits else idle)] * h
    return out


class SpiFrames():

    """
    Purpose: An spi_frames group's stream: frame after frame from its own
             random stream, seeded from the seed and the group's name, so it
             is the same for a seed whatever else the profile drives. next()
             gives the next (sck, cs_n, mosi) sample; frames lists the frames
             begun so far.
    """

    def __init__(self, seed, name, g):

        """Purpose: The group's stream at its first clock: CS high, SCK and MOSI low."""
        self.rng = random.Random(f"spi_frames/{seed}/{name}")
        self.s = spi_settings(g)
        self.queue = collections.deque()
        self.sample = (0, 1, 0)
        self.frames = []

    def next(self):

        """Purpose: Advance one clock; the sample to drive, a new frame scheduled when the last one is used up."""
        if not self.queue:
            frame = spi_frame(self.rng, self.s)
            self.frames.append(frame)
            self.queue.extend(spi_schedule(self.rng, self.s, frame))
        self.sample = self.queue.popleft()
        return self.sample


def spi_decode(samples):

    """
    Purpose: The bits a Mode 0 slave would take from samples: MOSI at each
             SCK rise while CS is low, one list per CS-low stretch.
    """
    frames, cur, prev = [], None, (0, 1, 0)
    for sck, cs_n, mosi in samples:
        if cs_n == 0 and prev[1] == 1:
            cur = []
        if cs_n == 0 and cur is not None and sck == 1 and prev[0] == 0:
            cur.append(mosi)
        if cs_n == 1 and prev[1] == 0 and cur is not None:
            frames.append(cur)
            cur = None
        prev = (sck, cs_n, mosi)
    return frames


def spi_self_check():

    """
    Purpose: Check the frame core: the CRC's published check value and its
             zero remainder over a message and its CRC, and frames decoded
             back from their schedule bit for bit, a good write's bytes
             leaving remainder 0. Raises AssertionError on a fault.
    """
    assert crc8(b"123456789") == 0xF4, "CRC-8/SMBUS check value"
    for msg in ([0x00], [0x05, 0xA5], list(range(16)), [0xFF] * 9):
        assert crc8(msg + [crc8(msg)]) == 0, f"remainder of {msg}"
    for rate in (0.0, 1.0):
        s = spi_settings({"ports": {r: r for r in SPI_ROLES}, "errors": {"rate": rate, "stall": [3, 5]}})
        rng = random.Random(7)
        for _ in range(200):
            f = spi_frame(rng, s)
            got = spi_decode(spi_schedule(rng, s, f) + [(0, 1, 0)])     # CS rises in the next gap
            assert got == [f["bits"]], f"schedule of {f}"
            if f["crc_ok"] and not f["error"]:
                assert crc8(f["bytes"]) == 0, f"CRC of {f['bytes']}"
            if f["crc_ok"] is False:
                assert crc8(f["bytes"]) != 0, f"bad CRC of {f['bytes']}"


def states_self_check():

    """
    Purpose: Check the states group and the per-input conditions on a made-up
             unit: the driven ports one-hot, the urgent move one clock after
             its input, the ordinary move only after its output, change_in,
             live_in, on_entry, sticky and the glitch. Raises AssertionError
             on a fault.
    """
    widths = {"rst_n": 1, "a": 1, "b": 1, "trip": 1, "cfg": 4, "lvl": 2, "lat": 1, "gl": 1}
    prof = {"inputs": {
        "a": {"kind": "states", "drive": {"a": ["A"], "b": ["B"]}, "start": "OFF",
              "dwell": {"OFF": [2, 9], "A": [3, 30], "B": [5, 60]},
              "transitions": [{"from": ["OFF"], "to": "A"},
                              {"from": ["A"], "to": "B", "when": {"outputs": {"done": 1}}},
                              {"from": ["B"], "to": "OFF", "urgent": True, "when": {"inputs": {"trip": 1}}},
                              {"from": "*", "to": "OFF", "weight": 0.2}]},
        "trip": {"kind": "hold", "change": 0.05, "values": [0, 1], "live_in": ["B"]},
        "cfg": {"kind": "hold", "change": 0.3, "change_in": ["OFF"]},
        "lvl": {"kind": "hold", "change": 0.02, "values": [0, 1], "change_in": ["OFF"],
                "on_entry": {"state": "A", "clock": 1, "add": 1, "max": 3}},
        "lat": {"kind": "hold", "change": 0.02, "values": [0, 1], "sticky": True},
        "gl": {"kind": "hold", "change": 0.01, "values": [1], "glitch": 0.05}}}
    reset = {"port": "rst_n", "active": 0, "cycles": [2, 3], "rate": 0.002, "length": [1, 3]}
    st = Stimulus(3, widths, prof, reset)
    hist, outs = [dict(st.values)], {"done": 0}
    for k in range(20000):
        outs = {"done": int(k % 7 == 0)}
        hist.append(st.next(outs))
    seen = collections.Counter()
    for k in range(2, len(hist)):
        v, p, pp = hist[k], hist[k - 1], hist[k - 2]
        assert not (v["a"] and v["b"]), f"clock {k}: a and b together"
        assert not v["trip"] or v["b"], f"clock {k}: trip outside B"
        if p["rst_n"] and v["rst_n"]:
            if p["b"] and p["trip"]:
                assert not v["b"], f"clock {k}: B held after trip"
                seen["urgent"] += 1
            if v["b"] and not p["b"]:
                assert p["a"] and (k - 2) % 7 == 0, f"clock {k}: B entered without done two clocks back"
                seen["gated"] += 1
            if v["cfg"] != p["cfg"]:
                assert not (v["a"] or v["b"] or p["a"] or p["b"]), f"clock {k}: cfg changed outside OFF"
                seen["cfg"] += 1
            if v["lvl"] != p["lvl"] and (v["a"] or v["b"]):
                assert p["a"] and not pp["a"] and v["lvl"] == min(p["lvl"] + 1, 3), f"clock {k}: lvl step"
                seen["step"] += 1
            if p["lat"] and pp["rst_n"]:
                assert v["lat"], f"clock {k}: sticky fell"
        if not p["rst_n"] and v["rst_n"]:
            assert not v["a"] and not v["b"], f"clock {k}: not back in OFF after reset"
        if v["gl"] == 0:
            seen["glitch"] += 1
    # the glitch: its held level is always 1, so every 0 is an independent one-clock inversion
    runs = "".join(str(h["gl"]) for h in hist).split("1")
    assert max(len(r) for r in runs) <= 3 and 0.03 < seen["glitch"] / len(hist) < 0.07, "glitch share or run"
    assert all(seen[x] for x in ("urgent", "gated", "cfg", "step", "glitch")), f"not reached: {seen}"


if __name__ == "__main__":
    import doctest
    spi_self_check()
    states_self_check()
    fails = doctest.testmod().failed
    print("stimulus.py self-check:", "FAILED" if fails else "ok")
    raise SystemExit(1 if fails else 0)
