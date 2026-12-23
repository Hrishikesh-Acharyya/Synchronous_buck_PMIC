#!/usr/bin/env python3
#
# Filename:         mine.py
#
# File Description: The trace miner. Reads the traces capture.py kept for a
#                   module (build/trace_mining/<module>/traces.json and the
#                   VCDs it names), samples the module's own signals at every
#                   rising edge of its clock, and tests a fixed set of
#                   templates against every sample of every trace. It lists
#                   two kinds of result:
#
#                     candidates  rules no sample of any trace broke, with
#                                 enough support - their antecedent fired
#                                 often enough, their signal took enough
#                                 distinct values or changed often enough
#                     anomalies   near-rules: rules that held with strong
#                                 support but were broken a few times (at
#                                 most near_max_breaks episodes, at a rate
#                                 below near_max_rate, with at least
#                                 near_min_support). Every break is kept -
#                                 the trace, the clock, the VCD time, how
#                                 long after a reset release - and the
#                                 breaks are grouped into events, each with
#                                 a window of every signal involved and the
#                                 module's state registers, window clocks
#                                 before and after. A break is the thing to
#                                 look at: a legal corner case the rule is
#                                 too strong for, a property nothing checks,
#                                 or a fault. A rule broken only within
#                                 reset_window clocks of a reset release is
#                                 marked so.
#
#                   What it lists are candidates, not facts: a rule no trace
#                   broke can still be a coincidence of weak stimulus, and a
#                   near-rule's breaks can be perfectly legal; judging that is
#                   a person's (or the mine_traces task's) job, never this
#                   script's. Nothing here is random: the same traces and
#                   thresholds give the same lists.
#
#                   Clocks where the reset is asserted are left out, and so
#                   is every clock where a signal of the module reads x or z;
#                   a next-clock template looks only at pairs of clocks that
#                   are both out of reset, as an assertion with
#                   `disable iff` on the reset does. A same-clock rule is
#                   also tested on the clocks in reset where no signal reads
#                   x, and a rule that only those clocks break is listed
#                   with the count, as broken inside reset only.
#
#                   The templates (TEMPLATES lists them in order):
#                     constant          x == K (as a near-rule: a signal that
#                                       is quiet but for a few pulses)
#                     range             x <= K, x >= K
#                     onehot, onehot0   $onehot(x), $onehot0(x) for a vector
#                     eq, neq, le       x == y, x != y; x <= y for two vectors
#                     implies           a |-> b on the same clock; a and b are
#                                       literals: a 1-bit signal or its
#                                       negation, or (v == S) for a vector v
#                                       with few values (a state)
#                     mutex             !(a && b) for two 1-bit signals
#                     next              a |=> b
#                     bounded_response  a |-> ##[1:N] b, N the longest wait seen
#                     sticky            a |=> a: once true, true until reset
#                     changes_only_when !y |=> $stable(x): x changes only on the
#                                       clock after y
#                     changes_with      $changed(x) |-> y: x changes only on a
#                                       clock where y holds
#                     changes_need_input x changes only within D clocks of a
#                                       change of an input (as a near-rule: a
#                                       value change with no input change)
#                     counter_step      x' in {x, x+1, 0} (as a near-rule: a
#                                       step other than the counter's usual set)
#                     transitions       a state register moves only along the
#                                       steps seen (as a near-rule: a step
#                                       seen only once or twice)
#                     encoding          a state register takes only the values
#                                       seen: v inside {...}
#                     onehot_group      $onehot0 / $onehot over three or more
#                                       1-bit signals never high together
#                     past              x == $past(y), $rose(y), $fell(y) or
#                                       $changed(y): a registered copy or an
#                                       edge detect. A copy the checker has no
#                                       port for is restated as $past(y) in
#                                       every other rule over it
#                     not_before        b never within N-1 clocks of a, beside
#                                       a bounded_response (the window's
#                                       tightest end)
#                     eventually        a is followed by b within its run,
#                                       some waits past max_delay
#                     holds_until       a 1-bit signal, once at a value, keeps
#                                       it until the clock after b
#                     pulse_width       a pulse is at most N clocks, or at
#                                       least M (as a near-rule: a few longer
#                                       pulses)
#                     min_gap           at least M clocks low between pulses
#                                       (as a near-rule: a few shorter gaps)
#                     counter_bound     a count that saturates at its bound
#                                       - since told apart from one that
#                                       wraps there: from its bound it only
#                                       holds, clears or returns to its least
#                                       value; saturating when it holds there
#                                       on a clock it would have counted,
#                                       wrapping when it leaves on every such
#                                       clock
#
#                   Since, also (each listed in TEMPLATES after the above):
#                     recurs            b holds at least once in every N clocks
#                                       (a response whose consequent recurs
#                                       on its own is dropped for it)
#                     implies_and       a && b -> c, neither alone giving c
#                     next_and          a && b |=> c
#                     offset, sum       x == y +/- K, x == y +/- z
#                     cond_const        L |-> x == K for a wide vector
#                     cond_eq           L |-> x == y
#                     cond_load         L |=> x == $past(y)
#                     change_follows    x changes only k clocks after y does
#                     after_reset       L on the first N clocks after reset
#                     past              also x == $past(y, k), k 2 to 4
#                   and beside the candidates: definitions of signals the
#                   checker cannot see over its ports (rules over them
#                   restated with them, or one clock later through a port
#                   that copies them), the candidates likely already checked
#                   by an assertion (listed apart, ids L1...), a port
#                   wishlist, rare and unreached behaviour, and the
#                   differential between testbench and shadow traces.
#                   Since also: the likely already checked are decided by
#                   logic first (implied.py: the checker's assertions and
#                   helper models imply the candidate in every build), the
#                   candidates that most likely say only how the stimulus
#                   is paced are listed apart (ids P1...), the arithmetic
#                   and conditional relations have near-rules, every
#                   differential rule is tested directly on the other
#                   kind's traces, and the proofs and the differential are
#                   cached beside the traces (mine_cache.json).
#
#                   A threshold literal (v < P - d), (v >= P - d) is mined for
#                   a vector whose largest value is a parameter P in every
#                   trace, so a rule that holds below a count's bound comes out
#                   in the parameter's terms; the same rule on the count's fixed
#                   values is pruned as implied through it. A rule over an input
#                   and its copies and edge detects alone is pruned: it follows
#                   from the past relation and the stimulus.
#
#                   Every drafted property is in what the checkers' simulator
#                   (Verilator 5) accepts: no ## delay, no [*N] repetition, no
#                   until, no s_eventually; a wait over several clocks is a
#                   $past chain, guarded by $past(rst_n, k) for each clock it
#                   reaches back.
#
#                   A constant K is written as a parameter or localparam
#                   when it is one: when the traces were built with different
#                   parameter values and K follows that name in each, or
#                   when K is the bound of a range in every trace. Otherwise
#                   it stays a number, with any name of the same value noted.
#
#                   Dropped before listing, and counted in the output:
#                   a rule over inputs alone (it describes the stimulus, not
#                   the design); a next or bounded rule whose consequent is
#                   inputs alone (the design cannot cause it); the second
#                   name of a net seen twice, and of two signals always
#                   equal; a contrapositive twin; an implication a -> c when
#                   a -> b and b -> c are both listed; an implication a -> b
#                   when !b -> c is listed and a and c never hold together
#                   (two values of one state); a next rule a |=> b
#                   when a -> b and b is sticky, or when it follows through a
#                   same-clock implication; a bounded rule already a same-
#                   clock or next rule; a mutex that is an implication's
#                   twin; a cause of a stability rule implied by a stronger
#                   cause; an anomaly past max_anomalies, or past
#                   near_per_event on one event.
#
#                   Each candidate and anomaly carries a property drafted
#                   mechanically in the names the module's checker uses (from
#                   sva/bind_sva.sv: `.dut_x(x)` connections, `.*` for
#                   same-named ports, and the parameter map), or a list of
#                   the names the checker cannot see - a candidate over a
#                   signal the checker has no port for cannot become a
#                   property as drafted; this flow never adds a dut_ port.
#
#                   Output, beside traces.json: candidates.json and
#                   candidates.md (the quality report, quality.md, is
#                   capture.py's).
#
#                   Usage: mine.py --module pgood_gen [--min-support N] [--min-changes N]
#                                  [--min-distinct N] [--max-state-values N] [--max-delay N]
#                                  [--max-causes N] [--max-density F] [--near-max-breaks N]
#                                  [--near-max-rate F] [--near-min-support N] [--window N]
#                                  [--reset-window N] [--max-anomalies N] [--near-per-event N]
#                                  [--max-triples N]
#
# Global variables: HERE, REPO, OUT, TEMPLATES, DEFAULTS, WIDTH_NAME,
#                   IDENT, SV_BUILTIN, PULSES_LISTED, PRIORITY, SELF_CHECK_PORTS,
#                   SELF_CHECK_NAMES - see below
#                   (since also SELF_CHECK_SAME)

import argparse
import array
import bisect
import collections
import datetime
import hashlib
import itertools
import json
import operator
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import capture  # noqa: E402
import quality as Q  # noqa: E402
import implied as IM  # noqa: E402

# REPO: the repository root
REPO = capture.REPO
# OUT: where capture.py left the traces, and where the candidates go
OUT = capture.OUT
# TEMPLATES: every template, in the order candidates are listed
TEMPLATES = ("constant", "range", "encoding", "onehot", "onehot0", "onehot_group", "eq", "neq", "le", "past",
             "implies", "mutex", "next", "bounded_response", "not_before", "eventually", "sticky", "holds_until",
             "changes_only_when", "changes_with", "changes_need_input", "pulse_width", "min_gap", "counter_step",
             "counter_bound", "transitions", "recurs", "implies_and", "next_and", "offset", "sum", "cond_const",
             "cond_eq", "cond_load", "change_follows", "after_reset", "cond_step")
# DEFAULTS: the thresholds (each a command-line option):
#   min_support       times the antecedent (or the literal, the relation's
#                     strict case, the counter's +1 step) must hold, over all
#                     traces together
#   min_changes       times a signal must change for a stability or equality
#                     rule over it
#   min_distinct      distinct values a vector must take for a range rule
#   max_state_values  a vector with at most this many values gives (v == S)
#                     literals
#   max_delay         the longest wait a bounded-response rule may have
#   max_causes        the most causes listed for one stability rule
#   max_density       a bounded-response literal true on more than this
#                     share of clocks is too common to mean anything
#   near_max_breaks   the most break episodes (runs of consecutive broken
#                     clocks) a near-rule may have; 0 turns anomalies off
#   near_max_rate     the largest share of a near-rule's support its break
#                     episodes may be
#   near_min_support  the least support a near-rule needs
#   window            clocks shown before and after each break
#   reset_window      a break this many clocks or fewer after a reset
#                     release is marked as right after reset
#   max_anomalies     the most anomalies listed, the most telling first
#   near_per_event    the most anomalies listed for one event
#   max_triples       since: the most rules over three signals listed per template (implies_and,
#                     next_and), the most supported first
DEFAULTS = {"min_support": 10, "min_changes": 5, "min_distinct": 3, "max_state_values": 8, "max_delay": 8,
            "max_causes": 2, "max_density": 0.5, "near_max_breaks": 3, "near_max_rate": 0.01,
            "near_min_support": 50, "window": 8, "reset_window": 2, "max_anomalies": 60, "near_per_event": 8,
            "max_triples": 40}
# WIDTH_NAME: a parameter that is a width, never written in place of a value
WIDTH_NAME = re.compile(r"(_W|WIDTH)$", re.I)
# IDENT: an identifier in a drafted property
IDENT = re.compile(r"(?<![$\w'])[A-Za-z_]\w*")
# SV_BUILTIN: words of SystemVerilog itself that a property may hold beside the checker's
#             names - the built-in types and signing a cast is written with (int'(x),
#             unsigned'(x), logic'(x)) and the keywords that stand in an expression (inside)
SV_BUILTIN = {"int", "integer", "shortint", "longint", "byte", "bit", "logic", "reg", "signed", "unsigned", "inside",
              "dist", "type", "const"}
# PULSES_LISTED: the most unsampled pulses listed per trace in candidates.json and .md (all are counted)
PULSES_LISTED = 20
# POSITIONS_LONG / POSITIONS_KEPT / _POSITIONS: since: positions() keeps the set-bit list of a mask
#                 of at least POSITIONS_LONG bits (a trace's counted clocks, its clock pairs), the
#                 last POSITIONS_KEPT of them, oldest dropped first - enough for every trace's two
#                 masks in one mining
POSITIONS_LONG = 1 << 16
POSITIONS_KEPT = 12
_POSITIONS = {}
# PRIORITY: the order anomalies are kept in when there are too many - the
#           "should not change" shapes first: a quiet signal that pulsed, a
#           change with no cause, a counter's odd step, a rare transition
PRIORITY = ("constant", "changes_only_when", "changes_with", "changes_need_input", "change_follows", "sticky", "holds_until", "past",
            "pulse_width", "min_gap", "counter_step", "counter_bound", "transitions", "eq", "neq", "onehot", "onehot0",
            "onehot_group", "mutex", "next", "implies", "bounded_response", "le", "encoding")


def bits(flags):

    """Purpose: A list of booleans as an int, bit i for item i."""
    return int("".join("1" if f else "0" for f in reversed(flags)) or "0", 2)


def ones(mask, n):

    """Purpose: The indices of the set bits of a mask, below n."""
    return [i for i in range(n) if (mask >> i) & 1]


def positions(mask):

    """Purpose: The indices of the set bits of a mask, lowest first."""
    # since: read from the binary text, one pass - clearing the lowest bit of a long mask once per set bit
    # took time quadratic in the trace's length
    if mask <= 0:
        return []
    # since also: a long mask is read once and its list kept (POSITIONS_KEPT) - the templates over three
    # signals (relations()) asked for a trace's counted clocks once per pair and triple, and over a module
    # with many vectors and a million clocks (reg_file) that alone ran for hours; a sparse mask is read
    # by searching its text for each set bit, a dense one by one pass. The list is the same either way,
    # and callers only read it.
    long_mask = mask.bit_length() >= POSITIONS_LONG
    if long_mask and mask in _POSITIONS:
        return _POSITIONS[mask]
    text = bin(mask)[:1:-1]
    if mask.bit_count() * 8 >= len(text):
        out = [i for i, ch in enumerate(text) if ch == "1"]
    else:
        out, i, find = [], text.find("1"), text.find
        while i >= 0:
            out.append(i)
            i = find("1", i + 1)
    if long_mask:
        if len(_POSITIONS) >= POSITIONS_KEPT:
            _POSITIONS.pop(next(iter(_POSITIONS)))
        # since also: kept as an array of machine integers, a fifth of a list's memory
        _POSITIONS[mask] = out = array.array("q", out)
    return out


def iter_positions(mask, chunk=4096):

    """
    Purpose: Since: the indices of the set bits of a mask, lowest first, as
             positions() gives them, but read a chunk of bits at a time - for
             a scan that stops at its first few misses (relations()), which
             need not read a long mask whole.
    """
    base = 0
    while mask > 0:
        part = mask & ((1 << chunk) - 1)
        if part:
            text = bin(part)[:1:-1]
            i = text.find("1")
            while i >= 0:
                yield base + i
                i = text.find("1", i + 1)
        mask >>= chunk
        base += chunk


def mask_sum(indices):

    """
    Purpose: Since: sum(1 << i for i in indices), built in one pass - the
             sum of many shifted ones adds a long integer once per index,
             time quadratic in the trace's length when a rule breaks on most
             clocks. The same value: a repeated index is summed as before.
    """
    idx = list(indices)
    if not idx:
        return 0
    top = max(idx)
    if min(idx) < 0 or len(set(idx)) != len(idx):
        return sum(1 << i for i in idx)
    text = bytearray(b"0") * (top + 1)
    for i in idx:
        text[top - i] = 49
    return int(text.decode(), 2)


def popcount(masks):

    """Purpose: The set bits of a {trace: mask} dict, over every trace."""
    return sum(m.bit_count() for m in masks.values())


class Trace():

    """
    Purpose: One trace, sampled: the module's signals at every rising edge
             of its clock (int, or None for x/z), which clocks count (out of
             reset, no x), which are in reset with every signal known, the
             parameter values it was built with, and for each counted clock
             how many clocks it is after the start of its run of counted
             clocks. It also keeps the pulses of the inputs and the reset
             that no edge sampled (they started and ended between two
             edges).
    """

    def __init__(self, rec, signals, clock, reset, watch=()):

        """
        Purpose: Read the VCD and build the samples and masks; watch names
                 the signals whose unsampled pulses are kept.
        """
        self.name, self.kind, self.params = rec["name"], rec["kind"], rec.get("parameters") or {}
        self.widths = {v["name"]: v["width"] for v in rec["variables"]}
        self.seeds = rec.get("seeds") or ([rec["seed"]] if "seed" in rec else [])
        self.pulses = []
        self.times, self.values, in_reset = Q.sample(REPO / rec["vcd"], rec["scope"], clock, signals, reset, watch,
                                                     self.pulses)
        self.n = len(self.times)
        xs = [any(self.values[s][i] is None for s in signals) for i in range(self.n)]
        self.in_reset = in_reset
        self.valid = [not (in_reset[i] or xs[i]) for i in range(self.n)]
        self.reset_clocks = sum(in_reset)
        self.x_clocks = sum(1 for i in range(self.n) if xs[i] and not in_reset[i])
        self.V = bits(self.valid)
        self.P = self.V & (self.V >> 1)
        self.R = bits([in_reset[i] and not xs[i] for i in range(self.n)])
        self.segments = self._segments()
        self.since = [None] * self.n
        self.after_reset = [False] * self.n
        for a, b in self.segments:
            for i in range(a, b + 1):
                self.since[i] = i - a
                self.after_reset[i] = a > 0 and in_reset[a - 1]

    def _segments(self):

        """Purpose: The runs of consecutive counted clocks, as (first, last) pairs."""
        out, start = [], None
        for i, ok in enumerate(self.valid + [False]):
            if ok and start is None:
                start = i
            elif not ok and start is not None:
                out.append((start, i - 1))
                start = None
        return out

    def changed(self, s):

        """Purpose: The mask of clocks i (i and i+1 both counted) where signal s changes from i to i+1."""
        vals = self.values[s]
        return bits([self.valid[i] and self.valid[i + 1] and vals[i] != vals[i + 1] for i in range(self.n - 1)])


class Literal():

    """
    Purpose: A condition on one signal, evaluated per trace: a 1-bit
             signal, its negation, (v == S) for a vector, S a number or
             a parameter name (its value taken per trace), or a threshold
             against a parameter, (v < P - d) or (v >= P - d), d the value.
    """

    def __init__(self, signal, kind, value=None, names=None):

        """
        Purpose: kind is bit, nbit, eq, lt or ge; value is the number (for lt
                 and ge, the offset d), names the parameter names it stands for.
        """
        self.signal, self.kind, self.value, self.names = signal, kind, value, names or []
        self.masks, self.lists, self.rmasks = {}, {}, {}

    @property
    def key(self):

        """Purpose: A stable identity: the signal and the condition."""
        if self.kind == "bit":
            return self.signal
        if self.kind == "nbit":
            return "!" + self.signal
        if self.kind in ("lt", "ge"):
            return f"{self.signal}{'<' if self.kind == 'lt' else '>='}{self.names[0]}-{self.value}"
        return f"{self.signal}=={self.names[0] if self.names else self.value}"

    def text(self, names, params):

        """
        Purpose: The literal in SystemVerilog, in the names given (DUT names
                 or the checker's): `x`, `!x`, `(v == 3'd5)` or `(v == P)`.
        """
        s = names.get(self.signal, self.signal)
        if self.kind == "bit":
            return s
        if self.kind == "nbit":
            return f"!{s}"
        if self.kind in ("lt", "ge"):
            k = pick_name(self.names, params) + (f" - {self.value}" if self.value else "")
            return f"({s} {'<' if self.kind == 'lt' else '>='} {k})"
        if self.names:
            return f"({s} == {pick_name(self.names, params)})"
        return f"({s} == {sized(self.width, self.value)})"

    def evaluate(self, traces, width):

        """
        Purpose: The literal's truth at every clock of every trace: as a list
                 and a mask over the counted clocks, and as a mask over the
                 clocks in reset with every signal known. width is the
                 signal's width for a sized number in text(), or None when
                 the width differs between the traces' builds (the number is
                 then written unsized).
        """
        self.width = width
        for t in traces:
            vals = t.values[self.signal]
            if self.kind == "bit":
                flags = [v == 1 for v in vals]
            elif self.kind == "nbit":
                flags = [v == 0 for v in vals]
            elif self.kind in ("lt", "ge"):
                k = t.params.get(self.names[0])
                k = None if k is None else k - self.value
                flags = [k is not None and v is not None and ((v < k) if self.kind == "lt" else (v >= k)) for v in vals]
            else:
                k = t.params.get(self.names[0]) if self.names else self.value
                flags = [k is not None and v == k for v in vals]
            raw = bits(flags)
            self.rmasks[t.name] = raw & t.R
            self.masks[t.name] = raw & t.V
            # since: as a bytearray (1 or 0 per clock, the same truth) - a list of booleans per literal and trace
            # took most of the memory over pmic_top's five million clocks
            self.lists[t.name] = bytearray(map(operator.and_, flags, t.valid))


class _Lists(dict):

    """Purpose: Since: a {trace name: list} dict whose entries are made by a function the first time each is read."""

    def __init__(self, make):

        """Purpose: Hold the function that makes an entry from its trace's name."""
        super().__init__()
        self.make = make

    def __missing__(self, name):

        """Purpose: Make the entry, keep it and give it."""
        self[name] = self.make(name)
        return self[name]


class Conj():

    """
    Purpose: Since: the conjunction of two literals on different signals, as
             the antecedent of a rule over three signals (implies_and,
             next_and): masks per trace, a key and its text like a Literal's.
    """

    def __init__(self, a, b, traces):

        """Purpose: a && b over every trace's counted clocks."""
        self.a, self.b, self.kind, self.signal = a, b, "and", None
        self.masks = {t.name: a.masks[t.name] & b.masks[t.name] for t in traces}
        # since: a bytearray, made only when read (_Lists) - a three-signal rule's conjunctions are many, and their
        # lists were made and never read
        self.lists = _Lists(lambda name: bytearray(map(operator.and_, a.lists[name], b.lists[name])))

    @property
    def key(self):

        """Purpose: The two literals' keys, joined."""
        return f"{self.a.key}&&{self.b.key}"

    def text(self, names, params):

        """Purpose: (a && b) in the names given."""
        return f"({self.a.text(names, params)} && {self.b.text(names, params)})"


class InSet():

    """
    Purpose: Since: a vector at one of a few values, (v inside {S1, S2}), as
             one side of a merged three-signal rule: the members' masks
             joined, a key and its text like a Literal's.
    """

    def __init__(self, signal, values, members, traces, width):

        """Purpose: v inside {values}, members the (v == S) literals it joins."""
        self.signal, self.values, self.kind, self.width, self.names = signal, values, "in", width, []
        self.masks, self.lists = {}, {}
        for t in traces:
            self.masks[t.name] = 0
            # since: a bytearray, as a Literal's
            self.lists[t.name] = bytearray(t.n)
            for mlit in members:
                self.masks[t.name] |= mlit.masks[t.name]
                self.lists[t.name] = bytearray(map(operator.or_, self.lists[t.name], mlit.lists[t.name]))

    @property
    def key(self):

        """Purpose: The signal and the set."""
        return f"{self.signal} in {{{','.join(map(str, self.values))}}}"

    def text(self, names, params):

        """Purpose: (v inside {...}) in the names given."""
        return f"({names.get(self.signal, self.signal)} inside {{{', '.join(sized(self.width, v) for v in self.values)}}})"


def sized(width, value):

    """
    Purpose: A number as written in a property: sized to the width given
             (3'd5) when it fits, else unsized (24) - never a sized literal
             too narrow for its value. width None asks for unsized.
    """
    if width and 0 <= value < (1 << width):
        return f"{width}'d{value}"
    return str(value)


def number(m, s, v):

    """
    Purpose: A value of signal s as written in a property: sized to s's
             width, or unsized when s's width differs between the traces'
             builds (sized() does the rest).
    """
    return sized(None if s in m.width_varies else m.widths[s], v)


def pick_name(names, params):

    """
    Purpose: The name to write for a constant that several parameters stand
             for: one the checker can see (params maps DUT parameter to
             checker parameter), a parameter before a localparam, else the
             first. Returns the name in the checker's spelling when it has one.
    """
    for n in names:
        if n in params:
            return params[n]
    return names[0]


def names_in(expr):

    """
    Purpose: The names an expression uses that the checker must declare:
             every identifier, without a package-scoped name (pkg::NAME), a
             sized literal's base and digits (3'd5, 1'b1), a system
             function's name, or a word of SystemVerilog itself (SV_BUILTIN:
             int in int'(x), inside). A width cast N'(x) keeps N when N is a
             name, since the checker must declare it.
    """
    return {w for w in IDENT.findall(re.sub(r"\w+::\w+", "", expr)) if w not in SV_BUILTIN}


def port_names(head):

    """
    Purpose: The port names of a module header (the text after the module's
             name, up to the port list's closing parenthesis, with or
             without it; comments already blanked): the last identifier of
             each declaration in the port list, whatever comes before it - a
             direction, wire or
             var, logic or a user-defined type such as state_t or a
             package's pkg::state_t, signed, packed widths - and with any
             unpacked dimension or default value after it left out. A
             declaration that only continues the one before (input logic a,
             b) gives its name too. The port list is the parenthesis left
             open at the header's end, so a parameter list #(...) before it
             is skipped.
    """
    head = re.sub(r"\)\s*;?\s*$", "", head)
    end = len(head)
    depth, start = 0, None
    for i in range(end - 1, -1, -1):
        c = head[i]
        if c in ")]}":
            depth += 1
        elif c in "([{":
            if depth == 0 and c == "(":
                start = i + 1
                break
            depth -= 1
    body = head[start:end] if start is not None else head[:end]
    items, depth, cur = [], 0, ""
    for c in body:
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == "," and depth == 0:
            items.append(cur)
            cur = ""
        else:
            cur += c
    items.append(cur)
    out = []
    for it in items:
        it = it.split("=", 1)[0]
        it = re.sub(r"(\s*\[[^\]]*\])+\s*$", "", it.strip())
        m = re.search(r"([A-Za-z_]\w*)\s*$", it)
        if m and m.group(1) not in ("input", "output", "inout", "wire", "var", "logic", "signed", "unsigned"):
            out.append(m.group(1))
    return out


def checker_view(module):

    """
    Purpose: How the module's checker names the module's signals and
             parameters, from its bind in sva/bind_sva.sv and its own port
             and parameter lists. Returns {"checker": path, "signals": {DUT
             name: checker name}, "params": {DUT name: checker name},
             "ports": [checker ports], "locals": [names the checker declares]}.
             A DUT name missing from "signals" is one the checker cannot see.
    """
    sva = sorted((REPO / "sva").glob(f"*/{module}_sva.sv"))
    if not sva:
        return {"checker": None, "signals": {}, "params": {}, "ports": [], "locals": []}
    strip = lambda t: re.sub(r"/\*.*?\*/|//[^\n]*", " ", t, flags=re.S)  # noqa: E731
    text = strip(sva[0].read_text(errors="replace"))
    head = re.search(rf"\bmodule\s+{re.escape(module)}_sva\b(.*?)\)\s*;", text, re.S)
    head = head.group(1) if head else ""
    ports = port_names(head)
    cparams = re.findall(r"\bparameter\s+(?:int\s+|logic\s*(?:\[[^\]]*\])?\s*)?(\w+)\s*=", head)
    locs = re.findall(r"^\s*(?:logic|bit|int|wire)\s*(?:signed\s*)?(?:\[[^\]]*\]\s*)?(\w+)\s*[;=,]", text, re.M)
    bind = strip((REPO / "sva" / "bind_sva.sv").read_text(errors="replace"))
    m = re.search(rf"\bbind\s+{re.escape(module)}\s+{re.escape(module)}_sva\b(.*?);", bind, re.S)
    sig, par = {}, {}
    if m:
        body = m.group(1)
        pm = re.match(r"\s*#\s*\((.*?)\)\s*\w+\s*\(", body, re.S)
        if pm:
            for c, d in re.findall(r"\.(\w+)\s*\(\s*(\w+)\s*\)", pm.group(1)):
                par[d] = c
            body = body[pm.end():]
        else:
            body = re.sub(r"^\s*\w+\s*\(", "", body)
        for c, d in re.findall(r"\.(\w+)\s*\(\s*(\w+)\s*\)", body):
            sig[d] = c
        if re.search(r"\.\*", body):
            for p in ports:
                sig.setdefault(p, p)
    return {"checker": str(sva[0].relative_to(REPO)), "signals": sig, "params": par, "ports": ports,
            "params_declared": cparams, "locals": sorted(set(locs)), "imported": imported_names(text)}


def related_pairs(rtl, view):

    """
    Purpose: Since: the (signal, parameter) name pairs that share a
             statement in the module's RTL or its checker (the checker's
             names mapped back to the DUT's through the bind): every word
             pair of each statement, the module header and the ranges of
             declarations left out (a width is no relation).
    """
    out = set()
    texts = [(rtl, {})]
    if view.get("checker"):
        back = {c: d for d, c in list(view.get("signals", {}).items()) + list(view.get("params", {}).items())}
        texts.append(((REPO / view["checker"]).read_text(errors="replace"), back))
    for text, back in texts:
        code = re.sub(r"/\*.*?\*/|//[^\n]*", " ", text, flags=re.S)
        code = re.sub(r"\bmodule\b.*?\)\s*;", " ", code, flags=re.S)
        code = re.sub(r"\[[^\[\]]*\]", " ", code)
        for st in re.split(r";|\bbegin\b|\bend\b", code):
            words = {back.get(w, w) for w in re.findall(r"\b[A-Za-z_]\w*\b", st)}
            out |= {(a, b) for a in words for b in words if a != b}
    return out


def imported_names(text):

    """
    Purpose: Since: the names a text gets from the packages it imports with
             a wildcard (import pkg::*): each package's parameters and
             localparams, enum constants, typedefs and functions, read from
             the package's own source under rtl-systemverilog/ or sva/.
             Returns {name: value} - the value of an enum constant, None for
             the other names (a parameter's value comes from the build).
    """
    out = {}
    for pkg in sorted(set(re.findall(r"\bimport\s+(\w+)\s*::\s*\*", text))):
        for root in ("rtl-systemverilog", "sva"):
            for f in sorted((REPO / root).glob("**/*.sv")):
                src = re.sub(r"/\*.*?\*/|//[^\n]*", " ", f.read_text(errors="replace"), flags=re.S)
                pm = re.search(rf"\bpackage\s+{re.escape(pkg)}\s*;(.*?)\bendpackage\b", src, re.S)
                if not pm:
                    continue
                body = pm.group(1)
                for n in re.findall(r"\b(?:localparam|parameter)\b[^;=]*?\b([A-Za-z_]\w*)\s*=", body):
                    out.setdefault(n, None)
                for n in re.findall(r"\btypedef\b[^;]*?\b([A-Za-z_]\w*)\s*;", body):
                    out.setdefault(n, None)
                for n in re.findall(r"\bfunction\b[^;(]*?\b([A-Za-z_]\w*)\s*\(", body):
                    out.setdefault(n, None)
                out.update(IM.enum_states(body))
    return out


class Miner():

    """
    Purpose: The templates over one module's traces. run() fills
             self.found (template -> list of raw candidates), self.near
             (template -> list of raw near-rules, each with its breaks) and
             self.dropped (reason -> count).
    """

    def __init__(self, manifest, cfg):

        """Purpose: Load every trace of the manifest and the literals over its signals."""
        self.cfg, self.module = cfg, manifest["module"]
        recs = manifest["traces"]
        first = recs[0]
        self.clock, self.reset = manifest["clock"], manifest["reset"]
        skip = {self.clock} | ({self.reset["port"]} if self.reset else set())
        var = {v["name"]: v for v in first["variables"]}
        self.roles = {n: v["role"] for n, v in var.items()}
        # the widths a property is drafted with: the first trace's (the testbench's, where it was
        # captured - the build the checker is bound in); a width set by a parameter can differ in
        # another trace, and every template uses each trace's own widths
        # - widths per build since: a width set by a parameter can differ between the traces' builds
        # (a 3-bit count in the testbench, a 7-bit one in the shadow build): every template uses each
        # trace's own widths,
        # self.widths_per keeps them all, and self.widths is the widest seen - a property drafted for
        # a signal whose width varies writes its constants unsized (number()), so none is too wide
        # for the narrower build or too narrow for a value only the wider one reached
        self.widths_per = {}
        for r in recs:
            for v in r["variables"]:
                self.widths_per.setdefault(v["name"], {})[r["name"]] = v["width"]
        self.widths = {n: max(ws.values()) for n, ws in self.widths_per.items()}
        self.width_varies = {n for n, ws in self.widths_per.items() if len(set(ws.values())) > 1}
        seen_codes, self.aliases = {}, {}
        signals = []
        for v in first["variables"]:
            if v["role"] in ("parameter", "localparam") or v["name"] in skip:
                continue
            if v["code"] in seen_codes:
                self.aliases[v["name"]] = seen_codes[v["code"]]
                continue
            seen_codes[v["code"]] = v["name"]
            signals.append(v["name"])
        self.signals = signals
        self.inputs = [s for s in signals if self.roles.get(s) == "input"]
        # the inputs and the reset are watched for pulses between two edges, which sampling cannot see
        watch = self.inputs + ([self.reset["port"]] if self.reset else [])
        self.traces = [Trace(r, signals, self.clock, self.reset, watch) for r in recs]
        self.consts = sorted({n for t in self.traces for n in t.params if not WIDTH_NAME.search(n)})
        self.mixed = len({json.dumps(t.params, sort_keys=True) for t in self.traces}) > 1
        # since: every trace's masks laid end to end in one int, a zero bit between two traces (counted in
        # neither V nor P), so a rule over three literals is tested over all traces in one operation
        self.off, at = {}, 0
        for t in self.traces:
            self.off[t.name] = at
            at += t.n + 1
        self.GV = self.g({t.name: t.V for t in self.traces})
        self.GP = self.g({t.name: t.P for t in self.traces})
        self.found = {t: [] for t in TEMPLATES}
        self.near = {t: [] for t in TEMPLATES}
        self.dropped = {}
        self.view = checker_view(self.module)
        contract = json.loads((REPO / manifest["contract"]).read_text())
        rtl, pkgs = Q.rtl_texts(REPO, contract["file"])
        sig = {s: {"width": self.widths[s], "role": self.roles[s]} for s in signals}
        # the state machines only - an enum, a register assigned the module's localparams, one named as a
        # state; a small register of a few bits (a count, a data register) is no state machine, and reading
        # transitions into it lists every ordinary step of a ramp as an anomaly
        self.states = [r for r in Q.state_registers(rtl, pkgs, sig) if r.get("fsm")]
        # since: which signals each parameter is related to (read in one statement with it)
        self.related = related_pairs(rtl, self.view)
        # since: a localparam of the module that only renames a parameter the checker is bound to (pgood_gen's
        # TARGET = PGOOD_DELAY_W'(PGOOD_DELAY_CYCLES), QUAL_CYCLES in the checker) is written as that checker
        # parameter, where every build gives the two one value
        code = re.sub(r"/\*.*?\*/|//[^\n]*", " ", rtl, flags=re.S)
        alias_rx = r"\blocalparam\b[^;=]*?\b([A-Za-z_]\w*)\s*=\s*(?:\w+\s*'\s*\(\s*)?([A-Za-z_]\w*)\s*\)?\s*;"
        for mm in re.finditer(alias_rx, code):
            x, p_ = mm.group(1), mm.group(2)
            if p_ in self.view["params"] and x not in self.view["params"] and all(
                    t.params.get(x) is not None and t.params.get(x) == t.params.get(p_) for t in self.traces):
                self.view["params"][x] = self.view["params"][p_]
        # since: a register of the module the checker models with a helper of its own - the same asynchronous
        # reset, the same reset value and the same next value over the checker's names (fault_arbiter's
        # pwm_sync_d and the checker's pwm_sync_q) - is that helper on every clock after the first reset,
        # across an unsampled reset pulse too: the checker sees it under the helper's name (self.twins)
        self.twins = {}
        if self.view.get("checker"):
            ctext = IM.strip_comments((REPO / self.view["checker"]).read_text(errors="replace"))
            cff = IM.read_blocks(ctext, None)[1]
            vis = self.view["signals"]
            for x, (e, sg, rv) in sorted(IM.read_blocks(IM.strip_comments(rtl), None)[1].items()):
                if x in vis or x not in self.signals or sg is None or rv is None or sg not in vis:
                    continue
                ids = set()
                IM.ids_of(e, ids)
                ren = {i: ("id", vis.get(i, self.view["params"].get(i, i))) for i in ids}
                if any(i not in vis and i not in self.view["params"] for i in ids):
                    continue
                e2 = IM.subst(e, ren)
                for h, (he, hs, hrv) in sorted(cff.items()):
                    if hs != vis[sg] or hrv is None or he != e2 or h in vis.values():
                        continue
                    try:
                        same = IM.cval(rv, {}) == IM.cval(hrv, {})
                    except IM.Unsupported:
                        same = False
                    if same:
                        self.twins[x] = h
                        break
            vis.update(self.twins)
        # since: the RTL's own definitions of its signals (assign, always_comb, always_ff next values), for a
        # signal the checker cannot see whose values are too many for a definition from the traces alone
        self.rtl_comb, self.rtl_ff = IM.read_blocks(IM.strip_comments(rtl), None)
        self.rtl_enums, self.rtl_enum_pkg = {}, {}
        for t in [rtl] + list(pkgs.values()):
            self.rtl_enums.update(IM.enum_states(IM.strip_comments(t)))
        for pk, t in sorted(pkgs.items()):
            for n in IM.enum_states(IM.strip_comments(t)):
                self.rtl_enum_pkg.setdefault(n, pk)
        self.chg = {s: {t.name: t.changed(s) for t in self.traces} for s in signals}

    def g(self, masks):

        """Purpose: A {trace: mask} dict as one int, the traces end to end (self.off)."""
        out = 0
        for t in self.traces:
            out |= masks.get(t.name, 0) << self.off[t.name]
        return out

    def split(self, gmask):

        """Purpose: One int over every trace (self.g) back as a {trace: mask} dict."""
        return {t.name: (gmask >> self.off[t.name]) & ((1 << t.n) - 1) for t in self.traces}

    def drop(self, why, n=1):

        """Purpose: Count a candidate not listed, by reason."""
        self.dropped[why] = self.dropped.get(why, 0) + n

    def emit(self, tmpl, rec, brk, support, at=0, near=True):

        """
        Purpose: Judge one tested rule by its breaks: brk maps each trace to
                 the mask of clocks where the rule is broken (at is how many
                 clocks later than the mask's bit the failing clock is - 1
                 for a rule over a step). With no break it is a candidate
                 when its support reaches min_support. With a few breaks -
                 at most near_max_breaks episodes, a rate below
                 near_max_rate, support at least near_min_support - it is a
                 near-rule, and every break is kept. Returns "rule", "near"
                 or None.
        """
        cfg = self.cfg
        nb = popcount(brk)
        rec["support"] = support
        if nb == 0:
            if support >= cfg["min_support"]:
                self.found[tmpl].append(rec)
                return "rule"
            self.drop("below the support threshold")
            return None
        k = cfg["near_max_breaks"]
        if not near or not k or nb > 16 * k or support < cfg["near_min_support"]:
            return None
        eps = []
        for t in self.traces:
            ps = positions(brk.get(t.name, 0))
            for p in ps:
                if eps and eps[-1]["trace"] == t.name and eps[-1]["last"] == p + at - 1:
                    eps[-1]["last"] = p + at
                    eps[-1]["clocks"] += 1
                else:
                    eps.append({"trace": t.name, "clock": p + at, "last": p + at, "clocks": 1})
            if len(eps) > k:
                return None
        if len(eps) / support > cfg["near_max_rate"]:
            return None
        rec["breaks"] = eps
        self.near[tmpl].append(rec)
        return "near"

    # ---- per-signal facts ----

    def counted(self, s):

        """Purpose: Every counted value of a signal, over all traces."""
        # since: built once per signal and kept (callers only read it) - the templates ask for it once per
        # pair of signals, which over a module with many signals and a million clocks took most of an hour
        kept = self.__dict__.setdefault("_counted", {})
        if s not in kept:
            kept[s] = [v for t in self.traces for v, ok in zip(t.values[s], t.valid) if ok]
        return kept[s]

    def changes(self, s):

        """Purpose: Times a signal changes between two counted clocks, over all traces."""
        return sum(m.bit_count() for m in self.chg[s].values())

    def is_input(self, *sigs):

        """Purpose: True when every signal named is an input of the module."""
        return all(self.roles.get(s) == "input" for s in sigs)

    def const_names(self, per_trace, signals=None):

        """
        Purpose: The parameter names whose value in each trace equals the
                 value given for that trace ({trace name: value}).
                 Since: with signals given, only a parameter related to one
                 of them (self.relates) - a value that merely equals an
                 unrelated parameter in every build (a trip count equal to
                 BLANK_CLKS) keeps its numeric, per-build form.
        """
        return [n for n in self.consts if all(t.params.get(n) == per_trace[t.name] for t in self.traces)
                and (signals is None or any(self.relates(x, n) for x in signals))]

    def relates(self, s, n):

        """
        Purpose: Since: True when signal s and parameter n are read or
                 assigned in one statement of the RTL or of the checker (a
                 compare, an assignment, a case item), so a value of s may
                 be written as n.
        """
        return (s, n) in self.related or (self.aliases.get(s, s), n) in self.related

    def in_reset_breaks(self, brk):

        """Purpose: {"clocks", "breaks"}: the in-reset clocks tested and how many a same-clock rule broke."""
        return {"clocks": sum(t.R.bit_count() for t in self.traces), "breaks": popcount(brk)}

    # ---- the literals ----

    def literals(self):

        """
        Purpose: Every literal: x and !x for each 1-bit signal, and
                 (v == S) for each vector with at most max_state_values
                 values, S each value seen - written as a parameter where
                 the traces' parameters differ and S follows one of them,
                 else as the number. And for a vector that is not an input
                 and whose largest value is a parameter P in every trace
                 (a count's bound), the thresholds (v < P - d) for d 0 to 2
                 and (v >= P - d) for d 1 and 2: a rule over a count that
                 holds below its bound is then mined in the parameter's
                 terms, and the same rule on the count's fixed values (which
                 hold only for the parameter values the traces were built
                 with) is pruned as implied through it.
        """
        lits = []
        for s in self.signals:
            w = self.widths[s]
            if w == 1:
                lits += [Literal(s, "bit"), Literal(s, "nbit")]
                continue
            per = {t.name: sorted({v for v, ok in zip(t.values[s], t.valid) if ok}) for t in self.traces}
            allv = sorted({v for vs in per.values() for v in vs})
            if allv and not self.is_input(s):
                hi = {t.name: max(per[t.name]) for t in self.traces if per[t.name]}
                bound = [n for n in self.consts if all(t.params.get(n) == hi.get(t.name, t.params.get(n))
                                                       and t.params.get(n) is not None for t in self.traces)
                         and self.relates(s, n)]
                bound.sort(key=lambda n: (self.roles.get(n) != "parameter", n))
                if bound:
                    for d in range(3):
                        if all(t.params[bound[0]] - d > min(per[t.name] or [0]) for t in self.traces):
                            lits.append(Literal(s, "lt", value=d, names=bound))
                            if d:
                                lits.append(Literal(s, "ge", value=d, names=bound))
            if not allv or len(allv) > self.cfg["max_state_values"]:
                continue
            symbolic = set()
            if self.mixed:
                for n in self.consts:
                    if all(t.params.get(n) is not None for t in self.traces) and \
                            len({t.params[n] for t in self.traces}) > 1 and \
                            any(t.params[n] in per[t.name] for t in self.traces) and self.relates(s, n):
                        symbolic.add(n)
            groups = {}
            for n in sorted(symbolic):
                groups.setdefault(tuple(t.params[n] for t in self.traces), []).append(n)
            for names in groups.values():
                lits.append(Literal(s, "eq", names=sorted(names, key=lambda n: (self.roles.get(n) != "parameter", n))))
            for k in allv:
                lits.append(Literal(s, "eq", value=k))
        for lit in lits:
            lit.evaluate(self.traces, None if lit.signal in self.width_varies else self.widths[lit.signal])
        # a literal that never holds, or holds on every counted clock, says nothing
        keep = []
        for lit in lits:
            n = sum(m.bit_count() for m in lit.masks.values())
            full = all(lit.masks[t.name] == t.V for t in self.traces)
            if n and not full:
                keep.append(lit)
        return keep

    # ---- the templates ----

    def holds(self, rule):

        """Purpose: True when rule(trace) is true for every trace."""
        return all(rule(t) for t in self.traces)

    def subset(self, kind):

        """
        Purpose: Since: a miner over this one's traces of one kind only
                 (testbench or shadow), sharing the samples already read, with
                 near-rules off - for the differential between the kinds.
                 None when no trace is of that kind.
        """
        import copy
        sub = copy.copy(self)
        sub.traces = [t for t in self.traces if t.kind == kind]
        if not sub.traces or len(sub.traces) == len(self.traces):
            return None
        # since: the counted values kept by counted() are this miner's traces', not the subset's
        sub._counted = {}
        sub.cfg = dict(self.cfg, near_max_breaks=0)
        sub.found = {t: [] for t in TEMPLATES}
        sub.near = {t: [] for t in TEMPLATES}
        sub.dropped = {}
        sub.off, at = {}, 0
        for t in sub.traces:
            sub.off[t.name] = at
            at += t.n + 1
        sub.GV = sub.g({t.name: t.V for t in sub.traces})
        sub.GP = sub.g({t.name: t.P for t in sub.traces})
        sub.mixed = len({json.dumps(t.params, sort_keys=True) for t in sub.traces}) > 1
        return sub

    def run(self, core=False):

        """
        Purpose: Every template, in order, then the pruning between them.
                 Since: core runs only the one- and two-signal templates
                 (for the differential between trace kinds).
        """
        varying = [s for s in self.signals if len(set(self.counted(s))) > 1]
        self.constants(varying)
        canon = {}
        self.eq_neq(varying, canon)
        self.canon = canon
        sigs = [s for s in varying if s not in canon]
        self.vector_rules(sigs)
        lits = [lit for lit in self.literals() if lit.signal in sigs]
        for lit in lits:
            lit.g = self.g(lit.masks)
        self.lits = lits
        self.same_clock(lits)
        self.next_clock(lits)
        self.past_relations(sigs)
        self.defs = {}
        if not core:
            self.definitions()
            self.rtl_definitions()
            self.relations(sigs, lits)
            self.count_conditions(lits)
            self.triples(lits)
            self.change_links(sigs)
            self.bounded(lits)
        self.stability(sigs, lits)
        if not core:
            self.need_input(sigs)
        self.counters(sigs)
        self.transitions(sigs)
        self.pulses(sigs)
        if not core:
            self.holds_until(lits)
            self.after_reset_rules(lits)
        self.groups()
        self.encodings(sigs)
        self.prune_families()
        self.prune_weaker()
        if not core:
            self.prune_counted()

    def constants(self, varying):

        """
        Purpose: constant: a signal that is not an input and takes one value
                 on every counted clock. As a near-rule: a signal that takes
                 one value on all but a few clocks - a pulse or a glitch on a
                 signal that is otherwise quiet.
        """
        cfg = self.cfg
        for s in self.signals:
            vals = self.counted(s)
            if not vals:
                continue
            if self.is_input(s):
                if s not in varying:
                    self.drop("over inputs alone (stimulus, not design)")
                continue
            if s not in varying:
                if len(vals) >= cfg["min_support"]:
                    rec = {"signals": [s], "value": vals[0]}
                    rec["in_reset"] = self.in_reset_breaks(
                        {t.name: bits([v is not None and v != vals[0] for v in t.values[s]]) & t.R for t in self.traces})
                    self.emit("constant", rec, {}, len(vals))
                else:
                    self.drop("below the support threshold")
                continue
            # since: the values counted once (collections.Counter) - list.count per distinct value was quadratic
            # in the trace's length on a wide signal (reg_file's fault_time: thousands of values, a million clocks)
            cnt = collections.Counter(vals)
            common = max(cnt, key=lambda v: (cnt[v], -v))
            brk = {t.name: bits([v != common for v in t.values[s]]) & t.V for t in self.traces}
            if popcount(brk) <= 16 * cfg["near_max_breaks"]:
                self.emit("constant", {"signals": [s], "value": common}, brk, len(vals))

    def eq_neq(self, sigs, canon):

        """
        Purpose: x == y, x != y and x <= y over pairs of signals. Two
                 signals always equal are listed once (eq) and the second is
                 left out of every later template, so no rule is listed
                 twice under two names. Equal, or different, on all but a
                 few clocks is a near-rule.
        """
        cfg = self.cfg
        order = sorted(sigs, key=lambda s: ({"output": 0, "input": 1}.get(self.roles[s], 2), sigs.index(s)))
        for i, x in enumerate(order):
            for y in order[i + 1:]:
                if x in canon or y in canon:
                    continue
                if self.is_input(x, y):
                    continue
                same_w = self.widths[x] == self.widths[y]
                if same_w:
                    diff = {t.name: bits([a != b for a, b in zip(t.values[x], t.values[y])]) & t.V for t in self.traces}
                    same = {t.name: t.V & ~diff[t.name] for t in self.traces}
                    n = sum(t.V.bit_count() for t in self.traces)
                    if not popcount(diff):
                        if min(self.changes(x), self.changes(y)) >= cfg["min_changes"]:
                            self.emit("eq", {"signals": [x, y]}, {}, n)
                            canon[y] = x
                        else:
                            self.drop("below the support threshold")
                        continue
                    if min(self.changes(x), self.changes(y)) >= cfg["min_changes"]:
                        self.emit("eq", {"signals": [x, y]}, diff, n)
                    if not popcount(same):
                        if self.widths[x] == 1 or min(len(set(self.counted(x))), len(set(self.counted(y)))) >= \
                                cfg["min_distinct"]:
                            self.emit("neq", {"signals": [x, y]}, {}, n)
                        continue
                    if self.widths[x] > 1 and min(self.changes(x), self.changes(y)) >= cfg["min_changes"]:
                        self.emit("neq", {"signals": [x, y]}, same, n)
                if self.widths[x] == 1 or self.widths[y] == 1:
                    continue
                for a, b in ((x, y), (y, x)):
                    over = {t.name: bits([p is not None and q is not None and p > q
                                          for p, q in zip(t.values[a], t.values[b])]) & t.V for t in self.traces}
                    strict = sum(1 for t in self.traces for p, q, ok in zip(t.values[a], t.values[b], t.valid)
                                 if ok and p < q)
                    if not popcount(over) and strict < cfg["min_support"]:
                        self.drop("below the support threshold")
                        continue
                    if strict >= cfg["min_support"]:
                        self.emit("le", {"signals": [a, b], "strict": strict}, over,
                                  sum(t.V.bit_count() for t in self.traces))

    def vector_rules(self, sigs):

        """Purpose: range, onehot and onehot0 for each vector that is not an input."""
        cfg = self.cfg
        for s in sigs:
            w = self.widths[s]
            if w < 2:
                continue
            if self.is_input(s):
                self.drop("over inputs alone (stimulus, not design)")
                continue
            vals = self.counted(s)
            distinct = sorted(set(vals))
            if len(distinct) < cfg["min_distinct"]:
                self.drop("below the support threshold")
                continue
            hi, lo = max(vals), min(vals)
            per_hi = {t.name: max([v for v, ok in zip(t.values[s], t.valid) if ok], default=None) for t in self.traces}
            per_lo = {t.name: min([v for v, ok in zip(t.values[s], t.valid) if ok], default=None) for t in self.traces}
            if all(per_hi[t.name] is None or per_hi[t.name] < (1 << t.widths[s]) - 1 for t in self.traces):
                self.emit("range", {"signals": [s], "op": "<=", "value": hi, "names": self.const_names(per_hi, [s]),
                                    "per_trace": per_hi, "distinct": len(distinct), "at_bound": vals.count(hi)},
                          {}, len(vals))
            if lo > 0:
                self.emit("range", {"signals": [s], "op": ">=", "value": lo, "names": self.const_names(per_lo, [s]),
                                    "per_trace": per_lo, "distinct": len(distinct), "at_bound": vals.count(lo)},
                          {}, len(vals))
            nz = [v for v in distinct if v]
            if len(nz) < 2:
                continue
            not1 = {t.name: bits([v is not None and not (v and not (v & (v - 1))) for v in t.values[s]]) & t.V
                    for t in self.traces}
            not0 = {t.name: bits([v is not None and bool(v & (v - 1)) for v in t.values[s]]) & t.V for t in self.traces}
            if not popcount(not1):
                self.emit("onehot", {"signals": [s], "distinct": len(distinct)}, {}, len(vals))
            elif not popcount(not0):
                self.emit("onehot0", {"signals": [s], "distinct": len(distinct)}, {}, len(vals))
            elif self.emit("onehot", {"signals": [s], "distinct": len(distinct)}, not1, len(vals)) is None:
                self.emit("onehot0", {"signals": [s], "distinct": len(distinct)}, not0, len(vals))

    def fires(self, lit):

        """Purpose: Counted clocks a literal holds on, over all traces."""
        return sum(m.bit_count() for m in lit.masks.values())

    def density(self, lit):

        """Purpose: The share of counted clocks a literal holds on."""
        total = sum(t.V.bit_count() for t in self.traces)
        return self.fires(lit) / total if total else 0.0

    def misses(self, lit):

        """Purpose: Counted clocks a literal does not hold on, over all traces."""
        return sum(t.V.bit_count() for t in self.traces) - self.fires(lit)

    def implies(self, a, b):

        """Purpose: True when a -> b on every counted clock of every trace."""
        return self.holds(lambda t: a.masks[t.name] & ~b.masks[t.name] & t.V == 0)

    def nexts(self, a, b):

        """Purpose: True when a |=> b on every counted pair of clocks of every trace."""
        return self.holds(lambda t: a.masks[t.name] & t.P & ~(b.masks[t.name] >> 1) == 0)

    def same_clock(self, lits):

        """
        Purpose: implies and mutex: a -> b on the same clock, over literals
                 on different signals. a -> !b between two 1-bit signals is
                 listed as their mutex; a contrapositive twin (!b -> !a) is
                 listed once; an implication through a third listed literal
                 is pruned. An implication broken on a few clocks is a
                 near-rule when its antecedent held, and its consequent
                 failed, often enough elsewhere for the breaks to stand out.
        """
        cfg = self.cfg
        bykey = {x.key: x for x in lits}
        self.imp, self.simp = set(), set()
        near = {}
        for a in lits:
            for b in lits:
                if a.signal == b.signal:
                    # between two literals of one vector (a value and a threshold): kept apart, for pruning
                    if a.key != b.key and a.kind not in ("bit", "nbit") and self.implies(a, b):
                        self.simp.add((a.key, b.key))
                    continue
                brk = {t.name: a.masks[t.name] & ~b.masks[t.name] & t.V for t in self.traces}
                nb = popcount(brk)
                if not nb:
                    self.imp.add((a.key, b.key))
                elif nb <= 16 * cfg["near_max_breaks"]:
                    near[(a.key, b.key)] = brk
        # the implications that could be listed: not over inputs alone, enough support
        listable = {(a, b) for a, b in self.imp if not self.is_input(bykey[a].signal, bykey[b].signal)
                    and self.fires(bykey[a]) >= cfg["min_support"]}
        found = []
        seen = set()
        # positive antecedents first, so of two contrapositive twins the one read forwards is listed
        for a in sorted(lits, key=lambda x: x.kind == "nbit"):
            for b in lits:
                if (a.key, b.key) not in self.imp:
                    continue
                if self.is_input(a.signal, b.signal):
                    self.drop("over inputs alone (stimulus, not design)")
                    continue
                n = self.fires(a)
                if n < cfg["min_support"]:
                    self.drop("below the support threshold")
                    continue
                if a.kind == "bit" and b.kind == "nbit":
                    pair = tuple(sorted((a.signal, b.signal)))
                    if pair not in seen:
                        seen.add(pair)
                        nb = self.fires(bykey[b.signal]) if b.signal in bykey else 0
                        if nb >= cfg["min_support"]:
                            rec = {"signals": list(pair), "both": [n, nb]}
                            rec["in_reset"] = self.in_reset_breaks({t.name: a.rmasks[t.name] & bykey[b.signal].rmasks[
                                t.name] for t in self.traces})
                            self.emit("mutex", rec, {}, min(n, nb))
                        else:
                            self.drop("below the support threshold")
                    else:
                        self.drop("a contrapositive twin")
                    continue
                twin = (neg(b), neg(a))
                if twin[0] and twin[1] and (twin[0], twin[1]) in self.imp and (twin in seen):
                    self.drop("a contrapositive twin")
                    continue
                seen.add((a.key, b.key))
                found.append((a, b, n))
        for a, b, n in found:
            via = [m for m in lits if m.signal not in (a.signal, b.signal) and (a.key, m.key) in listable
                   and (m.key, b.key) in listable and not self.equivalent(m, a) and not self.equivalent(m, b)]
            if via or any(m.signal == a.signal and (a.key, m.key) in self.simp and (m.key, b.key) in listable
                          and not self.equivalent(m, a) for m in lits):
                self.drop("implied through another listed implication")
                continue
            # a -> b is the contrapositive of a listed !b -> c when a and c never hold together
            # (two values of one state: (v == 0) -> !y follows from y -> (v == TARGET))
            nb = neg(b)
            if nb in bykey and any((nb, c.key) in listable and c.key not in (a.key, neg(a)) and c.signal == a.signal
                                   and all(a.masks[t.name] & c.masks[t.name] == 0 for t in self.traces)
                                   for c in lits):
                self.drop("the contrapositive of a listed implication")
                continue
            rec = {"a": a, "b": b, "signals": [a.signal, b.signal]}
            rec["in_reset"] = self.in_reset_breaks({t.name: a.rmasks[t.name] & ~b.rmasks[t.name] & t.R
                                                    for t in self.traces})
            self.emit("implies", rec, {}, n)
        self.near_imp = set(near)
        # the near-rules: the same order, one of two contrapositive twins, one mutex per pair
        seen_near = set()
        for a in sorted(lits, key=lambda x: x.kind == "nbit"):
            for b in lits:
                brk = near.get((a.key, b.key))
                if brk is None or self.is_input(a.signal, b.signal):
                    continue
                if self.fires(a) < cfg["near_min_support"] or self.misses(b) < cfg["near_min_support"]:
                    continue
                if a.kind == "bit" and b.kind == "nbit":
                    pair = tuple(sorted((a.signal, b.signal)))
                    if pair in seen_near:
                        continue
                    seen_near.add(pair)
                    self.emit("mutex", {"signals": list(pair), "both": [self.fires(a), self.misses(b)]}, brk,
                              min(self.fires(a), self.misses(b)))
                    continue
                twin = (neg(b), neg(a))
                if twin[0] and twin[1] and twin in seen_near:
                    continue
                seen_near.add((a.key, b.key))
                self.emit("implies", {"a": a, "b": b, "signals": [a.signal, b.signal]}, brk, self.fires(a))

    def equivalent(self, x, y):

        """Purpose: True when two literals imply each other on the same clock."""
        both = self.imp | self.simp
        return (x.key, y.key) in both and (y.key, x.key) in both

    def next_clock(self, lits):

        """
        Purpose: next: a |=> b over literals (a's and b's signals may be the
                 same: a state's successor). Not listed when b's signal is an
                 input (the design cannot cause it), when a -> b and b is
                 sticky, or when it follows from a same-clock implication
                 and another next rule. Broken on a few clocks, a near-rule.
        """
        cfg = self.cfg
        self.nxt, near = set(), {}
        for a in lits:
            for b in lits:
                if a.key == b.key:
                    continue
                brk = {t.name: a.masks[t.name] & t.P & ~(b.masks[t.name] >> 1) for t in self.traces}
                nb = popcount(brk)
                if not nb:
                    self.nxt.add((a.key, b.key))
                elif nb <= 16 * cfg["near_max_breaks"]:
                    near[(a.key, b.key)] = brk
        sticky = {a.key for a in lits if self.nexts(a, a)}
        self.sticky_keys = sticky
        self.near_nxt = set(near)
        for a in lits:
            for b in lits:
                if (a.key, b.key) not in self.nxt and (a.key, b.key) not in near:
                    continue
                if self.is_input(b.signal):
                    if (a.key, b.key) in self.nxt:
                        self.drop("a next or bounded rule whose consequent is an input")
                    continue
                if a.signal == b.signal and not (a.kind == "eq" and b.kind == "eq"):
                    continue
                n = sum((a.masks[t.name] & t.P).bit_count() for t in self.traces)
                if (a.key, b.key) in near:
                    if self.misses(b) >= cfg["near_min_support"]:
                        self.emit("next", {"a": a, "b": b, "signals": sorted({a.signal, b.signal})}, near[(a.key, b.key)],
                                  n, at=1)
                    continue
                if n < cfg["min_support"]:
                    self.drop("below the support threshold")
                    continue
                if (a.key, b.key) in self.imp and b.key in sticky:
                    self.drop("a next rule implied by a same-clock rule and a sticky one")
                    continue
                imp = self.imp | self.simp
                if any((a.key, m.key) in imp and (m.key, b.key) in self.nxt and not self.equivalent(m, a)
                       for m in lits if m.key != a.key) or \
                        any((a.key, m.key) in self.nxt and (m.key, b.key) in imp and not self.equivalent(m, b)
                            for m in lits if m.key != b.key):
                    self.drop("implied through another listed implication")
                    continue
                self.emit("next", {"a": a, "b": b, "signals": sorted({a.signal, b.signal})}, {}, n)

    def relations(self, sigs, lits):

        """
        Purpose: Since: relations through arithmetic and under a condition,
                 over vectors that are not inputs (x):
                   offset      x == y + K or x == y - K, K a nonzero
                               constant (or a parameter it follows), on
                               every counted clock, as integers (no wrap)
                   sum         x == y + z or x == y - z, as integers
                   cond_const  L |-> (x == K) for a vector with more values
                               than a state literal takes (K a number or a
                               parameter it follows in every trace)
                   cond_eq     L |-> (x == y) where x == y does not always
                               hold
                   cond_load   L |=> (x == $past(y)): the register x loads
                               y on the clock after L, where x is no copy of
                               y otherwise
                 L is a literal on a third signal. Of the conditions that
                 give one relation, the most frequent max_causes are listed,
                 and not one that implies a listed one (it says less).
        """
        cfg = self.cfg
        vec = [s for s in sigs if self.widths[s] >= 2]
        tr = self.traces

        def every(fn):

            """Purpose: True when fn(trace, i) holds on every counted clock of every trace (stops at the first miss)."""
            for t in tr:
                for i in positions(t.V):
                    if not fn(t, i):
                        return False
            return True

        nvals = {s: len(set(self.counted(s))) for s in vec}
        conds = [y for y in lits if y.kind in ("bit", "nbit", "eq", "lt", "ge") and
                 cfg["min_support"] <= self.fires(y) and self.density(y) <= 0.9]
        conds.sort(key=lambda y: (-self.fires(y), y.key))
        copies = {(c["x"], c["y"]) for c in self.found["past"] if c["kind"] == "copy"}
        n_all = sum(t.V.bit_count() for t in tr)
        # since also: every relation is tested as a near-rule too - its misses are kept, up to 16 times
        # near_max_breaks (past that the scan stops), and emit() keeps it as an anomaly when they are few
        lim = 16 * cfg["near_max_breaks"]

        def misses(fn, masks=None):

            """
            Purpose: Since also: the clocks where fn(trace, i) fails, as
                     {trace: mask} over the masks given (every counted clock
                     by default), or None past lim misses.
            """
            out, n = {}, 0
            for t in tr:
                mk = 0
                # since: a condition's mask is read a chunk at a time (iter_positions), as the scan stops at
                # its first lim misses
                for i in (iter_positions(masks[t.name]) if masks else positions(t.V)):
                    if not fn(t, i):
                        n += 1
                        if n > lim:
                            return None
                        mk |= 1 << i
                out[t.name] = mk
            return out

        def mode(vals):

            """Purpose: Since also: the most frequent of a list of values (the least of a tie), or None."""
            cnt = {}
            for v in vals:
                cnt[v] = cnt.get(v, 0) + 1
            return min(cnt, key=lambda v: (-cnt[v], v)) if cnt else None

        for x in vec:
            if self.is_input(x) or self.changes(x) < cfg["min_changes"]:
                continue
            vx = {t.name: t.values[x] for t in tr}
            for y in vec:
                if y == x or nvals[y] < cfg["min_distinct"]:
                    continue
                # offset: the difference is one nonzero constant per trace (since also: the most frequent one,
                # and a few clocks of another difference make it a near-rule)
                d = {}
                for t in tr:
                    ps = positions(t.V)
                    if ps:
                        d[t.name] = mode(t.values[x][i] - t.values[y][i] for i in ps[:64])
                brk = misses(lambda t, i: t.values[x][i] - t.values[y][i] == d[t.name]) if d and all(d.values()) \
                    else None
                if brk is not None:
                    k = list(d.values())[0]
                    names = self.const_names({t.name: abs(d.get(t.name, 0)) for t in tr}, [x, y])
                    if len(set(d.values())) == 1 or names:
                        self.emit("offset", {"x": x, "y": y, "signals": [x, y], "value": k, "names": names}, brk,
                                  n_all)
                for z in vec:
                    if z in (x, y) or nvals[z] < cfg["min_distinct"]:
                        continue
                    brk = misses(lambda t, i: t.values[x][i] == t.values[y][i] + t.values[z][i]) if y < z else None
                    if brk is not None:
                        self.emit("sum", {"x": x, "y": y, "z": z, "op": "+", "signals": [x, y, z]}, brk, n_all)
                        continue
                    brk = misses(lambda t, i: t.values[x][i] == t.values[y][i] - t.values[z][i])
                    if brk is not None:
                        self.emit("sum", {"x": x, "y": y, "z": z, "op": "-", "signals": [x, y, z]}, brk, n_all)
            # under a condition
            wide = nvals[x] > cfg["max_state_values"]
            for tmpl in ("cond_const", "cond_eq", "cond_load"):
                partners = [None] if tmpl == "cond_const" else \
                    [y for y in self.signals if y != x and self.widths[y] == self.widths[x] and
                     len(set(self.counted(y))) > 1 and y not in self.canon]
                if tmpl == "cond_const" and not wide:
                    continue
                for y in partners:
                    if tmpl == "cond_eq" and every(lambda t, i: vx[t.name][i] == t.values[y][i]):
                        continue
                    if tmpl == "cond_eq" and y < x and y in vec and not self.is_input(y) and \
                            self.changes(y) >= cfg["min_changes"]:
                        continue  # x == y and y == x are one rule: listed from the first name
                    if tmpl == "cond_load" and (x, y) in copies:
                        continue
                    kept, best = [], None
                    for c in conds:
                        if c.signal in (x, y) or len(kept) >= cfg["max_causes"]:
                            continue
                        if any(self.implies(c, k) for k, _ in kept):
                            continue
                        mask = {t.name: c.masks[t.name] & (t.P if tmpl == "cond_load" else t.V) for t in tr}
                        if tmpl == "cond_load" and popcount(mask) < cfg["min_support"]:
                            continue
                        val = {}
                        if tmpl == "cond_const":
                            for t in tr:
                                # since: only the first 64 set bits are read (iter_positions)
                                v = mode(vx[t.name][i] for i in itertools.islice(iter_positions(mask[t.name]), 64))
                                if v is not None:
                                    val[t.name] = v
                            brk = misses(lambda t, i: vx[t.name][i] == val[t.name], mask)
                        elif tmpl == "cond_eq":
                            brk = misses(lambda t, i: vx[t.name][i] == t.values[y][i], mask)
                        else:
                            brk = misses(lambda t, i: vx[t.name][i + 1] == t.values[y][i], mask)
                        if brk is None:
                            continue
                        rec = {"x": x, "a": c, "signals": [x, c.signal] + ([y] if y else []),
                               "support_clocks": popcount(mask)}
                        if tmpl == "cond_const":
                            ks = set(val.values())
                            names = self.const_names({t.name: val.get(t.name) for t in tr}, [x]) \
                                if len(val) == len(tr) \
                                else []
                            if len(ks) > 1 and not names:
                                continue
                            rec.update(value=min(ks), names=names)
                        else:
                            rec["y"] = y
                        if popcount(brk):
                            # since also: a near-rule - only the condition with the fewest misses, and only when
                            # no condition gives the relation exactly
                            if best is None or popcount(brk) < popcount(best[1]):
                                best = (rec, brk, popcount(mask))
                            continue
                        if self.emit(tmpl, rec, {}, popcount(mask)) == "rule":
                            kept.append((c, y))
                    if best and not kept:
                        self.emit(tmpl, best[0], best[1], best[2], at=1 if tmpl == "cond_load" else 0)

    def change_links(self, sigs):

        """
        Purpose: Since: change_follows - a signal that is not an input
                 changes only k clocks after a change of another signal y
                 (k 0 to max_delay, the smallest that holds), marked "iff"
                 when every change of y is also followed by one of x k
                 clocks later. y changes on at most half the clocks; the
                 rarest max_causes y are listed per x, the smallest k first,
                 and not where a past relation of x on y already says it.
                 As a near-rule: a few changes of x with no change of y k
                 clocks before - a change from nowhere.
        """
        cfg = self.cfg
        gch = {s: self.g(self.chg[s]) for s in self.signals}
        total = sum(t.V.bit_count() for t in self.traces)
        related = {(c["x"], c["y"]) for c in self.found["past"]}
        for x in sigs:
            if self.is_input(x) or self.changes(x) < cfg["min_changes"]:
                continue
            gx = gch[x]
            found, near = [], []
            for y in self.signals:
                if y == x or y in self.canon or (x, y) in related or not 0 < self.changes(y) <= total / 2:
                    continue
                for k in range(cfg["max_delay"] + 1):
                    ok = self.GP
                    for j in range(1, k + 1):
                        ok &= self.GP << j
                    miss = gx & ok & ~(gch[y] << k)
                    if not miss:
                        both = (gch[y] << k) & ok & ~gx
                        found.append((k, self.changes(y), y, not both))
                        break
                    if miss.bit_count() <= cfg["near_max_breaks"] and not any(n[0] == y for n in near):
                        # since also: the smallest lag k at which only a few changes of x have no change of y
                        # k clocks before (it was k 0 only)
                        near.append((y, miss, k))
            found.sort(key=lambda r: (r[0], r[1], r[2]))
            for k, _, y, iff in found[:cfg["max_causes"]]:
                self.emit("change_follows", {"x": x, "y": y, "delay": k, "iff": iff, "signals": [x, y]}, {},
                          self.changes(x))
            if len(found) > cfg["max_causes"]:
                self.drop("a cause past max_causes", len(found) - cfg["max_causes"])
            if not found:
                near.sort(key=lambda r: (r[1].bit_count(), r[2], self.changes(r[0]), r[0]))
                for y, miss, k in near[:1]:
                    self.emit("change_follows", {"x": x, "y": y, "delay": k, "iff": False, "signals": [x, y]},
                              self.split(miss), self.changes(x), at=1)

    def after_reset_rules(self, lits):

        """
        Purpose: Since: after_reset - a literal on a signal that is not an
                 input holds on the first N clocks after every reset
                 release (N the shortest such run over every run of counted
                 clocks that a reset started, at least 2): what a block
                 shows while it starts up (an output held low, a count at
                 0). Listed when at least min_changes reset releases were
                 seen and the literal does not hold on every clock; not
                 drafted past 16 clocks.
        """
        cfg = self.cfg
        got = []
        for a in lits:
            if self.is_input(a.signal) or self.density(a) > 0.9 or a.key in self.sticky_keys:
                continue
            runs = []
            for t in self.traces:
                fl = a.lists[t.name]
                for lo, hi in t.segments:
                    if not t.after_reset[lo]:
                        continue
                    i = lo
                    while i <= hi and fl[i]:
                        i += 1
                    runs.append(i - lo)
            if len(runs) >= cfg["min_changes"] and min(runs) >= 2:
                got.append((a, min(runs), len(runs)))
        # one implied by another listed for as long - (v < P) after (v < P - 1), or !y after a state
        # that implies !y - is the weaker and is left out
        imp = self.imp | self.simp
        for a, d, n in got:
            if self.roles.get(a.signal) != "output" and any(o is not a and (o.key, a.key) in imp and od >= d and not (od == d and (a.key, o.key) in imp
                                                                                 and o.key > a.key)
                   for o, od, _ in got):
                self.drop("a weaker startup rule than a listed one")
                continue
            self.emit("after_reset", {"a": a, "signals": [a.signal], "delay": d, "releases": n}, {}, n)

    def definitions(self):

        """
        Purpose: Since: for a signal the checker has no port for (and no
                 registered-copy restatement), a definition as a function of
                 one to three signals the checker can see, on the same clock:
                 x == f(v1, v2, v3), each v a 1-bit signal or a vector of at
                 most max_state_values values, the smallest set that
                 determines x on every counted clock (the first such set in
                 signal order). f is written as a cover of the value
                 combinations seen - each cube grown against the
                 combinations that give another value, so a combination the
                 traces never reached is a don't-care - or, for a vector, a
                 chain of ? : over its values. Kept in self.defs: every
                 other rule over x is then drafted with (f) in x's place
                 (restated: x defined as ...), so it can become a property
                 over the checker's ports; the definition holds only on the
                 combinations the traces reached, which its note says.
        """
        cfg = self.cfg
        vis = self.view["signals"]
        self.defs = {}
        cand_vars = []
        for v in self.signals:
            if v not in vis or v in self.canon:
                continue
            vals = sorted(set(self.counted(v)))
            if 1 < len(vals) <= cfg["max_state_values"]:
                cand_vars.append((v, {k: self.g({t.name: bits([q == k for q in t.values[v]]) & t.V
                                                 for t in self.traces}) for k in vals}))
        from itertools import combinations, product
        for x in self.signals:
            if x in vis or x in self.canon or x in getattr(self, "restate", {}) or self.is_input(x) or \
                    x in getattr(self, "restate_edge", {}):
                continue
            xv = sorted(set(self.counted(x)))
            if not 1 < len(xv) <= cfg["max_state_values"] or self.changes(x) < cfg["min_changes"]:
                continue
            # - since: a value per trace, so a signal that takes a parameter's value in each build (target_clks
            # is ASSERT_CLKS in one build and 8 in another) is still a function: each combination's value is a
            # number the same in every trace, or a parameter it follows in every trace that reached it
            xm = {k: self.g({t.name: bits([q == k for q in t.values[x]]) & t.V for t in self.traces}) for k in xv}
            spans = [((1 << (t.n + 1)) - 1) << self.off[t.name] for t in self.traces]
            pool = [cv for cv in cand_vars if cv[0] != x]
            found = None

            def token(cm):

                """Purpose: The value x takes on the clocks of cm: a number, ("P", names), or None when not one."""
                per = {}
                for t, sp in zip(self.traces, spans):
                    part = cm & sp
                    if not part:
                        continue
                    hit = [k for k in xv if xm[k] & part == part]
                    if not hit:
                        return None
                    per[t.name] = hit[0]
                if len(set(per.values())) == 1:
                    return list(per.values())[0]
                nm = [n for n in self.consts if all(tt.params.get(n) == per[tt.name] for tt in self.traces
                                                    if tt.name in per)]
                nm.sort(key=lambda n: (self.roles.get(n) != "parameter", n))
                return ("P", tuple(nm)) if nm else None

            for size in (1, 2, 3, 4) if sum(len(cv[1]) for cv in pool) <= 40 else (1, 2, 3):
                for subset in combinations(pool, size):
                    table, ok = {}, True
                    for combo in product(*[sorted(cv[1].items()) for cv in subset]):
                        cm = self.GV
                        for _, m in combo:
                            cm &= m
                            if not cm:
                                break
                        if not cm:
                            continue
                        tok = token(cm)
                        if tok is None:
                            ok = False
                            break
                        table[tuple(k for k, _ in combo)] = (tok, cm.bit_count())
                    if ok and len({v for v, _ in table.values()}) > 1:
                        found = (subset, table)
                        break
                if found:
                    break
            if not found:
                continue
            subset, table = found
            xv = sorted({v for v, _ in table.values()}, key=lambda v: (isinstance(v, tuple), str(v)))
            names = [cv[0] for cv in subset]
            cover = {}
            for k in xv:
                on = [c for c, (v, _) in table.items() if v == k]
                off = [c for c, (v, _) in table.items() if v != k]
                cubes = []
                for c in on:
                    cube = list(c)
                    for i in range(len(cube)):
                        trial = cube[:i] + [None] + cube[i + 1:]
                        if not any(all(t is None or t == o for t, o in zip(trial, oc)) for oc in off):
                            cube = trial
                    if cube not in cubes:
                        cubes.append(cube)
                cubes = [cb for cb in cubes if not any(o is not cb and o != cb and all(p is None or p == q for p, q
                                                                                         in zip(o, cb)) for o in cubes)]
                cover[k] = cubes
            size_ = sum(sum(t is not None for t in cb) for cbs in cover.values() for cb in cbs)
            if size_ > 8 * len(xv):
                self.drop("a definition too large to restate with")
                continue
            self.defs[x] = {"vars": names, "cover": cover, "values": xv, "default": max(
                xv, key=lambda k: (sum(n for c, (v, n) in table.items() if v == k), str(k))),
                "support": sum(n for _, n in table.values()), "combos": len(table)}

    def rtl_definitions(self):

        """
        Purpose: Since: for a signal the checker has no port for and that
                 Miner.definitions() could not define - a register or a
                 combination over a signal of more than max_state_values
                 values (a count, a fault register) - its definition from
                 the RTL: the assign or always_comb expression that gives it
                 on the same clock, or the always_ff next value that gives
                 it one clock later (restated as $past of the expression).
                 A name the checker cannot see inside it is replaced by its
                 own RTL definition (three levels deep at most); a parameter
                 the checker has no name for is written as its value when
                 every trace was built with the same one. The definition is
                 kept only when it gives the signal's value on every counted
                 clock (every counted pair, for a next value) of every trace
                 - the RTL read, then confirmed on the traces.
        """
        vis = self.view["signals"]
        sigs = set(self.signals) | set(self.aliases)
        self.rtl_alt = {}
        for x in self.signals:
            # (a signal a port shows one clock later - next_state in state_out - keeps that restatement: it reads
            # the DUT's register, where the RTL's own expression in its place would only restate the RTL)
            if x in vis or x in self.canon or x in self.defs or self.is_input(x) or x in self.width_varies or \
                    x in getattr(self, "future", {}):
                continue
            # - since also: a signal already restated through a register (a copy, an edge detect) gets its
            # same-clock RTL definition kept apart (self.rtl_alt), for a draft whose restatement the checker
            # has no out-of-reset guard for (record())
            alt = x in getattr(self, "restate", {}) or x in getattr(self, "restate_edge", {})
            past = x not in self.rtl_comb and x in self.rtl_ff
            if not past and x not in self.rtl_comb:
                continue
            e = self.rtl_ff[x][0] if past else self.rtl_comb[x]
            # names the checker cannot see, replaced by their own same-clock definitions
            for _ in range(3):
                ids = set()
                IM.ids_of(e, ids)
                hidden = {n for n in ids if n in sigs and self.aliases.get(n, n) not in vis and n not in vis}
                if not hidden or not all(n in self.rtl_comb and n != x for n in hidden):
                    break
                e = IM.subst(e, {n: self.rtl_comb[n] for n in hidden})
            # (a name the VCD shows as another's alias - state beside state_out - is read as the one kept)
            e = IM.subst(e, {a: ("id", b) for a, b in self.aliases.items()})
            ids = set()
            IM.ids_of(e, ids)
            if past and x in ids:
                continue
            vars_, consts, ok = [], {}, True
            for n in sorted(ids):
                if n in sigs and (n in vis or self.aliases.get(n, n) in vis):
                    vars_.append(n)
                elif n in self.view["params"]:
                    consts[n] = self.view["params"][n]
                elif n in self.rtl_enums and n in self.rtl_enum_pkg:
                    consts[n] = f"{self.rtl_enum_pkg[n]}::{n}"
                elif n in self.rtl_enums:
                    consts[n] = str(self.rtl_enums[n])
                elif all(n in t.params for t in self.traces) and len({t.params[n] for t in self.traces}) == 1:
                    consts[n] = str(self.traces[0].params[n])
                else:
                    ok = False
                    break
            if not ok or not vars_ or re.search(r"'\$", repr(e)):
                continue
            if not self.rtl_confirmed(x, e, past):
                self.drop("an RTL definition the traces do not confirm")
                continue
            n = sum((t.P if past else t.V).bit_count() for t in self.traces)
            d = {"vars": vars_, "expr": e, "consts": consts, "past": past, "support": n, "combos": None, "from": "rtl"}
            if alt:
                if not past:
                    self.rtl_alt[x] = d
                continue
            self.defs[x] = d

    def impossible(self, conds):

        """
        Purpose: Since: True when the values given ([(signal, value)], on one
                 clock) cannot hold together by the RTL's own same-clock
                 definitions (assign, always_comb), in every build the
                 traces were made with - proved over every value of every
                 other signal (implied.py's prover); False when any build
                 allows them or a definition cannot be read.
        """
        for t in self.traces:
            consts = dict(self.rtl_enums)
            consts.update(t.params)
            widths = {s: t.widths.get(s, self.widths[s]) for s in self.signals}
            for a, b in self.aliases.items():
                widths.setdefault(a, widths.get(b, 1))
            try:
                mdl = IM.finish(IM.Model(consts, widths, {}, {}, {}, None), {},
                                {n: e for n, e in self.rtl_comb.items() if n in widths}, {}, {})
                P = IM.Prover(mdl, 100000)
                f = 1
                for s_, v in conds:
                    f = P.b.AND(f, P.truth(("bin", "==", ("id", s_), ("num", v, max(widths[s_], 1), False)), 0))
            except (IM.Unsupported, IM.Budget, KeyError, IndexError, TypeError):
                return False
            if f != 0:
                return False
        return True

    def rtl_confirmed(self, x, e, past):

        """Purpose: Since: True when the RTL expression e gives x on every counted clock (pair) of every trace."""
        for t in self.traces:
            consts = dict(self.rtl_enums)
            consts.update(t.params)
            widths = {s: t.widths.get(s, self.widths[s]) for s in self.signals}
            for a, b in self.aliases.items():
                widths[a] = widths.get(b, self.widths.get(b, 1))
            vals = {s: t.values[self.aliases.get(s, s)] for s in widths}
            valid = t.valid
            S = IM.Sampled(widths, consts, lambda nm, i: vals[nm][i] if valid[i] else None)
            mask = t.P if past else t.V
            xv, w = t.values[x], widths[x]
            try:
                for i in positions(mask):
                    v = S.val(e, i, w, False)
                    if v is None or v != xv[i + 1 if past else i]:
                        return False
            except (IM.Unsupported, KeyError, IndexError, TypeError):
                return False
        return True

    def def_text(self, x, names, d=None):

        """Purpose: A definition of self.defs as an expression in the names given (DUT or checker names)."""
        # (since: d, when given, is the definition to write - one of self.rtl_alt)
        d = d or self.defs[x]
        # since: a definition read from the RTL is its own expression, renamed
        if "expr" in d:
            ren = dict(d["consts"])
            ren.update({v: names.get(v, v) for v in d["vars"]})
            txt = expr_text(d["expr"], ren)
            if self.widths[x] > 1:
                txt = f"{self.widths[x]}'({txt})"
            return f"$past({txt})" if d.get("past") else f"({txt})"

        def cube_text(cb):

            """Purpose: One cube: the conjunction of its fixed variables."""
            terms = []
            for v, val in zip(d["vars"], cb):
                if val is None:
                    continue
                nm = names.get(v, v)
                terms.append((nm if val else f"!{nm}") if self.widths[v] == 1 else f"({nm} == {number(self, v, val)})")
            return " && ".join(terms) or "1'b1"

        def cover_text(cbs):

            """Purpose: A cover: the disjunction of its cubes."""
            parts = [cube_text(cb) for cb in cbs]
            return parts[0] if len(parts) == 1 else " || ".join(f"({p})" if "&&" in p else p for p in parts)

        if self.widths[x] == 1:
            on, off = d["cover"].get(1, []), d["cover"].get(0, [])
            lits_in = lambda cbs: sum(sum(t is not None for t in cb) for cb in cbs)  # noqa: E731
            if lits_in(off) < lits_in(on):
                txt = cover_text(off)
                return f"!({txt})"
            return f"({cover_text(on)})"
        params = self.view["params"] if names else {}
        val = lambda k: (pick_name(list(k[1]), params) if isinstance(k, tuple)  # noqa: E731
                         else number(self, x, k))
        out = val(d["default"])
        for k in reversed([k for k in d["values"] if k != d["default"]]):
            out = f"({cover_text(d['cover'][k])}) ? {val(k)} : {out}"
        return f"({out})"

    def count_conditions(self, lits):

        """
        Purpose: Since: cond_step - the condition under which a vector that is
                 not an input counts: L |=> x == $past(x) + 1, L a literal on
                 another signal or the conjunction of two, on every counted
                 pair of clocks where L holds. The most frequent max_causes
                 conditions per vector are listed, not one that implies a
                 listed one; their clocks (self.counted_by) let triples() drop
                 the per-value steps they already say.
        """
        cfg = self.cfg
        self.counted_by = {}
        conds = [y for y in lits if y.kind in ("bit", "nbit", "eq") and self.fires(y) >= cfg["min_support"]]
        for x in self.signals:
            if self.widths[x] < 2 or self.is_input(x) or x in self.canon or self.changes(x) < cfg["min_changes"]:
                continue
            inc = self.g({t.name: mask_sum(i for i in positions(t.P) if t.values[x][i + 1] is not None and
                                      t.values[x][i] is not None and t.values[x][i + 1] == t.values[x][i] + 1)
                          for t in self.traces})
            if inc.bit_count() < cfg["min_support"]:
                continue
            mine_ = [y for y in conds if y.signal != x]
            options = [(y.g & self.GP, y) for y in mine_]
            for i, a in enumerate(mine_):
                for b in mine_[i + 1:]:
                    if a.signal != b.signal:
                        ab = a.g & b.g & self.GP
                        if ab.bit_count() >= cfg["min_support"] and ab != a.g & self.GP and ab != b.g & self.GP:
                            options.append((ab, (a, b)))
            ok = [(m_, y) for m_, y in options if m_ and not m_ & ~inc]
            # - a count that also clears under its condition (at its bound) counts "or clears" there; such a
            # rule does not stand in for the per-value steps
            clr = self.g({t.name: mask_sum(i for i in positions(t.P) if t.values[x][i + 1] == 0)
                          for t in self.traces})
            okc = [] if ok else [(m_, y) for m_, y in options if m_ and not m_ & ~(inc | clr) and
                                 (m_ & clr).bit_count() >= cfg["min_support"] and
                                 (m_ & inc).bit_count() >= cfg["min_support"]]
            okc.sort(key=lambda r: (-r[0].bit_count(), isinstance(r[1], tuple),
                                    r[1].key if not isinstance(r[1], tuple) else r[1][0].key + r[1][1].key))
            for m_, y in okc[:1]:
                cond = Conj(y[0], y[1], self.traces) if isinstance(y, tuple) else y
                sig = [x] + ([y[0].signal, y[1].signal] if isinstance(y, tuple) else [y.signal])
                self.emit("cond_step", {"x": x, "a": cond, "signals": sig, "or_clear": True}, {}, m_.bit_count())
            ok.sort(key=lambda r: (-r[0].bit_count(), isinstance(r[1], tuple),
                                   r[1].key if not isinstance(r[1], tuple) else r[1][0].key + r[1][1].key))
            kept = []
            for m_, y in ok:
                if any(not m_ & ~km for km, _ in kept):
                    continue
                if len(kept) >= cfg["max_causes"]:
                    self.drop("a cause past max_causes")
                    continue
                kept.append((m_, y))
                cond = Conj(y[0], y[1], self.traces) if isinstance(y, tuple) else y
                sig = [x] + ([y[0].signal, y[1].signal] if isinstance(y, tuple) else [y.signal])
                self.emit("cond_step", {"x": x, "a": cond, "signals": sig}, {}, m_.bit_count())
            if kept:
                cov = 0
                for km, _ in kept:
                    cov |= km
                self.counted_by[x] = cov

    def triples(self, lits):

        """
        Purpose: Since: rules over three signals - implies_and, a && b -> c
                 on the same clock, and next_and, a && b |=> c - where
                 neither a nor b alone gives c (a pair rule says the rest).
                 a and b are literals on different signals with a && b
                 holding on at least min_support clocks and on fewer clocks
                 than either alone; c is not an input's literal. For
                 implies_and, c is on a third signal, and one rule is listed
                 per clause (a && b -> c and its contrapositive a && !c ->
                 !b are one rule); for next_and c may be on a's or b's
                 signal (a state's successor under a condition). The most
                 supported max_triples of each are listed, a consequent the
                 checker can see and an output first; the rest are counted.
        """
        cfg = self.cfg
        imp = self.imp | self.simp
        vis = self.view["signals"]
        conds = [x for x in lits if x.kind in ("bit", "nbit", "eq")]
        # of literals that are the same condition (each implies the other: ss_active and (state == RUN)), only
        # one stands in a three-signal rule - the one the checker can see, a 1-bit one, the first by key
        pref = lambda x: (x.signal not in vis, x.kind not in ("bit", "nbit"), x.key)  # noqa: E731
        rep = {}
        for x in sorted(conds, key=pref):
            if x.key not in rep:
                for y in conds:
                    if y.key not in rep and (y.key == x.key or self.equivalent(x, y)):
                        rep[y.key] = x.key
        conds = [x for x in conds if rep[x.key] == x.key]
        # not a registered copy of an input (it is the input a clock late - a rule over it is the stimulus's),
        # nor a value of a wide input vector (a data or configuration word: which value a rule holds for is
        # the stimulus's choice); an input's copy is no consequent either
        copies = {c["x"] for c in self.found["past"] if c["kind"] == "copy" and self.is_input(c["y"])}
        fam = set().union(*self.family.values()) if self.family else set()
        # nor a signal defined over the checker's ports (definitions()): a rule over it is a rule over those
        conds = [x for x in conds if x.signal not in copies and x.signal not in self.defs and
                 not (x.kind == "eq" and self.is_input(x.signal) and self.widths[x.signal] > 4)]
        outs = sorted([x for x in conds if not self.is_input(x.signal) and x.signal not in fam],
                      key=lambda x: (x.signal not in vis, self.roles.get(x.signal) != "output", x.key))
        nk = lambda x: neg(x) or "~" + x.key  # noqa: E731
        got = {"implies_and": [], "next_and": []}
        # since: near-rules too - a three-signal rule broken on a few clocks, where no pair rule (exact or
        # near) already gives c: a change that should not have happened under a condition
        nearg = {"implies_and": [], "next_and": []}
        kmax = cfg["near_max_breaks"]
        seen = set()
        for i, a in enumerate(conds):
            for b in conds[i + 1:]:
                if a.signal == b.signal:
                    continue
                ab = a.g & b.g
                n = ab.bit_count()
                if n < cfg["min_support"] or ab == a.g or ab == b.g:
                    continue
                abp = ab & self.GP
                np_ = abp.bit_count()
                for c in outs:
                    if c.signal not in (a.signal, b.signal) and (a.key, c.key) not in imp and (b.key, c.key) not in imp:
                        miss = ab & ~c.g
                        if not miss:
                            clause = frozenset((nk(a), nk(b), c.key))
                            if clause not in seen:
                                seen.add(clause)
                                got["implies_and"].append((a, b, c, n))
                        elif kmax and n >= cfg["near_min_support"] and miss.bit_count() <= kmax and \
                                (a.key, c.key) not in self.near_imp and (b.key, c.key) not in self.near_imp:
                            clause = frozenset((nk(a), nk(b), c.key, "near"))
                            if clause not in seen:
                                seen.add(clause)
                                nearg["implies_and"].append((a, b, c, n, miss, 0))
                    if np_ >= cfg["min_support"] and c.key not in (a.key, b.key) and \
                            (a.key, c.key) not in self.nxt and (b.key, c.key) not in self.nxt and \
                            not ((a.key, c.key) in imp or (b.key, c.key) in imp) and \
                            not (c.signal not in (a.signal, b.signal) and not ab & ~c.g and c.key in self.sticky_keys):
                        miss = abp & ~(c.g >> 1)
                        step = c.kind == "eq" and any(o.kind == "eq" and o.signal == c.signal and
                                                      o.value is not None and c.value == o.value + 1
                                                      for o in (a, b))
                        if not miss and step and not abp & ~self.counted_by.get(c.signal, 0):
                            self.drop("a count's step already said by a cond_step rule")
                        elif not miss:
                            got["next_and"].append((a, b, c, np_))
                        elif kmax and np_ >= cfg["near_min_support"] and miss.bit_count() <= kmax and \
                                (a.key, c.key) not in self.near_nxt and (b.key, c.key) not in self.near_nxt:
                            nearg["next_and"].append((a, b, c, np_, miss, 1))
        for tmpl, rows in nearg.items():
            rows.sort(key=lambda r: (r[4].bit_count(), -r[3], r[0].key, r[1].key, r[2].key))
            for a, b, c, n, miss, at in rows[:cfg["max_triples"]]:
                sig = [a.signal, b.signal] + ([c.signal] if c.signal not in (a.signal, b.signal) else [])
                self.emit(tmpl, {"a": Conj(a, b, self.traces), "b": c, "signals": sig}, self.split(miss), n, at=at)
        for tmpl, rows in got.items():
            # one rule for a family: a && (v == S) -> c for two or more values S of one vector is listed once,
            # as a && (v inside {...}) -> c
            fams = {}
            for r in rows:
                for o, v in ((r[0], r[1]), (r[1], r[0])):
                    if v.kind == "eq" and not v.names:
                        fams.setdefault((o.key, v.signal, r[2].key), []).append((r, o, v))
            merged, done = [], set()
            for key, items in sorted(fams.items()):
                vals = sorted({v.value for _, _, v in items})
                if len(vals) < 2 or any(id(r) in done for r, _, _ in items):
                    continue
                for r, _, _ in items:
                    done.add(id(r))
                o, v = items[0][1], items[0][2]
                inset = InSet(v.signal, vals, [x for _, _, x in items], self.traces,
                              None if v.signal in self.width_varies else self.widths[v.signal])
                merged.append((o, inset, items[0][0][2], sum(r[3] for r, _, _ in items)))
                self.drop("a three-signal rule merged into one over a set of values", len(items) - 1)
            rows = [r for r in rows if id(r) not in done] + merged
            # the rules the checker can see all three signals of first, then a consequent it sees, an output,
            # taking each consequent's best in turn so one consequent does not fill the list
            rank = {x.key: k for k, x in enumerate(outs)}
            rows.sort(key=lambda r: (sum(x.signal not in vis for x in r[:3]), rank[r[2].key], -r[3], r[0].key,
                                     r[1].key))
            turn, seen_c = {}, {}
            for r in rows:
                grp = (sum(x.signal not in vis for x in r[:3]), r[2].key)
                turn[id(r)] = seen_c.get(grp, 0)
                seen_c[grp] = turn[id(r)] + 1
            rows.sort(key=lambda r: (sum(x.signal not in vis for x in r[:3]), turn[id(r)], rank[r[2].key], -r[3],
                                     r[0].key, r[1].key))
            for k, (a, b, c, n) in enumerate(rows):
                if k >= cfg["max_triples"]:
                    self.drop(f"a three-signal rule past max_triples ({tmpl})")
                    continue
                conj = Conj(a, b, self.traces)
                sig = [a.signal, b.signal] + ([c.signal] if c.signal not in (a.signal, b.signal) else [])
                self.emit(tmpl, {"a": conj, "b": c, "signals": sig}, {}, n)

    def waits(self, a, b):

        """
        Purpose: For every clock where a holds, the wait to the first later
                 clock where b holds. Returns (waits, open, late): waits as
                 {trace: [(clock, wait)]} for every wait that ended inside
                 the run of counted clocks it started in; open, the count of
                 waits the trace ended before; a wait cut by the reset is
                 dropped, as `disable iff` drops it.
        """
        # since: from the clocks where each literal holds and where the trace is not counted, each listed
        # once and kept (on the literal and the trace), with a binary search for the next b and the next
        # uncounted clock after each a - the same waits as one pass over every clock per pair, which over
        # every pair of a module with many literals and a million clocks ran for hours
        def held(lit, t):
            kept = lit.__dict__.setdefault("_held", {})
            if t.name not in kept:
                # since: as an array of machine integers, a fifth of a list's memory (pmic_top's five million
                # clocks)
                kept[t.name] = array.array("q", (i for i, f in enumerate(lit.lists[t.name]) if f))
            return kept[t.name]

        out, open_ = {}, 0
        for t in self.traces:
            bpos = held(b, t)
            if "_uncounted" not in t.__dict__:
                t._uncounted = array.array("q", (i for i, ok in enumerate(t.valid) if not ok))
            gaps = t._uncounted
            nb, ng = len(bpos), len(gaps)
            ws = []
            for i in held(a, t):
                k = bisect.bisect_right(bpos, i)
                g = bisect.bisect_right(gaps, i)
                j = bpos[k] if k < nb else None
                e = gaps[g] if g < ng else None
                if j is not None and (e is None or j < e):
                    ws.append((i, j - i))
                elif e is None:
                    open_ += 1
            out[t.name] = ws
        return out, open_

    def bounded(self, lits):

        """
        Purpose: Response shapes between a literal a and a later literal b,
                 both true on at most max_density of the counted clocks, b's
                 signal not an input and not a's:
                   bounded_response  a |-> ##[1:N] b, N the longest wait
                                     seen, 2 <= N <= max_delay (the loosest
                                     bound the traces allow)
                   not_before        b never within the first N-1 clocks
                                     after a, N the shortest wait seen, when
                                     it is 2 or more (the tightest), listed
                                     only beside a bounded_response of the
                                     same pair: together the window
                   eventually        every a was followed by b before the
                                     reset or the trace's end, though some
                                     waits ran past max_delay; the longest
                                     wait is given. Not for a b of an
                                     input's family (an input's copy or
                                     edge: the stimulus decides when it
                                     comes)
                 Each clock where a holds starts a wait that ends at the
                 first later clock where b holds; a wait cut by the reset is
                 dropped, as `disable iff` drops it; a wait still open at the
                 end of a trace is counted as open, and a rule with open
                 waits is still listed (the trace ended, the design did not
                 break it), with the count. As a near-rule: a few waits ran
                 past max_delay while the rest did not.
        """
        cfg = self.cfg
        cand = [lit for lit in lits if 0 < self.density(lit) <= cfg["max_density"]]
        cap = 16 * cfg["near_max_breaks"]
        imp = self.imp | self.simp
        # since: how long b can be absent from any clock at all - the longest wait to b from every counted
        # clock (b's recurrence). A response a |-> ##[1:N] b with N at least that long says nothing of a: b
        # comes within N clocks whatever happened (a free-running timebase answers every antecedent), so it
        # is dropped and b's recurrence is listed once instead (recurs)
        anyclock = Literal("1", "true")
        anyclock.lists = {t.name: list(t.valid) for t in self.traces}
        self.recur = {}
        for b in cand:
            if self.is_input(b.signal):
                continue
            ws, _ = self.waits(anyclock, b)
            flat = [w for v in ws.values() for _, w in v]
            if len(flat) >= cfg["min_support"]:
                self.recur[b.key] = max(flat)
                if 2 <= max(flat) <= cfg["max_delay"]:
                    self.emit("recurs", {"b": b, "signals": [b.signal], "delay": max(flat)}, {}, len(flat))
        for a in cand:
            for b in cand:
                if a.signal == b.signal or self.is_input(b.signal):
                    continue
                if (a.key, b.key) in imp or (a.key, b.key) in self.nxt:
                    continue
                ws, open_ = self.waits(a, b)
                flat = [w for v in ws.values() for _, w in v]
                short = [w for w in flat if w <= cfg["max_delay"]] or flat
                if flat and self.recur.get(b.key, 1 << 30) <= max(short):
                    self.drop("a response whose consequent recurs within the bound on its own (the antecedent "
                              "plays no part)")
                    continue
                if len(flat) < cfg["min_support"]:
                    continue
                late = {t.name: mask_sum((i + cfg["max_delay"]) for i, w in ws[t.name] if w > cfg["max_delay"])
                        for t in self.traces}
                nlate = popcount(late)
                within = [w for w in flat if w <= cfg["max_delay"]]
                rec = {"a": a, "b": b, "signals": [a.signal, b.signal], "open": open_,
                       "median": sorted(flat)[len(flat) // 2]}
                got = None
                if not nlate:
                    if max(flat) >= 2:
                        got = self.emit("bounded_response", dict(rec, delay=max(flat)), {}, len(flat))
                elif nlate <= cap and within and max(within) >= 2:
                    self.emit("bounded_response", dict(rec, delay=max(within)), late, len(flat))
                elif nlate > cap and not open_ and a.kind != "nbit" and b.kind != "nbit" and \
                        not any(b.signal in f for f in self.family.values()) and self.density(b) <= 0.1:
                    # every a met its b, some long after: eventually
                    # - since: not from a configuration input held at a value for long stretches: every clock
                    # of the stretch starts a wait, and the response is the design's ordinary progress, not a's
                    # doing
                    runs = sum(1 for t in self.traces for i in range(t.n) if a.lists[t.name][i] and
                               (i == 0 or not a.lists[t.name][i - 1])) if self.is_input(a.signal) else 0
                    if runs and self.fires(a) / runs > cfg["max_delay"]:
                        self.drop("an eventually rule from a configuration input's level")
                        continue
                    self.emit("eventually", dict(rec, delay=max(flat)), {}, len(flat), near=False)
                if got == "rule" and min(flat) >= 2 and (a.key, neg(b) or "") not in imp:
                    self.emit("not_before", dict(rec, delay=min(flat)), {}, len(flat), near=False)

    def stability(self, sigs, lits):

        """
        Purpose: sticky (a literal that, once true, stays true until reset),
                 changes_only_when (x changes only on the clock after y) and
                 changes_with (x changes only on a clock where y holds), for
                 signals that are not inputs. Up to max_causes causes are
                 listed for each signal, the rarest first; a cause implied
                 by a listed one is pruned as weaker. As near-rules: a
                 sticky literal that fell a few times out of reset, and a
                 change of x on a few clocks without its usual cause - a
                 change that should not have happened. A near cause is listed
                 only when it is rarer than every exact cause of x.
        """
        cfg = self.cfg
        for a in lits:
            if self.is_input(a.signal):
                continue
            rises = sum(1 for t in self.traces for i in range(t.n - 1)
                        if t.valid[i] and t.valid[i + 1] and not a.lists[t.name][i] and a.lists[t.name][i + 1])
            if not rises:
                continue
            brk = {t.name: a.masks[t.name] & t.P & ~(a.masks[t.name] >> 1) for t in self.traces}
            if a.key in self.sticky_keys:
                if self.fires(a) >= cfg["min_support"]:
                    self.emit("sticky", {"a": a, "signals": [a.signal], "rises": rises}, {}, self.fires(a))
                else:
                    self.drop("below the support threshold")
            elif rises >= cfg["min_changes"]:
                self.emit("sticky", {"a": a, "signals": [a.signal], "rises": rises}, brk, self.fires(a), at=1)
        for x in sigs:
            if self.is_input(x):
                continue
            nch = self.changes(x)
            if nch < cfg["min_changes"]:
                continue
            for tmpl, shift in (("changes_only_when", 0), ("changes_with", 1)):
                causes, nears = [], []
                for y in lits:
                    if y.signal == x or self.density(y) > 0.9:
                        continue
                    brk = {t.name: self.chg[x][t.name] & ~(y.masks[t.name] >> shift) for t in self.traces}
                    nb = popcount(brk)
                    if not nb:
                        causes.append(y)
                    elif nb <= 16 * cfg["near_max_breaks"]:
                        nears.append((y, brk))
                causes.sort(key=lambda y: (self.fires(y), y.key))
                kept = []
                for y in causes:
                    if any(self.implies(k, y) for k in kept):
                        self.drop("a weaker cause of a listed stability rule")
                        continue
                    if len(kept) >= cfg["max_causes"]:
                        self.drop("a cause past max_causes")
                        continue
                    kept.append(y)
                    self.emit(tmpl, {"x": x, "y": y, "signals": [x, y.signal]}, {}, nch)
                rarest = min((self.fires(y) for y in causes), default=None)
                nears.sort(key=lambda p: (popcount(p[1]), self.fires(p[0]), p[0].key))
                listed = 0
                for y, brk in nears:
                    if listed >= cfg["max_causes"] or (rarest is not None and self.fires(y) >= rarest):
                        continue
                    if self.emit(tmpl, {"x": x, "y": y, "signals": [x, y.signal]}, brk, nch, at=1) == "near":
                        listed += 1

    def need_input(self, sigs):

        """
        Purpose: changes_need_input: a signal that is not an input changes
                 only on a clock within D clocks of a change of some input
                 (D the smallest that holds, at most max_delay). A change
                 whose D clocks before are not all counted is not tested. As
                 a near-rule: a few changes with every input quiet for longer
                 than max_delay - a value that moved with nothing to move
                 it.
        """
        cfg = self.cfg
        if not self.inputs:
            return
        ic = {t.name: 0 for t in self.traces}
        for s in self.inputs:
            for t in self.traces:
                ic[t.name] |= self.chg[s][t.name]

        def uncovered(x, d):

            """Purpose: The changes of x with no input change in the d clocks before, and the changes tested."""
            brk, tested = {}, 0
            for t in self.traces:
                cov, ok = 0, t.P
                for k in range(d + 1):
                    cov |= ic[t.name] << k
                    ok &= t.P << k
                ch = self.chg[x][t.name] & ok
                tested += ch.bit_count()
                brk[t.name] = ch & ~cov
            return brk, tested

        for x in sigs:
            if self.is_input(x) or self.changes(x) < cfg["min_changes"]:
                continue
            last, tested_last = uncovered(x, cfg["max_delay"])
            if popcount(last) > 16 * cfg["near_max_breaks"]:
                continue
            for d in range(cfg["max_delay"] + 1):
                brk, tested = uncovered(x, d)
                if popcount(brk) == popcount(last):
                    break
            rec = {"x": x, "signals": [x] + self.inputs, "delay": d, "inputs": list(self.inputs)}
            self.emit("changes_need_input", rec, brk if popcount(brk) else {}, tested, at=1)

    def counters(self, sigs):

        """
        Purpose: counter_step: every step of a vector is one of the steps
                 the counter takes - hold, +1 (wrapping), -1, clear to 0 -
                 the set seen, with +1 or -1 seen at least min_support times.
                 counter_bound: a counting vector that reaches its largest
                 value (a parameter where one names it) and, from there,
                 only holds or clears - it saturates. As near-rules: a few
                 steps outside the usual set (a step of more than one, a
                 load), and a few steps out of the bound other than hold or
                 clear.
                 Since: from its bound it may also return to its smallest
                 value (a step there is no break), and how it leaves tells
                 a saturating count from a wrapping one (bound_kind()): one
                 that holds at the bound on a clock where it would
                 otherwise have counted saturates; one that leaves the
                 bound for 0 or its least value on every such clock - or
                 steps past an all-ones bound to 0 by +1 - wraps.
        """
        cfg = self.cfg
        cap = 16 * cfg["near_max_breaks"]
        for s in sigs:
            if self.widths[s] < 2 or self.is_input(s):
                continue
            kinds = {"hold": 0, "inc": 0, "dec": 0, "clear": 0}
            steps = {}
            odd = {t.name: [] for t in self.traces}
            his = {t.name: max([v for v, ok in zip(t.values[s], t.valid) if ok], default=None) for t in self.traces}
            los = {t.name: min([v for v, ok in zip(t.values[s], t.valid) if ok], default=None) for t in self.traces}
            from_hi = {}
            for t in self.traces:
                vals, w = t.values[s], t.widths[s]
                for i in positions(t.P):
                    a, b = vals[i], vals[i + 1]
                    if a == his[t.name]:
                        k = "hold" if b == a else "clear" if b == 0 else "low" if b == los[t.name] else "other"
                        from_hi.setdefault(k, []).append((t.name, i))
                    if b == a:
                        k = "hold"
                    elif b == (a + 1) % (1 << w):
                        k = "inc"
                    elif b == 0:
                        k = "clear"
                    elif b == (a - 1) % (1 << w):
                        k = "dec"
                    else:
                        odd[t.name].append(i)
                        continue
                    kinds[k] += 1
                    steps.setdefault(k, []).append((t.name, i))
            if sum(map(len, odd.values())) > cap:
                continue
            move = max(kinds["inc"], kinds["dec"])
            if move < cfg["min_support"]:
                continue
            # a rare kind of step (a few -1 in an up counter) is an anomaly, not part of the set
            rare = [k for k in ("inc", "dec", "clear") if 0 < kinds[k] <= cfg["near_max_breaks"]
                    and kinds[k] * 50 < move]
            brk = {t.name: mask_sum(p for p in odd[t.name]) for t in self.traces}
            for k in rare:
                for tn, i in steps[k]:
                    brk[tn] |= 1 << i
                kinds[k] = 0
            self.emit("counter_step", {"signals": [s], "steps": dict(kinds)}, brk, move, at=1)
            if kinds["inc"] < cfg["min_support"] or all(his[t.name] == (1 << t.widths[s]) - 1 for t in self.traces):
                continue
            held = len(from_hi.get("hold", []))
            other = from_hi.get("other", [])
            names = self.const_names(his, [s])
            bad = {t.name: mask_sum(i for tn, i in other if tn == t.name) for t in self.traces}
            if held >= cfg["min_support"]:
                low = {t.name: los[t.name] for t in self.traces if los[t.name]}
                rec = {"signals": [s], "value": max(v for v in his.values() if v is not None), "names": names,
                       "per_trace": his, "held": held, "cleared": len(from_hi.get("clear", [])),
                       "returned": len(from_hi.get("low", []))}
                if rec["returned"]:
                    rec["low"] = max(low.values())
                    rec["low_names"] = self.const_names({t.name: los[t.name] for t in self.traces}, [s])
                rec["bound_kind"] = self.bound_kind(s, steps.get("inc", []), his, from_hi)
                self.emit("counter_bound", rec, bad, held, at=1)

    def bound_kind(self, s, incs, his, from_hi):

        """
        Purpose: How a count leaves its largest value: "wrap", "saturate" or
                 "bound" (the traces cannot tell). The clocks it counted on
                 are its +1 steps; the conditions true on every one of them
                 (1-bit signals at a value) are its count condition. At the
                 bound, a clock with the count condition that holds is a
                 saturation; one that goes to 0 or the least value is a wrap.
                 With no such clock, or both, a leave from an all-ones bound
                 to 0 is the +1 overflow, a wrap; anything else is "bound".
        """
        by = {t.name: t for t in self.traces}
        ones = [x for x in self.signals if self.widths[x] == 1 and x != s]
        cond = []
        for x in ones:
            for v in (0, 1):
                if incs and all(by[tn].values[x][i] == v for tn, i in incs):
                    cond.append((x, v))
        sat = wrap = 0
        if cond:
            for k, n in (("hold", "sat"), ("clear", "wrap"), ("low", "wrap")):
                hits = sum(1 for tn, i in from_hi.get(k, []) if all(by[tn].values[x][i] == v for x, v in cond))
                if n == "sat":
                    sat += hits
                else:
                    wrap += hits
        if wrap and not sat:
            return "wrap"
        if sat and not wrap:
            return "saturate"
        full = from_hi.get("clear") and all(his[tn] == (1 << by[tn].widths[s]) - 1 for tn, _ in from_hi["clear"])
        return "wrap" if full and not from_hi.get("low") else "bound"

    def transitions(self, sigs):

        """
        Purpose: transitions: a state register (quality.state_registers: an
                 enum, a signal named as a state, or a small register that is
                 not a counter) moves only along the steps the traces show.
                 Since, only quality.state_registers' state machines are
                 read: an enum, a signal assigned the module's localparams,
                 or one named as a state - never a register found only by
                 its size. Listed when it moved at least min_changes times along at
                 most 16 steps. As a near-rule, one per step: a step seen on
                 only a few occasions, among many - each occasion a break of
                 "the register never makes that step".
        """
        cfg = self.cfg
        counters = {c["signals"][0] for c in self.found["counter_step"] + self.near["counter_step"]}
        for reg in self.states:
            s = reg["name"]
            if s not in sigs or s in counters:
                continue
            steps = {}
            for t in self.traces:
                vals = t.values[s]
                for i in positions(self.chg[s][t.name]):
                    steps.setdefault((vals[i], vals[i + 1]), {}).setdefault(t.name, []).append(i)
            total = sum(len(p) for st in steps.values() for p in st.values())
            if total < cfg["min_changes"]:
                continue
            if len(steps) <= 16:
                self.emit("transitions", {"signals": [s], "steps": {f"{a}->{b}": sum(len(p) for p in st.values())
                                                                    for (a, b), st in sorted(steps.items())},
                                          "state_names": reg.get("states")}, {}, total)
            for (a, b), st in sorted(steps.items()):
                brk = {t.name: mask_sum(p for p in st.get(t.name, [])) for t in self.traces}
                if popcount(brk) <= cfg["near_max_breaks"]:
                    self.emit("transitions", {"signals": [s], "never": [a, b], "state_names": reg.get("states")},
                              brk, total, at=1)


    def past_relations(self, sigs):

        """
        Purpose: past: a signal that is not an input and is, on every
                 counted pair of clocks, a function of another signal's last
                 value: a registered copy, x == $past(y), or an edge detect,
                 x == $rose(y), $fell(y) or $changed(y). Each is listed (or,
                 broken a few times, a near-rule). A copy x of a y the
                 checker can see lets every other rule over x be drafted
                 with $past(y) in x's place (self.restate). And every rule
                 over such an x and its y alone, y an input, is a
                 consequence of the relation and the stimulus, and is pruned
                 once collected (self.family).
        """
        cfg = self.cfg
        self.restate, self.family = {}, {}
        # since: a signal the checker cannot see whose value the next clock shows on one it can (next_state,
        # copied into state_out): a rule over it is drafted one clock later (record())
        self.future = {}
        self.restate_edge = {}
        by = {t.name: t for t in self.traces}
        ports = self.view["signals"]
        bm = {}
        for s in self.signals:
            if self.widths[s] == 1:
                bm[s] = {t.name: bits([v == 1 for v in t.values[s]]) & t.V for t in self.traces}
        for x in sigs:
            if self.is_input(x) or self.changes(x) < cfg["min_changes"]:
                continue
            for y in self.signals:
                if y == x or self.widths[y] != self.widths[x] or len(set(self.counted(y))) < 2:
                    continue
                n = sum(t.P.bit_count() for t in self.traces)
                tried = []
                if self.widths[x] == 1:
                    for kind in ("copy", "rise", "fall", "toggle"):
                        brk = {}
                        for t in self.traces:
                            X, Y = bm[x][t.name], bm[y][t.name]
                            f = {"copy": Y, "rise": ~Y & (Y >> 1), "fall": Y & ~(Y >> 1), "toggle": Y ^ (Y >> 1)}[kind]
                            brk[t.name] = ((X >> 1) ^ f) & t.P
                        tried.append((kind, brk))
                else:
                    brk = {t.name: mask_sum(i for i in positions(t.P) if t.values[x][i + 1] != t.values[y][i])
                           for t in self.traces}
                    tried.append(("copy", brk))
                done = False
                for kind, brk in tried:
                    rec = {"x": x, "y": y, "kind": kind, "signals": [x, y]}
                    got = self.emit("past", rec, brk, n, at=1)
                    if got == "near" and kind == "copy" and x in ports and y not in ports and self.reset and all(
                            any(p["signal"] == self.reset["port"] and 0 <= b["clock"] - p["edge"] <= 1
                                for p in by[b["trace"]].pulses) for b in rec["breaks"]):
                        # broken only where a reset pulse fell between two edges (the register was reset, the
                        # edges never saw it): still a copy for drafting one clock later
                        self.future.setdefault(y, x)
                    if got == "rule":
                        if kind == "copy" and x not in ports and y in ports:
                            self.restate[x] = y
                        if kind != "copy" and x not in ports and y in ports:
                            # since: an edge detect the checker cannot see is $rose/$fell/$changed of its source
                            self.restate_edge[x] = (kind, y)
                        if kind == "copy" and x in ports and y not in ports:
                            self.future.setdefault(y, x)
                        if self.is_input(y):
                            self.family.setdefault(y, {y}).add(x)
                        done = True
                        break
                # since: a copy two to four clocks back - a synchronizer's or a delay line's later stage,
                # x == $past(y, k) - when no relation one clock back holds; the shallowest that holds
                for k in range(2, 5) if not done and self.changes(x) >= cfg["min_changes"] else ():
                    brk, n = {}, 0
                    for t in self.traces:
                        ok = t.V
                        for j in range(1, k + 1):
                            ok &= t.V >> j
                        n += ok.bit_count()
                        if self.widths[x] == 1:
                            brk[t.name] = ((bm[x][t.name] >> k) ^ bm[y][t.name]) & ok
                        else:
                            vx, vy = t.values[x], t.values[y]
                            brk[t.name] = 0
                            for i in positions(ok):
                                if vx[i + k] != vy[i]:
                                    brk[t.name] = 1 << i
                                    break
                        if brk[t.name]:
                            break
                    if not popcount(brk):
                        if self.emit("past", {"x": x, "y": y, "kind": "copy", "depth": k, "signals": [x, y]},
                                     {}, n, at=k) == "rule":
                            if x not in ports and y in ports:
                                self.restate[x] = (y, k)
                            if self.is_input(y):
                                self.family.setdefault(y, {y}).add(x)
                        break

    def pulses(self, sigs):

        """
        Purpose: pulse_width and min_gap, for a 1-bit signal that is not an
                 input. A pulse is a run of clocks it is high; pulse_width
                 lists that every pulse is at most N clocks long (N the
                 longest seen, when it is at most max_delay) and, when the
                 shortest pulse is 2 to max_delay, at least M; min_gap that
                 the signal stays low at least M clocks between two pulses
                 (M the shortest gap, 2 to max_delay: a longer shortest gap
                 is the stimulus's pace, not a rule to write out). A
                 pulse or gap that the reset or the trace's end cut short
                 counts toward the longest, never the shortest. As
                 near-rules: a few pulses longer than the rest, or a few
                 gaps shorter.
        """
        cfg = self.cfg
        k = cfg["near_max_breaks"]
        for x in sigs:
            if self.widths[x] != 1 or self.is_input(x):
                continue
            runs = {1: [], 0: []}
            for t in self.traces:
                vals = t.values[x]
                for a, b in t.segments:
                    i = a
                    while i <= b:
                        j = i
                        while j < b and vals[j + 1] == vals[i]:
                            j += 1
                        whole = i > a and j < b
                        runs[vals[i]].append((j - i + 1, whole, t.name, i))
                        i = j + 1
            hi = runs[1]
            if len(hi) >= cfg["min_changes"]:
                longest = max(r[0] for r in hi)
                whole = [r[0] for r in hi if r[1]]
                shortest = min(whole) if whole else None
                if longest <= cfg["max_delay"]:
                    self.emit("pulse_width", {"signals": [x], "most": longest, "pulses": len(hi)}, {}, len(hi))
                if shortest and 2 <= shortest <= cfg["max_delay"]:
                    self.emit("pulse_width", {"signals": [x], "least": shortest, "pulses": len(hi)}, {}, len(hi))
                bound = min(b for b in sorted({r[0] for r in hi}) if sum(r[0] > b for r in hi) <= k)
                over = [r for r in hi if r[0] > bound]
                if over and bound <= cfg["max_delay"] and len(hi) >= cfg["near_min_support"]:
                    brk = {t.name: mask_sum((i + bound) for _, _, tn, i in over if tn == t.name) for t in self.traces}
                    self.emit("pulse_width", {"signals": [x], "most": bound, "pulses": len(hi)}, brk, len(hi))
            lo = [r for r in runs[0] if r[1]]
            if len(lo) >= cfg["min_changes"]:
                shortest = min(r[0] for r in lo)
                if 2 <= shortest <= cfg["max_delay"]:
                    self.emit("min_gap", {"signals": [x], "least": shortest, "gaps": len(lo)}, {}, len(lo))
                best = max(b for b in {r[0] for r in lo} if sum(r[0] < b for r in lo) <= k)
                under = [r for r in lo if r[0] < best]
                if under and 2 <= best <= cfg["max_delay"] and len(lo) >= cfg["near_min_support"]:
                    brk = {t.name: mask_sum((i + ln) for ln, _, tn, i in under if tn == t.name) for t in self.traces}
                    self.emit("min_gap", {"signals": [x], "least": best, "gaps": len(lo)}, brk, len(lo))

    def holds_until(self, lits):

        """
        Purpose: holds_until: once a 1-bit signal that is not an input
                 (or its negation) holds, it keeps holding until the clock
                 after b - it ends only on the clock after b (b on another
                 signal). Up to max_causes b are listed for each a, the
                 rarest first, and not where a changes_only_when rule of a's
                 signal on b, or on a literal that implies b, is listed
                 (that already says it). As a near-rule: a few
                 ends with no b before them.
        """
        cfg = self.cfg
        listed = [(c["x"], c["y"].key) for c in self.found["changes_only_when"]]
        imp = self.imp | self.simp
        for a in lits:
            if a.kind not in ("bit", "nbit") or self.is_input(a.signal) or a.key in self.sticky_keys or \
                    self.density(a) > 0.9:
                continue
            ends = {t.name: a.masks[t.name] & t.P & ~(a.masks[t.name] >> 1) for t in self.traces}
            nends = popcount(ends)
            if nends < cfg["min_changes"]:
                continue
            exact, nears = [], []
            for b in lits:
                if b.signal == a.signal or self.density(b) > 0.9 or \
                        any(x == a.signal and (y == b.key or (y, b.key) in imp) for x, y in listed):
                    continue
                if (a.key, b.key) in self.imp:
                    continue
                brk = {t.name: ends[t.name] & ~b.masks[t.name] for t in self.traces}
                nb = popcount(brk)
                if not nb:
                    exact.append(b)
                elif nb <= cfg["near_max_breaks"]:
                    nears.append((b, brk))
            exact.sort(key=lambda b: (self.fires(b), b.key))
            kept = []
            for b in exact:
                if any(self.implies(k, b) for k in kept) or len(kept) >= cfg["max_causes"]:
                    self.drop("a weaker cause of a listed stability rule")
                    continue
                kept.append(b)
                self.emit("holds_until", {"a": a, "b": b, "signals": [a.signal, b.signal], "ends": nends}, {},
                          self.fires(a))
            if not exact:
                nears.sort(key=lambda p: (popcount(p[1]), self.fires(p[0]), p[0].key))
                for b, brk in nears[:1]:
                    self.emit("holds_until", {"a": a, "b": b, "signals": [a.signal, b.signal], "ends": nends}, brk,
                              self.fires(a), at=1)

    def groups(self):

        """
        Purpose: onehot_group: three or more 1-bit signals, not inputs, no
                 two of them ever high together - $onehot0 over the group,
                 or $onehot when one of them is always high. The pairwise
                 mutexes inside a listed group are pruned.
        """
        cfg = self.cfg
        pairs = {tuple(c["signals"]) for c in self.found["mutex"]}
        nodes = sorted({s for p in pairs for s in p if not self.is_input(s)})
        adj = {s: {t for p in pairs for t in p if s in p and t != s and not self.is_input(t)} for s in nodes}
        cliques = []

        def grow(r, p, x):

            """Purpose: Bron-Kerbosch: every maximal clique of the mutex graph."""
            if not p and not x:
                if len(r) >= 3:
                    cliques.append(sorted(r))
                return
            for v in sorted(p):
                grow(r | {v}, p & adj[v], x & adj[v])
                p = p - {v}
                x = x | {v}

        grow(set(), set(nodes), set())
        for g in cliques:
            ones_ = {t.name: 0 for t in self.traces}
            for s in g:
                for t in self.traces:
                    ones_[t.name] |= bits([v == 1 for v in t.values[s]]) & t.V
            full = all(ones_[t.name] == t.V for t in self.traces)
            n = sum(t.V.bit_count() for t in self.traces)
            self.emit("onehot_group", {"signals": g, "full": full}, {}, n)
            inside = [c for c in self.found["mutex"] if set(c["signals"]) <= set(g)]
            self.found["mutex"] = [c for c in self.found["mutex"] if c not in inside]
            self.drop("a mutex inside a listed one-hot group", len(inside))

    def encodings(self, sigs):

        """
        Purpose: encoding: a state register (quality.state_registers) that
                 takes only some of the values its width allows, and not a
                 run from its smallest to its largest (a range rule says
                 that): v inside {the values seen}.
        """
        cfg = self.cfg
        for reg in self.states:
            s = reg["name"]
            if s not in sigs or self.is_input(s):
                continue
            vals = self.counted(s)
            seen = sorted(set(vals))
            if len(seen) < 2 or seen == list(range(seen[0], seen[-1] + 1)):
                continue
            if len(vals) >= cfg["min_support"]:
                self.emit("encoding", {"signals": [s], "values": seen, "state_names": reg.get("states")}, {}, len(vals))

    def prune_families(self):

        """
        Purpose: Drop every rule (and near-rule) whose signals are all of one
                 input's family - the input and the signals that are a
                 registered copy or an edge detect of it: such a rule
                 follows from the past relations and the stimulus, and says
                 nothing of the design. The past relations themselves stay.
        """
        for fam in self.family.values():
            for store in (self.found, self.near):
                for tmpl in TEMPLATES:
                    if tmpl == "past":
                        continue
                    keep = []
                    for c in store[tmpl]:
                        subj = {c["x"]} if tmpl == "changes_need_input" else set(c["signals"])
                        if subj <= fam:
                            if store is self.found:
                                self.drop("follows from a past relation over an input and the stimulus")
                            continue
                        keep.append(c)
                    store[tmpl] = keep

    def prune_counted(self):

        """
        Purpose: Since: drop a recurrence of a counting vector's value (recurs
                 on (v == S) or a threshold of v, v with a counter_step rule):
                 that the count comes back to a value follows from its steps.
        """
        counting = {c["signals"][0] for c in self.found["counter_step"]}
        keep = []
        for c in self.found["recurs"]:
            if c["b"].signal in counting and c["b"].kind not in ("bit", "nbit"):
                self.drop("a counter's value recurring (its steps say it)")
                continue
            keep.append(c)
        self.found["recurs"] = keep

    def prune_weaker(self):

        """
        Purpose: Drop an implication a -> b when a -> c is listed, c on b's
                 signal and c implying b (a value and a threshold it
                 passes): it is the weaker of the two.
        """
        found = self.found["implies"]
        keep = []
        for c in found:
            if any(o is not c and o["a"].key == c["a"].key and o["b"].signal == c["b"].signal
                   and (o["b"].key, c["b"].key) in self.simp for o in found):
                self.drop("a weaker consequent of a listed implication")
                continue
            keep.append(c)
        self.found["implies"] = keep


def neg(lit):

    """Purpose: The key of a literal's negation, for a 1-bit literal; None for a state literal."""
    if lit.kind == "bit":
        return "!" + lit.signal
    if lit.kind == "nbit":
        return lit.signal
    return None


def negate(lit, text):

    """Purpose: A literal's negation as written in a property: !x for x, x for !x, !(...) for a vector's."""
    if lit.kind == "bit":
        return f"!{text}"
    if lit.kind == "nbit":
        return text[1:]
    return f"!{text}"


def state_text(m, s, v, names):

    """Purpose: A value of a state register as written in a property: its package enum name, else a sized number."""
    st = (names or {}).get(v)
    if st and "::" in st:
        return st
    return number(m, s, v)


def expr_text(e, ren):

    """
    Purpose: Since: a parsed expression (implied.parse's tuples) written back
             as SystemVerilog text, every name through ren ({name: text});
             each operation in parentheses, so the text reads the same in
             any context.
    """
    k = e[0]
    if k == "num":
        if e[2] == -1:
            return f"'{e[1]}"
        return f"{e[2]}'d{e[1]}" if e[2] else str(e[1])
    if k == "id":
        return ren.get(e[1], e[1])
    if k == "un":
        return f"{e[1]}({expr_text(e[2], ren)})"
    if k == "bin":
        return f"({expr_text(e[2], ren)} {e[1]} {expr_text(e[3], ren)})"
    if k == "?":
        return f"({expr_text(e[1], ren)} ? {expr_text(e[2], ren)} : {expr_text(e[3], ren)})"
    if k == "call":
        return f"{e[1]}({', '.join(expr_text(a, ren) for a in e[2])})"
    if k == "cat":
        return "{" + ", ".join(expr_text(a, ren) for a in e[1]) + "}"
    if k == "rep":
        return "{" + expr_text(e[1], ren) + "{" + expr_text(e[2], ren) + "}}"
    if k == "sel":
        hi, lo = expr_text(e[2], ren), expr_text(e[3], ren)
        return f"{expr_text(e[1], ren)}[{hi}]" if hi == lo else f"{expr_text(e[1], ren)}[{hi}:{lo}]"
    if k == "cast":
        w = e[1] if isinstance(e[1], str) else expr_text(e[1], ren) if isinstance(e[1], tuple) else str(e[1])
        return f"{w}'({expr_text(e[2], ren)})"
    if k == "inside":
        return f"({expr_text(e[1], ren)} inside {{{', '.join(expr_text(a, ren) for a in e[2])}}})"
    raise IM.Unsupported(k)


def draft(m, c, tmpl, names, params):

    """
    Purpose: One candidate's rule in SystemVerilog, in the names given:
             (human text, property body, cover expression). The body goes
             after `@(posedge clk) disable iff (<reset>)`; the cover is the
             antecedent, or the rule's interesting case. Every property
             is written in what the checkers' simulator accepts: no ##
             delay, no repetition, no until or eventually - a wait over
             several clocks is written with $past.
    """
    n = lambda s: names.get(s, s)  # noqa: E731
    lit = lambda x: x.text(names, params)  # noqa: E731
    rst = m.reset["port"] if m.reset else None
    past = f"$past({n(rst)}) && " if rst and m.reset["active"] == 0 else (f"!$past({n(rst)}) && " if rst else "")
    pastk = lambda k: (f"$past({n(rst)}, {k}) && " if m.reset["active"] == 0 else  # noqa: E731
                       f"!$past({n(rst)}, {k}) && ") if rst else ""
    s = c["signals"]
    if tmpl == "constant":
        v = number(m, s[0], c["value"])
        return f"{s[0]} is always {c['value']}", f"{n(s[0])} == {v}", f"{n(s[0])} != {v}"
    if tmpl == "range":
        k = pick_name(c["names"], params) if c["names"] else number(m, s[0], c["value"])
        return (f"{s[0]} {c['op']} {c['names'][0] if c['names'] else c['value']}", f"{n(s[0])} {c['op']} {k}",
                f"{n(s[0])} == {k}")
    if tmpl in ("onehot", "onehot0"):
        return f"${tmpl}({s[0]})", f"${tmpl}({n(s[0])})", f"{n(s[0])} != '0"
    if tmpl in ("eq", "neq", "le"):
        op = {"eq": "==", "neq": "!=", "le": "<="}[tmpl]
        cov = f"{n(s[0])} != {n(s[1])}" if tmpl == "le" else f"$changed({n(s[0])})"
        return f"{s[0]} {op} {s[1]}", f"{n(s[0])} {op} {n(s[1])}", cov
    if tmpl == "implies":
        return (f"{c['a'].text({}, {})} -> {c['b'].text({}, {})}", f"{lit(c['a'])} |-> {lit(c['b'])}", lit(c["a"]))
    if tmpl == "offset":
        k = c["value"]
        kt = pick_name(c["names"], params) if c["names"] else str(abs(k))
        op = "+" if k > 0 else "-"
        return (f"{c['x']} == {c['y']} {op} {c['names'][0] if c['names'] else abs(k)}",
                f"{n(c['x'])} == {n(c['y'])} {op} {kt}", f"$changed({n(c['x'])})")
    if tmpl == "sum":
        return (f"{c['x']} == {c['y']} {c['op']} {c['z']}", f"{n(c['x'])} == {n(c['y'])} {c['op']} {n(c['z'])}",
                f"$changed({n(c['x'])})")
    if tmpl == "cond_const":
        k = pick_name(c["names"], params) if c["names"] else number(m, c["x"], c["value"])
        return (f"{c['a'].text({}, {})} -> {c['x']} == {c['names'][0] if c['names'] else c['value']}",
                f"{lit(c['a'])} |-> ({n(c['x'])} == {k})", lit(c["a"]))
    if tmpl == "cond_eq":
        return (f"{c['a'].text({}, {})} -> {c['x']} == {c['y']}", f"{lit(c['a'])} |-> ({n(c['x'])} == {n(c['y'])})",
                f"{lit(c['a'])} && ({n(c['x'])} != {n(c['y'])})")
    if tmpl == "cond_load":
        return (f"{c['a'].text({}, {})} |=> {c['x']} == $past({c['y']})",
                f"{past}{lit(c['a'])} |=> ({n(c['x'])} == $past({n(c['y'])}))", lit(c["a"]))
    if tmpl == "change_follows":
        x, y, k = n(c["x"]), n(c["y"]), c["delay"]
        text = f"{c['x']} changes only {k} clock{'s' if k != 1 else ''} after a change of {c['y']}" + \
            (" (and after every one)" if c["iff"] else "")
        guard = past + "".join(pastk(j) for j in range(2, k + 2))
        cause = f"$changed({y})" if k == 0 else f"($past({y}, {k}) != $past({y}, {k + 1}))"
        return text, f"({guard}$changed({x})) |-> {cause}", f"{past}$changed({x})"
    if tmpl == "after_reset":
        a, d = c["a"], c["delay"]
        text = f"{a.text({}, {})} holds on the first {d} clocks after every reset release"
        if d > 16:
            return text, None, lit(a)
        rst = n(m.reset["port"]) if m.reset else None
        if not rst:
            return text, None, lit(a)
        off = "!" if m.reset["active"] == 0 else ""
        recent = " || ".join(f"{off}$past({rst}" + (f", {k})" if k > 1 else ")") for k in range(1, d + 1))
        return text, f"({recent}) |-> {lit(a)}", f"{off}$past({rst}) && {lit(a)}"
    if tmpl == "cond_step":
        x = n(c["x"])
        clear = f" || ({x} == '0)" if c.get("or_clear") else ""
        return (f"{c['a'].text({}, {})} |=> {c['x']} == $past({c['x']}) + 1" + (" or 0" if clear else ""),
                f"{past}{lit(c['a'])} |=> (({x} == $past({x}) + 1'b1){clear})", lit(c["a"]))
    if tmpl == "implies_and":
        return draft(m, c, "implies", names, params)
    if tmpl == "next_and":
        return draft(m, c, "next", names, params)
    if tmpl == "mutex":
        return (f"never {s[0]} and {s[1]} together", f"!({n(s[0])} && {n(s[1])})", f"{n(s[0])} || {n(s[1])}")
    if tmpl == "next":
        return (f"{c['a'].text({}, {})} |=> {c['b'].text({}, {})}", f"{past}{lit(c['a'])} |=> {lit(c['b'])}",
                lit(c["a"]))
    if tmpl == "bounded_response":
        a, b, d = c["a"], c["b"], c["delay"]
        guard = past + "".join(pastk(k) for k in range(2, d + 1))
        quiet = " && ".join(f"!$past({lit(b)}, {k})" if k > 1 else f"!$past({lit(b)})" for k in range(1, d))
        return (f"{a.text({}, {})} |-> ##[1:{d}] {b.text({}, {})}",
                f"({guard}$past({lit(a)}, {d}) && {quiet}) |-> {lit(b)}", lit(a))
    if tmpl == "recurs":
        b, d = c["b"], c["delay"]
        guard = past + "".join(pastk(k) for k in range(2, d))
        quiet = " && ".join(f"!$past({lit(b)}, {k})" if k > 1 else f"!$past({lit(b)})" for k in range(1, d))
        return (f"{b.text({}, {})} holds at least once in every {d} consecutive clocks",
                f"({guard}{quiet}) |-> {lit(b)}", lit(b))
    if tmpl == "sticky":
        return (f"{c['a'].text({}, {})} stays true until reset", f"{past}{lit(c['a'])} |=> {lit(c['a'])}",
                lit(c["a"]))
    if tmpl == "changes_only_when":
        y = c["y"]
        ny = f"!{lit(y)}" if y.kind != "nbit" else n(y.signal)
        return (f"{c['x']} changes only on the clock after {y.text({}, {})}",
                f"{past}{ny} |=> $stable({n(c['x'])})", f"{past}$changed({n(c['x'])})")
    if tmpl == "changes_with":
        y = c["y"]
        return (f"{c['x']} changes only on a clock where {y.text({}, {})}",
                f"({past}$changed({n(c['x'])})) |-> {lit(y)}", f"{past}$changed({n(c['x'])})")
    if tmpl == "changes_need_input":
        d, x = c["delay"], n(c["x"])
        terms = []
        for k in range(d + 1):
            for i in c["inputs"]:
                terms.append(f"$changed({n(i)})" if k == 0 else f"($past({n(i)}, {k}) != $past({n(i)}, {k + 1}))")
        guard = past + "".join(pastk(k) for k in range(2, d + 2))
        return (f"{c['x']} changes only within {d} clock{'s' if d != 1 else ''} of a change of an input",
                f"({guard}$changed({x})) |-> ({' || '.join(terms)})", f"{past}$changed({x})")
    if tmpl == "counter_step":
        x = n(s[0])
        ways = {"hold": f"({x} == $past({x}))", "inc": f"({x} == $past({x}) + 1'b1)",
                "dec": f"({x} == $past({x}) - 1'b1)", "clear": f"({x} == '0)"}
        words = {"hold": "hold", "inc": "+1", "dec": "-1", "clear": "clear to 0"}
        kinds = [k for k in ways if c["steps"].get(k)]
        body = " || ".join(ways[k] for k in kinds)
        return (f"{s[0]} steps only by {', '.join(words[k] for k in kinds)}",
                f"{past.rstrip(' &')} |-> ({body})" if past else body,
                ways["inc"] if c["steps"].get("inc") else ways["dec"])
    if tmpl == "counter_bound":
        x = n(s[0])
        k = pick_name(c["names"], params) if c["names"] else number(m, s[0], c["value"])
        lo = None
        if c.get("returned"):
            lo = pick_name(c["low_names"], params) if c.get("low_names") else number(m, s[0], c["low"])
        stay = f"({x} == {k})" + (f" || ({x} == '0)" if c["cleared"] else "") + (f" || ({x} == {lo})" if lo else "")
        kname = c["names"][0] if c["names"] else c["value"]
        kind = c.get("bound_kind", "saturate")
        ways = " or ".join(w for w in ("holds", ("steps to 0" if kind == "wrap" else "clears") if c["cleared"] else "",
                                       f"returns to {c['low_names'][0] if c.get('low_names') else c['low']}"
                                       if lo else "") if w)
        head = {"saturate": f"saturates at {kname}", "wrap": f"wraps at {kname}",
                "bound": f"tops out at {kname}"}[kind]
        return (f"{s[0]} {head}: from there it only {ways}", f"({past}($past({x}) == {k})) |-> ({stay})",
                f"{past}($past({x}) == {k}) && ({x} == {k})")
    if tmpl == "past" and c.get("depth", 1) > 1:
        x, y, k = n(c["x"]), n(c["y"]), c["depth"]
        guard = (past + "".join(pastk(j) for j in range(2, k + 1))).rstrip(" &")
        return (f"{c['x']} == $past({c['y']}, {k})", f"{guard} |-> ({x} == $past({y}, {k}))" if guard else
                f"{x} == $past({y}, {k})", f"{past}$changed({x})")
    if tmpl == "past":
        x, y = n(c["x"]), n(c["y"])
        f = {"copy": f"$past({y})", "rise": f"$rose({y})", "fall": f"$fell({y})", "toggle": f"$changed({y})"}
        g = {"copy": f"$past({c['y']})", "rise": f"$rose({c['y']})", "fall": f"$fell({c['y']})",
             "toggle": f"$changed({c['y']})"}
        return (f"{c['x']} == {g[c['kind']]}", f"{past.rstrip(' &')} |-> ({x} == {f[c['kind']]})",
                f"{past}$changed({x})")
    if tmpl == "not_before":
        a, b, d = c["a"], c["b"], c["delay"]
        guard = past + "".join(pastk(k) for k in range(2, d))
        seen = " || ".join(f"$past({lit(a)})" if k == 1 else f"$past({lit(a)}, {k})" for k in range(1, d))
        return (f"after {a.text({}, {})}, {b.text({}, {})} not before {d} clocks",
                f"({guard}({seen})) |-> {negate(b, lit(b))}", lit(a))
    if tmpl == "pulse_width":
        x = n(s[0])
        if "most" in c:
            k = c["most"]
            guard = past + "".join(pastk(j) for j in range(2, k + 1))
            high = " && ".join(f"$past({x})" if j == 1 else f"$past({x}, {j})" for j in range(1, k + 1))
            return (f"{s[0]} is high at most {k} clock{'s' if k > 1 else ''} at a time",
                    f"({guard}{high}) |-> !{x}", f"$fell({x})")
        k = c["least"]
        guard = past + "".join(pastk(j) for j in range(2, k + 1))
        high = " && ".join(f"$past({x}, {j})" for j in range(2, k + 1))
        return (f"{s[0]} is high at least {k} clocks at a time", f"({guard}$fell({x})) |-> ({high})", f"$fell({x})")
    if tmpl == "min_gap":
        x, k = n(s[0]), c["least"]
        guard = past + "".join(pastk(j) for j in range(2, k + 1))
        low = " && ".join(f"!$past({x}, {j})" for j in range(2, k + 1))
        return (f"{s[0]} stays low at least {k} clocks between pulses", f"({guard}$rose({x})) |-> ({low})",
                f"$rose({x})")
    if tmpl == "holds_until":
        a, b = c["a"], c["b"]
        return (f"{a.text({}, {})}, once true, ends only on the clock after {b.text({}, {})}",
                f"{past}{lit(a)} && {negate(b, lit(b))} |=> {lit(a)}", f"{past}{lit(a)} && {lit(b)}")
    if tmpl == "onehot_group":
        fn = "$onehot" if c["full"] else "$onehot0"
        return (f"{fn}({{{', '.join(s)}}})", f"{fn}({{{', '.join(n(x) for x in s)}}})", " || ".join(n(x) for x in s))
    if tmpl == "encoding":
        x, st = n(s[0]), c.get("state_names")
        return (f"{s[0]} takes only {', '.join(map(str, c['values']))}",
                f"{x} inside {{{', '.join(state_text(m, s[0], v, st) for v in c['values'])}}}", f"$changed({x})")
    if tmpl == "eventually":
        a, b, d = c["a"], c["b"], c["delay"]
        text = f"{a.text({}, {})} is followed by {b.text({}, {})} within the run (longest wait {d})"
        if d > 16:
            return text, None, lit(a)
        c = dict(c)
        return (text,) + draft(m, c, "bounded_response", names, params)[1:]
    if tmpl == "transitions":
        x, st = n(s[0]), c.get("state_names")
        if "never" in c:
            a, b = c["never"]
            va, vb = state_text(m, s[0], a, st), state_text(m, s[0], b, st)
            return (f"{s[0]} never steps {a} -> {b}", f"({past}($past({x}) == {va})) |-> ({x} != {vb})",
                    f"{past}($past({x}) == {va})")
        edges = []
        for e in c["steps"]:
            a, b = (int(v) for v in e.split("->"))
            edges.append(f"(($past({x}) == {state_text(m, s[0], a, st)}) && ({x} == {state_text(m, s[0], b, st)}))")
        return (f"{s[0]} steps only {', '.join(c['steps'])}", f"({past}$changed({x})) |-> ({' || '.join(edges)})",
                f"{past}$changed({x})")
    raise ValueError(tmpl)


def per_trace_support(m, c, tmpl):

    """Purpose: How often a candidate's antecedent (or subject) held in each trace."""
    out = {}
    for t in m.traces:
        if "a" in c:
            out[t.name] = (c["a"].masks[t.name] & (t.P if tmpl in ("next", "sticky", "next_and", "cond_load", "cond_step")
                                                   else t.V)).bit_count()
        else:
            out[t.name] = t.V.bit_count()
    return out


def record(m, c, tmpl, names, params, view):

    """Purpose: One raw candidate or near-rule as an output record: its rule in both namings, support, roles."""
    text, body_dut, cov_dut = draft(m, c, tmpl, {}, {})
    # a signal the checker has no port for, but which is a registered copy of one it has, is written as
    # $past of that one - with $past(rst_n) in the guard, so the copy's first clock out of reset is left out
    # - since: a copy k clocks back (a later stage of a synchronizer) is written as $past(y, k), with the
    # guard reaching k clocks back
    # - since: where the checker has no out-of-reset guard and the DUT resets asynchronously, a copy or an edge
    # detect with a same-clock RTL definition over what the checker sees (a register it models itself, under
    # its own helper's name) is written as that definition, not through $past: exact across a reset pulse
    alt = {}
    if getattr(m, "oor_guard", None) is None and getattr(m, "async_regs", None) and tmpl != "past":
        alt = {x: d for x, d in getattr(m, "rtl_alt", {}).items() if x in c["signals"] and
               all(v in names for v in d["vars"])}
    rmap = {x: v for x, v in getattr(m, "restate", {}).items() if x not in alt}
    emap = {x: v for x, v in getattr(m, "restate_edge", {}).items() if x not in alt}
    deep = {x: v for x, v in rmap.items() if isinstance(v, tuple)}
    restated = {x: f"$past({names[y]})" for x, y in rmap.items()
                if x in c["signals"] and tmpl != "past" and not isinstance(y, tuple) and y in names}
    restated.update({x: f"$past({names[y]}, {k})" for x, (y, k) in deep.items()
                     if x in c["signals"] and tmpl != "past" and y in names})
    fn = {"rise": "$rose", "fall": "$fell", "toggle": "$changed"}
    restated.update({x: f"{fn[k]}({names[y]})" for x, (k, y) in emap.items()
                     if x in c["signals"] and tmpl != "past" and y in names})
    # - since: a signal the checker cannot see but that is a function of signals it can (Miner.definitions)
    # is written as that function, on the same clock
    defined = {x: m.def_text(x, names) for x in getattr(m, "defs", {}) if x in c["signals"] and x not in restated
               and all(v in names for v in m.defs[x]["vars"])}
    defined.update({x: m.def_text(x, names, d) for x, d in alt.items()})
    restated.update(defined)
    names2 = dict(names, **restated)
    _, body, cov = draft(m, c, tmpl, names2, params)
    # - since: a signal the checker cannot see, but whose value a port it can see shows one clock later
    # (state_out == $past(next_state)), is written as that port with the whole rule moved one clock later:
    # every other signal as $past of itself, the reset too, and $past(rst_n) in the guard
    fut = [x for x in c["signals"] if x in getattr(m, "future", {}) and x not in names2 and tmpl != "past"]
    rst0 = m.reset["port"] if m.reset else None
    if fut and rst0 and rst0 in names and body:
        names3 = {k: f"$past({v})" for k, v in names2.items()}
        for x in fut:
            names3[x] = names[m.future[x]]
        _, body3, cov3 = draft(m, c, tmpl, names3, params)
        if body3:
            g0 = f"$past({names[rst0]})" if m.reset["active"] == 0 else f"!$past({names[rst0]})"
            body = f"{g0} && {body3}" if ("|->" in body3 or "|=>" in body3) else f"{g0} |-> ({body3})"
            cov = f"{g0} && ({cov3})"
            restated.update({x: f"{names[m.future[x]]} one clock later" for x in fut})
            names2 = dict(names2, **{x: names[m.future[x]] for x in fut})
    rst = names.get(m.reset["port"], m.reset["port"]) if m.reset else None
    # - since: a restatement that moves a signal one clock or more back through a register the DUT resets
    # asynchronously ($past of a copy's source, an edge detect's $rose, a port that shows next_state one clock
    # later) is not the mined rule on the edge after a reset pulse no edge sampled: the register was reset, the
    # edges never saw it, and $past(rst_n) reads high. Such a draft takes the checker's out-of-reset guard
    # (implied.out_of_reset_guard: true only where both edges read the reset high with no pulse between), at
    # every clock the restatement reaches back; with no such guard in the checker, the restatement is not made
    # (a definition from the RTL's always_ff next value is $past of its expression: a shift as well)
    timed = (set(restated) - set(defined)) | {x for x in defined if (alt.get(x) or m.defs[x]).get("past")}
    shifted = [x for x in timed if x not in fut] + [m.future[x] for x in fut if x in restated]
    regs = getattr(m, "async_regs", None)
    via_async = bool(shifted) and rst is not None and regs is not None and any(
        x in regs or (regs and x in getattr(m, "restate_edge", {})) for x in shifted)
    guard = getattr(m, "oor_guard", None) if via_async else None
    depth = max([k for x, (y, k) in deep.items() if x in restated] or [0])
    guarded = False
    if body and via_async and guard:
        # the guard at every clock a restated signal may be read: from each side of the implication's own clock
        # back as far as that side reaches ($past depth), and as far again as the restatement reaches back
        k = max(depth, 1)

        def gterms(n):

            """Purpose: The guard at the clock of its side and n - 1 clocks before."""
            return [guard if j == 0 else f"$past({guard})" if j == 1 else f"$past({guard}, {j})" for j in range(n)]

        # (the depths read from the rule as mined, before the restatement added its own $past)
        parts = split_top(body, ["|=>", "|->"])
        dparts = split_top(body_dut, ["|=>", "|->"]) if body_dut else []
        if len(dparts) != len(parts) or (len(parts) == 3 and dparts[1] != parts[1]):
            dparts = parts
        if len(parts) == 3 and parts[1] == "|=>":
            ga = " && ".join(gterms(past_depth(dparts[0]) + k))
            gc = " && ".join(gterms(past_depth(dparts[2]) + k))
            body = f"{ga} && {parts[0].strip()} |=> (!({gc}) || ({parts[2].strip()}))"
            cov = f"{ga} && ({cov})" if cov else cov
        else:
            ga = " && ".join(gterms(max(past_depth(x) for x in dparts[::2]) + k))
            body = f"{ga} && {body}" if len(parts) == 3 else f"{ga} |-> ({body})"
            cov = f"{ga} && ({cov})" if cov else cov
        guarded = True
    elif body and via_async:
        body = None
        why_async = ("the restatement moves a signal back through a register the DUT resets asynchronously, "
                     "which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave "
                     "that edge out, so the draft would not say what was mined")
    # (a guarded draft keeps $past(rst_n) too: lint P4 asks it of every property that spans two edges)
    if body and timed and rst and f"$past({rst})" not in body:
        body = f"$past({rst}) && {body}" if ("|->" in body or "|=>" in body) else f"$past({rst}) |-> ({body})"
    if body and not guarded and rst and depth > 1:
        more = "".join(f"$past({rst}, {j}) && " for j in range(2, depth + 1) if f"$past({rst}, {j})" not in body)
        body = more + body if more else body
    why = None
    if body is None:
        why = f"the longest wait ({c.get('delay')} clocks) is too long to write out with $past, and the checkers' " \
              "simulator has no s_eventually"
        if tmpl == "after_reset":
            why = f"{c.get('delay')} clocks after a reset release are too many to write out with $past"
        if "why_async" in locals():
            why = why_async
        body = ""
    used = set(c["signals"]) | ({m.reset["port"]} if m.reset and "$past" in body else set())
    missing = sorted(s for s in used if s not in names2)
    cmissing = sorted(names_in(body + " " + cov) - set(names.values())
                      - set(params.values()) - set(view.get("params_declared") or [])
                      - (names_in(guard) if guarded else set()))
    bad = bool(missing or cmissing or why)
    rec = {"template": tmpl, "signals": c["signals"], "rule": text, "sva_dut": body_dut,
           "sva": None if bad else body, "cover": None if bad else cov,
           "expressible": not bad,
           "missing_in_checker": missing or cmissing,
           "roles": {s: m.roles.get(s) for s in c["signals"]},
           "support": c["support"], "per_trace": per_trace_support(m, c, tmpl)}
    for k in ("value", "names", "op", "distinct", "at_bound", "strict", "delay", "open", "median", "steps",
              "rises", "both", "in_reset", "never", "kind", "most", "least", "shortest", "pulses", "gaps", "held",
              "cleared", "returned", "low", "bound_kind", "values", "full", "ends", "depth", "iff", "releases", "or_clear"):
        if k in c:
            rec[k] = c[k]
    if why:
        rec["why_not"] = why
    if restated:
        rec["restated"] = {x: v for x, v in restated.items()}
        rec["note"] = "restated: " + ", ".join(f"{x} as {v}" for x, v in restated.items())
        if defined:
            # since: a definition read from the RTL holds on every value, not only those the traces reached
            seen = [x for x in defined if (alt.get(x) or m.defs[x]).get("from") != "rtl"]
            rtl_ = [x for x in defined if (alt.get(x) or m.defs[x]).get("from") == "rtl"]
            if seen:
                rec["note"] += " (" + ", ".join(seen) + " defined on the value combinations the traces reached)"
            if rtl_:
                rec["note"] += " (" + ", ".join(rtl_) + " defined by its RTL expression, confirmed on every trace)"
    if tmpl in ("implies", "next", "bounded_response", "not_before", "eventually", "holds_until", "implies_and",
                "next_and"):
        rec["antecedent"], rec["consequent"] = c["a"].key, c["b"].key
    if tmpl == "range" and m.mixed and not c["names"]:
        rec["note"] = "numeric bound over traces built with different parameters"
    if tmpl == "range" and not m.mixed:
        same = [n for n in m.consts if all(t.params.get(n) == c["per_trace"][t.name] for t in m.traces)]
        if same and not c["names"]:
            rec["note"] = f"the bound equals {', '.join(same)} in every trace"
    if tmpl in ("range", "counter_bound") and m.mixed and not c.get("names"):
        rec["note"] = "numeric bound over traces built with different parameters"
    if c.get("in_reset", {}).get("breaks"):
        rec["note"] = ((rec.get("note") + "; ") if rec.get("note") else "") + \
            f"broken inside reset on {c['in_reset']['breaks']} of {c['in_reset']['clocks']} in-reset clocks"
    return rec


def collect(m):

    """Purpose: The raw candidates as records: id, template, signals, drafted rule in both namings, support."""
    view = m.view
    names, params = view["signals"], view["params"]
    out = []
    for tmpl in TEMPLATES:
        for c in m.found[tmpl]:
            out.append(record(m, c, tmpl, names, params, view))
    for i, r in enumerate(out, 1):
        r["id"] = f"M{i}"
    return out


def fold_families(m, raw):

    """
    Purpose: Since: the near-rules of anomalies(), ranked, with two floods
             folded. A next-clock near-rule a |=> b whose same-clock twin
             a -> b is listed and breaks within two clocks of each of its
             breaks is dropped (the twin already shows those breaks). And a
             family - near-rules of one template whose condition is the
             level of one slowly changing input (a configuration value,
             changing on under one clock in a hundred) and whose result
             bounds one count (v < P - d, v >= P - d) - becomes one
             anomaly: its first-ranked member, with every member's breaks
             and the members' rules listed under "family".
    """
    def lit(x):
        return x if isinstance(x, Literal) else None

    def key(c):
        a, b = lit(c.get("a")), lit(c.get("b"))
        return (a.key, b.key) if a and b else None

    same = {key(c): c for _, _, _, tmpl, c in raw if tmpl == "implies" and key(c)}
    out = []
    for r in raw:
        c = r[4]
        twin = same.get(key(c)) if r[3] == "next" and key(c) else None
        if twin and all(any(tb["trace"] == b["trace"] and abs(tb["clock"] - b["clock"]) <= 2 for tb in twin["breaks"])
                        for b in c["breaks"]):
            m.drop("a next-clock near-rule whose same-clock twin shows the same breaks")
            continue
        out.append(r)
    total = sum(t.V.bit_count() for t in m.traces) or 1
    fams, folded = {}, []
    for r in out:
        c = r[4]
        a, b = lit(c.get("a")), lit(c.get("b"))
        if a and b and a.kind == "eq" and b.kind in ("lt", "ge") and m.is_input(a.signal) and \
                m.changes(a.signal) * 100 < total:
            k = (r[3], a.signal, b.signal)
            if k in fams:
                head = fams[k]
                head["breaks"] = head["breaks"] + [x for x in c["breaks"] if x not in head["breaks"]]
                head["family_members"].append(c)
                m.drop("a near-rule folded into its family (one configuration input bounding one count)")
                continue
            c = dict(c, family_members=[c])
            fams[k] = c
            r = r[:4] + (c,)
        folded.append(r)
    return folded


def anomalies(m):

    """
    Purpose: The near-rules as records, each break placed in an event (a
             trace and a clock; breaks of different near-rules within two
             clocks of each other are one event), ranked by PRIORITY, the
             fewest break episodes and the largest support, and cut to
             max_anomalies and near_per_event. Each event gets its window:
             every signal (or, for a module of more than 16, those involved,
             the state registers and the inputs) from window clocks before
             to window clocks after, and the reset. Returns (anomalies,
             events).
    """
    cfg = m.cfg
    view = m.view
    names, params = view["signals"], view["params"]
    raw = []
    for tmpl in TEMPLATES:
        for c in m.near[tmpl]:
            raw.append((PRIORITY.index(tmpl) if tmpl in PRIORITY else len(PRIORITY), len(c["breaks"]), -c["support"],
                        tmpl, c))
    raw.sort(key=lambda r: r[:3] + (r[3],))
    raw = fold_families(m, raw)
    events, per_event, kept = [], {}, []
    by_trace = {t.name: t for t in m.traces}

    def event_of(trace, clock):

        """Purpose: The event a break belongs to: an existing one within two clocks in the same trace, or a new one."""
        for e in events:
            if e["trace"] == trace and abs(e["clock"] - clock) <= 2:
                return e
        t = by_trace[trace]
        e = {"trace": trace, "clock": clock, "time": t.times[clock], "since_release": t.since[clock],
             "after_reset": t.after_reset[clock], "anomalies": [], "signals": set(), "n": len(events)}
        events.append(e)
        return e

    def pulse_before(trace, clock):

        """
        Purpose: The latest pulse no edge sampled (an input or the reset
                 that moved and came back between two edges) whose next edge
                 is at most window clocks before the clock given, or None.
        """
        best = None
        for p in by_trace[trace].pulses:
            if p["edge"] <= clock and clock - p["edge"] <= cfg["window"] and (best is None or p["edge"] > best["edge"]):
                best = p
        return best

    def pulse_text(p):

        """Purpose: A pulse as the mark on a break or an event."""
        return f"after an unsampled pulse on {p['signal']} at VCD time {p['start']}"

    for _, _, _, tmpl, c in raw:
        if len(kept) >= cfg["max_anomalies"]:
            m.drop("an anomaly past max_anomalies")
            continue
        evs = [event_of(b["trace"], b["clock"]) for b in c["breaks"]]
        if all(per_event.get(id(e), 0) >= cfg["near_per_event"] for e in evs):
            m.drop("an anomaly past near_per_event on its events")
            continue
        rec = record(m, c, tmpl, names, params, view)
        rec.pop("family_members", None)
        if len(c.get("family_members") or []) > 1:
            # since: a folded family (fold_families) lists every member's rule and drafted property
            rec["family"] = []
            for fm in c["family_members"]:
                fr = record(m, fm, tmpl, names, params, view)
                rec["family"].append({"rule": fr["rule"], "sva": fr.get("sva"), "breaks": len(fm["breaks"])})
        brks = []
        for b, e in zip(c["breaks"], evs):
            t = by_trace[b["trace"]]
            sr = t.since[b["clock"]]
            near_reset = t.after_reset[b["clock"]] and sr is not None and sr <= cfg["reset_window"]
            brks.append({"trace": b["trace"], "clock": b["clock"], "clocks": b["clocks"], "time": t.times[b["clock"]],
                         "since_release": sr, "after_reset": near_reset, "_event": e})
            p = pulse_before(b["trace"], b["clock"])
            if p:
                brks[-1]["after_pulse"] = pulse_text(p)
            per_event[id(e)] = per_event.get(id(e), 0) + 1
            e["signals"] |= set(c["signals"])
        rec["breaks"] = brks
        rec["episodes"] = len(brks)
        rec["only_after_reset"] = all(b["after_reset"] for b in brks)
        rec["after_pulse"] = sum(1 for b in brks if b.get("after_pulse"))
        kept.append(rec)
    events = sorted((e for e in events if per_event.get(id(e))), key=lambda e: (e["trace"] != m.traces[0].name,
                                                                                 e["trace"], e["clock"]))
    for n, e in enumerate(events, 1):
        e["id"] = f"E{n}"
    for i, rec in enumerate(kept, 1):
        rec["id"] = f"N{i}"
        for b in rec["breaks"]:
            e = b.pop("_event")
            b["event"] = e["id"]
            if rec["id"] not in e["anomalies"]:
                e["anomalies"].append(rec["id"])
    regs = [r["name"] for r in m.states]
    for e in events:
        t = by_trace[e["trace"]]
        show = list(m.signals) if len(m.signals) <= 16 else \
            [s for s in m.signals if s in e["signals"] or s in regs or s in m.inputs][:20]
        lo, hi = max(0, e["clock"] - cfg["window"]), min(t.n - 1, e["clock"] + cfg["window"])
        p = pulse_before(e["trace"], e["clock"])
        if p:
            e["after_pulse"] = pulse_text(p)
        e["window"] = {"first": lo, "break_at": e["clock"] - lo,
                       "reset": [1 if t.in_reset[i] else 0 for i in range(lo, hi + 1)],
                       "rows": {s: t.values[s][lo:hi + 1] for s in show}}
        e["signals"] = sorted(e["signals"])
        e.pop("n", None)
    return kept, events


def past_depth(expr):

    """
    Purpose: Since: how many clocks back an expression reads at most -
             $past(e, n) adds n, $rose/$fell/$stable/$changed one - from
             its text; a text the reader cannot parse counts 16 (deep
             enough for any drafted property).
    """
    try:
        e = IM.parse(expr)
    except IM.Unsupported:
        return 16

    def walk(x):

        """Purpose: The depth of one parsed expression."""
        if not isinstance(x, tuple):
            return 0
        if x[0] == "call" and x[1] == "$past":
            n = x[2][1][1] if len(x[2]) > 1 and x[2][1][0] == "num" else 1
            return n + walk(x[2][0])
        add = 1 if x[0] == "call" and x[1] in ("$rose", "$fell", "$stable", "$changed") else 0
        sub = [walk(y) for y in x[1:] if isinstance(y, tuple)]
        sub += [walk(z) for y in x[1:] if isinstance(y, list) for z in y]
        return add + max(sub or [0])

    return walk(e)


def split_top(expr, ops):

    """
    Purpose: Since: an expression split at its top-level operators (outside
             every parenthesis and brace) of those given, longest first:
             [part, op, part, op, ...].
    """
    out, depth, cur, i = [], 0, "", 0
    ops = sorted(ops, key=len, reverse=True)
    while i < len(expr):
        ch = expr[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if depth == 0:
            hit = next((o for o in ops if expr.startswith(o, i)), None)
            if hit:
                out += [cur, hit]
                cur, i = "", i + len(hit)
                continue
        cur += ch
        i += 1
    return out + [cur]


def norm_expr(expr, rst, enums=None):

    """
    Purpose: Since: an expression's text for comparing properties: no
             reset guard ($past(rst_n) and $past(rst_n, k) in a conjunction or
             before an implication), sized numbers as plain decimals, no
             whitespace, no outer parentheses.
    """
    e = re.sub(r"\s+", "", expr)
    if enums:
        # an enum's state name, package-scoped or bare, as its value - the checker writes S_RUN, a draft 2'd2
        e = re.sub(r"(?:\w+::)?([A-Za-z_]\w*)", lambda mm: str(enums.get(mm.group(1), mm.group(0))), e)
    if rst:
        g = r"!?\$past\(" + re.escape(rst) + r"(,\d+)?\)"
        e = re.sub(g + r"(&&|\|->)", "", e)
        e = re.sub(r"&&" + g + r"(?=\)|$)", "", e)
    e = re.sub(r"\d+'[dD](\d+)", r"\1", e)
    e = re.sub(r"\d+'[bB]([01]+)", lambda mm: str(int(mm.group(1), 2)), e)
    e = e.replace("'0", "0")
    while e.startswith("(") and e.endswith(")") and len(split_top(e[1:-1], [")("])) == 1 and \
            _balanced(e[1:-1]):
        e = e[1:-1]
    return e


def _balanced(e):

    """Purpose: True when every parenthesis in e closes inside e."""
    d = 0
    for ch in e:
        d += {"(": 1, ")": -1}.get(ch, 0)
        if d < 0:
            return False
    return d == 0


def prop_forms(body, rst, enums=None):

    """
    Purpose: Since: a property body as (antecedent conjuncts, operator,
             consequent conjuncts), normalized; a body with no implication is
             (frozenset(), "", its conjuncts). |=> is also written as $past
             of the antecedent with |->, so `a |=> b` and `$past(a) |-> b`
             compare equal.
    """
    e = norm_expr(strip_clock(body), rst, enums)
    parts = split_top(e, ["|->", "|=>"])
    conj = lambda t: frozenset(norm_expr(x, rst) for x in split_top(norm_expr(t, rst), ["&&"])[::2]  # noqa: E731
                               if x)
    if len(parts) == 1:
        return [(frozenset(), "", conj(parts[0]))]
    ant, op, cons = parts[0], parts[1], "".join(parts[2:])
    forms = [(conj(ant), op, conj(cons))]
    if op == "|=>":
        forms.append((frozenset(f"$past({x})" for x in conj(ant)), "|->", conj(cons)))
    return forms


def strip_clock(body):

    """Purpose: Since: a property body without its clocking event and disable iff."""
    b = body.strip()
    for rx in (r"@\s*\(", r"disable\s+iff\s*\("):
        mm = re.match(rx, b)
        if mm:
            d, j = 0, mm.end() - 1
            for j in range(mm.end() - 1, len(b)):
                d += {"(": 1, ")": -1}.get(b[j], 0)
                if d == 0:
                    break
            b = b[j + 1:].strip()
    return b


def checker_bodies(view):

    """Purpose: Since: the checker's assertion bodies by assertion label (a named property followed to its body)."""
    if not view.get("checker"):
        return {}
    text = re.sub(r"/\*.*?\*/|//[^\n]*", " ", (REPO / view["checker"]).read_text(errors="replace"), flags=re.S)
    props = {mm.group(1): mm.group(2).strip().rstrip(";")
             for mm in re.finditer(r"\bproperty\s+(\w+)\s*;(.*?)\bendproperty\b", text, re.S)}
    out = {}
    for mm in re.finditer(r"\b(\w+)\s*:\s*assert\s+property\s*\(", text):
        d, j = 1, mm.end()
        while j < len(text) and d:
            d += {"(": 1, ")": -1}.get(text[j], 0)
            j += 1
        inner = text[mm.end():j - 1].strip()
        out[mm.group(1)] = props.get(inner, inner)
    return out


# CHECKED_BUT_PULSE: since: the checked_how of a candidate the checker's assertions imply on every edge but the one
#                    after a reset pulse no edge sampled
CHECKED_BUT_PULSE = "implied but after an unsampled reset pulse"


def likely_checked(m, cands, builds=None, proofs=None):

    """
    Purpose: Since: split the candidates into those to judge and those an
             assertion of the checker already says, by a cheap syntactic
             check on normalized text: the same body; or the same operator
             with the checker's antecedent conjuncts a subset of the
             candidate's (the candidate's antecedent is stronger) and the
             candidate's consequent conjuncts a subset of the checker's (its
             consequent is weaker); a mutex !(a && b) as a |-> !b; a
             candidate's contrapositive. Each moved candidate names the
             assertions. Nothing is dropped: the likely checked are listed
             apart, for a person to open.
             Since also: first by logic (implied.py) - builds holds the
             checker read for every build the traces were made with, and a
             candidate the assertions imply in each (checked_how
             "implied") is moved with the assertions the proof needed. The
             syntactic match is then only a fallback, for a candidate the
             proof could not read: where the proof read every assertion the
             match names and still found the candidate not implied, the
             match is not trusted and the candidate stays to be judged.
             proofs, when given, memoizes the proofs by drafted property
             ({sva: [implied, labels or reason]}) - the cache of mine().
    """
    raw = checker_bodies(m.view)
    if not builds:
        keep, moved = likely_checked_against(m, cands, raw)
        return keep, [dict(c, checked_how="same text") for c in moved]
    has_reset = m.reset is not None
    keep, moved = [], []
    for c in cands:
        if not c.get("sva"):
            keep.append(c)
            continue
        if proofs is not None and c["sva"] in proofs:
            ok, why = proofs[c["sva"]][:2]
            how = proofs[c["sva"]][2:]
        else:
            how = []
            ok, why = IM.check_builds(builds, c["sva"], has_reset, how)
            if proofs is not None:
                proofs[c["sva"]] = [ok, why] + how
        # - since: a proof that holds only on the edges no unsampled reset pulse precedes (the checker's
        # out-of-reset guard disarms the edge after one, where the drafted $past(rst_n) guard sees nothing) is
        # moved as that, never as a plain proof
        if ok and how:
            moved.append(dict(c, checked_by=why, checked_how=CHECKED_BUT_PULSE))
            continue
        if ok:
            moved.append(dict(c, checked_by=why, checked_how="implied"))
            continue
        # since: a drafted property proved with no assertion at all, in every build (a restatement through the
        # checker's own definitions that leaves a tautology) checks nothing: listed apart, not judged
        if why == "true by the widths alone":
            moved.append(dict(c, checked_by=[], checked_how="true by construction"))
            continue
        k2, m2 = likely_checked_against(m, [c], raw)
        if not m2:
            keep.append(c)
            continue
        read = all(model is not None and set(m2[0]["checked_by"]) <= set(model.asserts) for _, model in builds)
        if read and why.endswith("not implied by the assertions read"):
            keep.append(c)
        else:
            moved.append(dict(m2[0], checked_how="same text"))
    return keep, moved


def likely_checked_against(m, cands, raw):

    """Purpose: Since: likely_checked() against the bodies given ({label: body}), for the self-check too."""
    rst = m.view["signals"].get(m.reset["port"], m.reset["port"]) if m.reset else None
    enums = {}
    for reg in m.states:
        for v, nm in (reg.get("states") or {}).items():
            enums[nm.split("::")[-1]] = v
    bodies = {lab: prop_forms(b, rst, enums) for lab, b in raw.items()}
    keep, moved = [], []
    for c in cands:
        if not c.get("sva"):
            keep.append(c)
            continue
        forms = prop_forms(c["sva"], rst, enums)
        e = norm_expr(strip_clock(c["sva"]), rst, enums)
        mm = re.fullmatch(r"!\((.*)&&(.*)\)", e)
        if mm and len(split_top(e[2:-1], ["&&"])) == 3:
            a, b = (norm_expr(x, rst) for x in split_top(e[2:-1], ["&&"])[::2])
            forms += [(frozenset([a]), "|->", frozenset([norm_expr("!" + b, rst)])),
                      (frozenset([b]), "|->", frozenset([norm_expr("!" + a, rst)]))]
        for ants, op, cons in list(forms):
            if op == "|->" and len(ants) == 1 and len(cons) == 1:
                neg_ = lambda x: x[1:] if x.startswith("!") and _balanced(x[1:]) and "&&" not in x and \
                    "||" not in x else "!" + x  # noqa: E731
                forms.append((frozenset([neg_(next(iter(cons)))]), "|->", frozenset([neg_(next(iter(ants)))])))
        hits = []
        for lab, bforms in sorted(bodies.items()):
            if any(op == bop and bants <= ants and cons <= bcons and cons
                   for ants, op, cons in forms for bants, bop, bcons in bforms):
                hits.append(lab)
        if hits:
            moved.append(dict(c, checked_by=hits))
        else:
            keep.append(c)
    return keep, moved


def stimulus_pace(m, cands):

    """
    Purpose: Since: split the candidates into those to judge and those that
             most likely say only how the stimulus is paced - listed apart
             (stimulus_pace, ids P1, ...), still in the output, not judged.
             A signal's drivers are the inputs (changing at least
             min_changes times) within max_delay clocks after a change of
             which at least 95% of its own changes fall (since also: and
             whose changes leave at least half the counted clocks outside
             that window, so the match is not chance). A candidate is
             paced when the same rule holds on a driver itself:
               pulse_width   x high at least M (at most N) clocks: a driver
                             never holds a value fewer than M (more than N)
                             clocks
               min_gap       x low at least M clocks: the same
               recurs        b at least once in every N clocks: a driver
                             never holds a value more than N clocks
               eventually    b's changes all follow a driver: how long the
                             wait is depends on when the stimulus moves it
               bounded_response, not_before   the same, when a is not an input
               after_reset   L on the first N clocks after every release: no
                             input moved in those clocks of any release
             Each carries "pace", the reason, naming the driver.
    """
    cfg = m.cfg
    dly = cfg["max_delay"]
    ins = [s for s in m.inputs if s in m.chg and s != (m.reset or {}).get("port") and
           sum(c.bit_count() for c in m.chg[s].values()) >= cfg["min_changes"]]
    win = {}
    for i in ins:
        win[i] = {}
        for t in m.traces:
            c, w = m.chg[i][t.name], 0
            for k in range(dly + 1):
                w |= c << k
            win[i][t.name] = w

    # since also: an input whose changes leave few clocks outside its window (one that toggles faster than
    # max_delay) would "drive" every signal by chance - only an input whose window covers at most half the
    # counted clocks can be a driver
    nv = sum(t.V.bit_count() for t in m.traces) or 1
    ins = [i for i in ins if sum((win[i][t.name] & t.V).bit_count() for t in m.traces) * 2 <= nv]

    def drivers(x):

        """Purpose: The inputs whose changes at least 95% of x's changes follow within max_delay clocks."""
        if x not in m.chg:
            return []
        tot = sum(m.chg[x][t.name].bit_count() for t in m.traces)
        if tot < cfg["min_changes"]:
            return []
        return [i for i in ins if i != x and
                sum((m.chg[x][t.name] & win[i][t.name]).bit_count() for t in m.traces) * 20 >= tot * 19]

    def runs(s, val=None):

        """Purpose: The lengths of the complete runs of s (of value val, or any) between two changes in one segment."""
        out = []
        for t in m.traces:
            pos = positions(m.chg[s][t.name])
            for a, b in zip(pos, pos[1:]):
                if t.since[a + 1] is None or t.since[b] is None or t.since[b] - t.since[a + 1] != b - a - 1:
                    continue
                if val is None or t.values[s][a + 1] == val:
                    out.append(b - a)
        return out

    def stat(i):

        """Purpose: A driver's shortest and longest complete run, or None when it has none."""
        r = runs(i)
        return (min(r), max(r)) if r else None

    def first_moves():

        """Purpose: The fewest clocks after a reset release before any input moved, over every release seen."""
        best = None
        for t in m.traces:
            for a, b in t.segments:
                if a == 0 or not t.in_reset[a - 1]:
                    continue
                first = b - a + 1
                for i in ins:
                    c = m.chg[i][t.name] >> a
                    if c:
                        first = min(first, (c & -c).bit_length())
                best = first if best is None else min(best, first)
        return best

    keep, paced = [], []
    moves = None
    for c in cands:
        tm, sg, why = c["template"], c["signals"], None
        if tm in ("pulse_width", "min_gap") and len(sg) == 1:
            x = sg[0]
            val = 1 if tm == "pulse_width" else 0
            mine_runs = runs(x, val)
            if mine_runs:
                least, most = min(mine_runs), max(mine_runs)
                for i in drivers(x):
                    st = stat(i)
                    if st is None:
                        continue
                    if "at least" in c["rule"] and st[0] >= least:
                        why = f"{i} itself never holds a value fewer than {st[0]} clocks, and {x} follows it"
                    elif "at most" in c["rule"] and st[1] <= most:
                        why = f"{i} itself never holds a value more than {st[1]} clocks, and {x} follows it"
                    if why:
                        break
        elif tm == "recurs" and sg:
            x = sg[-1]
            n = c.get("delay")
            for i in drivers(x):
                st = stat(i)
                if st and n and st[1] <= n:
                    why = f"{i} itself changes at least once in every {st[1]} clocks, and {x} follows it"
                    break
        elif tm in ("eventually", "bounded_response", "not_before") and len(sg) == 2:
            a, b = sg
            if tm == "eventually" or not m.is_input(a):
                dv = drivers(b)
                if dv:
                    why = f"{b} changes only after a change of {', '.join(dv[:2])}; the wait is the stimulus's"
        elif tm == "after_reset" and sg:
            if moves is None:
                moves = first_moves()
            n = c.get("delay")
            if moves is not None and n and moves >= n:
                why = f"no input moved in the first {moves} clocks after any reset release"
        if why:
            paced.append(dict(c, pace=why))
        else:
            keep.append(c)
    return keep, paced


def port_wishlist(m, cands, anoms):

    """
    Purpose: Since: for every signal the checker has no port for, the
             candidates and anomalies that cannot become a property as
             drafted because of it: those it alone blocks (a dut_ port for
             it would make them expressible) and those it blocks with other
             names. The designer decides whether to add a port; this flow
             never adds one.
    """
    out = {}
    for r in cands + anoms:
        if r["expressible"]:
            continue
        miss = [x for x in r["missing_in_checker"] if x in m.roles and m.roles[x] not in ("parameter", "localparam")]
        for x in miss:
            e = out.setdefault(x, {"signal": x, "role": m.roles.get(x), "width": m.widths.get(x), "alone": [],
                                   "with_others": []})
            (e["alone"] if len(miss) == 1 else e["with_others"]).append(r["id"])
    rows = sorted(out.values(), key=lambda e: (-len(e["alone"]), -len(e["with_others"]), e["signal"]))
    for e in rows:
        e["note"] = ("a registered copy is restated with $past" if e["signal"] in getattr(m, "restate", {}) else
                     "no definition over the checker's ports was found" if e["signal"] not in getattr(m, "defs", {})
                     else "its definition uses a name the checker lacks")
    return rows


def rare_findings(m):

    """
    Purpose: Since: behaviour the traces reached only once or twice, and
             input combinations they never reached - not rules, but where a
             corner case sits that nothing may check, or a test is thin:
               rare_value       a value of a signal that is not an input (of
                                at most max_state_values values) held on at
                                most 2 counted clocks
               rare_step        a step a -> b of a small vector that is not
                                an input, a state machine or a counter, seen
                                once or twice among many steps
               rare_pair        two values of two signals (one not an input;
                                state registers and outputs) together on at
                                most 2 counted clocks
               one_kind_pair    two such values together only in the
                                testbench traces, or only in the shadow ones
               unseen_inputs    two 1-bit inputs never at a combination, or
                                a 1-bit input never at a value while a state
                                register held a state it reached
             Each with where it was seen (trace and clock). At most 40 of
             each kind, the rarest first.
    """
    cfg = m.cfg
    small = [s for s in m.signals if s not in getattr(m, "canon", {}) and 1 < len(set(m.counted(s))) <= cfg[
        "max_state_values"]]
    counters = {c["signals"][0] for c in m.found["counter_step"] + m.near["counter_step"]}
    fsm = {r["name"] for r in m.states}
    out = {"rare_value": [], "rare_step": [], "rare_pair": [], "one_kind_pair": [], "unseen_inputs": []}

    def where(hits):

        """Purpose: The first three places of a list of (trace, clock)."""
        return [{"trace": tn, "clock": i} for tn, i in hits[:3]]

    for x in small:
        if m.is_input(x):
            continue
        hits = {}
        for t in m.traces:
            for i, (v, ok) in enumerate(zip(t.values[x], t.valid)):
                if ok:
                    hits.setdefault(v, []).append((t.name, i))
        for v, h in sorted(hits.items()):
            if len(h) <= 2:
                out["rare_value"].append({"signals": [x], "what": f"{x} == {v}", "clocks": len(h), "where": where(h)})
        if x in counters or x in fsm or m.widths[x] == 1:
            continue
        steps = {}
        for t in m.traces:
            for i in positions(m.chg[x][t.name]):
                steps.setdefault((t.values[x][i], t.values[x][i + 1]), []).append((t.name, i + 1))
        total = sum(len(h) for h in steps.values())
        for (a, b), h in sorted(steps.items()):
            if len(h) <= 2 and total >= cfg["near_min_support"]:
                out["rare_step"].append({"signals": [x], "what": f"{x} steps {a} -> {b}", "clocks": len(h),
                                         "of": total, "where": where(h)})
    pairs_of = [s for s in small if m.roles.get(s) == "output" or s in fsm] + \
        [s for s in small if m.widths[s] == 1 and m.roles.get(s) != "output" and s not in fsm]
    for i, x in enumerate(pairs_of):
        for y in pairs_of[i + 1:]:
            if m.is_input(x, y):
                continue
            # since: each combination counted per trace (collections.Counter), and its first three places
            # looked up only for the combinations listed - a list of every clock per combination and pair took
            # pmic_top's five million clocks past the memory; the same rows come out
            counts, kinds, total = [], {}, collections.Counter()
            for t in m.traces:
                c = collections.Counter(itertools.compress(zip(t.values[x], t.values[y]), t.valid))
                counts.append((t, c))
                total.update(c)
                for pq in c:
                    kinds.setdefault(pq, set()).add(t.kind)
            allk = {t.kind for t in m.traces}
            listed = {pq for pq, n in total.items() if n <= 2 or (len(allk) > 1 and len(kinds[pq]) == 1)}
            places = {pq: [] for pq in listed}
            for t, c in counts:
                want = {pq for pq in listed if pq in c and len(places[pq]) < 3}
                if not want:
                    continue
                for k, (p, q, ok) in enumerate(zip(t.values[x], t.values[y], t.valid)):
                    if ok and (p, q) in want:
                        places[(p, q)].append((t.name, k))
                        if len(places[(p, q)]) >= 3:
                            want.discard((p, q))
                            if not want:
                                break
            for (p, q), n in sorted(total.items()):
                what = f"{x} == {p} && {y} == {q}"
                if n <= 2:
                    out["rare_pair"].append({"signals": [x, y], "what": what, "clocks": n, "where": where(places[(p, q)])})
                elif len(allk) > 1 and len(kinds[(p, q)]) == 1:
                    out["one_kind_pair"].append({"signals": [x, y], "what": what, "clocks": n,
                                                 "only_in": sorted(kinds[(p, q)])[0], "where": where(places[(p, q)])})
    ins = [s for s in m.inputs if m.widths[s] == 1 and len(set(m.counted(s))) > 1]
    for i, x in enumerate(ins):
        for y in ins[i + 1:]:
            seen = {(p, q) for t in m.traces for p, q, ok in zip(t.values[x], t.values[y], t.valid) if ok}
            for p in (0, 1):
                for q in (0, 1):
                    if (p, q) not in seen:
                        out["unseen_inputs"].append({"signals": [x, y], "what": f"{x} == {p} && {y} == {q}",
                                                     "clocks": 0})
    for reg in m.states:
        r = reg["name"]
        if r not in m.signals:
            continue
        states = sorted(set(m.counted(r)))
        for x in ins:
            seen = {(p, q) for t in m.traces for p, q, ok in zip(t.values[r], t.values[x], t.valid) if ok}
            for st in states:
                for q in (0, 1):
                    if (st, q) not in seen:
                        out["unseen_inputs"].append({"signals": [r, x], "what": f"{x} == {q} while {r} == {st}",
                                                     "clocks": 0})
    # - since: a combination the RTL's own definitions make impossible (a hard fault while next_state, computed from
    # it on the same clock, is not S_OFF) is no gap of the stimulus: left out, and counted (m.rare_impossible)
    keep = []
    m.rare_impossible = 0
    for e in out["unseen_inputs"]:
        mm = re.fullmatch(r"(\w+) == (\d+) (?:&&|while) (\w+) == (\d+)", e["what"])
        if mm and m.impossible([(mm.group(1), int(mm.group(2))), (mm.group(3), int(mm.group(4)))]):
            m.rare_impossible += 1
            continue
        keep.append(e)
    out["unseen_inputs"] = keep
    for k in out:
        out[k] = sorted(out[k], key=lambda e: (e["clocks"], e["what"]))[:40]
    return out


def differential(m):

    """
    Purpose: Since: the rules that hold on the traces of one kind but not on
             all - the one- and two-signal templates mined again over the
             testbench traces alone and the shadow traces alone. A rule of
             one kind absent from the mining over every trace and from the
             other kind's is (most likely) broken by the other kind: a
             testbench rule the shadow stimulus breaks is a behaviour the
             testbench never reaches, a shadow rule the testbench breaks one
             the shadow profile never reaches. Pruning can differ between
             the minings, so each is a lead, not a fact. At most 30 per
             direction, the most supported first.
    """
    full = {(tm, c["rule"]) for tm in TEMPLATES for c in collect_rules(m, m.found[tm], tm)}
    subs = {}
    for kind in ("testbench", "shadow"):
        sub = m.subset(kind)
        if sub is None:
            return {}
        sub.run(core=True)
        subs[kind] = {(tm, r["rule"]): r for tm in TEMPLATES for r in collect_rules(sub, sub.found[tm], tm)}
    # a rule with a fixed number in it says nothing across builds of different parameter values: the number is
    # one build's (a count's bound), so it is left out when the kinds were built differently
    pk = {kind: {json.dumps(t.params, sort_keys=True) for t in m.traces if t.kind == kind} for kind in subs}
    numeric = re.compile(r"\b\d+'d\d+\b|[=<>] \d+\b|\{[\d, ]+\}")
    out = {}
    for kind, other in (("testbench", "shadow"), ("shadow", "testbench")):
        rows = [dict(r, template=k[0]) for k, r in subs[kind].items() if k not in full and k not in subs[other]
                and not (pk["testbench"] != pk["shadow"] and numeric.search(k[1]))]
        rows.sort(key=lambda r: (-r["support"], r["template"], r["rule"]))
        # since also: each row is tested directly on the other kind's traces - broken there (where first),
        # never exercised there (its antecedent never held: a case the other kind never reaches), or held
        # there too, when the two minings only pruned it differently: such a row is no differential and is
        # left out; at most 30 are kept per direction
        kept = []
        for r in rows:
            if len(kept) >= 30:
                break
            r["on_" + other] = test_on(m, other, r.get("body"))
            r.pop("body", None)
            res = r["on_" + other]
            if res.get("fired") and not res.get("broken"):
                m.drop("a differential rule that holds on the other kind when tested directly")
                continue
            kept.append(r)
        out[f"holds_only_on_{kind}"] = kept
    return out


def collect_rules(m, found, tmpl):

    """
    Purpose: A template's raw rules as {rule, support, signals}: their text only, for comparing minings.
             Since also: and body, the drafted property in the module's own names (None when there is none).
    """
    out = []
    for c in found:
        d = draft(m, c, tmpl, {}, {})
        out.append({"rule": d[0], "support": c["support"], "signals": c["signals"], "body": d[1] or None})
    return out


def test_on(m, kind, body):

    """
    Purpose: Since: a drafted property (the module's own names) evaluated
             directly on every trace of one kind, clock by clock, under the
             reset as an assertion's disable iff (a clock it reads that is
             not counted gives no attempt). Returns {"fired": attempts,
             "broken": 0} when it held on all of them, {"fired": attempts
             so far, "broken": 1, "at": {trace, clock}} at the first break
             (the scan stops there), or {"untested": why}.
    """
    if not body:
        return {"untested": "no drafted property"}
    try:
        p = IM.parse(body)
    except IM.Unsupported as ex:
        return {"untested": str(ex)}
    rst = m.reset["port"] if m.reset else None
    fired = 0
    for t in m.traces:
        if t.kind != kind:
            continue

        def get(name, i, t=t):

            """Purpose: A signal's value at clock i of trace t, None where the clock is not counted."""
            if name == rst:
                return (0 if t.in_reset[i] else 1) if m.reset["active"] == 0 else (1 if t.in_reset[i] else 0)
            return t.values[name][i] if t.valid[i] else None

        widths = dict(t.widths)
        if rst:
            widths[rst] = 1
        consts = dict(t.params)
        # Since: an enum constant of a package the checker imports with ::* (S_OFF) reads as its value
        for k, v in (m.view.get("imported") or {}).items():
            if v is not None and k not in widths:
                consts.setdefault(k, v)
        S = IM.Sampled(widths, consts, get)
        try:
            for i in positions(t.V):
                f, ok = S.attempt(p, i)
                fired += f
                if f and not ok:
                    return {"fired": fired, "broken": 1, "at": {"trace": t.name, "clock": i}}
        except (IM.Unsupported, KeyError) as ex:
            return {"untested": str(ex) or "unknown name"}
    return {"fired": fired, "broken": 0}


def cache_of(module, cfg, view):

    """
    Purpose: Since: the key of the module's mining cache - a hash of its
             traces.json, the thresholds, the source of every script of
             this folder, the module's checker and the binds - and the
             cache kept beside the traces when its key is the same (else an
             empty one).
    """
    h = hashlib.sha256()
    # since: traces.json without what a recapture always changes and the mining never reads - each trace's
    # and the capture's wall-clock time (secs) and the commit it was made at (the scripts, the checker and
    # the binds are hashed themselves below) - so a recapture of the same design keeps the proofs, which
    # over a large checker (reg_file's) take hours to make again
    man = json.loads((OUT / module / "traces.json").read_text())
    man.pop("commit", None)
    for r in man.get("traces", []):
        r.pop("secs", None)
    if isinstance(man.get("saturation"), dict):
        man["saturation"].pop("secs", None)
    h.update(json.dumps(man, sort_keys=True).encode())
    h.update(json.dumps(cfg, sort_keys=True).encode())
    for f in sorted(HERE.glob("*.py")):
        h.update(f.name.encode() + f.read_bytes())
    for f in ([view["checker"]] if view.get("checker") else []) + ["sva/bind_sva.sv"]:
        if (REPO / f).exists():
            h.update((REPO / f).read_bytes())
    key = h.hexdigest()
    cf = OUT / module / "mine_cache.json"
    try:
        old = json.loads(cf.read_text()) if cf.exists() else {}
    except ValueError:
        old = {}
    return key, ({k: v for k, v in old.items() if k != "key"} if old.get("key") == key else {})


def mine(module, cfg):

    """Purpose: Mine the module's captured traces; write candidates.json and .md. Returns the result dict."""
    mf = OUT / module / "traces.json"
    if not mf.exists():
        sys.exit(f"{module}: no traces - run make mine MODULE={module} (capture.py) first")
    manifest = json.loads(mf.read_text())
    m = Miner(manifest, cfg)
    m.run()
    # since also: by logic first - the checker read for every build the traces were made with (implied.py)
    rstc = m.view["signals"].get(m.reset["port"], m.reset["port"]) if m.reset else None
    builds = IM.load_builds(module, m.view, manifest, rstc)
    # - since: the registers the DUT resets asynchronously, and the checker's out-of-reset guard: a rule restated
    # one clock or more back through such a register is drafted under that guard (record())
    m.async_regs = set(IM.dut_resets(m.view, manifest)[1])
    m.oor_guard = IM.out_of_reset_guard(builds)
    cands = collect(m)
    # since: the candidates an assertion of the checker already says are listed apart (likely_checked), and
    # the rest numbered again so the judge sees M1, M2, ... without gaps
    # since also: the proofs and the differential are kept in a cache beside the traces, valid while the traces,
    # the thresholds, these scripts, the checker and the binds are the same - a rerun reads them back
    key, cache = cache_of(module, cfg, m.view)
    proofs = cache.get("implied", {})
    cands, checked = likely_checked(m, cands, builds, proofs)
    # since also: the candidates that most likely say only how the stimulus is paced are listed apart too
    cands, paced = stimulus_pace(m, cands)
    for i, r in enumerate(cands, 1):
        r["id"] = f"M{i}"
    for i, r in enumerate(checked, 1):
        r["id"] = f"L{i}"
    for i, r in enumerate(paced, 1):
        r["id"] = f"P{i}"
    anoms, events = anomalies(m)
    wish = port_wishlist(m, cands + checked + paced, anoms)
    rare = rare_findings(m)
    # since: how many never-reached combinations the RTL's definitions make impossible (left out of rare)
    rare_impossible = getattr(m, "rare_impossible", 0)
    if "differential" in cache:
        diff = cache["differential"]
        for k, v in cache.get("differential_dropped", {}).items():
            m.drop(k, v)
    else:
        before = dict(m.dropped)
        diff = differential(m)
        cache["differential"] = diff
        cache["differential_dropped"] = {k: v - before.get(k, 0) for k, v in m.dropped.items()
                                         if v != before.get(k, 0)}
    cache["implied"] = proofs
    (OUT / module / "mine_cache.json").write_text(json.dumps(dict(cache, key=key), indent=0) + "\n")
    traces = [{"name": t.name, "kind": t.kind, "vcd": r["vcd"], "scope": r["scope"], "verdict": r.get("verdict"),
               "seeds": t.seeds, "clocks": t.n, "counted": t.V.bit_count(), "in_reset": t.reset_clocks,
               "x_clocks": t.x_clocks, "parameters": t.params, "command": r.get("command"),
               "unsampled_pulses": len(t.pulses), "pulses": t.pulses[:PULSES_LISTED]}
              for t, r in zip(m.traces, manifest["traces"])]
    qf = OUT / module / "quality.json"
    qual = json.loads(qf.read_text()) if qf.exists() else None
    # nothing of the wall clock goes into candidates.json - not the day it was mined, not how long the
    # capture took (traces.json and quality.json keep that) - so a recapture of the same design gives
    # the same file byte for byte; the day is written in candidates.md's title only
    sat = {k: v for k, v in (manifest.get("saturation") or {}).items() if k != "secs"} or None
    res = {"module": module, "commit": manifest.get("commit"),
           "clock": m.clock, "reset": m.reset, "checker": m.view["checker"], "thresholds": cfg,
           "signals": [dict({"name": s, "role": m.roles[s], "width": m.widths[s]},
                            **({"widths": m.widths_per[s]} if s in m.width_varies else {})) for s in m.signals],
           "state_registers": [{"name": r["name"], "source": r["source"]} for r in m.states],
           "aliases": {**m.aliases, **m.canon}, "traces": traces, "skipped_traces": manifest.get("skipped", []),
           "saturation": sat, "quality_gaps": (qual or {}).get("gaps"),
           "mixed_parameters": m.mixed, "dropped": m.dropped,
           "counts": {t: sum(c["template"] == t for c in cands) for t in TEMPLATES},
           "anomaly_counts": {t: sum(a["template"] == t for a in anoms) for t in TEMPLATES},
           "candidates": cands, "anomalies": anoms, "events": events,
           "definitions": {x: {"rule": f"{x} == {m.def_text(x, {})}", "sva": m.def_text(x, m.view["signals"]),
                               "vars": d["vars"], "combos": d["combos"], "support": d["support"],
                               **({"from": "rtl"} if d.get("from") == "rtl" else {})}
                           for x, d in sorted(m.defs.items())},
           "port_wishlist": wish, "rare": rare,
           "rare_impossible": rare_impossible, "differential": diff, "likely_checked": checked,
           "likely_checked_counts": {t: sum(c["template"] == t for c in checked) for t in TEMPLATES},
           "stimulus_pace": paced}
    (OUT / module / "candidates.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / module / "candidates.md").write_text(report(res, datetime.date.today().isoformat()))
    return res


def width_text(sig):

    """Purpose: A signal record's width for the report: one number, or the range when the builds differ."""
    ws = sorted(set((sig.get("widths") or {}).values()))
    return f"{ws[0]} to {ws[-1]}" if len(ws) > 1 else str(sig["width"])


def window_text(e, sig_order):

    """Purpose: An event's window as a fixed-width grid: one row per signal, one column per clock, the break marked."""
    w = e["window"]
    n = len(w["reset"])
    cols = [i - w["break_at"] for i in range(n)]
    cell = lambda v: "x" if v is None else str(v)  # noqa: E731
    width = max([len(cell(v)) for vs in w["rows"].values() for v in vs] + [len(str(c)) + 1 for c in cols] + [1])
    name_w = max([len(s) for s in w["rows"]] + [5])
    head = " " * name_w + " " + " ".join(("*0" if c == 0 else str(c)).rjust(width) for c in cols)
    lines = [head, "reset".ljust(name_w) + " " + " ".join(("R" if r else ".").rjust(width) for r in w["reset"])]
    for s in sig_order:
        if s in w["rows"]:
            lines.append(s.ljust(name_w) + " " + " ".join(cell(v).rjust(width) for v in w["rows"][s]))
    return "\n".join(lines)


def extra_text(c):

    """Purpose: The details a candidate or anomaly carries beside its support, as a parenthesis."""
    extra = []
    for k in ("delay", "open", "distinct", "strict", "rises", "pulses", "gaps", "shortest", "held", "ends"):
        if k in c:
            extra.append(f"{k} {c[k]}")
    if "steps" in c and isinstance(c["steps"], dict):
        extra.append("steps " + ", ".join(f"{k} {v}" for k, v in c["steps"].items()))
    if c.get("note"):
        extra.append(c["note"])
    return f" ({'; '.join(extra)})" if extra else ""


def prop_text(c):

    """Purpose: A record's drafted property for the tables, or why there is none."""
    if c["sva"]:
        return f"`{c['sva']}`"
    if c.get("why_not"):
        return f"not expressible as drafted: {c['why_not']}"
    return f"not expressible: the checker has no {', '.join(c['missing_in_checker'])}"


def report(res, date):

    """Purpose: candidates.json as Markdown, for a person to read; date is the day it was mined."""
    r = res
    lines = [f"# Trace-mined candidates for `{r['module']}` - {date} - commit {r['commit']}", "",
             "Candidate invariants: rules no sampled clock of any trace below broke, with enough support. "
             "Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the "
             "mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with "
             "strong support but were broken a few times, with every break shown.", "",
             f"Sampled at every rising edge of `{r['clock']}`; clocks with "
             + (f"`{r['reset']['port']}` at {r['reset']['active']} (reset asserted)" if r["reset"] else "no reset")
             + " or any signal at x/z are left out.", "",
             "| Trace | Kind | Clocks | Counted | In reset | Parameters |", "|---|---|---:|---:|---:|---|"]
    for t in r["traces"]:
        seeds = t["seeds"]
        stext = (f" seeds {seeds[0]}-{seeds[-1]}" if len(seeds) > 2 else " seeds " + ", ".join(map(str, seeds))) \
            if seeds else ""
        lines.append(f"| {t['name']} | {t['kind']}{stext} "
                     f"| {t['clocks']} | {t['counted']} | {t['in_reset']} | "
                     f"{', '.join(f'{k}={v}' for k, v in t['parameters'].items()) or '-'} |")
    for s in r["skipped_traces"]:
        lines.append(f"\nNot captured: {s['trace']} - {s['why']}")
    pulses = [(t["name"], p) for t in r["traces"] for p in t.get("pulses") or []]
    if pulses:
        lines += ["", "Pulses no clock edge sampled - an input or the reset that moved and came back between two "
                      "rising edges, which every rule here, sampled at the edges, cannot see; a break within "
                      f"{r['thresholds']['window']} clocks after one is marked: " + "; ".join(
                          f"`{p['signal']}` to {p['value']} in {n} at {p['start']}-{p['end']} "
                          f"(before clock {p['edge']})" for n, p in pulses[:PULSES_LISTED])
                  + ("; ..." if len(pulses) > PULSES_LISTED else "") + "."]
    if r.get("saturation"):
        lines += ["", f"Capture: {r['saturation']['stopped']}. The trace-quality report (quality.md) says what the "
                      "traces reached and what they cannot speak about."]
    lines += ["", "Thresholds: " + ", ".join(f"{k} {v}" for k, v in r["thresholds"].items()) + ".", "",
              "Signals: " + ", ".join(f"`{s['name']}` ({s['role']}, {width_text(s)} bit)" for s in r["signals"]) + "."]
    if r.get("state_registers"):
        lines += ["", "State registers: " + ", ".join(f"`{s['name']}` ({s['source']})"
                                                               for s in r["state_registers"]) + "."]
    if r["aliases"]:
        lines += ["", "Left out as another name of the same value: " + ", ".join(
            f"`{a}` = `{b}`" for a, b in r["aliases"].items()) + "."]
    lines += ["", "| Template | Candidates | Anomalies |", "|---|---:|---:|"] + [
        f"| {t} | {n} | {r['anomaly_counts'].get(t, 0)} |" for t, n in r["counts"].items()
        if n or r["anomaly_counts"].get(t)] + [f"| **total** | {len(r['candidates'])} | {len(r['anomalies'])} |"]
    if r["dropped"]:
        lines += ["", "Not listed: " + "; ".join(f"{n} {why}" for why, n in sorted(r["dropped"].items())) + "."]
    if r.get("definitions"):
        lines += ["", "Definitions (since): signals the checker has no port for, each a function of signals it "
                      "can see on every counted clock - on the value combinations the traces reached, a combination "
                      "never reached being a don't-care. Every candidate and anomaly over such a signal is drafted "
                      "with the function in its place (its note says restated): "
                  + "; ".join(f"`{d['rule']}` ({d['combos']} combinations seen)" if d.get("from") != "rtl" else
                              f"`{d['rule']}` (since: its RTL expression, confirmed on every counted clock)"
                              for d in r["definitions"].values())
                  + "."]
    lines += ["", "## Candidates", "", "| Id | Template | Rule | Support | Property in the checker's names |",
              "|---|---|---|---:|---|"]
    for c in r["candidates"]:
        lines.append(f"| {c['id']} | {c['template']} | `{c['rule']}` | {c['support']}{extra_text(c)} | {prop_text(c)} |")
    if r.get("likely_checked"):
        lines += ["", "## Likely already checked", "", "Since: candidates that an assertion of the checker already "
                  "says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and "
                  "a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed "
                  "apart and not judged; open them to check the match.",
                  "Since also: \"implied\" - the assertions named (with the checker's own helper signals and "
                  "models) imply the candidate in every build the traces were made with, proved over every value "
                  "of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously "
                  "reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not "
                  "read as $past(rst_n). \"same text\" - only the syntactic match, where the proof could not "
                  "read the candidate or an assertion. Since also: \"true by construction\" - the drafted property "
                  "is proved with no assertion at all (a restatement through the checker's own definitions that "
                  "leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the "
                  "DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset "
                  "value on that clock) and the checker model registers' bounds proved by induction; \""
                  + CHECKED_BUT_PULSE + "\" - the assertions imply the candidate on every edge but the one after "
                  "a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted "
                  "$past(rst_n) guard does not see (the drafted form may not hold there).", "", "<details><summary>"
                  f"{len(r['likely_checked'])} candidate(s)</summary>", "",
                  "| Id | Template | Rule | Support | Property | Checked by | How |", "|---|---|---|---:|---|---|---|"]
        for c in r["likely_checked"]:
            lines.append(f"| {c['id']} | {c['template']} | `{c['rule']}` | {c['support']} | {prop_text(c)} | "
                         f"{', '.join(c['checked_by']) or 'no assertion'} | {c.get('checked_how', 'same text')} |")
        lines += ["", "</details>"]
    if r.get("stimulus_pace"):
        lines += ["", "## Stimulus pace", "", "Since: candidates that most likely say only how the stimulus is paced: "
                  "the same rule holds on an input that drives the signal (its changes follow that input's), so "
                  "the traces cannot tell the design's rule from the stimulus's pace. Listed apart and not judged; "
                  "a shadow profile with a faster or slower input is what would tell them apart.", "",
                  "<details><summary>" f"{len(r['stimulus_pace'])} candidate(s)</summary>", "",
                  "| Id | Template | Rule | Support | Property | Why |", "|---|---|---|---:|---|---|"]
        for c in r["stimulus_pace"]:
            lines.append(f"| {c['id']} | {c['template']} | `{c['rule']}` | {c['support']} | {prop_text(c)} | "
                         f"{c['pace']} |")
        lines += ["", "</details>"]
    if r.get("port_wishlist"):
        lines += ["", "## Port wishlist", "", "Since: signals the checker has no `dut_` port for, with the candidates "
                  "and anomalies above that cannot become a property as drafted because of them - those the signal "
                  "alone blocks (a port for it would make them expressible) and those it blocks with other names. "
                  "Adding a port is the designer's decision; this flow never adds one.", "",
                  "| Signal | Role | Width | Alone | With other names | Note |", "|---|---|---:|---|---|---|"]
        for e in r["port_wishlist"]:
            lines.append(f"| `{e['signal']}` | {e['role']} | {e['width']} | {', '.join(e['alone']) or '-'} | "
                         f"{', '.join(e['with_others']) or '-'} | {e['note']} |")
    if any((r.get("rare") or {}).values()):
        words = {"rare_value": "values held on at most 2 counted clocks", "rare_step": "steps seen once or twice",
                 "rare_pair": "two values together on at most 2 counted clocks",
                 "one_kind_pair": "two values together in only one kind of trace",
                 "unseen_inputs": "input combinations never reached"}
        lines += ["", "## Rare and unreached behaviour", "", "Since: not rules - behaviour the traces reached only "
                  "once or twice (a corner case nothing may check) and input combinations they never reached (a "
                  "thin test or a contract that forbids them). For test-weakness notes; nothing here is judged."]
        if r.get("rare_impossible"):
            lines += ["", f"Since: {r['rare_impossible']} never-reached combination(s) left out - the RTL's own "
                      "same-clock definitions make them impossible (proved in every build), so they are no gap "
                      "of the stimulus."]
        for k, rows in r["rare"].items():
            if rows:
                lines += ["", f"- {words[k]}: " + "; ".join(
                    f"`{e['what']}`" + (f" ({e['clocks']} clock{'s' if e['clocks'] != 1 else ''}"
                                        + (f" of {e['of']} steps" if e.get("of") else "")
                                        + (f", only in {e['only_in']}" if e.get("only_in") else "")
                                        + (", " + ", ".join(f"{w['trace']} clock {w['clock']}" for w in e["where"])
                                           if e.get("where") and e["clocks"] <= 2 else "") + ")"
                                        if e["clocks"] else "") for e in rows)]
    if any((r.get("differential") or {}).values()):
        lines += ["", "## Differential: testbench against shadow traces", "", "Since: one- and two-signal rules that "
                  "hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule "
                  "the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. "
                  "Leads for test-weakness notes, not candidates; nothing here is judged.",
                  "Since also: each rule was tested directly on the other kind's traces - \"broken at\" the first "
                  "clock there that breaks it, or \"never exercised\" when its antecedent never held there (a "
                  "case that kind of trace never reaches); a rule that held there too is left out."]

        def other_text(e):

            """Purpose: Since also: what the direct test on the other kind's traces found, as a parenthesis."""
            res = next((v for kk, v in e.items() if kk.startswith("on_")), None) or {}
            if res.get("broken"):
                return f"; broken at {res['at']['trace']} clock {res['at']['clock']}"
            if "fired" in res and not res["fired"]:
                return "; never exercised"
            return f"; not tested: {res['untested']}" if res.get("untested") else ""

        for k, rows in r["differential"].items():
            if rows:
                lines += ["", f"- holds only on the {k.split('_')[-1]} traces: " + "; ".join(
                    f"{e['template']} `{e['rule']}` ({e['support']}{other_text(e)})" for e in rows)]
    lines += ["", "## Anomalies", ""]
    if not r["anomalies"]:
        lines += ["No near-rule: no rule with enough support was broken on only a few clocks."]
    else:
        lines += ["Each anomaly is a rule that held on its support but was broken on the events named. The property "
                  "drafted is the rule itself - the one the break fails. A break is marked right after reset when "
                  f"it is within {r['thresholds']['reset_window']} clocks of a reset release.", "",
                  "| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |",
                  "|---|---|---|---:|---|---|---|"]
        for a in r["anomalies"]:
            where = ", ".join(sorted({b["event"] for b in a["breaks"]}, key=lambda e: int(e[1:])))
            brk = f"{a['episodes']} time{'s' if a['episodes'] > 1 else ''}" + \
                (", only right after reset" if a["only_after_reset"] else "") + \
                ((", only after an unsampled pulse" if a["after_pulse"] == a["episodes"] else
                  f", {a['after_pulse']} after an unsampled pulse") if a.get("after_pulse") else "")
            # since: a folded family names its other members' rules in the same row
            fam = "; family of " + str(len(a["family"])) + ": " + ", ".join(f"`{x['rule']}`" for x in a["family"][1:]) \
                if a.get("family") else ""
            lines.append(f"| {a['id']} | {a['template']} | `{a['rule']}`{fam} | {a['support']}{extra_text(a)} | {brk} | "
                         f"{where} | {prop_text(a)} |")
        lines += ["", "### Events", "",
                  "Each window shows the module's signals (or, for a large module, those involved, the state "
                  "registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; "
                  "`R` marks a clock in reset."]
        order = [s["name"] for s in r["signals"]]
        for e in r["events"]:
            lines += ["", f"**{e['id']}** - trace `{e['trace']}`, clock {e['clock']} (VCD time {e['time']}), "
                          f"{e['since_release']} clocks into its run of counted clocks"
                          + (" after a reset" if e["after_reset"] else "")
                          + (f", {e['after_pulse']}" if e.get("after_pulse") else "")
                          + f"; breaks {', '.join(e['anomalies'])}.",
                      "", "```", window_text(e, order), "```"]
    return "\n".join(lines) + "\n"


# SELF_CHECK_PORTS: module headers and the port names port_names() must find in each
SELF_CHECK_PORTS = (
    ("(input wire logic clk, input wire logic rst_n, input wire state_t state_out", ["clk", "rst_n", "state_out"]),
    ("#(parameter int W = 4, parameter logic [1:0] M = 2'd1) (input logic [W-1:0] a, b, output logic y);",
     ["a", "b", "y"]),
    ("import pkg::*; (input wire logic [pkg::TRIP_W-1:0] trip, input pkg::state_t st, input logic signed [3:0] s)",
     ["trip", "st", "s"]),
    ("(input wire clk, input var logic q, input logic [3:0] mem [0:7], input logic [1:0][3:0] packed2)",
     ["clk", "q", "mem", "packed2"]),
    ("(input state_t cur_state, next_state, input logic [$clog2(N)-1:0] idx)", ["cur_state", "next_state", "idx"]),
)

# SELF_CHECK_NAMES: expressions and the names names_in() must find in each
SELF_CHECK_NAMES = (
    ("int'(trip_run) <= WINDOW_RUN && int'(trip_run) >= 1", {"trip_run", "WINDOW_RUN"}),
    ("unsigned'(a) == signed'(b) + logic'(c) && W'(d) == 4'(e)", {"a", "b", "c", "W", "d", "e"}),
    ("st inside {pmic_types_pkg::RUN, 2'd1} && $past(q, 2) == 1'b0", {"st", "q"}),
    ("foo_bar == bogus_name", {"foo_bar", "bogus_name"}),
)


# SELF_CHECK_SAME: since - pairs of property bodies the likely-checked match must find the same (the first
#                  stronger or equal), and pairs it must not
SELF_CHECK_SAME = (
    ("$past(rst_n) |-> (pgood_LED == $past(pgood))", "@(posedge clk) disable iff (!rst_n) $past(rst_n) |->"
     "(pgood_LED == $past(pgood))", True),
    ("$past(rst_n) && a && b |=> (q == 3'd2)", "a |=> ((q == 2) && r)", True),
    ("!(x && y)", "x |-> !y", True),
    ("a |-> b", "a |-> c", False),
    ("a |=> b", "a |-> b", False),
)


def self_check():

    """
    Purpose: Check the pieces of this file that read SystemVerilog text
             against small fixed examples, so a change to them that breaks
             one is seen at once. Returns the failures (empty when every
             check holds).
    """
    fails = []
    for head, want in SELF_CHECK_PORTS:
        got = port_names(head)
        if got != want:
            fails.append(f"port_names({head!r}) gave {got}, not {want}")
    for args, want in (((3, 5), "3'd5"), ((3, 24), "24"), ((4, 74), "74"), ((None, 7), "7"), ((1, 1), "1'd1")):
        if sized(*args) != want:
            fails.append(f"sized{args} gave {sized(*args)}, not {want}")
    rtl = ("localparam logic [1:0] IDLE = 2'd0, RUN = 2'd1; localparam int LIMIT = 9;\n"
           "always_ff @(posedge clk) begin cur <= IDLE; if (go) cur <= RUN; count <= count + 1'b1; "
           "max_on <= LIMIT; end")
    sig = {"cur": {"width": 2, "role": "internal"}, "count": {"width": 3, "role": "internal"},
           "max_on": {"width": 7, "role": "output"}, "fsm_q": {"width": 3, "role": "internal"},
           "go": {"width": 1, "role": "input"}}
    got = {r["name"]: (r["source"], r["fsm"]) for r in Q.state_registers(rtl, {}, sig)}
    want = {"cur": ("localparam", True), "count": ("small", False), "fsm_q": ("name", True)}
    if got != want:
        fails.append(f"state_registers() gave {got}, not {want}")
    # a reset pulse a quarter period after an edge, back before the next: no edge samples it
    import tempfile
    vcd = ("$timescale 1ps $end\n$scope module t $end\n$var wire 1 ! clk $end\n$var wire 1 \" rst_n $end\n"
           "$upscope $end\n$enddefinitions $end\n#0\n0!\n1\"\n#10\n1!\n#15\n0\"\n#18\n1\"\n#20\n0!\n#30\n1!\n"
           "#40\n0!\n#50\n1!\n")
    with tempfile.NamedTemporaryFile("w", suffix=".vcd", delete=False) as f:
        f.write(vcd)
    found = []
    times, _, _ = Q.sample(pathlib.Path(f.name), "t", "clk", [], None, ["rst_n"], found)
    pathlib.Path(f.name).unlink()
    want = [{"signal": "rst_n", "start": 15, "end": 18, "value": 0, "edge": 1}]
    if times != [10, 30, 50] or found != want:
        fails.append(f"sample() found the edges {times} and the pulses {found}, not [10, 30, 50] and {want}")
    for cand, body, want in SELF_CHECK_SAME:
        m0 = type("M", (), {})()
        m0.view, m0.reset, m0.states = {"signals": {"rst_n": "rst_n"}, "checker": None}, {"port": "rst_n"}, []
        got = bool(likely_checked_against(m0, [{"sva": cand}], {"a_x": body})[1])
        if got != want:
            fails.append(f"likely_checked({cand!r} against {body!r}) gave {got}, not {want}")
    # since: the logical match (implied.py) on its own small examples
    fails += IM.self_check()
    for expr, want in (("a && (b || c) |-> d", ["a", "&&", "(b || c)", "|->", "d"]),):
        got = [x.strip() for x in split_top(expr, ["&&", "|->"])]
        if got != want:
            fails.append(f"split_top({expr!r}) gave {got}, not {want}")
    # since: how far back a drafted property reads, and the checker's out-of-reset guard found by logic - a
    # register an asynchronous reset clears and that is high otherwise, never one that also falls out of reset
    for expr, want in (("a |-> b", 0), ("$past(a, 3) && $rose(b)", 3), ("$past($past(a)) |=> $stable(b)", 2)):
        if past_depth(expr) != want:
            fails.append(f"past_depth({expr!r}) gave {past_depth(expr)}, not {want}")
    # since: an RTL expression written back as text reads the same once parsed again, every name renamed
    for expr in ("running && (fault_reg == '0) && (a | b[2] | {c, d} != 2'd3)", "x ? W'(y + 1) : z inside {1, 2}"):
        e = IM.parse(expr)
        if IM.parse(expr_text(e, {})) != e:
            fails.append(f"expr_text({expr!r}) does not read back the same")
    if expr_text(IM.parse("a && b"), {"a": "dut_a"}) != "(dut_a && b)":
        fails.append("expr_text does not rename")
    # since: a combination the RTL's same-clock definition makes impossible, and one it allows
    fake = type("M", (), {})()
    fake.traces = [type("T", (), {"params": {}, "widths": {"f": 1, "a": 1, "n": 2}})()]
    fake.signals, fake.widths, fake.aliases, fake.rtl_enums = ["f", "a", "n"], {"f": 1, "a": 1, "n": 2}, {}, {}
    fake.rtl_comb = {"n": IM.parse("f ? 2'd0 : (a ? 2'd1 : 2'd2)")}
    for conds, want in (([("f", 1), ("n", 1)], True), ([("f", 0), ("n", 1)], False), ([("a", 1), ("n", 2)], True),
                        ([("a", 0), ("n", 2)], False)):
        if Miner.impossible(fake, conds) != want:
            fails.append(f"impossible({conds}) gave {not want}, not {want}")
    one = ("num", 1, 1, False)
    for ff, want in (({"oor": (one, "rst_n", ("num", 0, 1, False))}, "oor"),
                     ({"oor": (("id", "a"), "rst_n", ("num", 0, 1, False))}, None),
                     ({"oor": (one, None, None)}, None)):
        mm = IM.Model({}, {"a": 1, "rst_n": 1, "oor": 1, "pulse:rst_n": 1}, {}, ff, {}, "rst_n")
        got = IM.out_of_reset_guard([("testbench", mm)])
        if got != want:
            fails.append(f"out_of_reset_guard({ff}) gave {got}, not {want}")
    for expr, want in SELF_CHECK_NAMES:
        got = names_in(expr)
        if got != want:
            fails.append(f"names_in({expr!r}) gave {sorted(got)}, not {sorted(want)}")
    return fails


def main():

    """Purpose: The command line in the file header."""
    ap = argparse.ArgumentParser(description="mine candidate invariants and anomalies from a module's captured traces")
    ap.add_argument("--module")
    ap.add_argument("--self-check", action="store_true", help="check the SystemVerilog readers and exit")
    for k, v in DEFAULTS.items():
        ap.add_argument("--" + k.replace("_", "-"), type=type(v), default=v)
    a = ap.parse_args()
    if a.self_check:
        fails = self_check()
        for f in fails:
            print("    " + f)
        print("mine.py self-check:", "FAILED" if fails else "ok")
        sys.exit(1 if fails else 0)
    if not a.module:
        ap.error("--module is required")
    cfg = {k: getattr(a, k) for k in DEFAULTS}
    res = mine(a.module, cfg)
    print(f"{a.module}: {len(res['candidates'])} candidate(s) - " + ", ".join(
        f"{t} {n}" for t, n in res["counts"].items() if n))
    print(f"    {len(res['anomalies'])} anomal{'y' if len(res['anomalies']) == 1 else 'ies'} in {len(res['events'])} "
          "event(s)" + (" - " + ", ".join(f"{t} {n}" for t, n in res["anomaly_counts"].items() if n)
                        if res["anomalies"] else ""))
    print(f"    {(OUT / a.module / 'candidates.md').relative_to(REPO)}")


if __name__ == "__main__":
    main()
