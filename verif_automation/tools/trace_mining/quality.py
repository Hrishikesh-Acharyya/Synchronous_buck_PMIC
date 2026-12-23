#!/usr/bin/env python3
#
# Filename:         quality.py
#
# File Description: Trace quality for the trace miner: what the captured
#                   traces of a module show of it, and what they cannot
#                   speak about. A rule mined from traces is only as good as
#                   the traces: a state never entered, an input never moved
#                   or a signal that never toggled gives no rule, and a rule
#                   that held only because of that is a coincidence of the
#                   stimulus. This file measures that before anything is
#                   mined, so the miner and its judge can read every
#                   candidate against it.
#
#                   It holds three things:
#                     sample()            a trace's samples: every chosen
#                                         signal at every rising clock edge,
#                                         with the VCD time and whether the
#                                         reset was asserted (the miner's
#                                         Trace is built on it)
#                     state_registers()   the module's state registers: a
#                                         signal declared with an enum type
#                                         (in the module or in the package),
#                                         with every declared state; a signal
#                                         named as a state (state, fsm, mode,
#                                         phase); and the small registers
#                                         (2 to 4 bits, not inputs), whose
#                                         values and steps are reported the
#                                         same way, states or counts. Since:
#                                         also a signal assigned two or more
#                                         of the module's localparams (its
#                                         states' names); the names are now
#                                         state, st, fsm, next_state; and
#                                         only the enum, localparam and name
#                                         ones are state machines (fsm true),
#                                         the ones the miner's transitions
#                                         and encoding templates read
#                     Quality             the measure over a set of traces:
#                                         clocks, resets in mid-run, every
#                                         signal's values, toggles and range,
#                                         every input's change rate, the
#                                         states and transitions reached, and
#                                         the gaps - signals that never
#                                         toggled, bits that never moved,
#                                         states never reached, and what the
#                                         module's own testbench reached that
#                                         the shadow stimulus never did. Its
#                                         features() is the set the capture's
#                                         saturation loop watches grow.
#
#                   Output (written by capture.py, beside traces.json):
#                     quality.json and quality.md
#
#                   Usage: quality.py --module pgood_gen      measure the traces already captured again
#
# Global variables: HERE, STATE_NAME, LOCALPARAM, ENUM, ENUM_DECL,
#                   SMALL_MAX_W, VALUE_CAP, PAIR_MAX - see below

import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vcd as V  # noqa: E402

# STATE_NAME: a signal named as a state register
#             (state, st, fsm, next_state, cur_st, ...; mode and phase, once in it, are left
#             out - a mode or phase can as well be a data register)
STATE_NAME = re.compile(r"(^|_)(state|st|fsm)(_|$)", re.I)
# LOCALPARAM: one localparam declaration, up to its semicolon (it may declare several names)
LOCALPARAM = re.compile(r"\blocalparam\b([^;]*);")
# ENUM: a typedef'd enum: its base type, its members and its type name
ENUM = re.compile(r"\btypedef\s+enum\s*(?:logic|bit|reg)?\s*(?:\[\s*(\d+)\s*:\s*(\d+)\s*\])?\s*\{(.*?)\}\s*(\w+)\s*;",
                  re.S)
# ENUM_DECL: a declaration of signals (or a port) with a named type
ENUM_DECL = r"(?:\b(?:input|output|inout)\s+(?:wire\s+|var\s+)?)?\b{t}\s+((?:\w+\s*,\s*)*\w+)\s*[;,)=]"
# SMALL_MAX_W: the widest register reported as a small register (its values and steps)
SMALL_MAX_W = 4
# VALUE_CAP: distinct values counted per signal before the count is given as "at least"
VALUE_CAP = 4096
# PAIR_MAX: the most 1-bit signals whose value pairs the saturation features cover
PAIR_MAX = 24


def strip_comments(text):

    """Purpose: SystemVerilog text with its comments blanked."""
    return re.sub(r"/\*.*?\*/|//[^\n]*", " ", text, flags=re.S)


def sample(vcd_path, scope, clock, signals, reset=None, watch=(), pulses=None):

    """
    Purpose: Read one VCD: the chosen signals of a scope at every rising edge
             of its clock, as an assertion samples them. Returns (times,
             values, in_reset): the VCD time of each edge, {signal: [int or
             None for x/z]}, and per edge whether the reset was asserted (or
             unknown, which counts as asserted). The reset is read but not
             returned among the values. When a list pulses is given, every
             pulse of a signal named in watch (the reset among them, if
             named) that starts and ends between two rising edges - a pulse
             no edge samples - is appended to it as {"signal", "start",
             "end", "value", "edge"}: its VCD times, the value it took and
             the index of the first edge after it.
    """
    vcd = V.Vcd(vcd_path)
    by_name = {v.name: v for v in vcd.scopes()[scope]}
    clk = by_name[clock]
    want = {s: by_name[s] for s in signals}
    rvar = by_name[reset["port"]] if reset else None
    codes = [v.code for v in want.values()] + ([rvar.code] if rvar else [])
    wvars = {by_name[s].code: by_name[s] for s in watch if s in by_name}
    found = [] if pulses is not None else None
    times, values, in_reset = [], {s: [] for s in want}, []
    for t, smp in vcd.samples(clk, codes, list(wvars), found):
        times.append(t)
        for s, v in want.items():
            values[s].append(V.to_int(smp[v.code], v.width))
        if rvar:
            r = V.to_int(smp[rvar.code], 1)
            in_reset.append(r is None or r == reset["active"])
        else:
            in_reset.append(False)
    for p in found or []:
        v = wvars[p["code"]]
        pulses.append({"signal": v.name, "start": p["start"], "end": p["end"], "value": V.to_int(p["value"], v.width),
                       "edge": p["edge"]})
    return times, values, in_reset


def literal_value(text):

    """Purpose: A SystemVerilog integer literal (3'b101, 'h3, 4, 2'd2) as an int, or None."""
    t = text.strip().replace("_", "")
    m = re.fullmatch(r"(\d*)\s*'\s*[sS]?([bBoOdDhH])\s*([0-9a-fA-F]+)", t)
    if m:
        return int(m.group(3), {"b": 2, "o": 8, "d": 10, "h": 16}[m.group(2).lower()])
    return int(t) if t.isdigit() else None


def enums_of(text, package=None):

    """
    Purpose: The enum types a text declares: {type name: {"width", "members":
             {value: name}, "package"}}. A member without a value takes the
             one after the previous member's.
    """
    out = {}
    for m in ENUM.finditer(strip_comments(text)):
        width = abs(int(m.group(1)) - int(m.group(2))) + 1 if m.group(1) else 32
        members, nxt = {}, 0
        for part in m.group(3).split(","):
            part = part.strip()
            if not part:
                continue
            name, _, val = part.partition("=")
            v = literal_value(val) if val.strip() else nxt
            if v is None:
                v = nxt
            members[v] = name.strip()
            nxt = v + 1
        out[m.group(4)] = {"width": width, "members": members, "package": package}
    return out


def state_registers(rtl_text, pkg_texts, signals):

    """
    Purpose: The module's state registers among its sampled signals.
             signals maps each name to {"width", "role"}. Returns a list of
             {"name", "source", "states"}: source is "enum" (declared with an
             enum type - states maps every declared value to its name, the
             package's name prefixed where the type is the package's), "name"
             (named as a state) or "small" (a register of 2 to 4 bits that is
             not an input); states is None when not declared. An input is
             listed only when it is declared with an enum type.
             Since: each entry also carries "fsm", and source may be
             "localparam" (assigned two or more of the module's localparams
             - states maps their values to their names). fsm is true for
             "enum", "localparam" and "name" - a state machine - and false
             for a small register, which may as well be a count or a data
             register: its values and steps are measured, but the miner
             reads no state machine rule into it.
    """
    enums = {}
    for pkg, text in pkg_texts.items():
        enums.update(enums_of(text, pkg))
    enums.update(enums_of(rtl_text))
    code = strip_comments(rtl_text)
    typed = {}
    for t, e in enums.items():
        names = [t] + ([f"{e['package']}::{t}"] if e["package"] else [])
        for n in names:
            for m in re.finditer(ENUM_DECL.format(t=re.escape(n)), code):
                for s in re.split(r"\s*,\s*", m.group(1)):
                    typed[s.strip()] = t
    # the module's localparams with a number for a value, and the ones each signal is assigned
    lps = {}
    for m in LOCALPARAM.finditer(code):
        for n, v in re.findall(r"\b(\w+)\s*=\s*([^,=]+)", m.group(1)):
            if literal_value(v) is not None:
                lps[n] = literal_value(v)
    assigned = {}
    for m in re.finditer(r"\b(\w+)\s*(?:\[[^\]]*\]\s*)?<?=\s*(\w+)\s*;", code):
        if m.group(2) in lps:
            assigned.setdefault(m.group(1), set()).add(m.group(2))
    out = []
    for s, info in signals.items():
        if s in typed:
            e = enums[typed[s]]
            pre = f"{e['package']}::" if e["package"] else ""
            out.append({"name": s, "source": "enum", "type": typed[s], "fsm": True,
                        "states": {v: pre + n for v, n in sorted(e["members"].items())}, "local": not e["package"]})
        elif info["role"] not in ("input", "parameter", "localparam") and len(assigned.get(s, ())) >= 2:
            out.append({"name": s, "source": "localparam", "fsm": True,
                        "states": {lps[n]: n for n in sorted(assigned[s], key=lambda n: lps[n])}})
        elif info["role"] != "input" and 2 <= info["width"] <= 8 and STATE_NAME.search(s):
            out.append({"name": s, "source": "name", "states": None, "fsm": True})
        elif info["role"] not in ("input", "parameter", "localparam") and 2 <= info["width"] <= SMALL_MAX_W:
            out.append({"name": s, "source": "small", "states": None, "fsm": False})
    return out


class Run():

    """
    Purpose: One trace's samples for the quality measure: its record, the
             signals' values at each edge, and which edges count (out of
             reset, no x or z on any signal). Since, also the signals'
             widths in its build, and the pulses of the inputs and the
             reset that started and ended between two edges, which no
             sample shows.
    """

    def __init__(self, rec, signals, clock, reset, root, watch=()):

        """
        Purpose: Sample the trace's VCD (rec["vcd"], relative to root), and
                 keep the pulses of the signals in watch that no edge sampled.
        """
        self.rec, self.name, self.kind = rec, rec["name"], rec["kind"]
        # each trace's own widths: a width set by a parameter differs between builds
        self.widths = {v["name"]: v["width"] for v in rec.get("variables") or []}
        self.pulses = []
        self.times, self.values, self.in_reset = sample(root / rec["vcd"], rec["scope"], clock, signals, reset, watch,
                                                        self.pulses)
        self.n = len(self.times)
        xs = [any(self.values[s][i] is None for s in signals) for i in range(self.n)]
        self.valid = [not (self.in_reset[i] or xs[i]) for i in range(self.n)]
        self.x_clocks = sum(1 for i in range(self.n) if xs[i] and not self.in_reset[i])
        first = next((i for i, ok in enumerate(self.valid) if ok), self.n)
        self.mid_resets = sum(1 for i in range(max(first, 1), self.n) if self.in_reset[i] and not self.in_reset[i - 1])


class Quality():

    """
    Purpose: The quality measure over a module's traces. add() takes one
             trace at a time (so the capture's saturation loop can watch the
             features grow round by round); result() gives the whole report.
    """

    def __init__(self, module, signals, clock, reset, states, root):

        """
        Purpose: Start empty. signals maps every sampled signal of the module
                 to {"width", "role"}; states is state_registers()' list.
        """
        self.module, self.signals, self.clock, self.reset, self.root = module, signals, clock, reset, root
        self.states = states
        self.runs = []
        self.feats = set()
        self.per_kind = {}

    def add(self, rec):

        """
        Purpose: Measure one more trace. Returns the features it added that
                 no earlier trace had.
        """
        names = list(self.signals)
        watch = [s for s, i in self.signals.items() if i["role"] == "input"]
        watch += [self.reset["port"]] if self.reset else []
        run = Run(rec, names, self.clock, self.reset, self.root, watch)
        self.runs.append(run)
        f = self.features_of(run)
        new = f - self.feats
        self.feats |= f
        self.per_kind.setdefault("testbench" if run.kind == "testbench" else "shadow", set()).update(f)
        return new

    def features_of(self, run):

        """
        Purpose: What one trace reached, as a set of tuples: the values of
                 every signal of at most SMALL_MAX_W bits (and every state
                 register), the rise and the fall of every bit, the smallest
                 and largest value of every vector of at most 16 bits, every
                 step of a state or small register, every pair of values
                 of two 1-bit signals on one clock, every value of a state or
                 small register beside every value of a 1-bit signal, and
                 every rise and fall of a 1-bit signal at every value of a
                 state or small register. Only counted clocks, and steps
                 between two counted clocks, are read.
        """
        out = set()
        regs = {r["name"] for r in self.states}
        ones = [s for s, i in self.signals.items() if i["width"] == 1][:PAIR_MAX]
        idx = [i for i in range(run.n) if run.valid[i]]
        steps = [i for i in range(run.n - 1) if run.valid[i] and run.valid[i + 1]]
        for s, info in self.signals.items():
            vals = run.values[s]
            w = run.widths.get(s, info["width"])
            if w <= SMALL_MAX_W or s in regs:
                out |= {("value", s, vals[i]) for i in idx}
            if 1 < w <= 16 and idx:
                seen = [vals[i] for i in idx]
                out.add(("min", s, min(seen)))
                out.add(("max", s, max(seen)))
            for i in steps:
                a, b = vals[i], vals[i + 1]
                if a != b:
                    d = a ^ b
                    for bit in range(w):
                        if (d >> bit) & 1:
                            out.add(("rise" if (b >> bit) & 1 else "fall", s, bit))
                    if s in regs:
                        out.add(("step", s, a, b))
        for n, x in enumerate(ones):
            for y in ones[n + 1:]:
                out |= {("pair", x, y, run.values[x][i], run.values[y][i]) for i in idx}
        for r in regs:
            rv = run.values[r]
            for x in ones:
                xv = run.values[x]
                out |= {("cross", r, rv[i], x, xv[i]) for i in idx}
                out |= {("event", x, "rise" if xv[i + 1] else "fall", r, rv[i]) for i in steps if xv[i] != xv[i + 1]}
        return out

    def result(self, saturation=None):

        """
        Purpose: The whole quality report as a dict: per trace, per signal,
                 per state register, the gaps and (when given) the capture's
                 saturation history.
        """
        traces = []
        for r in self.runs:
            traces.append({"name": r.name, "kind": r.kind, "clocks": r.n, "counted": sum(r.valid),
                           "in_reset": sum(r.in_reset), "x_clocks": r.x_clocks, "mid_run_resets": r.mid_resets,
                           "seeds": r.rec.get("seeds") or ([r.rec["seed"]] if "seed" in r.rec else []),
                           "cycles_per_seed": r.rec.get("cycles"), "parameters": r.rec.get("parameters") or {},
                           "unsampled_pulses": r.pulses})
        sigs = {}
        for s, info in self.signals.items():
            sigs[s] = self.signal_report(s, info)
        regs = [self.register_report(r) for r in self.states]
        res = {"module": self.module, "clock": self.clock, "reset": self.reset, "traces": traces,
               "totals": {"traces": len(traces), "clocks": sum(t["clocks"] for t in traces),
                          "counted": sum(t["counted"] for t in traces),
                          "mid_run_resets": sum(t["mid_run_resets"] for t in traces),
                          "features": len(self.feats)},
               "signals": sigs, "state_registers": regs, "saturation": saturation}
        res["gaps"] = self.gaps(sigs, regs)
        return res

    def signal_report(self, s, info):

        """
        Purpose: One signal over every trace: values seen, smallest and
                 largest, changes between counted clocks (and per trace), the
                 rises and falls of a 1-bit signal, the bits of a vector that
                 never rose or never fell, and per kind of trace whether it
                 changed at all.
        """
        # the widest build's width for the bits; every build's width is reported
        widths = {r.name: r.widths.get(s, info["width"]) for r in self.runs}
        w = max(list(widths.values()) + [info["width"]])
        seen, changes, per, rises, falls = set(), 0, {}, 0, 0
        up = down = 0
        by_kind = {}
        for r in self.runs:
            vals = r.values[s]
            c = 0
            for i in range(r.n):
                if r.valid[i] and len(seen) < VALUE_CAP:
                    seen.add(vals[i])
            for i in range(r.n - 1):
                if r.valid[i] and r.valid[i + 1] and vals[i] != vals[i + 1]:
                    c += 1
                    d = vals[i] ^ vals[i + 1]
                    up |= d & vals[i + 1]
                    down |= d & vals[i]
                    if w == 1:
                        rises += vals[i + 1]
                        falls += vals[i]
            per[r.name] = {"changes": c, "counted": sum(r.valid),
                           "rate": round(c / max(1, sum(r.valid)), 5)}
            changes += c
            k = "testbench" if r.kind == "testbench" else "shadow"
            by_kind[k] = by_kind.get(k, 0) + c
        out = {"role": info["role"], "width": w, "widths": sorted(set(widths.values())),
               "values_seen": len(seen) if len(seen) < VALUE_CAP else f">={VALUE_CAP}",
               "min": min(seen) if seen else None, "max": max(seen) if seen else None, "changes": changes,
               "per_trace": per, "changes_by_kind": by_kind}
        if w == 1:
            out.update(rises=rises, falls=falls)
        else:
            out["bits_never_rose"] = [b for b in range(w) if not (up >> b) & 1]
            out["bits_never_fell"] = [b for b in range(w) if not (down >> b) & 1]
        if w <= SMALL_MAX_W:
            out["values"] = sorted(seen)
        return out

    def register_report(self, reg):

        """
        Purpose: One state register over every trace: the states (values)
                 reached with the clocks spent in each, the declared states
                 never reached, the steps seen with their counts, and per
                 kind of trace which states were reached.
        """
        s = reg["name"]
        dwell, steps, by_kind = {}, {}, {}
        for r in self.runs:
            vals = r.values[s]
            k = "testbench" if r.kind == "testbench" else "shadow"
            for i in range(r.n):
                if r.valid[i]:
                    dwell[vals[i]] = dwell.get(vals[i], 0) + 1
                    by_kind.setdefault(k, set()).add(vals[i])
                if i + 1 < r.n and r.valid[i] and r.valid[i + 1] and vals[i] != vals[i + 1]:
                    steps[(vals[i], vals[i + 1])] = steps.get((vals[i], vals[i + 1]), 0) + 1
        names = reg.get("states") or {}
        label = lambda v: names.get(v, str(v))  # noqa: E731
        out = {"name": s, "source": reg["source"], "type": reg.get("type"),
               "reached": {label(v): n for v, n in sorted(dwell.items())},
               "steps": [{"from": label(a), "to": label(b), "count": n} for (a, b), n in sorted(steps.items())],
               "reached_by_kind": {k: [label(v) for v in sorted(vs)] for k, vs in by_kind.items()}}
        if names:
            out["declared"] = [names[v] for v in sorted(names)]
            out["never_reached"] = [names[v] for v in sorted(names) if v not in dwell]
            out["undeclared_values"] = sorted(v for v in dwell if v not in names)
        return out

    def unseen_events(self):

        """
        Purpose: For every input of one bit and every state or small
                 register: the register's values at which the input never
                 rose, or never fell, though the register held the value
                 with the input at the level the move starts from, and the
                 input made that move at other values. These are the
                 combinations the stimulus never tried - where a rule that
                 held may be only a coincidence of it.
        """
        out = []
        ins = [s for s, i in self.signals.items() if i["width"] == 1 and i["role"] == "input"]
        for reg in self.states:
            r = reg["name"]
            label = lambda v: (reg.get("states") or {}).get(v, v)  # noqa: E731
            vals = {f[2] for f in self.feats if f[0] == "value" and f[1] == r}
            for x in ins:
                for d in ("rise", "fall"):
                    seen = {f[4] for f in self.feats if f[0] == "event" and f[1] == x and f[2] == d and f[3] == r}
                    # only where the register held the value with the input at its level before the move
                    before = {f[2] for f in self.feats if f[0] == "cross" and f[1] == r and f[3] == x
                              and f[4] == (0 if d == "rise" else 1)}
                    miss = sorted((vals & before) - seen) if seen else []
                    if miss:
                        out.append({"input": x, "edge": d, "register": r, "never_at": [label(v) for v in miss]})
        return out

    def gaps(self, sigs, regs):

        """
        Purpose: What the traces cannot speak about: signals that never
                 changed on a counted clock, vector bits that never rose or
                 never fell, declared states never reached, and - where both
                 the testbench and the shadow stimulus were captured - the
                 signals, states and steps the testbench reached that the
                 shadow stimulus never did (the profile is too weak to reach
                 them) and the inputs the shadow stimulus never moved; and
                 the values and steps one kind of trace reached and no trace
                 of the other kind did (only_in()).
        """
        g = {"never_toggled": [s for s, r in sigs.items() if r["changes"] == 0],
             "bits_stuck": {s: {"never_rose": r["bits_never_rose"], "never_fell": r["bits_never_fell"]}
                            for s, r in sigs.items() if r["width"] > 1 and r["changes"]
                            and (r["bits_never_rose"] or r["bits_never_fell"])},
             "states_never_reached": {r["name"]: r["never_reached"] for r in regs if r.get("never_reached")},
             "undeclared_state_values": {r["name"]: r["undeclared_values"] for r in regs if r.get("undeclared_values")}}
        g["events_never_seen"] = self.unseen_events()
        kinds = {r.kind for r in self.runs}
        if "testbench" in kinds and kinds - {"testbench"}:
            g["shadow_never_moved_inputs"] = [s for s, r in sigs.items() if r["role"] == "input"
                                              and not r["changes_by_kind"].get("shadow")]
            g["shadow_never_toggled"] = [s for s, r in sigs.items() if r["role"] != "input"
                                         and r["changes_by_kind"].get("testbench")
                                         and not r["changes_by_kind"].get("shadow")]
            g["shadow_never_reached_states"] = {}
            for r in regs:
                tb, sh = set(r["reached_by_kind"].get("testbench", [])), set(r["reached_by_kind"].get("shadow", []))
                if tb - sh:
                    g["shadow_never_reached_states"][r["name"]] = sorted(tb - sh, key=str)
            tbf, shf = self.per_kind.get("testbench", set()), self.per_kind.get("shadow", set())
            g["testbench_only_features"] = self.only_in("testbench", tbf - shf)
            g["shadow_only_features"] = self.only_in("shadow", shf - tbf)
        return g

    def only_in(self, kind, feats):

        """
        Purpose: Of the features one kind of trace reached and the other did
                 not, the values and steps truly absent from every trace of
                 the other kind, as text. Each is checked against the other
                 kind's samples themselves, not its features (which depend
                 on each build's widths): a value, or a smallest or largest
                 value (min, max), is listed only when no counted clock of
                 the other kind holds it, and a step only when no pair of
                 counted clocks makes it - an extreme of one kind that lies
                 inside the other's range (the testbench's least
                 clean_run_target 5, reached by the shadow stimulus too) is
                 not something only one kind reached.
        """
        other = [r for r in self.runs if ("testbench" if r.kind == "testbench" else "shadow") != kind]
        values, steps = {}, {}

        def reached(f):

            """Purpose: True when a trace of the other kind holds the feature's value, or makes its step."""
            s = f[1]
            if f[0] == "step":
                if s not in steps:
                    steps[s] = {(r.values[s][i], r.values[s][i + 1]) for r in other for i in range(r.n - 1)
                                if r.valid[i] and r.valid[i + 1]}
                return (f[2], f[3]) in steps[s]
            if s not in values:
                values[s] = {r.values[s][i] for r in other for i in range(r.n) if r.valid[i]}
            return f[2] in values[s]

        out = []
        for f in sorted((f for f in feats if f[0] in ("value", "step", "max", "min")), key=str):
            if not reached(f):
                out.append(" ".join(map(str, f)))
        return out


def report_md(q):

    """Purpose: quality.json as Markdown, for a person (and the judge) to read."""
    lines = [f"# Trace quality for `{q['module']}`", "",
             "What the captured traces show of the module, and what they cannot speak about. A rule is mined only "
             "from what the traces reached: a signal that never toggled, an input never moved or a state never "
             "entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.",
             "", f"Sampled at every rising edge of `{q['clock']}`; a clock counts when "
             + (f"`{q['reset']['port']}` is not asserted" if q["reset"] else "it is sampled")
             + " and no signal of the module reads x or z.", "",
             "| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |",
             "|---|---|---|---:|---:|---:|---:|---:|---|"]
    for t in q["traces"]:
        seeds = (f"{t['seeds'][0]}-{t['seeds'][-1]}" if len(t["seeds"]) > 2 else ", ".join(map(str, t["seeds"]))) or "-"
        lines.append(f"| {t['name']} | {t['kind']} | {seeds} | {t['cycles_per_seed'] or '-'} | {t['clocks']} | "
                     f"{t['counted']} | {t['in_reset']} | {t['mid_run_resets']} | "
                     f"{', '.join(f'{k}={v}' for k, v in t['parameters'].items()) or '-'} |")
    if len({json.dumps(t["parameters"], sort_keys=True) for t in q["traces"]}) > 1:
        lines += ["", "The traces were built with different parameter values: a value tied to a parameter (a count's "
                      "bound) differs between them, and is compared below as it was reached."]
    tot = q["totals"]
    lines += ["", f"Total: {tot['traces']} traces, {tot['clocks']} clocks, {tot['counted']} counted, "
                  f"{tot['mid_run_resets']} resets after the first release (the shadow harness resets at every seed's "
                  f"start, and at random in mid-run); {tot['features']} distinct features reached."]
    sat = q.get("saturation")
    if sat:
        lines += ["", "## Saturation", "", sat["summary"], "",
                  "| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |",
                  "|---:|---|---|---:|---:|---:|---|"]
        for r in sat["rounds"]:
            lines.append(f"| {r['round']} | {r['trace']} | {r.get('seeds_text', '-')} | {r.get('cycles') or '-'} | "
                         f"{r['new']} | {r['total']} | {'; '.join(r['examples']) or '-'} |")
    # since: a module tested by a cocotb suite is captured from a slice of it: which, and what was left out
    cs = (sat or {}).get("cocotb")
    if cs:
        lines += ["", "## The cocotb suite's slice", "",
                  f"The testbench traces come from the cocotb suite (`make -C sim {cs['target']}`), not the whole "
                  "of it: the whole suite runs millions of clocks more than a trace can be mined over. The first "
                  f"testbench trace ran {len(cs['tests'])} directed test(s)"
                  + (f" and random_walk with {cs['events']} events" if cs["events"] else ", no random_walk")
                  + "; each later round's testbench trace "
                  + (f"reran random_walk alone, {cs['rerun_events']} events, with a new seed"
                     if cs["rerun_events"] else "did not run (no reruns)")
                  + f". Checker set: {cs['checkers']}. Set by capture.py's --cocotb-tests, --cocotb-events, "
                  "--cocotb-rerun-events and --cocotb-checkers (CAPTURE_OPTS= from make). What the other "
                  "tests reach is not in these traces: a rule they would break can be listed here.", "",
                  "Directed tests run: " + (", ".join(f"`{t}`" for t in cs["tests"]) or "none") + "."]
        if cs.get("missing"):
            lines.append("Asked for but not defined by the suite (left out): "
                         + ", ".join(f"`{t}`" for t in cs["missing"]) + ".")
    varied = [s for s, r in q["signals"].items() if len(r.get("widths") or []) > 1]
    lines += ["", "## Signals", ""]
    if varied:
        lines += ["The traces' builds give " + ", ".join(f"`{s}`" for s in varied) + " different widths: the "
                  "Width column shows each build's width, and the bits below are those of the widest.", ""]
    lines += ["| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |",
              "|---|---|---|---:|---:|---:|---:|---|"]
    for s, r in q["signals"].items():
        rates = ", ".join(f"{k} {v['rate']}" for k, v in r["per_trace"].items())
        width = ", ".join(map(str, r.get("widths") or [r["width"]]))
        lines.append(f"| `{s}` | {r['role']} | {width} | {r['values_seen']} | {r['min']} | {r['max']} | "
                     f"{r['changes']} | {rates} |")
    if q["state_registers"]:
        lines += ["", "## State registers and small registers", ""]
        for r in q["state_registers"]:
            what = {"enum": f"declared with the enum type `{r['type']}`", "name": "named as a state",
                    "localparam": "assigned the module's localparams (its states)",
                    "small": "a small register (a state or a count)"}[r["source"]]
            lines += [f"### `{r['name']}` - {what}", "",
                      "Reached (clocks in each): " + ", ".join(f"{k} {v}" for k, v in r["reached"].items()) + "."]
            if r.get("never_reached"):
                lines.append(f"Declared but never reached: {', '.join(r['never_reached'])}.")
            if r.get("undeclared_values"):
                lines.append(f"Values outside the declared states: {r['undeclared_values']}.")
            lines.append("Steps seen: " + (", ".join(f"{x['from']}->{x['to']} ({x['count']})" for x in r["steps"])
                                           or "none") + ".")
            for k, vs in r["reached_by_kind"].items():
                lines.append(f"Reached in the {k} traces: {', '.join(vs)}.")
            lines.append("")
    pulses = [(t["name"], p) for t in q["traces"] for p in t.get("unsampled_pulses") or []]
    if pulses:
        lines += ["## Pulses no clock edge sampled", "",
                  "An input or the reset that moved and came back between two rising edges: every sample, and so "
                  "every mined rule, misses it, and the design may still have acted on it (an asynchronous reset "
                  "does). The miner marks an anomaly's break that follows one within its window.", "",
                  "| Trace | Signal | To | VCD time | Before clock |", "|---|---|---:|---|---:|"]
        lines += [f"| {n} | `{p['signal']}` | {p['value']} | {p['start']}-{p['end']} | {p['edge']} |"
                  for n, p in pulses[:60]]
        if len(pulses) > 60:
            lines.append(f"| ... | {len(pulses) - 60} more | | | |")
        lines.append("")
    g = q["gaps"]
    lines += ["## What the traces cannot speak about", ""]
    items = []
    if g["never_toggled"]:
        items.append(f"Never changed on a counted clock, in any trace: {', '.join(f'`{s}`' for s in g['never_toggled'])}"
                     " - no rule about how they move can be mined.")
    for s, b in g["bits_stuck"].items():
        items.append(f"`{s}`: bits that never rose {b['never_rose'] or '-'}, never fell {b['never_fell'] or '-'}.")
    for s, st in g["states_never_reached"].items():
        items.append(f"`{s}`: declared states never reached: {', '.join(st)}.")
    for s, v in g["undeclared_state_values"].items():
        items.append(f"`{s}`: values outside its declared states: {v}.")
    for e in g.get("events_never_seen") or []:
        items.append(f"`{e['input']}` never {'rose' if e['edge'] == 'rise' else 'fell'} while `{e['register']}` was "
                     f"{', '.join(map(str, e['never_at']))} (it did at other values): a rule that needs it to is "
                     "untested there.")
    if g.get("shadow_never_moved_inputs"):
        items.append("Inputs the shadow stimulus never moved (its profile holds them): "
                     + ", ".join(f"`{s}`" for s in g["shadow_never_moved_inputs"]) + ".")
    if g.get("shadow_never_toggled"):
        items.append("Signals only the testbench moved - the shadow profile never reaches them: "
                     + ", ".join(f"`{s}`" for s in g["shadow_never_toggled"]) + ".")
    for s, st in (g.get("shadow_never_reached_states") or {}).items():
        items.append(f"`{s}`: values the testbench reached and the shadow stimulus never did: {', '.join(map(str, st))}.")
    for key, who in (("testbench_only_features", "the testbench"), ("shadow_only_features", "the shadow stimulus")):
        if g.get(key):
            items.append(f"Reached only by {who}, in no trace of the other kind ({len(g[key])}): "
                         + "; ".join(g[key][:12]) + ("; ..." if len(g[key]) > 12 else "") + ".")
    lines += [f"- {x}" for x in items] or ["- Nothing found: every signal changed and every declared state was reached."]
    return "\n".join(lines) + "\n"


def module_signals(manifest):

    """
    Purpose: The signals the quality measure reads, from the first trace of
             a manifest: {name: {"width", "role"}}, without the clock, the
             reset, the parameters and a second name for one net.
    """
    first = manifest["traces"][0]
    skip = {manifest["clock"]} | ({manifest["reset"]["port"]} if manifest["reset"] else set())
    out, codes = {}, set()
    for v in first["variables"]:
        if v["role"] in ("parameter", "localparam") or v["name"] in skip or v["code"] in codes:
            continue
        codes.add(v["code"])
        out[v["name"]] = {"width": v["width"], "role": v["role"]}
    return out


def rtl_texts(root, rtl_file):

    """Purpose: The module's RTL text and the package texts {package name: text} for state detection."""
    rtl = (root / rtl_file).read_text(errors="replace")
    pkgs = {}
    for f in sorted((root / "rtl-systemverilog" / "pkg").glob("*.sv")):
        m = re.search(r"\bpackage\s+(\w+)", f.read_text(errors="replace"))
        if m:
            pkgs[m.group(1)] = f.read_text(errors="replace")
    return rtl, pkgs


def measure(manifest, root, rtl_file, saturation=None):

    """Purpose: The quality report of every trace a manifest names. Returns (Quality, result dict)."""
    sig = module_signals(manifest)
    rtl, pkgs = rtl_texts(root, rtl_file)
    q = Quality(manifest["module"], sig, manifest["clock"], manifest["reset"], state_registers(rtl, pkgs, sig), root)
    for rec in manifest["traces"]:
        q.add(rec)
    return q, q.result(saturation)


def main():

    """Purpose: The command line in the file header: measure the captured traces again, write the report."""
    import capture  # noqa: E402 - capture imports this file
    ap = argparse.ArgumentParser(description="measure the quality of a module's captured traces")
    ap.add_argument("--module", required=True)
    a = ap.parse_args()
    out = capture.OUT / a.module
    mf = out / "traces.json"
    if not mf.exists():
        sys.exit(f"{a.module}: no traces - run capture.py --module {a.module} first")
    manifest = json.loads(mf.read_text())
    _, contract = capture.contract_of(a.module)
    old = json.loads((out / "quality.json").read_text()) if (out / "quality.json").exists() else {}
    _, res = measure(manifest, capture.REPO, contract["file"], old.get("saturation"))
    (out / "quality.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / "quality.md").write_text(report_md(res))
    print(f"{a.module}: {(out / 'quality.md').relative_to(capture.REPO)}")


if __name__ == "__main__":
    main()
