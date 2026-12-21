#!/usr/bin/env python3
#
# Filename:         implied.py
#
# File Description: Whether a mined candidate is already implied by the
#                   assertions of the module's checker, decided by logic and
#                   not by comparing text. The checker's assertions, its own
#                   helper signals (assign, always_comb and always_ff models
#                   such as out_of_reset, pwm_sync_q or a clean-cycle count)
#                   and the candidate are all read into one small expression
#                   language, unrolled over the clocks the candidate reaches
#                   back ($past, $rose, |=> and the rest become the same
#                   signal at an earlier clock), bit-blasted into binary
#                   decision diagrams, and the candidate is called implied
#                   only when no assignment of values to every signal at
#                   every clock satisfies the assertions and breaks the
#                   candidate.
#
#                   It is sound by construction, never complete:
#                     - every signal at every clock is a free variable over
#                       its full width; nothing is assumed from the traces;
#                     - a helper signal the reader cannot model (a for loop,
#                       an array, a case statement, a bit-select assignment)
#                       is a free variable too, so an assertion over it can
#                       only constrain less, never more;
#                     - a helper register with an asynchronous reset takes
#                       its reset value when the reset reads low at either
#                       of two edges or when a free "pulse" variable says a
#                       reset pulse fell unseen between them - so a guard
#                       such as out_of_reset is never read as $past(rst_n);
#                     - an assertion the reader cannot parse (a sequence
#                       with ##, a named sequence, $past with a gate) is
#                       left out, which can only make the proof fail;
#                     - anything over the node budget is "not proven" - the
#                       candidate stays for the judge;
#                     - a candidate is implied only when it is implied in
#                       every build the traces were made with: the testbench
#                       build (the only one the checker is bound in) with the
#                       values read from the bound checker's scope in its
#                       VCD, and every other build (the shadow harness's) with
#                       the checker's parameters, localparams and widths
#                       evaluated again from its declarations - a build that
#                       cannot be evaluated fails the candidate;
#                     - a rule true by its widths alone, with no assertion
#                       used, is not called checked.
#
#                   Usage: imported by mine.py (likely_checked);
#                          implied.py --module pgood_gen   prove each candidate of
#                                                          candidates.json against the checker
#                          implied.py --self-check         the prover on small fixed examples
#
# Global variables: OPS, BUDGET, MAX_DEPTH, HEAVY, SELF_CHECK - see below

import argparse
import json
import pathlib
import re
import sys

sys.setrecursionlimit(20000)

# OPS: binary operators by precedence, lowest first (|-> and |=> are property operators, -> the logical one;
#      "?" stands for the conditional operator's level)
OPS = [("|->", "|=>"), ("->",), ("?",), ("||",), ("&&",), ("|",), ("^", "~^", "^~"), ("&",), ("==", "!=", "===", "!=="),
       ("<", "<=", ">", ">=", "inside"), ("<<", ">>"), ("+", "-"), ("*", "/", "%")]
# BUDGET: the most BDD nodes one proof may build; past it the candidate is "not proven"
BUDGET = 400000
# MAX_DEPTH: the most clocks back a proof unrolls the checker's registers and assertions
MAX_DEPTH = 10
# HEAVY: an assertion whose one evaluation takes more nodes than this is tried after the light ones
HEAVY = 5000


class Unsupported(Exception):

    """Purpose: A construct this reader does not model; the expression holding it is left out (or kept unproven)."""


class Budget(Exception):

    """Purpose: A proof that grew past BUDGET nodes."""


# ---------------------------------------------------------------- expressions

TOKEN = re.compile(r"\s*(?:(\d+)?'([sS]?[bBdDhHoO])\s*([0-9a-fA-F_xXzZ?]+)|'([01])|(\d[\d_]*)|"
                   r"(\$?[A-Za-z_]\w*(?:::\w+)?)|(\|->|\|=>|===|!==|<<|>>|->|&&|\|\||==|!=|<=|>=|~\^|\^~|##|"
                   r"[-+*/%<>!~&|^?:(){}\[\],']))")


def tokens(text):

    """Purpose: An expression's tokens: ("num", value, width or None, signed), ("id", name) or ("op", text)."""
    out, i = [], 0
    text = text.strip()
    while i < len(text):
        mm = TOKEN.match(text, i)
        if not mm or mm.end() == i:
            if text[i:].strip() == "":
                break
            raise Unsupported(f"token at {text[i:i + 12]!r}")
        i = mm.end()
        if mm.group(2):
            base = {"b": 2, "d": 10, "h": 16, "o": 8}[mm.group(2)[-1].lower()]
            digits = mm.group(3).replace("_", "")
            if re.search(r"[xXzZ?]", digits):
                raise Unsupported("x or z literal")
            out.append(("num", int(digits, base), int(mm.group(1)) if mm.group(1) else None,
                        mm.group(2)[0] in "sS"))
        elif mm.group(4):
            out.append(("num", int(mm.group(4)), -1, False))   # '0 / '1: fills the context width
        elif mm.group(5):
            out.append(("num", int(mm.group(5).replace("_", "")), None, True))
        elif mm.group(6):
            out.append(("id", mm.group(6)))
        else:
            out.append(("op", mm.group(7)))
    return out


class Parser():

    """
    Purpose: A precedence parser of the SystemVerilog expressions the
             checkers and the drafted candidates use, into tuples:
             ("num", v, w, signed), ("id", name), ("un", op, e),
             ("bin", op, a, b), ("?", c, a, b), ("call", $name, [args]),
             ("cat", [parts]), ("rep", n, e), ("sel", e, hi, lo),
             ("cast", width or "int"/"signed"/"unsigned", e),
             ("inside", e, [items]), ("imp", a, op, b).
    """

    def __init__(self, text):

        """Purpose: Tokenize the text."""
        self.t = tokens(text)
        self.i = 0

    def peek(self, k=0):

        """Purpose: The token k ahead, or None."""
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def eat(self, op=None):

        """Purpose: The next token, which must be the operator op when given."""
        tok = self.peek()
        if tok is None or (op is not None and tok != ("op", op)):
            raise Unsupported(f"expected {op} at {tok}")
        self.i += 1
        return tok

    def parse(self):

        """Purpose: The whole text as one expression."""
        e = self.expr(0)
        if self.peek() is not None:
            raise Unsupported(f"trailing {self.peek()}")
        return e

    def expr(self, level):

        """Purpose: An expression whose operators bind at least as tightly as OPS[level] (?: sits after ->)."""
        if level == 2:
            c = self.expr(3)
            if self.peek() == ("op", "?"):
                self.eat("?")
                a = self.expr(2)
                self.eat(":")
                b = self.expr(2)
                return ("?", c, a, b)
            return c
        if level >= len(OPS):
            return self.unary()
        left = self.expr(level + 1)
        while True:
            tok = self.peek()
            if tok is None:
                return left
            word = tok[1] if tok[0] in ("op", "id") else None
            if word not in OPS[level]:
                return left
            self.eat()
            if word == "inside":
                self.eat("{")
                items = [self.expr(2)]
                while self.peek() == ("op", ","):
                    self.eat(",")
                    items.append(self.expr(2))
                self.eat("}")
                left = ("inside", left, items)
            elif word in ("|->", "|=>"):
                return ("imp", left, word, self.expr(level))
            elif word == "->":
                return ("bin", "->", left, self.expr(level))
            else:
                left = ("bin", word, left, self.expr(level + 1))

    def unary(self):

        """Purpose: A unary operator and what follows it."""
        tok = self.peek()
        if tok and tok[0] == "op" and tok[1] in ("!", "~", "-", "+", "&", "|", "^", "~&", "~|"):
            self.eat()
            return ("un", tok[1], self.unary())
        return self.postfix(self.primary())

    def postfix(self, e):

        """Purpose: Bit and part selects after a primary."""
        while self.peek() == ("op", "["):
            self.eat("[")
            hi = self.expr(2)
            lo = hi
            if self.peek() == ("op", ":"):
                self.eat(":")
                lo = self.expr(2)
            self.eat("]")
            e = ("sel", e, hi, lo)
        return e

    def primary(self):

        """Purpose: A number, a name, a call, a parenthesis, a concatenation or a cast."""
        tok = self.eat()
        if tok[0] == "num":
            if self.peek() == ("op", "'"):
                self.eat("'")
                self.eat("(")
                e = self.expr(0)
                self.eat(")")
                return ("cast", tok[1], e)
            return tok
        if tok == ("op", "("):
            e = self.expr(0)
            self.eat(")")
            return e
        if tok == ("op", "{"):
            first = self.expr(2)
            if self.peek() == ("op", "{"):
                self.eat("{")
                inner = self.expr(2)
                self.eat("}")
                self.eat("}")
                return ("rep", first, inner)
            parts = [first]
            while self.peek() == ("op", ","):
                self.eat(",")
                parts.append(self.expr(2))
            self.eat("}")
            return ("cat", parts)
        if tok[0] == "id":
            name = tok[1]
            if name.startswith("$"):
                self.eat("(")
                args = [self.expr(0)]
                while self.peek() == ("op", ","):
                    self.eat(",")
                    args.append(self.expr(0))
                self.eat(")")
                return ("call", name, args)
            if self.peek() == ("op", "'"):
                self.eat("'")
                self.eat("(")
                e = self.expr(0)
                self.eat(")")
                if name in ("int", "integer", "signed", "unsigned", "logic", "bit"):
                    return ("cast", name, e)
                return ("cast", ("id", name), e)
            if self.peek() == ("op", "("):
                raise Unsupported(f"function call {name}")
            return ("id", name.split("::")[-1])
        raise Unsupported(f"unexpected {tok}")


def parse(text):

    """Purpose: Parse an expression or property text."""
    return Parser(text).parse()


# ----------------------------------------------------------------------- BDDs

class BDD():

    """
    Purpose: A reduced ordered binary decision diagram store: node 0 is
             false, 1 is true, every other node (var, low, high) unique;
             ite() is the one operation, memoized. Raises Budget past the
             node limit.
    """

    def __init__(self, limit=BUDGET):

        """Purpose: An empty store with the two terminals."""
        self.var, self.lo, self.hi = [1 << 30, 1 << 30], [0, 1], [0, 1]
        self.uniq, self.memo, self.limit = {}, {}, limit

    def mk(self, v, lo, hi):

        """Purpose: The node (v, lo, hi), reduced and shared."""
        if lo == hi:
            return lo
        key = (v, lo, hi)
        n = self.uniq.get(key)
        if n is None:
            n = len(self.var)
            if n > self.limit:
                raise Budget()
            self.var.append(v)
            self.lo.append(lo)
            self.hi.append(hi)
            self.uniq[key] = n
        return n

    def ite(self, f, g, h):

        """Purpose: if f then g else h."""
        if f == 1:
            return g
        if f == 0:
            return h
        if g == h:
            return g
        if g == 1 and h == 0:
            return f
        key = (f, g, h)
        r = self.memo.get(key)
        if r is not None:
            return r
        v = min(self.var[f], self.var[g], self.var[h])
        cof = lambda n, b: (self.hi[n] if b else self.lo[n]) if self.var[n] == v else n  # noqa: E731
        r = self.mk(v, self.ite(cof(f, 0), cof(g, 0), cof(h, 0)), self.ite(cof(f, 1), cof(g, 1), cof(h, 1)))
        self.memo[key] = r
        return r

    def NOT(self, f):

        """Purpose: not f."""
        return self.ite(f, 0, 1)

    def AND(self, f, g):

        """Purpose: f and g."""
        return self.ite(f, g, 0)

    def OR(self, f, g):

        """Purpose: f or g."""
        return self.ite(f, 1, g)

    def XOR(self, f, g):

        """Purpose: f xor g."""
        return self.ite(f, self.NOT(g), g)


class Vec():

    """Purpose: A bit-vector of BDD nodes, least significant bit first, and whether it is signed."""

    def __init__(self, bits, signed=False):

        """Purpose: Hold the bits."""
        self.bits, self.signed = list(bits), signed

    @property
    def w(self):

        """Purpose: The width."""
        return len(self.bits)


# ------------------------------------------------------------------ the model

class Model():

    """
    Purpose: One checker, read for proofs: its constants (parameters,
             localparams, the package's constants and enum states, with the
             testbench build's values), its signals' widths, its helper
             definitions and its assertions, each parsed once.
               consts   {name: int}
               widths   {name: int}; signed names in signed
               comb     {name: expression}: name == expression at every clock
               ff       {name: (expression, async signal or None, reset
                        value or None)}: name at clock t == expression at
                        clock t-1; with an asynchronous reset, the reset
                        value instead when the reset reads low at either
                        edge or pulsed unseen between them (a free 1-bit
                        "pulse:<signal>" per clock stands for that pulse)
               asserts  {label: (disable or None, property)}
               skipped  {label: why} - assertions left out
             rst names the reset port (None for a module with none).
    """

    def __init__(self, consts, widths, comb, ff, asserts, rst, signed=(), skipped=None):

        """Purpose: Hold the parts."""
        self.consts, self.widths, self.comb, self.ff = consts, widths, comb, ff
        self.asserts, self.rst, self.signed = asserts, rst, set(signed)
        self.skipped = skipped or {}
        # weight: the nodes one evaluation of each assertion took - a heavy one is tried after the light ones
        self.weight = {}

    # ---- widths (a simplified version of SystemVerilog's sizing rules)

    def selfw(self, e):

        """Purpose: The self-determined width of an expression, and whether it is signed."""
        k = e[0]
        if k == "num":
            if e[2] == -1:
                return 1, False
            return (e[2] or 32), (e[3] if e[2] else True)
        if k == "id":
            if e[1] in self.widths:
                return self.widths[e[1]], e[1] in self.signed
            if e[1] in self.consts:
                return 32, True
            raise Unsupported(f"unknown name {e[1]}")
        if k == "un":
            if e[1] in ("!", "&", "|", "^", "~&", "~|"):
                return 1, False
            return self.selfw(e[2])
        if k == "bin":
            if e[1] in ("&&", "||", "->", "==", "!=", "===", "!==", "<", "<=", ">", ">="):
                return 1, False
            a, b = self.selfw(e[2]), self.selfw(e[3])
            if e[1] in ("<<", ">>"):
                return a
            return max(a[0], b[0]), a[1] and b[1]
        if k == "?":
            a, b = self.selfw(e[2]), self.selfw(e[3])
            return max(a[0], b[0]), a[1] and b[1]
        if k == "call":
            if e[1] == "$past":
                return self.selfw(e[2][0])
            if e[1] == "$countones":
                return 32, True
            if e[1] in ("$rose", "$fell", "$stable", "$changed", "$onehot", "$onehot0"):
                return 1, False
            raise Unsupported(e[1])
        if k == "cat":
            return sum(self.selfw(p)[0] for p in e[1]), False
        if k == "rep":
            return self.const(e[1]) * self.selfw(e[2])[0], False
        if k == "sel":
            return self.const(e[2]) - self.const(e[3]) + 1, False
        if k == "cast":
            if e[1] in ("int", "integer"):
                return 32, True
            if e[1] == "signed":
                return self.selfw(e[2])[0], True
            if e[1] in ("unsigned", "logic", "bit"):
                return self.selfw(e[2])[0], False
            return self.const(e[1] if isinstance(e[1], tuple) else ("num", e[1], None, True)), False
        if k == "inside":
            return 1, False
        raise Unsupported(k)

    def const(self, e):

        """Purpose: A constant expression's value (parameters by name), or Unsupported."""
        k = e[0]
        if k == "num":
            return e[1]
        if k == "id":
            if e[1] in self.consts:
                return self.consts[e[1]]
            raise Unsupported(f"not a constant: {e[1]}")
        if k == "un" and e[1] == "-":
            return -self.const(e[2])
        if k == "bin" and e[1] in ("+", "-", "*", "/", "%", "<<", ">>"):
            a, b = self.const(e[2]), self.const(e[3])
            return {"+": a + b, "-": a - b, "*": a * b, "/": a // b if b else 0, "%": a % b if b else 0,
                    "<<": a << b, ">>": a >> b}[e[1]]
        raise Unsupported("not a constant")


class Prover():

    """
    Purpose: One proof: a BDD store, the variables of (signal, clocks back,
             bit), and the evaluation of expressions and properties at a
             number of clocks back. Variables are made in the order given
             by order() so that the bits of every vector of the same weight
             sit next to each other.
    """

    def __init__(self, model, limit=BUDGET):

        """
        Purpose: A fresh store for a model. lim is the deepest clock a
                 helper register is computed from its definition; deeper, it
                 is a free signal. A helper is substituted by its definition
                 (a function of the signals it reads), never tied to it by an
                 equality, so the store holds functions of the free signals
                 only.
        """
        self.m, self.b = model, BDD(limit)
        self.vars = {}
        self.lim = MAX_DEPTH
        self.helpers, self.busy = {}, set()

    def order(self, refs):

        """
        Purpose: Make the variables for the (name, clocks back) pairs: the
                 1-bit signals first, the oldest clock first; then the
                 vectors bit by bit, MSB first, every vector and every clock
                 of one bit weight together - so x == $past(x) + 1, a window
                 that shifts by one, and x == y all compare neighbours.
        """
        one = sorted((r for r in refs if self.m.widths[r[0]] == 1), key=lambda r: (-r[1], r[0]))
        vec = sorted((r for r in refs if self.m.widths[r[0]] > 1), key=lambda r: (r[0], -r[1]))
        for r in one:
            self.var(r[0], r[1], 0)
        for bit in range(max([self.m.widths[r[0]] for r in vec] + [0]) - 1, -1, -1):
            for r in vec:
                if self.m.widths[r[0]] > bit:
                    self.var(r[0], r[1], bit)

    def helper(self, name, d):

        """Purpose: A helper signal at d clocks back as its definition (always_comb, assign, or next value)."""
        key = (name, d)
        if key not in self.helpers:
            self.busy.add(key)
            try:
                self.helpers[key] = self.define_value(name, d)
            finally:
                self.busy.discard(key)
        return self.helpers[key]

    def define_value(self, name, d):

        """
        Purpose: The value a helper's definition gives at d clocks back: an
                 always_comb or assign's expression at d; a register's next
                 value from clock d+1, or, with an asynchronous reset, its
                 reset value when the reset reads low at either edge or a
                 pulse no edge sampled fell between them (a free 1-bit
                 pulse:<signal> per clock).
        """
        m = self.m
        w, s = m.widths[name], name in m.signed
        if name in m.comb:
            e = m.comb[name]
            return self.fit(self.ev(e, d, max(w, m.selfw(e)[0]), s), w, s)
        e, sig, rv = m.ff[name]
        nxt = self.fit(self.ev(e, d + 1, max(w, m.selfw(e)[0]), s), w, s)
        if sig:
            hit = self.b.OR(self.b.OR(self.b.NOT(self.var(sig, d, 0)), self.b.NOT(self.var(sig, d + 1, 0))),
                            self.var("pulse:" + sig, d, 0))
            rvec = self.fit(self.ev(rv, d, max(w, m.selfw(rv)[0]), s), w, s)
            nxt = Vec([self.b.ite(hit, x, y) for x, y in zip(rvec.bits, nxt.bits)], s)
        return nxt

    def var(self, name, d, bit):

        """Purpose: The BDD of one bit of a signal d clocks back."""
        key = (name, d, bit)
        if key not in self.vars:
            self.vars[key] = self.b.mk(len(self.vars), 0, 1)
        return self.vars[key]

    # ---- vectors

    def fit(self, v, w, signed):

        """Purpose: A vector extended (by sign when it and the context are signed) or cut to w bits."""
        bits = v.bits[:w]
        fill = v.bits[-1] if (v.signed and signed and v.bits) else 0
        return Vec(bits + [fill] * (w - len(bits)), signed)

    def const_vec(self, value, w, signed=False):

        """Purpose: A constant as a w-bit vector."""
        return Vec([1 if (value >> i) & 1 else 0 for i in range(w)], signed)

    def boolv(self, v):

        """Purpose: The truth of a vector (any bit set)."""
        r = 0
        for x in v.bits:
            r = self.b.OR(r, x)
        return r

    def add(self, a, b, cin=0):

        """Purpose: a + b (+ cin), as wide as a."""
        out, c = [], cin
        for x, y in zip(a.bits, b.bits):
            s = self.b.XOR(self.b.XOR(x, y), c)
            c = self.b.OR(self.b.AND(x, y), self.b.AND(c, self.b.XOR(x, y)))
            out.append(s)
        return Vec(out, a.signed)

    def neg_bits(self, a):

        """Purpose: ~a."""
        return Vec([self.b.NOT(x) for x in a.bits], a.signed)

    def eq(self, a, b):

        """Purpose: a == b for two vectors of one width."""
        r = 1
        for x, y in zip(a.bits, b.bits):
            r = self.b.AND(r, self.b.NOT(self.b.XOR(x, y)))
        return r

    def lt(self, a, b, signed):

        """Purpose: a < b for two vectors of one width."""
        ab, bb = list(a.bits), list(b.bits)
        if signed and ab:
            ab[-1], bb[-1] = bb[-1], ab[-1]
        r = 0
        for x, y in zip(ab, bb):   # LSB first: the higher bit decides
            r = self.b.ite(self.b.XOR(x, y), y, r)
        return r

    def mul(self, a, b):

        """Purpose: a * b, as wide as a (shift and add)."""
        acc = self.const_vec(0, a.w, a.signed)
        for i, y in enumerate(b.bits):
            if y == 0:
                continue
            sh = Vec([0] * i + a.bits[:a.w - i], a.signed)
            acc = Vec([self.b.ite(y, s, o) for s, o in zip(self.add(acc, sh).bits, acc.bits)], a.signed)
        return acc

    # ---- evaluation

    def ev(self, e, d, w=None, signed=None):

        """
        Purpose: The vector of expression e at d clocks back, sized to the
                 context width w (its own width when None) and signedness.
        """
        m = self.m
        sw, ss = m.selfw(e)
        if w is None:
            w, signed = sw, ss
        if signed is None:
            signed = ss
        k = e[0]
        if k == "num":
            if e[2] == -1:
                return Vec([e[1]] * w, False)
            return self.fit(self.const_vec(e[1] & ((1 << sw) - 1) if sw else e[1], sw, ss), w, signed)
        if k == "id":
            name = e[1]
            if name in m.widths:
                if (name in m.comb or (name in m.ff and d + 1 <= self.lim)) and (name, d) not in self.busy:
                    return self.fit(self.helper(name, d), w, signed)
                return self.fit(Vec([self.var(name, d, i) for i in range(m.widths[name])], ss), w, signed)
            return self.fit(self.const_vec(m.consts[name] & 0xFFFFFFFF, 32, True), w, signed)
        if k == "un":
            op = e[1]
            if op == "!":
                return self.fit(Vec([self.b.NOT(self.boolv(self.ev(e[2], d)))]), w, signed)
            if op in ("&", "~&"):
                v, r = self.ev(e[2], d), 1
                for x in v.bits:
                    r = self.b.AND(r, x)
                return self.fit(Vec([r if op == "&" else self.b.NOT(r)]), w, signed)
            if op in ("|", "~|"):
                r = self.boolv(self.ev(e[2], d))
                return self.fit(Vec([r if op == "|" else self.b.NOT(r)]), w, signed)
            if op == "^":
                v, r = self.ev(e[2], d), 0
                for x in v.bits:
                    r = self.b.XOR(r, x)
                return self.fit(Vec([r]), w, signed)
            v = self.ev(e[2], d, w, signed)
            if op == "~":
                return self.neg_bits(v)
            if op == "-":
                return self.add(self.neg_bits(v), self.const_vec(0, w), 1)
            return v
        if k == "bin":
            op = e[1]
            if op in ("&&", "||", "->"):
                a, b = self.boolv(self.ev(e[2], d)), self.boolv(self.ev(e[3], d))
                r = self.b.AND(a, b) if op == "&&" else self.b.OR(a, b) if op == "||" else self.b.OR(self.b.NOT(a), b)
                return self.fit(Vec([r]), w, signed)
            if op in ("==", "!=", "===", "!==", "<", "<=", ">", ">="):
                (wa, sa), (wb, sb) = m.selfw(e[2]), m.selfw(e[3])
                cw, cs = max(wa, wb), sa and sb
                a, b = self.ev(e[2], d, cw, cs), self.ev(e[3], d, cw, cs)
                if op in ("==", "==="):
                    r = self.eq(a, b)
                elif op in ("!=", "!=="):
                    r = self.b.NOT(self.eq(a, b))
                elif op == "<":
                    r = self.lt(a, b, cs)
                elif op == ">":
                    r = self.lt(b, a, cs)
                elif op == "<=":
                    r = self.b.NOT(self.lt(b, a, cs))
                else:
                    r = self.b.NOT(self.lt(a, b, cs))
                return self.fit(Vec([r]), w, signed)
            if op in ("<<", ">>"):
                a = self.ev(e[2], d, w, signed)
                n = m.const(e[3])
                if op == "<<":
                    return Vec(([0] * n + a.bits)[:w], signed)
                return Vec(a.bits[n:] + [0] * min(n, w), signed)
            a, b = self.ev(e[2], d, w, signed), self.ev(e[3], d, w, signed)
            if op == "+":
                return self.add(a, b)
            if op == "-":
                return self.add(a, self.neg_bits(b), 1)
            if op == "*":
                return self.mul(a, b)
            if op in ("&", "|", "^", "~^", "^~"):
                f = {"&": self.b.AND, "|": self.b.OR, "^": self.b.XOR}.get(op)
                if f is None:
                    return Vec([self.b.NOT(self.b.XOR(x, y)) for x, y in zip(a.bits, b.bits)], signed)
                return Vec([f(x, y) for x, y in zip(a.bits, b.bits)], signed)
            raise Unsupported(op)
        if k == "?":
            c = self.boolv(self.ev(e[1], d))
            a, b = self.ev(e[2], d, w, signed), self.ev(e[3], d, w, signed)
            return Vec([self.b.ite(c, x, y) for x, y in zip(a.bits, b.bits)], signed)
        if k == "call":
            f, args = e[1], e[2]
            if f == "$past":
                n = m.const(args[1]) if len(args) > 1 else 1
                if len(args) > 2:
                    raise Unsupported("$past with a gate")
                return self.ev(args[0], d + n, w, signed)
            if f in ("$rose", "$fell", "$stable", "$changed"):
                now, before = self.ev(args[0], d), self.ev(args[0], d + 1)
                if f == "$rose":
                    r = self.b.AND(now.bits[0], self.b.NOT(before.bits[0]))
                elif f == "$fell":
                    r = self.b.AND(self.b.NOT(now.bits[0]), before.bits[0])
                else:
                    r = self.eq(now, before)
                    r = r if f == "$stable" else self.b.NOT(r)
                return self.fit(Vec([r]), w, signed)
            if f in ("$onehot", "$onehot0", "$countones"):
                v = self.ev(args[0], d)
                cnt = self.const_vec(0, 32)
                for x in v.bits:
                    cnt = self.add(cnt, Vec([x] + [0] * 31))
                if f == "$countones":
                    return self.fit(Vec(cnt.bits, True), w, signed)
                r = self.eq(cnt, self.const_vec(1, 32))
                if f == "$onehot0":
                    r = self.b.OR(r, self.eq(cnt, self.const_vec(0, 32)))
                return self.fit(Vec([r]), w, signed)
            raise Unsupported(f)
        if k == "cat":
            bits = []
            for p in reversed(e[1]):
                bits += self.ev(p, d).bits
            return self.fit(Vec(bits), w, signed)
        if k == "rep":
            return self.fit(Vec(self.ev(e[2], d).bits * m.const(e[1])), w, signed)
        if k == "sel":
            v = self.ev(e[1], d)
            hi, lo = m.const(e[2]), m.const(e[3])
            if lo < 0 or hi >= v.w:
                raise Unsupported("select out of range")
            return self.fit(Vec(v.bits[lo:hi + 1]), w, signed)
        if k == "cast":
            cw, cs = m.selfw(e)
            return self.fit(self.fit(self.ev(e[2], d), cw, cs) if e[1] not in ("signed", "unsigned") else
                            Vec(self.ev(e[2], d).bits, cs), w, signed)
        if k == "inside":
            ws = [m.selfw(e[1])] + [m.selfw(x) for x in e[2]]
            cw, cs = max(x[0] for x in ws), all(x[1] for x in ws)
            a, r = self.ev(e[1], d, cw, cs), 0
            for x in e[2]:
                r = self.b.OR(r, self.eq(a, self.ev(x, d, cw, cs)))
            return self.fit(Vec([r]), w, signed)
        raise Unsupported(k)

    def truth(self, e, d):

        """Purpose: The BDD of an expression's truth at d clocks back."""
        return self.boolv(self.ev(e, d))

    def prop(self, disable, p, d):

        """
        Purpose: The BDD of a property attempt whose last clock is d clocks
                 back: an implication's antecedent at its first clock, its
                 consequent at its own, |=> one clock later; the attempt
                 counts only when the disable condition is false on every
                 clock it spans.
        """
        span = depth_of(p)
        r = self.body(p, d + span)
        if disable is not None:
            off = 0
            for k in range(span + 1):
                off = self.b.OR(off, self.truth(disable, d + k))
            r = self.b.OR(off, r)
        return r

    def body(self, p, d):

        """Purpose: A property started d clocks back."""
        if p[0] == "imp":
            nd = d - 1 if p[2] == "|=>" else d
            return self.b.OR(self.b.NOT(self.truth(p[1], d)), self.body(p[3], nd))
        return self.truth(p, d)


def depth_of(p):

    """Purpose: The clocks a property spans (its |=> count along the implication chain)."""
    if p[0] == "imp":
        return (1 if p[2] == "|=>" else 0) + depth_of(p[3])
    return 0


def refs(m, e, d, out):

    """Purpose: Add to out the (name, clocks back) pairs an expression reads at d clocks back."""
    k = e[0]
    if k == "id":
        if e[1] in m.widths:
            out.add((e[1], d))
        elif e[1] not in m.consts:
            raise Unsupported(f"unknown name {e[1]}")
        return
    if k == "num":
        return
    if k == "call":
        f, args = e[1], e[2]
        if f == "$past":
            refs(m, args[0], d + (m.const(args[1]) if len(args) > 1 else 1), out)
            return
        for a in args:
            refs(m, a, d, out)
        if f in ("$rose", "$fell", "$stable", "$changed"):
            for a in args:
                refs(m, a, d + 1, out)
        return
    if k == "imp":
        refs(m, e[1], d, out)
        refs(m, e[3], d - 1 if e[2] == "|=>" else d, out)
        return
    for x in e[1:]:
        if isinstance(x, tuple):
            refs(m, x, d, out)
        elif isinstance(x, list):
            for y in x:
                if isinstance(y, tuple):
                    refs(m, y, d, out)


def prop_refs(m, disable, p, d):

    """Purpose: The (name, clocks back) pairs a property attempt ending d clocks back reads."""
    out = set()
    span = depth_of(p)
    refs(m, p, d + span, out)
    if disable is not None:
        for k in range(span + 1):
            refs(m, disable, d + k, out)
    return out
