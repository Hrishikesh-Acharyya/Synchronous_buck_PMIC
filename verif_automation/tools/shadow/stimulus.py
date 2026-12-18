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
# Global variables: CLOCK_NAME, RESET_LOW, RESET_HIGH, DEFAULT_CHANGE,
#                   DEFAULT_CORNERS, DEFAULT_SEEDS, DEFAULT_CYCLES,
#                   DEFAULT_RESET, GENERATORS - see below
#                   SPI_ROLES, SPI_ERRORS, SPI_DEFAULTS - the SPI frame
#                   core's, see below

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
GENERATORS = ("hold", "random", "const", "pwm", "spi_frames")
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
        self.groups, self.members = self._groups()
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
        groups, members = {}, {}
        for name, g in self.spec.items():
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
        for group in self.groups.values():
            group.next()
        for name in self.values:
            if self.reset and name == self.reset["port"]:
                continue
            if name in self.members:
                leader, i = self.members[name]
                self.values[name] = self.groups[leader].sample[i]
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


if __name__ == "__main__":
    import doctest
    spi_self_check()
    fails = doctest.testmod().failed
    print("stimulus.py self-check:", "FAILED" if fails else "ok")
    raise SystemExit(1 if fails else 0)
