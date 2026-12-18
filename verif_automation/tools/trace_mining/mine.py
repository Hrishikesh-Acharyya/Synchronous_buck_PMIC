#!/usr/bin/env python3
#
# Filename:         mine.py
#
# File Description: The trace miner. Reads the traces capture.py kept for a
#                   module (build/trace_mining/<module>/traces.json and the
#                   VCDs it names), samples the module's own signals at every
#                   rising edge of its clock, and tests a fixed set of
#                   templates against every sample of every trace. A
#                   candidate is kept only if no sample of any trace breaks
#                   it and it has enough support - its antecedent fired often
#                   enough, its signal took enough distinct values or changed
#                   often enough. What it lists are candidates, not facts: a
#                   rule no trace broke can still be a coincidence of weak
#                   stimulus, and judging that is a person's (or the
#                   mine_traces task's) job, never this script's.
#
#                   Clocks where the reset is asserted are left out, and so
#                   is every clock where a signal of the module reads x or z;
#                   a next-clock template looks only at pairs of clocks that
#                   are both out of reset, as an assertion with
#                   `disable iff` on the reset does.
#
#                   The templates (TEMPLATES lists them in order):
#                     constant          x == K
#                     range             x <= K, x >= K
#                     onehot, onehot0   $onehot(x), $onehot0(x) for a vector
#                     eq, neq, le       x == y, x != y; x <= y for two vectors
#                     implies           a |-> b on the same clock; a and b are
#                                       literals: a 1-bit signal or its
#                                       negation, or (v == S) for a vector v
#                                       with few values (a state)
#                     next              a |=> b
#                     bounded_response  a |-> ##[1:N] b, N the longest wait seen
#                     sticky            a |=> a: once true, true until reset
#                     changes_only_when !y |=> $stable(x): x changes only on the
#                                       clock after y
#                     changes_with      $changed(x) |-> y: x changes only on a
#                                       clock where y holds
#                     counter_step      x' in {x, x+1, 0}
#                     mutex             !(a && b) for two 1-bit signals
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
#                   cause.
#
#                   Each candidate carries a property drafted mechanically in
#                   the names the module's checker uses (from sva/bind_sva.sv:
#                   `.dut_x(x)` connections, `.*` for same-named ports, and
#                   the parameter map), or a list of the names the checker
#                   cannot see - a candidate over a signal the checker has no
#                   port for cannot become a property without a new dut_
#                   port, which this flow never adds.
#
#                   Output, beside traces.json: candidates.json and
#                   candidates.md.
#
#                   Usage: mine.py --module pgood_gen [--min-support N] [--min-changes N]
#                                  [--min-distinct N] [--max-state-values N] [--max-delay N]
#                                  [--max-causes N]
#
# Global variables: HERE, REPO, OUT, TEMPLATES, DEFAULTS, WIDTH_NAME,
#                   IDENT - see below

import argparse
import datetime
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vcd as V  # noqa: E402
import capture  # noqa: E402

# REPO: the repository root
REPO = capture.REPO
# OUT: where capture.py left the traces, and where the candidates go
OUT = capture.OUT
# TEMPLATES: every template, in the order candidates are listed
TEMPLATES = ("constant", "range", "onehot", "onehot0", "eq", "neq", "le", "implies", "mutex", "next",
             "bounded_response", "sticky", "changes_only_when", "changes_with", "counter_step")
# DEFAULTS: the support thresholds (each a command-line option):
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
DEFAULTS = {"min_support": 10, "min_changes": 5, "min_distinct": 3, "max_state_values": 8, "max_delay": 8,
            "max_causes": 2, "max_density": 0.5}
# WIDTH_NAME: a parameter that is a width, never written in place of a value
WIDTH_NAME = re.compile(r"(_W|WIDTH)$", re.I)
# IDENT: an identifier in a drafted property
IDENT = re.compile(r"(?<![$\w'])[A-Za-z_]\w*")


def bits(flags):

    """Purpose: A list of booleans as an int, bit i for item i."""
    return int("".join("1" if f else "0" for f in reversed(flags)) or "0", 2)


def ones(mask, n):

    """Purpose: The indices of the set bits of a mask, below n."""
    return [i for i in range(n) if (mask >> i) & 1]


class Trace():

    """
    Purpose: One trace, sampled: the module's signals at every rising edge
             of its clock (int, or None for x/z), which clocks count (out of
             reset, no x), and the parameter values it was built with.
    """

    def __init__(self, rec, signals, clock, reset):

        """Purpose: Read the VCD and build the samples and masks."""
        self.name, self.kind, self.params = rec["name"], rec["kind"], rec.get("parameters") or {}
        self.widths = {v["name"]: v["width"] for v in rec["variables"]}
        self.seeds = rec.get("seeds") or ([rec["seed"]] if "seed" in rec else [])
        vcd = V.Vcd(REPO / rec["vcd"])
        scope = vcd.scopes()[rec["scope"]]
        by_name = {v.name: v for v in scope}
        clk = by_name[clock]
        want = {s: by_name[s] for s in signals}
        if reset:
            want[reset["port"]] = by_name[reset["port"]]
        self.values = {s: [] for s in want}
        for _, sample in vcd.samples(clk, [v.code for v in want.values()]):
            for s, v in want.items():
                self.values[s].append(V.to_int(sample[v.code], v.width))
        self.n = len(self.values[signals[0]]) if signals else 0
        in_reset = [False] * self.n
        if reset:
            in_reset = [r is None or r == reset["active"] for r in self.values.pop(reset["port"])]
        xs = [any(self.values[s][i] is None for s in signals) for i in range(self.n)]
        self.valid = [not (in_reset[i] or xs[i]) for i in range(self.n)]
        self.reset_clocks = sum(in_reset)
        self.x_clocks = sum(1 for i in range(self.n) if xs[i] and not in_reset[i])
        self.V = bits(self.valid)
        self.P = self.V & (self.V >> 1)
        self.segments = self._segments()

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


class Literal():

    """
    Purpose: A condition on one signal, evaluated per trace: a 1-bit
             signal, its negation, or (v == S) for a vector, S a number or
             a parameter name (its value taken per trace).
    """

    def __init__(self, signal, kind, value=None, names=None):

        """Purpose: kind is bit, nbit or eq; value is the number, names the parameter names it stands for."""
        self.signal, self.kind, self.value, self.names = signal, kind, value, names or []
        self.masks, self.lists = {}, {}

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

        """Purpose: The literal's truth at every clock of every trace, as a list and a mask (counted clocks only)."""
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
            flags = [f and ok for f, ok in zip(flags, t.valid)]
            self.lists[t.name], self.masks[t.name] = flags, bits(flags)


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
             self.found (template -> list of raw candidates) and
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
        self.traces = [Trace(r, signals, self.clock, self.reset) for r in recs]
        self.consts = sorted({n for t in self.traces for n in t.params if not WIDTH_NAME.search(n)})
        self.mixed = len({json.dumps(t.params, sort_keys=True) for t in self.traces}) > 1
        self.found = {t: [] for t in TEMPLATES}
        self.dropped = {}
        self.view = checker_view(self.module)

    def drop(self, why, n=1):

        """Purpose: Count a candidate not listed, by reason."""
        self.dropped[why] = self.dropped.get(why, 0) + n

    # ---- per-signal facts ----

    def counted(self, s):

        """Purpose: Every counted value of a signal, over all traces."""
        return [v for t in self.traces for v, ok in zip(t.values[s], t.valid) if ok]

    def changes(self, s):

        """Purpose: Times a signal changes between two counted clocks, over all traces."""
        return sum(1 for t in self.traces for i in range(t.n - 1)
                   if t.valid[i] and t.valid[i + 1] and t.values[s][i] != t.values[s][i + 1])

    def is_input(self, *sigs):

        """Purpose: True when every signal named is an input of the module."""
        return all(self.roles.get(s) == "input" for s in sigs)

    def const_names(self, per_trace):

        """
        Purpose: The parameter names whose value in each trace equals the
                 value given for that trace ({trace name: value}).
        """
        return [n for n in self.consts if all(t.params.get(n) == per_trace[t.name] for t in self.traces)]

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
        cfg = self.cfg
        varying = [s for s in self.signals if len(set(self.counted(s))) > 1]
        for s in self.signals:
            vals = self.counted(s)
            if not vals:
                continue
            if len(set(vals)) == 1 and s not in varying:
                if self.is_input(s):
                    self.drop("over inputs alone (stimulus, not design)")
                elif len(vals) >= cfg["min_support"]:
                    self.found["constant"].append({"signals": [s], "value": vals[0], "support": len(vals)})
                else:
                    self.drop("below the support threshold")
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
        self.counters(sigs)

    def eq_neq(self, sigs, canon):

        """
        Purpose: x == y, x != y and x <= y over pairs of signals. Two
                 signals always equal are listed once (eq) and the second is
                 left out of every later template, so no rule is listed
                 twice under two names.
        """
        cfg = self.cfg
        order = sorted(sigs, key=lambda s: ({"output": 0, "input": 1}.get(self.roles[s], 2), sigs.index(s)))
        for i, x in enumerate(order):
            for y in order[i + 1:]:
                if x in canon or y in canon:
                    continue
                if self.is_input(x, y):
                    continue
                pairs = [(t.values[x][k], t.values[y][k]) for t in self.traces for k in range(t.n) if t.valid[k]]
                if not pairs:
                    continue
                same_w = self.widths[x] == self.widths[y]
                if same_w and all(a == b for a, b in pairs):
                    if min(self.changes(x), self.changes(y)) >= cfg["min_changes"]:
                        self.found["eq"].append({"signals": [x, y], "support": len(pairs)})
                        canon[y] = x
                    else:
                        self.drop("below the support threshold")
                    continue
                if same_w and all(a != b for a, b in pairs):
                    if self.widths[x] == 1 or min(len({a for a, _ in pairs}), len({b for _, b in pairs})) >= \
                            cfg["min_distinct"]:
                        self.found["neq"].append({"signals": [x, y], "support": len(pairs)})
                    continue
                if self.widths[x] == 1 or self.widths[y] == 1:
                    continue
                for a, b, ps in ((x, y, pairs), (y, x, [(q, p) for p, q in pairs])):
                    if all(p <= q for p, q in ps):
                        strict = sum(1 for p, q in ps if p < q)
                        if strict >= cfg["min_support"]:
                            self.found["le"].append({"signals": [a, b], "support": len(ps), "strict": strict})
                        else:
                            self.drop("below the support threshold")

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
                self.found["range"].append({"signals": [s], "op": "<=", "value": hi,
                                            "names": self.const_names(per_hi), "per_trace": per_hi,
                                            "support": len(vals), "distinct": len(distinct),
                                            "at_bound": vals.count(hi)})
            if lo > 0:
                self.found["range"].append({"signals": [s], "op": ">=", "value": lo,
                                            "names": self.const_names(per_lo), "per_trace": per_lo,
                                            "support": len(vals), "distinct": len(distinct),
                                            "at_bound": vals.count(lo)})
            nz = [v for v in distinct if v]
            if all(v and not (v & (v - 1)) for v in vals) and len(nz) >= 2:
                self.found["onehot"].append({"signals": [s], "support": len(vals), "distinct": len(distinct)})
            elif all(not (v & (v - 1)) for v in vals) and len(nz) >= 2:
                self.found["onehot0"].append({"signals": [s], "support": len(vals), "distinct": len(distinct)})

    def fires(self, lit):

        """Purpose: Counted clocks a literal holds on, over all traces."""
        return sum(m.bit_count() for m in lit.masks.values())

    def density(self, lit):

        """Purpose: The share of counted clocks a literal holds on."""
        total = sum(t.V.bit_count() for t in self.traces)
        return self.fires(lit) / total if total else 0.0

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
                 is pruned.
        """
        cfg = self.cfg
        bykey = {x.key: x for x in lits}
        self.imp = set()
        for a in lits:
            for b in lits:
                if a.signal == b.signal or not self.implies(a, b):
                    continue
                self.imp.add((a.key, b.key))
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
                            self.found["mutex"].append({"signals": list(pair), "support": min(n, nb),
                                                        "both": [n, nb]})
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
            self.found["implies"].append({"a": a, "b": b, "signals": [a.signal, b.signal], "support": n})

    def equivalent(self, x, y):

        """Purpose: True when two literals imply each other on the same clock."""
        return (x.key, y.key) in self.imp and (y.key, x.key) in self.imp

    def next_clock(self, lits):

        """
        Purpose: next: a |=> b over literals (a's and b's signals may be the
                 same: a state's successor). Not listed when b's signal is an
                 input (the design cannot cause it), when a -> b and b is
                 sticky, or when it follows from a same-clock implication
                 and another next rule.
        """
        cfg = self.cfg
        self.nxt = {(a.key, b.key) for a in lits for b in lits if a.key != b.key and self.nexts(a, b)}
        sticky = {a.key for a in lits if self.nexts(a, a)}
        self.sticky_keys = sticky
        for a in lits:
            for b in lits:
                if (a.key, b.key) not in self.nxt:
                    continue
                if self.is_input(b.signal):
                    self.drop("a next or bounded rule whose consequent is an input")
                    continue
                if a.signal == b.signal and a.kind != "eq":
                    continue
                n = sum((a.masks[t.name] & t.P).bit_count() for t in self.traces)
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
                self.found["next"].append({"a": a, "b": b, "signals": sorted({a.signal, b.signal}), "support": n})

    def bounded(self, lits):

        """
        Purpose: bounded_response: a |-> ##[1:N] b, N the longest wait seen,
                 2 <= N <= max_delay. Each clock where a holds starts a wait
                 that ends at the first later clock where b holds; a wait cut
                 by the reset is dropped, as `disable iff` drops it; a wait
                 still open at the end of a trace is counted as open, and a
                 rule with open waits is still listed (the trace ended, the
                 design did not break it), with the count.
        """
        cfg = self.cfg
        cand = [lit for lit in lits if 0 < self.density(lit) <= cfg["max_density"]]
        for a in cand:
            for b in cand:
                if a.signal == b.signal or self.is_input(b.signal):
                    continue
                if (a.key, b.key) in self.imp or (a.key, b.key) in self.nxt:
                    continue
                waits, open_, ok = [], 0, True
                for t in self.traces:
                    al, bl = a.lists[t.name], b.lists[t.name]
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
                                ok = False
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                if not ok or len(waits) < cfg["min_support"] or max(waits) < 2:
                    continue
                self.found["bounded_response"].append({"a": a, "b": b, "signals": [a.signal, b.signal],
                                                       "delay": max(waits), "support": len(waits), "open": open_,
                                                       "median": sorted(waits)[len(waits) // 2]})

    def stability(self, sigs, lits):

        """
        Purpose: sticky (a literal that, once true, stays true until reset),
                 changes_only_when (x changes only on the clock after y) and
                 changes_with (x changes only on a clock where y holds), for
                 signals that are not inputs. Up to max_causes causes are
                 listed for each signal, the rarest first; a cause implied
                 by a listed one is pruned as weaker.
        """
        cfg = self.cfg
        for a in lits:
            if a.key not in self.sticky_keys or self.is_input(a.signal):
                continue
            rises = sum(1 for t in self.traces for i in range(t.n - 1)
                        if t.valid[i] and t.valid[i + 1] and not a.lists[t.name][i] and a.lists[t.name][i + 1])
            if rises and self.fires(a) >= cfg["min_support"]:
                self.found["sticky"].append({"a": a, "signals": [a.signal], "support": self.fires(a), "rises": rises})
            else:
                self.drop("below the support threshold")
        for x in sigs:
            if self.is_input(x):
                continue
            nch = self.changes(x)
            if nch < cfg["min_changes"]:
                continue
            for tmpl, shift in (("changes_only_when", 0), ("changes_with", 1)):
                causes = []
                for y in lits:
                    if y.signal == x or self.density(y) > 0.9:
                        continue
                    good = True
                    for t in self.traces:
                        vals, yl = t.values[x], y.lists[t.name]
                        for i in range(t.n - 1):
                            if t.valid[i] and t.valid[i + 1] and vals[i] != vals[i + 1] and not yl[i + shift]:
                                good = False
                                break
                        if not good:
                            break
                    if good:
                        causes.append(y)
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
                    self.found[tmpl].append({"x": x, "y": y, "signals": [x, y.signal], "support": nch})

    def counters(self, sigs):

        """Purpose: counter_step: every step of a vector is a hold, +1 (wrapping) or a clear to 0."""
        cfg = self.cfg
        for s in sigs:
            w = self.widths[s]
            if w < 2 or self.is_input(s):
                continue
            kinds = {"hold": 0, "inc": 0, "clear": 0}
            ok = True
            for t in self.traces:
                vals, w = t.values[s], t.widths[s]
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
                        ok = False
                        break
                if not ok:
                    break
            if ok and kinds["inc"] >= cfg["min_support"]:
                self.found["counter_step"].append({"signals": [s], "steps": kinds, "support": kinds["inc"]})
            elif ok:
                self.drop("below the support threshold")


def neg(lit):

    """Purpose: The key of a literal's negation, for a 1-bit literal; None for a state literal."""
    if lit.kind == "bit":
        return "!" + lit.signal
    if lit.kind == "nbit":
        return lit.signal
    return None


def draft(m, c, tmpl, names, params):

    """
    Purpose: One candidate's rule in SystemVerilog, in the names given:
             (human text, property body, cover expression). The body goes
             after `@(posedge clk) disable iff (<reset>)`; the cover is the
             antecedent, or the rule's interesting case.
    """
    n = lambda s: names.get(s, s)  # noqa: E731
    lit = lambda x: x.text(names, params)  # noqa: E731
    rst = m.reset["port"] if m.reset else None
    past = f"$past({n(rst)}) && " if rst and m.reset["active"] == 0 else (f"!$past({n(rst)}) && " if rst else "")
    s = c["signals"]
    if tmpl == "constant":
        v = f"{m.widths[s[0]]}'d{c['value']}"
        return f"{s[0]} is always {c['value']}", f"{n(s[0])} == {v}", f"{n(s[0])} == {v}"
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
        return (f"{c['a'].text({}, {})} |-> ##[1:{c['delay']}] {c['b'].text({}, {})}",
                f"{lit(c['a'])} |-> ##[1:{c['delay']}] {lit(c['b'])}", lit(c["a"]))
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
    if tmpl == "counter_step":
        x = n(s[0])
        allowed = [f"({x} == $past({x}))", f"({x} == $past({x}) + 1'b1)"] + ([f"({x} == '0)"] if c["steps"]["clear"]
                                                                            else [])
        return (f"{s[0]} steps by hold, +1{' or clear to 0' if c['steps']['clear'] else ''}",
                f"{past.rstrip(' &')} |-> ({' || '.join(allowed)})" if past else " || ".join(allowed),
                f"{x} == $past({x}) + 1'b1")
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


def collect(m):

    """Purpose: The raw candidates as records: id, template, signals, drafted rule in both namings, support."""
    view = m.view
    names, params = view["signals"], view["params"]
    out = []
    for tmpl in TEMPLATES:
        for c in m.found[tmpl]:
            text, body_dut, cov_dut = draft(m, c, tmpl, {}, {})
            _, body, cov = draft(m, c, tmpl, names, params)
            used = set(c["signals"]) | ({m.reset["port"]} if m.reset and "$past" in body else set())
            missing = sorted(s for s in used if s not in names)
            cmissing = sorted({w for w in IDENT.findall(body + " " + cov)} - set(names.values()) - set(params.values())
                              - set(view.get("params_declared") or []))
            rec = {"template": tmpl, "signals": c["signals"], "rule": text, "sva_dut": body_dut,
                   "sva": None if missing or cmissing else body, "cover": None if missing or cmissing else cov,
                   "expressible": not (missing or cmissing),
                   "missing_in_checker": missing or cmissing,
                   "roles": {s: m.roles.get(s) for s in c["signals"]},
                   "support": c["support"], "per_trace": per_trace_support(m, c, tmpl)}
            for k in ("value", "names", "op", "distinct", "at_bound", "strict", "delay", "open", "median", "steps",
                      "rises", "both"):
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
            out.append(rec)
    for i, r in enumerate(out, 1):
        r["id"] = f"M{i}"
    return out


def mine(module, cfg):

    """Purpose: Mine the module's captured traces; write candidates.json and .md. Returns the result dict."""
    mf = OUT / module / "traces.json"
    if not mf.exists():
        sys.exit(f"{module}: no traces - run make mine_capture MODULE={module} (capture.py) first")
    manifest = json.loads(mf.read_text())
    m = Miner(manifest, cfg)
    m.run()
    cands = collect(m)
    traces = [{"name": t.name, "kind": t.kind, "vcd": r["vcd"], "scope": r["scope"], "verdict": r.get("verdict"),
               "seeds": t.seeds, "clocks": t.n, "counted": t.V.bit_count(), "in_reset": t.reset_clocks,
               "x_clocks": t.x_clocks, "parameters": t.params, "command": r.get("command")}
              for t, r in zip(m.traces, manifest["traces"])]
    res = {"module": module, "date": datetime.date.today().isoformat(), "commit": manifest.get("commit"),
           "clock": m.clock, "reset": m.reset, "checker": m.view["checker"], "thresholds": cfg,
           "signals": [{"name": s, "role": m.roles[s], "width": m.widths[s]} for s in m.signals],
           "aliases": {**m.aliases, **m.canon}, "traces": traces, "skipped_traces": manifest.get("skipped", []),
           "mixed_parameters": m.mixed, "dropped": m.dropped,
           "counts": {t: sum(c["template"] == t for c in cands) for t in TEMPLATES}, "candidates": cands}
    (OUT / module / "candidates.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / module / "candidates.md").write_text(report(res))
    return res


def report(res):

    """Purpose: candidates.json as Markdown, for a person to read."""
    r = res
    lines = [f"# Trace-mined candidates for `{r['module']}` - {r['date']} - commit {r['commit']}", "",
             "Candidate invariants: rules no sampled clock of any trace below broke, with enough support. "
             "Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the "
             "mine_traces task) to judge.", "",
             f"Sampled at every rising edge of `{r['clock']}`; clocks with "
             + (f"`{r['reset']['port']}` at {r['reset']['active']} (reset asserted)" if r["reset"] else "no reset")
             + " or any signal at x/z are left out.", "",
             "| Trace | Kind | Clocks | Counted | In reset | Parameters |", "|---|---|---:|---:|---:|---|"]
    for t in r["traces"]:
        lines.append(f"| {t['name']} | {t['kind']}{' seeds ' + ', '.join(map(str, t['seeds'])) if t['seeds'] else ''} "
                     f"| {t['clocks']} | {t['counted']} | {t['in_reset']} | "
                     f"{', '.join(f'{k}={v}' for k, v in t['parameters'].items()) or '-'} |")
    for s in r["skipped_traces"]:
        lines.append(f"\nNot captured: {s['trace']} - {s['why']}")
    lines += ["", "Thresholds: " + ", ".join(f"{k} {v}" for k, v in r["thresholds"].items()) + ".", "",
              "Signals: " + ", ".join(f"`{s['name']}` ({s['role']}, {s['width']} bit)" for s in r["signals"]) + "."]
    if r["aliases"]:
        lines += ["", "Left out as another name of the same value: " + ", ".join(
            f"`{a}` = `{b}`" for a, b in r["aliases"].items()) + "."]
    lines += ["", "| Template | Candidates |", "|---|---:|"] + [
        f"| {t} | {n} |" for t, n in r["counts"].items() if n] + [f"| **total** | {len(r['candidates'])} |"]
    if r["dropped"]:
        lines += ["", "Not listed: " + "; ".join(f"{n} {why}" for why, n in sorted(r["dropped"].items())) + "."]
    lines += ["", "| Id | Template | Rule | Support | Property in the checker's names |", "|---|---|---|---:|---|"]
    for c in r["candidates"]:
        prop = f"`{c['sva']}`" if c["sva"] else f"not expressible: the checker has no {', '.join(c['missing_in_checker'])}"
        extra = []
        for k in ("delay", "open", "distinct", "strict", "rises"):
            if k in c:
                extra.append(f"{k} {c[k]}")
        if "steps" in c:
            extra.append("steps " + ", ".join(f"{k} {v}" for k, v in c["steps"].items()))
        if c.get("note"):
            extra.append(c["note"])
        lines.append(f"| {c['id']} | {c['template']} | `{c['rule']}` | {c['support']}"
                     f"{' (' + '; '.join(extra) + ')' if extra else ''} | {prop} |")
    return "\n".join(lines) + "\n"


def main():

    """Purpose: The command line in the file header."""
    ap = argparse.ArgumentParser(description="mine candidate invariants from a module's captured traces")
    ap.add_argument("--module", required=True)
    for k, v in DEFAULTS.items():
        ap.add_argument("--" + k.replace("_", "-"), type=type(v), default=v)
    a = ap.parse_args()
    cfg = {k: getattr(a, k) for k in DEFAULTS}
    res = mine(a.module, cfg)
    print(f"{a.module}: {len(res['candidates'])} candidate(s) - " + ", ".join(
        f"{t} {n}" for t, n in res["counts"].items() if n))
    print(f"    {(OUT / a.module / 'candidates.md').relative_to(REPO)}")


if __name__ == "__main__":
    main()
