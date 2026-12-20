#!/usr/bin/env python3
#
# Filename:         vcd.py
#
# File Description: A small streaming reader for the VCD files Verilator
#                   writes (--trace), for the trace miner. It reads the
#                   header - the scope tree and every variable with its id
#                   code and width - and then streams the value changes,
#                   one timestamp at a time, never holding the whole body in
#                   memory. It is not a full VCD reader: it takes the subset
#                   Verilator writes (scalars, vectors, reals, $dumpvars
#                   blocks) and raises an error naming the line when it meets
#                   anything else, so no tool mines a trace it misread.
#
#                   What the miner needs from it is samples(): the value of
#                   chosen variables at every rising edge of a clock, as a
#                   concurrent assertion samples them - the values just
#                   before the edge (the preponed region), not the values the
#                   edge itself writes. A change written in the same
#                   timestamp as the clock edge is therefore seen at the
#                   next edge, as a flip-flop sees it.
#
#                   Usage: vcd.py FILE                  print the scopes and variables
#                          vcd.py FILE --scope a.b      print that scope's variables only
#
# Global variables: KEYWORDS - see below

import argparse
import sys

# KEYWORDS: the header and body keywords the reader understands; any other
#           $keyword stops it with an error
KEYWORDS = ("$version", "$date", "$timescale", "$comment", "$scope", "$upscope", "$var", "$enddefinitions",
            "$dumpvars", "$dumpall", "$dumpon", "$dumpoff", "$end")


class VcdError(Exception):

    """Purpose: A VCD the reader does not understand, with the line where it stopped."""


class Var():

    """
    Purpose: One variable of the header: its scope path (dot-separated), its
             name, its kind (wire, reg, real, ...), its width and id code.
             Several variables can share one id code (the same net seen
             from several scopes); their values are the same.
    """

    def __init__(self, scope, kind, width, code, name):

        """Purpose: Hold the fields of one $var line."""
        self.scope, self.kind, self.width, self.code, self.name = scope, kind, width, code, name

    @property
    def path(self):

        """Purpose: The variable's full dotted name."""
        return f"{self.scope}.{self.name}" if self.scope else self.name


def to_int(text, width):

    """
    Purpose: A VCD value string ('0', '1', 'x', '1010', ...) as an unsigned
             int, or None when any bit is x or z. A vector shorter than its
             width is left-extended as VCD says: with x or z when its first
             bit is one of those, else with 0 - which int() does by itself.
    """
    if text is None:
        return None
    t = text.lower()
    if "x" in t or "z" in t:
        return None
    try:
        return int(t, 2) & ((1 << width) - 1) if width else int(t, 2)
    except ValueError:
        return None


class Vcd():

    """
    Purpose: A VCD file, read in two passes over the text: header() once,
             then samples() as often as needed, each a fresh stream over the
             body.
    """

    def __init__(self, path):

        """Purpose: Open nothing yet; read the header on first use."""
        self.path = path
        self.vars, self.timescale, self._body_line = [], "", None

    def _tokens(self, start=0):

        """
        Purpose: Every whitespace-separated token of the file from line
                 start on, with its line number, read lazily.
        """
        with open(self.path, "r", errors="replace") as f:
            for n, line in enumerate(f, 1):
                if n < start:
                    continue
                for tok in line.split():
                    yield n, tok

    def header(self):

        """
        Purpose: Read the header: the variables with their scopes, and the
                 timescale. Returns the list of Var. Remembers the line the
                 body starts on, so samples() skips the header.
        """
        if self._body_line is not None:
            return self.vars
        scope, toks = [], self._tokens()
        for n, tok in toks:
            if tok == "$enddefinitions":
                for n2, t2 in toks:
                    if t2 == "$end":
                        self._body_line = n2 + 1
                        break
                break
            if tok in ("$version", "$date", "$comment"):
                for _, t2 in toks:
                    if t2 == "$end":
                        break
            elif tok == "$timescale":
                parts = []
                for _, t2 in toks:
                    if t2 == "$end":
                        break
                    parts.append(t2)
                self.timescale = "".join(parts)
            elif tok == "$scope":
                parts = []
                for _, t2 in toks:
                    if t2 == "$end":
                        break
                    parts.append(t2)
                if len(parts) < 2:
                    raise VcdError(f"{self.path}:{n}: $scope without a name")
                scope.append(parts[1])
            elif tok == "$upscope":
                for _, t2 in toks:
                    if t2 == "$end":
                        break
                if not scope:
                    raise VcdError(f"{self.path}:{n}: $upscope with no open scope")
                scope.pop()
            elif tok == "$var":
                parts = []
                for _, t2 in toks:
                    if t2 == "$end":
                        break
                    parts.append(t2)
                if len(parts) < 4 or not parts[1].isdigit():
                    raise VcdError(f"{self.path}:{n}: a $var line the reader does not understand: {' '.join(parts)}")
                self.vars.append(Var(".".join(scope), parts[0], int(parts[1]), parts[2], parts[3]))
            elif tok.startswith("$"):
                raise VcdError(f"{self.path}:{n}: header keyword {tok} is not one the reader understands")
        if self._body_line is None:
            raise VcdError(f"{self.path}: no $enddefinitions - not a complete VCD header")
        return self.vars

    def scopes(self):

        """Purpose: {scope path: [Var, ...]} - the variables directly in each scope."""
        out = {}
        for v in self.header():
            out.setdefault(v.scope, []).append(v)
        return out

    def changes(self):

        """
        Purpose: Stream the body as (time, [(code, value string), ...]) - every
                 timestamp with the changes written at it, in file order.
                 The changes before the first timestamp (none, in a
                 Verilator file) come at time 0.
        """
        self.header()
        time, block = 0, []
        toks = self._tokens(self._body_line)
        for n, tok in toks:
            c = tok[0]
            if c == "#":
                if block:
                    yield time, block
                    block = []
                try:
                    time = int(tok[1:])
                except ValueError:
                    raise VcdError(f"{self.path}:{n}: bad timestamp {tok}") from None
            elif c in "01xzXZ":
                block.append((tok[1:], tok[0]))
            elif c in "bBrR":
                try:
                    _, code = next(toks)
                except StopIteration:
                    raise VcdError(f"{self.path}:{n}: a vector value with no id code") from None
                block.append((code, tok[1:] if c in "bB" else None))
            elif c == "$":
                if tok == "$comment":
                    for _, t2 in toks:
                        if t2 == "$end":
                            break
                elif tok not in KEYWORDS:
                    raise VcdError(f"{self.path}:{n}: body keyword {tok} is not one the reader understands")
            else:
                raise VcdError(f"{self.path}:{n}: a body token the reader does not understand: {tok}")
        if block:
            yield time, block

    def samples(self, clock, codes, watch=(), pulses=None):

        """
        Purpose: Stream the sampled values at every rising edge of the
                 clock (a Var): (time, {code: value string or None}) for the
                 codes asked. A rising edge is a timestamp at which the
                 clock goes from 0 to 1; the values given are those in
                 force before that timestamp's changes - what an assertion
                 samples - so a register written on the edge is seen at the
                 next one.

                 Edge sampling cannot see a pulse that starts and ends
                 between two rising edges: both edges sample the same value.
                 For the codes in watch, every such pulse is appended to the
                 list pulses as {"code", "start", "end", "value", "edge"}:
                 the VCD times it left and came back to the sampled value,
                 the value it took, and the index of the edge after it (the
                 first edge that sampled the value it came back to). A
                 change written in the same timestamp as an edge belongs to
                 the period after that edge, as the sample does.
        """
        want = set(codes)
        watch = set(watch) if pulses is not None else set()
        cur, moves, edges = {}, {}, 0
        for time, block in self.changes():
            before = cur.get(clock.code)
            after = before
            for code, val in block:
                if code == clock.code:
                    after = val
            if before == "0" and after == "1":
                for code, mv in moves.items():
                    # a pulse no edge saw: the signal moved in this period and is back at the value the
                    # last edge sampled (mv[0] holds that value, then each change's time and value)
                    if len(mv) > 1 and cur.get(code) == mv[0][1] and edges:
                        pulses.append({"code": code, "start": mv[1][0], "end": mv[-1][0], "value": mv[1][1],
                                       "edge": edges})
                moves = {c: [(time, cur.get(c))] for c in watch}
                edges += 1
                yield time, {c: cur.get(c) for c in want}
            for code, val in block:
                if code in watch and edges and val != cur.get(code):
                    moves.setdefault(code, [(time, cur.get(code))]).append((time, val))
                cur[code] = val


def main():

    """Purpose: The command line in the file header: list scopes and variables."""
    ap = argparse.ArgumentParser(description="list the scopes and variables of a VCD")
    ap.add_argument("file")
    ap.add_argument("--scope")
    a = ap.parse_args()
    try:
        scopes = Vcd(a.file).scopes()
    except VcdError as e:
        sys.exit(str(e))
    for s, vs in scopes.items():
        if a.scope and s != a.scope:
            continue
        print(s or "(top)")
        for v in vs:
            print(f"  {v.kind:9} {v.width:3} {v.code:5} {v.name}")


if __name__ == "__main__":
    main()
