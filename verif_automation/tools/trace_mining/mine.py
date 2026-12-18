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
#
# Global variables: HERE, REPO, OUT, TEMPLATES, DEFAULTS, WIDTH_NAME,
#                   IDENT, PRIORITY - see below

import argparse
import datetime
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import capture  # noqa: E402
import quality as Q  # noqa: E402

# REPO: the repository root
REPO = capture.REPO
# OUT: where capture.py left the traces, and where the candidates go
OUT = capture.OUT
# TEMPLATES: every template, in the order candidates are listed
TEMPLATES = ("constant", "range", "onehot", "onehot0", "eq", "neq", "le", "implies", "mutex", "next",
             "bounded_response", "sticky", "changes_only_when", "changes_with", "changes_need_input", "counter_step",
             "transitions")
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
DEFAULTS = {"min_support": 10, "min_changes": 5, "min_distinct": 3, "max_state_values": 8, "max_delay": 8,
            "max_causes": 2, "max_density": 0.5, "near_max_breaks": 3, "near_max_rate": 0.01,
            "near_min_support": 50, "window": 8, "reset_window": 2, "max_anomalies": 60, "near_per_event": 8}
# WIDTH_NAME: a parameter that is a width, never written in place of a value
WIDTH_NAME = re.compile(r"(_W|WIDTH)$", re.I)
# IDENT: an identifier in a drafted property
IDENT = re.compile(r"(?<![$\w'])[A-Za-z_]\w*")
# PRIORITY: the order anomalies are kept in when there are too many - the
#           "should not change" shapes first: a quiet signal that pulsed, a
#           change with no cause, a counter's odd step, a rare transition
PRIORITY = ("constant", "changes_only_when", "changes_with", "changes_need_input", "sticky", "counter_step",
            "transitions", "eq", "neq", "onehot", "onehot0", "mutex", "next", "implies", "bounded_response", "le")


def bits(flags):

    """Purpose: A list of booleans as an int, bit i for item i."""
    return int("".join("1" if f else "0" for f in reversed(flags)) or "0", 2)


def ones(mask, n):

    """Purpose: The indices of the set bits of a mask, below n."""
    return [i for i in range(n) if (mask >> i) & 1]


def positions(mask):

    """Purpose: The indices of the set bits of a mask, lowest first."""
    out = []
    while mask:
        low = mask & -mask
        out.append(low.bit_length() - 1)
        mask ^= low
    return out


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
             clocks.
    """

    def __init__(self, rec, signals, clock, reset):

        """Purpose: Read the VCD and build the samples and masks."""
        self.name, self.kind, self.params = rec["name"], rec["kind"], rec.get("parameters") or {}
        self.widths = {v["name"]: v["width"] for v in rec["variables"]}
        self.seeds = rec.get("seeds") or ([rec["seed"]] if "seed" in rec else [])
        self.times, self.values, in_reset = Q.sample(REPO / rec["vcd"], rec["scope"], clock, signals, reset)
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
             signal, its negation, or (v == S) for a vector, S a number or
             a parameter name (its value taken per trace).
    """

    def __init__(self, signal, kind, value=None, names=None):

        """Purpose: kind is bit, nbit or eq; value is the number, names the parameter names it stands for."""
        self.signal, self.kind, self.value, self.names = signal, kind, value, names or []
        self.masks, self.lists, self.rmasks = {}, {}, {}

    @property
    def key(self):

        """Purpose: A stable identity: the signal and the condition."""
        if self.kind == "bit":
            return self.signal
        if self.kind == "nbit":
            return "!" + self.signal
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
        if self.names:
            return f"({s} == {pick_name(self.names, params)})"
        return f"({s} == {self.width}'d{self.value})"

    def evaluate(self, traces, width):

        """
        Purpose: The literal's truth at every clock of every trace: as a list
                 and a mask over the counted clocks, and as a mask over the
                 clocks in reset with every signal known.
        """
        self.width = width
        for t in traces:
            vals = t.values[self.signal]
            if self.kind == "bit":
                flags = [v == 1 for v in vals]
            elif self.kind == "nbit":
                flags = [v == 0 for v in vals]
            else:
                k = t.params.get(self.names[0]) if self.names else self.value
                flags = [k is not None and v == k for v in vals]
            raw = bits(flags)
            self.rmasks[t.name] = raw & t.R
            self.masks[t.name] = raw & t.V
            self.lists[t.name] = [f and ok for f, ok in zip(flags, t.valid)]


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
    ports = re.findall(r"\b(?:input|output)\s+(?:wire\s+)?(?:logic\s*)?(?:signed\s*)?(?:\[[^\]]*\]\s*)?(\w+)", head)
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
            "params_declared": cparams, "locals": sorted(set(locs))}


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
        self.widths = {n: v["width"] for n, v in var.items()}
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
        self.traces = [Trace(r, signals, self.clock, self.reset) for r in recs]
        self.consts = sorted({n for t in self.traces for n in t.params if not WIDTH_NAME.search(n)})
        self.mixed = len({json.dumps(t.params, sort_keys=True) for t in self.traces}) > 1
        self.found = {t: [] for t in TEMPLATES}
        self.near = {t: [] for t in TEMPLATES}
        self.dropped = {}
        self.view = checker_view(self.module)
        contract = json.loads((REPO / manifest["contract"]).read_text())
        rtl, pkgs = Q.rtl_texts(REPO, contract["file"])
        sig = {s: {"width": self.widths[s], "role": self.roles[s]} for s in signals}
        self.states = Q.state_registers(rtl, pkgs, sig)
        self.chg = {s: {t.name: t.changed(s) for t in self.traces} for s in signals}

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
        return [v for t in self.traces for v, ok in zip(t.values[s], t.valid) if ok]

    def changes(self, s):

        """Purpose: Times a signal changes between two counted clocks, over all traces."""
        return sum(m.bit_count() for m in self.chg[s].values())

    def is_input(self, *sigs):

        """Purpose: True when every signal named is an input of the module."""
        return all(self.roles.get(s) == "input" for s in sigs)

    def const_names(self, per_trace):

        """
        Purpose: The parameter names whose value in each trace equals the
                 value given for that trace ({trace name: value}).
        """
        return [n for n in self.consts if all(t.params.get(n) == per_trace[t.name] for t in self.traces)]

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
                 else as the number.
        """
        lits = []
        for s in self.signals:
            w = self.widths[s]
            if w == 1:
                lits += [Literal(s, "bit"), Literal(s, "nbit")]
                continue
            per = {t.name: sorted({v for v, ok in zip(t.values[s], t.valid) if ok}) for t in self.traces}
            allv = sorted({v for vs in per.values() for v in vs})
            if not allv or len(allv) > self.cfg["max_state_values"]:
                continue
            symbolic = set()
            if self.mixed:
                for n in self.consts:
                    if all(t.params.get(n) is not None for t in self.traces) and \
                            len({t.params[n] for t in self.traces}) > 1 and \
                            any(t.params[n] in per[t.name] for t in self.traces):
                        symbolic.add(n)
            groups = {}
            for n in sorted(symbolic):
                groups.setdefault(tuple(t.params[n] for t in self.traces), []).append(n)
            for names in groups.values():
                lits.append(Literal(s, "eq", names=sorted(names, key=lambda n: (self.roles.get(n) != "parameter", n))))
            for k in allv:
                lits.append(Literal(s, "eq", value=k))
        for lit in lits:
            lit.evaluate(self.traces, self.widths[lit.signal])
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

    def run(self):

        """Purpose: Every template, in order, then the pruning between them."""
        varying = [s for s in self.signals if len(set(self.counted(s))) > 1]
        self.constants(varying)
        canon = {}
        self.eq_neq(varying, canon)
        self.canon = canon
        sigs = [s for s in varying if s not in canon]
        self.vector_rules(sigs)
        lits = [lit for lit in self.literals() if lit.signal in sigs]
        self.lits = lits
        self.same_clock(lits)
        self.next_clock(lits)
        self.bounded(lits)
        self.stability(sigs, lits)
        self.need_input(sigs)
        self.counters(sigs)
        self.transitions(sigs)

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
            common = max(set(vals), key=lambda v: (vals.count(v), -v))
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
                self.emit("range", {"signals": [s], "op": "<=", "value": hi, "names": self.const_names(per_hi),
                                    "per_trace": per_hi, "distinct": len(distinct), "at_bound": vals.count(hi)},
                          {}, len(vals))
            if lo > 0:
                self.emit("range", {"signals": [s], "op": ">=", "value": lo, "names": self.const_names(per_lo),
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
        self.imp = set()
        near = {}
        for a in lits:
            for b in lits:
                if a.signal == b.signal:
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
            if via:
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
        return (x.key, y.key) in self.imp and (y.key, x.key) in self.imp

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
        for a in lits:
            for b in lits:
                if (a.key, b.key) not in self.nxt and (a.key, b.key) not in near:
                    continue
                if self.is_input(b.signal):
                    if (a.key, b.key) in self.nxt:
                        self.drop("a next or bounded rule whose consequent is an input")
                    continue
                if a.signal == b.signal and a.kind != "eq":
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
                if any((a.key, m.key) in self.imp and (m.key, b.key) in self.nxt and not self.equivalent(m, a)
                       for m in lits if m.key != a.key) or \
                        any((a.key, m.key) in self.nxt and (m.key, b.key) in self.imp and not self.equivalent(m, b)
                            for m in lits if m.key != b.key):
                    self.drop("implied through another listed implication")
                    continue
                self.emit("next", {"a": a, "b": b, "signals": sorted({a.signal, b.signal})}, {}, n)

    def bounded(self, lits):

        """
        Purpose: bounded_response: a |-> ##[1:N] b, N the longest wait seen,
                 2 <= N <= max_delay. Each clock where a holds starts a wait
                 that ends at the first later clock where b holds; a wait cut
                 by the reset is dropped, as `disable iff` drops it; a wait
                 still open at the end of a trace is counted as open, and a
                 rule with open waits is still listed (the trace ended, the
                 design did not break it), with the count. Every wait that
                 ran past max_delay is a break; a few of them make a
                 near-rule, N then the longest wait of the rest.
        """
        cfg = self.cfg
        cand = [lit for lit in lits if 0 < self.density(lit) <= cfg["max_density"]]
        cap = 16 * cfg["near_max_breaks"]
        for a in cand:
            for b in cand:
                if a.signal == b.signal or self.is_input(b.signal):
                    continue
                if (a.key, b.key) in self.imp or (a.key, b.key) in self.nxt:
                    continue
                waits, open_, brk, nb = [], 0, {}, 0
                for t in self.traces:
                    al, bl = a.lists[t.name], b.lists[t.name]
                    late = []
                    for i in range(t.n):
                        if not al[i]:
                            continue
                        d = 1
                        while True:
                            j = i + d
                            if j >= t.n:
                                open_ += 1
                                break
                            if not t.valid[j]:
                                break
                            if bl[j]:
                                waits.append(d)
                                break
                            d += 1
                            if d > cfg["max_delay"]:
                                late.append(i + d - 1)
                                break
                        if len(late) + nb > cap:
                            break
                    nb += len(late)
                    brk[t.name] = sum(1 << p for p in late)
                    if nb > cap:
                        break
                if nb > cap or len(waits) < cfg["min_support"] or not waits or max(waits) < 2:
                    continue
                self.emit("bounded_response", {"a": a, "b": b, "signals": [a.signal, b.signal], "delay": max(waits),
                                               "open": open_, "median": sorted(waits)[len(waits) // 2]},
                          brk, len(waits))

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
        Purpose: counter_step: every step of a vector is a hold, +1
                 (wrapping) or a clear to 0. As a near-rule: all but a few
                 steps are - a step other than the counter's usual set.
        """
        cfg = self.cfg
        cap = 16 * cfg["near_max_breaks"]
        for s in sigs:
            w = self.widths[s]
            if w < 2 or self.is_input(s):
                continue
            kinds = {"hold": 0, "inc": 0, "clear": 0}
            brk = {}
            odd = 0
            for t in self.traces:
                vals, w = t.values[s], t.widths[s]
                bad = []
                for i in range(t.n - 1):
                    if not (t.valid[i] and t.valid[i + 1]):
                        continue
                    a, b = vals[i], vals[i + 1]
                    if b == a:
                        kinds["hold"] += 1
                    elif b == (a + 1) % (1 << w):
                        kinds["inc"] += 1
                    elif b == 0:
                        kinds["clear"] += 1
                    else:
                        bad.append(i)
                        if odd + len(bad) > cap:
                            break
                odd += len(bad)
                brk[t.name] = sum(1 << p for p in bad)
                if odd > cap:
                    break
            if odd > cap:
                continue
            if kinds["inc"] >= cfg["min_support"]:
                self.emit("counter_step", {"signals": [s], "steps": kinds}, brk, kinds["inc"], at=1)
            elif not odd:
                self.drop("below the support threshold")

    def transitions(self, sigs):

        """
        Purpose: transitions: a state register (quality.state_registers: an
                 enum, a signal named as a state, or a small register that is
                 not a counter) moves only along the steps the traces show.
                 Listed when it moved at least min_changes times along at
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
                brk = {t.name: sum(1 << p for p in st.get(t.name, [])) for t in self.traces}
                if popcount(brk) <= cfg["near_max_breaks"]:
                    self.emit("transitions", {"signals": [s], "never": [a, b], "state_names": reg.get("states")},
                              brk, total, at=1)


def neg(lit):

    """Purpose: The key of a literal's negation, for a 1-bit literal; None for a state literal."""
    if lit.kind == "bit":
        return "!" + lit.signal
    if lit.kind == "nbit":
        return lit.signal
    return None


def state_text(m, s, v, names):

    """Purpose: A value of a state register as written in a property: its package enum name, else a sized number."""
    st = (names or {}).get(v)
    if st and "::" in st:
        return st
    return f"{m.widths[s]}'d{v}"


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
        v = f"{m.widths[s[0]]}'d{c['value']}"
        return f"{s[0]} is always {c['value']}", f"{n(s[0])} == {v}", f"{n(s[0])} != {v}"
    if tmpl == "range":
        k = pick_name(c["names"], params) if c["names"] else f"{m.widths[s[0]]}'d{c['value']}"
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
        allowed = [f"({x} == $past({x}))", f"({x} == $past({x}) + 1'b1)"] + ([f"({x} == '0)"] if c["steps"]["clear"]
                                                                            else [])
        return (f"{s[0]} steps by hold, +1{' or clear to 0' if c['steps']['clear'] else ''}",
                f"{past.rstrip(' &')} |-> ({' || '.join(allowed)})" if past else " || ".join(allowed),
                f"{x} == $past({x}) + 1'b1")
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
            out[t.name] = (c["a"].masks[t.name] & (t.P if tmpl in ("next", "sticky") else t.V)).bit_count()
        else:
            out[t.name] = t.V.bit_count()
    return out


def record(m, c, tmpl, names, params, view):

    """Purpose: One raw candidate or near-rule as an output record: its rule in both namings, support, roles."""
    text, body_dut, cov_dut = draft(m, c, tmpl, {}, {})
    _, body, cov = draft(m, c, tmpl, names, params)
    used = set(c["signals"]) | ({m.reset["port"]} if m.reset and "$past" in body else set())
    missing = sorted(s for s in used if s not in names)
    cmissing = sorted({w for w in IDENT.findall(re.sub(r"\w+::\w+", "", body + " " + cov))} - set(names.values())
                      - set(params.values()) - set(view.get("params_declared") or []))
    rec = {"template": tmpl, "signals": c["signals"], "rule": text, "sva_dut": body_dut,
           "sva": None if missing or cmissing else body, "cover": None if missing or cmissing else cov,
           "expressible": not (missing or cmissing),
           "missing_in_checker": missing or cmissing,
           "roles": {s: m.roles.get(s) for s in c["signals"]},
           "support": c["support"], "per_trace": per_trace_support(m, c, tmpl)}
    for k in ("value", "names", "op", "distinct", "at_bound", "strict", "delay", "open", "median", "steps",
              "rises", "both", "in_reset", "never"):
        if k in c:
            rec[k] = c[k]
    if tmpl in ("implies", "next", "bounded_response"):
        rec["antecedent"], rec["consequent"] = c["a"].key, c["b"].key
    if tmpl == "range" and m.mixed and not c["names"]:
        rec["note"] = "numeric bound over traces built with different parameters"
    if tmpl == "range" and not m.mixed:
        same = [n for n in m.consts if all(t.params.get(n) == c["per_trace"][t.name] for t in m.traces)]
        if same and not c["names"]:
            rec["note"] = f"the bound equals {', '.join(same)} in every trace"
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

    for _, _, _, tmpl, c in raw:
        if len(kept) >= cfg["max_anomalies"]:
            m.drop("an anomaly past max_anomalies")
            continue
        evs = [event_of(b["trace"], b["clock"]) for b in c["breaks"]]
        if all(per_event.get(id(e), 0) >= cfg["near_per_event"] for e in evs):
            m.drop("an anomaly past near_per_event on its events")
            continue
        rec = record(m, c, tmpl, names, params, view)
        brks = []
        for b, e in zip(c["breaks"], evs):
            t = by_trace[b["trace"]]
            sr = t.since[b["clock"]]
            near_reset = t.after_reset[b["clock"]] and sr is not None and sr <= cfg["reset_window"]
            brks.append({"trace": b["trace"], "clock": b["clock"], "clocks": b["clocks"], "time": t.times[b["clock"]],
                         "since_release": sr, "after_reset": near_reset, "_event": e})
            per_event[id(e)] = per_event.get(id(e), 0) + 1
            e["signals"] |= set(c["signals"])
        rec["breaks"] = brks
        rec["episodes"] = len(brks)
        rec["only_after_reset"] = all(b["after_reset"] for b in brks)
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
        e["window"] = {"first": lo, "break_at": e["clock"] - lo,
                       "reset": [1 if t.in_reset[i] else 0 for i in range(lo, hi + 1)],
                       "rows": {s: t.values[s][lo:hi + 1] for s in show}}
        e["signals"] = sorted(e["signals"])
        e.pop("n", None)
    return kept, events


def mine(module, cfg):

    """Purpose: Mine the module's captured traces; write candidates.json and .md. Returns the result dict."""
    mf = OUT / module / "traces.json"
    if not mf.exists():
        sys.exit(f"{module}: no traces - run make mine MODULE={module} (capture.py) first")
    manifest = json.loads(mf.read_text())
    m = Miner(manifest, cfg)
    m.run()
    cands = collect(m)
    anoms, events = anomalies(m)
    traces = [{"name": t.name, "kind": t.kind, "vcd": r["vcd"], "scope": r["scope"], "verdict": r.get("verdict"),
               "seeds": t.seeds, "clocks": t.n, "counted": t.V.bit_count(), "in_reset": t.reset_clocks,
               "x_clocks": t.x_clocks, "parameters": t.params, "command": r.get("command")}
              for t, r in zip(m.traces, manifest["traces"])]
    qf = OUT / module / "quality.json"
    qual = json.loads(qf.read_text()) if qf.exists() else None
    res = {"module": module, "date": datetime.date.today().isoformat(), "commit": manifest.get("commit"),
           "clock": m.clock, "reset": m.reset, "checker": m.view["checker"], "thresholds": cfg,
           "signals": [{"name": s, "role": m.roles[s], "width": m.widths[s]} for s in m.signals],
           "state_registers": [{"name": r["name"], "source": r["source"]} for r in m.states],
           "aliases": {**m.aliases, **m.canon}, "traces": traces, "skipped_traces": manifest.get("skipped", []),
           "saturation": manifest.get("saturation"), "quality_gaps": (qual or {}).get("gaps"),
           "mixed_parameters": m.mixed, "dropped": m.dropped,
           "counts": {t: sum(c["template"] == t for c in cands) for t in TEMPLATES},
           "anomaly_counts": {t: sum(a["template"] == t for a in anoms) for t in TEMPLATES},
           "candidates": cands, "anomalies": anoms, "events": events}
    (OUT / module / "candidates.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / module / "candidates.md").write_text(report(res))
    return res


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
    for k in ("delay", "open", "distinct", "strict", "rises"):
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
    return f"not expressible: the checker has no {', '.join(c['missing_in_checker'])}"


def report(res):

    """Purpose: candidates.json as Markdown, for a person to read."""
    r = res
    lines = [f"# Trace-mined candidates for `{r['module']}` - {r['date']} - commit {r['commit']}", "",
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
    if r.get("saturation"):
        lines += ["", f"Capture: {r['saturation']['stopped']}. The trace-quality report (quality.md) says what the "
                      "traces reached and what they cannot speak about."]
    lines += ["", "Thresholds: " + ", ".join(f"{k} {v}" for k, v in r["thresholds"].items()) + ".", "",
              "Signals: " + ", ".join(f"`{s['name']}` ({s['role']}, {s['width']} bit)" for s in r["signals"]) + "."]
    if r.get("state_registers"):
        lines += ["", "State and small registers: " + ", ".join(f"`{s['name']}` ({s['source']})"
                                                               for s in r["state_registers"]) + "."]
    if r["aliases"]:
        lines += ["", "Left out as another name of the same value: " + ", ".join(
            f"`{a}` = `{b}`" for a, b in r["aliases"].items()) + "."]
    lines += ["", "| Template | Candidates | Anomalies |", "|---|---:|---:|"] + [
        f"| {t} | {n} | {r['anomaly_counts'].get(t, 0)} |" for t, n in r["counts"].items()
        if n or r["anomaly_counts"].get(t)] + [f"| **total** | {len(r['candidates'])} | {len(r['anomalies'])} |"]
    if r["dropped"]:
        lines += ["", "Not listed: " + "; ".join(f"{n} {why}" for why, n in sorted(r["dropped"].items())) + "."]
    lines += ["", "## Candidates", "", "| Id | Template | Rule | Support | Property in the checker's names |",
              "|---|---|---|---:|---|"]
    for c in r["candidates"]:
        lines.append(f"| {c['id']} | {c['template']} | `{c['rule']}` | {c['support']}{extra_text(c)} | {prop_text(c)} |")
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
                (", only right after reset" if a["only_after_reset"] else "")
            lines.append(f"| {a['id']} | {a['template']} | `{a['rule']}` | {a['support']}{extra_text(a)} | {brk} | "
                         f"{where} | {prop_text(a)} |")
        lines += ["", "### Events", "",
                  "Each window shows the module's signals (or, for a large module, those involved, the state "
                  "registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; "
                  "`R` marks a clock in reset."]
        order = [s["name"] for s in r["signals"]]
        for e in r["events"]:
            lines += ["", f"**{e['id']}** - trace `{e['trace']}`, clock {e['clock']} (VCD time {e['time']}), "
                          f"{e['since_release']} clocks into its run of counted clocks"
                          + (" after a reset" if e["after_reset"] else "") + f"; breaks {', '.join(e['anomalies'])}.",
                      "", "```", window_text(e, order), "```"]
    return "\n".join(lines) + "\n"


def main():

    """Purpose: The command line in the file header."""
    ap = argparse.ArgumentParser(description="mine candidate invariants and anomalies from a module's captured traces")
    ap.add_argument("--module", required=True)
    for k, v in DEFAULTS.items():
        ap.add_argument("--" + k.replace("_", "-"), type=type(v), default=v)
    a = ap.parse_args()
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
