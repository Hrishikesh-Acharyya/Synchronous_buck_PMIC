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
#                   Since: facts no assertion states but the design does,
#                   each sound on its own:
#                     - the DUT's own asynchronous reset: a register of the
#                       module (or a port the module computes from such
#                       registers alone) reset on the checker's reset port
#                       holds its reset value on every clock its reset reads
#                       low at either edge or a pulse no edge sampled fell
#                       between them - read from the RTL's reset branch,
#                       with the build's own parameter values;
#                     - an invariant of a checker model register, proved by
#                       induction from its reset value (a count that never
#                       passes its bound): it holds on every clock after the
#                       first reset, as the model itself does;
#                     - where a proof fails only because of the edge after a
#                       reset pulse no edge sampled (the checker's
#                       out-of-reset guard disarms it, a $past(rst_n) guard
#                       does not see the pulse), the candidate is proved again
#                       with no such pulse, and a proof there is reported as
#                       that - implied on every edge but that one - never as
#                       a plain proof;
#                     - a rule the DUT's reset values give with no assertion
#                       used is not called checked (no assertion checks it),
#                       nor true by construction.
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
        memo = self.memo
        r = memo.get(key)
        if r is not None:
            return r
        # since: the cofactors and mk() written out here, with the store's lists held locally - the same
        # nodes, made in the same order (the low branch first), so the same proofs and the same budget, in
        # about half the time; the proofs over a large checker (reg_file's) were the miner's longest step
        var, lo, hi = self.var, self.lo, self.hi
        vf, vg, vh = var[f], var[g], var[h]
        v = vf if vf < vg else vg
        if vh < v:
            v = vh
        f0, f1 = (lo[f], hi[f]) if vf == v else (f, f)
        g0, g1 = (lo[g], hi[g]) if vg == v else (g, g)
        h0, h1 = (lo[h], hi[h]) if vh == v else (h, h)
        r0 = self.ite(f0, g0, h0)
        r1 = self.ite(f1, g1, h1)
        if r0 == r1:
            r = r0
        else:
            k2 = (v, r0, r1)
            r = self.uniq.get(k2)
            if r is None:
                r = len(var)
                if r > self.limit:
                    raise Budget()
                var.append(v)
                lo.append(r0)
                hi.append(r1)
                self.uniq[k2] = r
        memo[key] = r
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
        # since: facts - {checker port: the DUT's reset value} (dut_reset_facts()), and inv - {model register:
        # [invariant expressions]} proved by induction from its reset value (invariants())
        self.facts, self.inv = {}, {}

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


# ------------------------------------------------------------ the proof itself

def implied(m, cand_disable, cand, rings=2, limit=BUDGET, labels=None, no_pulse=False, facts=True):

    """
    Purpose: Whether the candidate property (cand, under cand_disable) is
             implied by the model's assertions and helper definitions.
             Returns (True, [labels used]) or (False, reason). Assertions
             are taken in rings: those over a signal the candidate reads
             (the most of their signals shared first), then those over a
             signal the first ring reads; each at every shift whose clocks
             meet the candidate's. The proof is tried with the whole first
             ring, then both rings; only when the first ring grows past the
             budget is it tried in smaller sets, each in a fresh store, so
             that one assertion that blows up does not stop the others:
             every first-ring assertion alone, then the first 2, 4 and 8.
             labels limits the assertions to those given.
             Since: no_pulse and facts as in prove().
    """
    try:
        crefs = prop_refs(m, cand_disable, cand, 0)
    except Unsupported as ex:
        return False, f"candidate: {ex}"
    dmax = max([d for _, d in crefs] + [0])
    if dmax > MAX_DEPTH:
        return False, "reaches too far back"
    pool = {lab: a for lab, a in m.asserts.items() if labels is None or lab in labels}
    cnames = {n for n, _ in crefs}
    hard = {m.rst} if m.rst else set()
    # a hub - a helper of the checker most assertions read (out_of_reset, its copy of an input) - joins the rings to
    # nothing: through it every assertion would be in the first or second ring, and the proof would grow past the
    # budget (a port of the module is never a hub)
    reads = {}
    for _, (_, _, an) in m.asserts.items():
        for n in an:
            reads[n] = reads.get(n, 0) + 1
    hard |= {n for n, k in reads.items() if k >= 4 and k * 5 >= len(m.asserts) * 2 and n not in cnames and
             (n in m.comb or n in m.ff)}
    ring_of, names = [], set(cnames)
    seen = set()
    for _ in range(rings):
        grow, ring = set(), []
        for lab, (dis, p, an) in sorted(pool.items()):
            if lab in seen or not ((an - hard) & names):
                continue
            seen.add(lab)
            ring.append((-len((an - hard) & cnames) / max(1, len(an - hard)), lab))
            grow |= an
        names |= grow
        ring_of.append([lab for _, lab in sorted(ring)])

    def inst(labs):

        """Purpose: The instances of the assertions named, at every shift 0 to the candidate's deepest clock."""
        return [(lab, pool[lab][0], pool[lab][1], s) for lab in labs for s in range(0, dmax + 1)]

    first = ring_of[0] if ring_of else []
    second = ring_of[1] if len(ring_of) > 1 else []
    light = lambda labs: [x for x in labs if m.weight.get(x, 0) <= HEAVY]  # noqa: E731
    nope = "not implied by the assertions read"
    # a set of assertions that does not imply the candidate has no subset that does: the smaller sets are tried
    # only when a whole ring grew past the budget; a heavy assertion (a wide model, a $countones) joins only after
    # the light ones have failed
    plan = [light(first)]
    if len(light(first)) < len(first):
        plan.append(first)
    if second:
        plan.append(light(first) + light(second))
    res = nope
    # since: with no assertion to read, the proof is still tried with none (the DUT's reset values or the model
    # registers' invariants may give the candidate alone; check_builds() then does not call it checked)
    if not any(plan):
        plan = [[]]
    for k, labs in enumerate(plan):
        if (not labs and k) or (k and labs == plan[k - 1]):
            continue
        ok, res = prove(m, cand_disable, cand, inst(labs), limit, no_pulse, facts)
        if ok:
            return True, res
        if res != nope:
            break
    if res == nope:
        return False, nope
    stages = [[lab] for lab in first[:12]] if len(first) > 1 else []
    for k in (2, 4, 8):
        if k < len(first):
            stages.append(first[:k])
    for labs in stages:
        ok, res2 = prove(m, cand_disable, cand, inst(labs), limit if len(labs) > 1 else min(limit, 100000), no_pulse,
                         facts)
        if ok:
            return True, res2
    return False, res


def prove(m, cand_disable, cand, chosen, limit=BUDGET, no_pulse=False, facts=True):

    """
    Purpose: The proof over the assertion instances given ((label,
             disable, property, shift)): not-candidate and each instance and
             helper definition in turn, false at the end (or sooner) means
             implied. Returns (True, labels used) or (False, reason).
             Since: the DUT's reset values (m.facts, unless facts is False)
             and the model registers' invariants (m.inv) join as
             hypotheses at every clock the proof reads; no_pulse makes every
             pulse no edge sampled false (the proof then speaks only of the
             edges no such pulse precedes).
    """
    try:
        allrefs = prop_refs(m, cand_disable, cand, 0)
        inst = []
        for lab, dis, p, s in chosen:
            inst.append((lab, dis, p, s, prop_refs(m, dis, p, s)))
            allrefs |= inst[-1][4]
        # the helper definitions every referenced helper needs, unrolled one clock past the deepest the candidate
        # and the assertions read (MAX_DEPTH at most)
        lim = min(MAX_DEPTH, max([d for _, d in allrefs] + [0]) + 1)
        defs, todo, done = [], sorted(allrefs), set()
        while todo:
            name, d = todo.pop()
            if (name, d) in done:
                continue
            done.add((name, d))
            if name in m.comb:
                new = set()
                refs(m, m.comb[name], d, new)
                defs.append(("comb", name, d))
            elif name in m.ff and d + 1 <= lim:
                new = set()
                refs(m, m.ff[name][0], d + 1, new)
                if m.ff[name][1]:
                    sig = m.ff[name][1]
                    new |= {(sig, d), (sig, d + 1), ("pulse:" + sig, d)}
                defs.append(("ff", name, d))
            else:
                continue
            allrefs |= new
            todo += sorted(new - done)
        # - since: a port the DUT resets with the checker's reset reads its reset value on a clock the reset
        # touched (low at either edge, or a pulse between them); the reset at both edges and the pulse join
        rst = m.rst
        fset = (m.facts if facts else {}) if rst else {}
        fact_at = sorted({(n, d) for n, d in allrefs if n in fset})
        for n, d in fact_at:
            allrefs |= {(rst, d), (rst, d + 1), ("pulse:" + rst, d)}
        inv_at = sorted({(n, d) for n, _ in allrefs if n in m.inv for d in range(0, lim + 1)})
        for n, d in inv_at:
            allrefs.add((n, d))
        P = Prover(m, limit)
        P.lim = lim
        P.order(allrefs)
        f = P.b.NOT(P.prop(cand_disable, cand, 0))
        for n, d in fact_at:
            hit = P.b.OR(P.b.OR(P.b.NOT(P.var(rst, d, 0)), P.b.NOT(P.var(rst, d + 1, 0))),
                         P.var("pulse:" + rst, d, 0))
            w = m.widths[n]
            val = P.truth(("bin", "==", ("id", n), ("num", fset[n] & ((1 << w) - 1), w, False)), d)
            f = P.b.AND(f, P.b.OR(P.b.NOT(hit), val))
        for n, d in inv_at:
            for e in m.inv[n]:
                f = P.b.AND(f, P.truth(e, d))
        if no_pulse:
            for n, d in sorted(allrefs):
                if n.startswith("pulse:"):
                    f = P.b.AND(f, P.b.NOT(P.var(n, d, 0)))
        used = []
        for lab, dis, p, s, _ in inst:
            if f == 0:
                break
            f = P.b.AND(f, P.prop(dis, p, s))
            if lab not in used:
                used.append(lab)
        if f != 0:
            return False, "not implied by the assertions read"
        return True, used
    except Budget:
        return False, "over the node budget"
    except Unsupported as ex:
        return False, f"unsupported: {ex}"


def define(P, m, kind, name, d):

    """Purpose: A helper definition evaluated once at d clocks back (a trial: it raises what the model cannot read)."""
    return P.define_value(name, d)


def minimal(m, cand_disable, cand, used, limit=BUDGET, no_pulse=False):

    """Purpose: The labels of a proof, cut to a set none of which can be left out (at most 16 tried)."""
    if len(used) > 16:
        return used
    keep = list(used)
    for lab in list(used):
        trial = [x for x in keep if x != lab]
        if not trial:
            continue
        ok, _ = implied(m, cand_disable, cand, labels=set(trial), limit=limit, no_pulse=no_pulse)
        if ok:
            keep = trial
    return keep


# ---------------------------------------------------------- reading a checker

def strip_comments(text):

    """Purpose: SystemVerilog text with its comments blanked."""
    return re.sub(r"/\*.*?\*/|//[^\n]*", " ", text, flags=re.S)


def statements(toks, i):

    """
    Purpose: One statement of an always block from token i: begin/end, if/else,
             or an assignment name <= / = expression ;. Returns (tree, next i);
             anything else raises Unsupported.
    """
    t = toks[i]
    if t == "begin":
        body, i = [], i + 1
        if i < len(toks) and toks[i] == ":":
            i += 2
        while toks[i] != "end":
            s, i = statements(toks, i)
            body.append(s)
        i += 1
        if i < len(toks) and toks[i] == ":":
            i += 2
        return ("seq", body), i
    if t == "if":
        j, depth = i + 1, 0
        while True:
            depth += {"(": 1, ")": -1}.get(toks[j], 0)
            j += 1
            if depth == 0:
                break
        cond = parse(" ".join(toks[i + 2:j - 1]))
        a, j = statements(toks, j)
        b = None
        if j < len(toks) and toks[j] == "else":
            b, j = statements(toks, j + 1)
        return ("if", cond, a, b), j
    # since: a case statement (unique, unique0 or priority too) is read as the chain of ifs it stands for: each
    # item's labels compared with the selector in order, default (or no assignment) last
    if t in ("unique", "unique0", "priority") and toks[i + 1] == "case":
        i, t = i + 1, "case"
    if t == "case":
        j, depth = i + 1, 0
        while True:
            depth += {"(": 1, ")": -1}.get(toks[j], 0)
            j += 1
            if depth == 0:
                break
        sel = parse(" ".join(toks[i + 2:j - 1]))
        items, k = [], j
        while toks[k] != "endcase":
            st, d = k, 0
            while not (toks[k] == ":" and d == 0):
                d += {"(": 1, ")": -1, "{": 1, "}": -1}.get(toks[k], 0)
                k += 1
            lab = toks[st:k]
            body, k = statements(toks, k + 1)
            items.append((lab, body))
        tree = next((b for lab, b in items if lab == ["default"]), None)
        for lab, body in reversed([x for x in items if x[0] != ["default"]]):
            alts, cur, d = [], [], 0
            for x in lab + [","]:
                if x == "," and d == 0:
                    alts.append(parse(" ".join(cur)))
                    cur = []
                    continue
                d += {"(": 1, ")": -1, "{": 1, "}": -1}.get(x, 0)
                cur.append(x)
            cond = None
            for a in alts:
                c = ("bin", "==", sel, a)
                cond = c if cond is None else ("bin", "||", cond, c)
            tree = ("if", cond, body, tree)
        return (tree if tree is not None else ("seq", [])), k + 1
    if re.fullmatch(r"[A-Za-z_]\w*", t) and toks[i + 1] in ("<=", "="):
        j = i + 2
        while toks[j] != ";":
            j += 1
        return ("set", t, toks[i + 1], parse(" ".join(toks[i + 2:j]))), j + 1
    raise Unsupported(f"statement at {t}")


def run_block(tree, env, comb):

    """
    Purpose: Execute a statement tree symbolically: env maps each assigned
             name to its value as an expression (an if merges two branches
             with ?:); a blocking assignment's later reads see the new value.
    """
    k = tree[0]
    if k == "seq":
        for s in tree[1]:
            env = run_block(s, env, comb)
        return env
    if k == "set":
        _, name, op, e = tree
        if comb:
            e = subst(e, env)
        env = dict(env)
        env[name] = e
        return env
    cond = subst(tree[1], env) if comb else tree[1]
    a = run_block(tree[2], env, comb)
    b = run_block(tree[3], env, comb) if tree[3] else env
    out = dict(env)
    for name in set(a) | set(b):
        va, vb = a.get(name, ("id", name)), b.get(name, ("id", name))
        if comb and (name not in a or name not in b):
            va, vb = a.get(name, ("undef", name)), b.get(name, ("undef", name))
        out[name] = va if va == vb else ("?", cond, va, vb)
    return out


def subst(e, env):

    """Purpose: An expression with the names env assigns replaced by their values."""
    if not isinstance(e, tuple):
        return e
    if e[0] == "id" and e[1] in env:
        return env[e[1]]
    return tuple(subst(x, env) if isinstance(x, tuple) else [subst(y, env) for y in x] if isinstance(x, list)
                 else x for x in e)


def has_undef(e):

    """Purpose: True when an expression holds an undefined value (a path of an always_comb that assigns nothing)."""
    if not isinstance(e, tuple):
        return False
    if e[0] == "undef":
        return True
    return any(has_undef(x) if isinstance(x, tuple) else any(has_undef(y) for y in x) if isinstance(x, list)
               else False for x in e)


def read_blocks(text, rst):

    """
    Purpose: The checker's helper definitions: assign statements and
             always_comb blocks as {name: expression}, always_ff blocks as
             {name: (next-value expression, async signal, reset value)}. An
             always_ff with an asynchronous signal in its event list (negedge
             s) must open with if (!s) <reset values> else <the rest>: the
             reset branch gives each name's reset value (a name with none
             there is left free), the else branch its next value. A block
             this reader cannot execute is skipped whole. rst is unused
             (kept for the callers); the event list names the signal.
    """
    comb, ff = {}, {}
    for mm in re.finditer(r"\bassign\s+([A-Za-z_]\w*)\s*=\s*(.*?);", text, re.S):
        try:
            comb[mm.group(1)] = parse(mm.group(2))
        except Unsupported:
            pass
    tok = re.compile(r"<=|==|!=|>=|&&|\|\||\d+'[sS]?[bBdDhH][0-9a-fA-F_]+|'[sS]?[bBdDhH][0-9a-fA-F_]+|'[01]\b|"
                     r"\w+(?:::\w+)?|\S")
    for mm in re.finditer(r"\balways_(ff|comb)\b", text):
        kind = mm.group(1)
        rest = text[mm.end():]
        head = re.match(r"\s*@\s*\(([^)]*)\)", rest) if kind == "ff" else None
        if kind == "ff" and not head:
            continue
        body = rest[head.end():] if head else rest
        toks = tok.findall(re.sub(r"(\d+)\s*'", r"\1'", body))
        try:
            tree, _ = statements(fix_sized(toks), 0)
        except (Unsupported, IndexError):
            continue
        if kind == "comb":
            env = run_block(tree, {}, True)
            for name, e in env.items():
                if not has_undef(e):
                    comb[name] = e
            continue
        edges = re.findall(r"\b(posedge|negedge)\s+([A-Za-z_]\w*)", head.group(1))
        asyncs = edges[1:]
        if len(asyncs) > 1 or (asyncs and asyncs[0][0] != "negedge"):
            continue
        sig, resets = None, {}
        if asyncs:
            sig = asyncs[0][1]
            if not (tree[0] == "if" or (tree[0] == "seq" and len(tree[1]) == 1 and tree[1][0][0] == "if")):
                continue
            top = tree if tree[0] == "if" else tree[1][0]
            if top[1] != ("un", "!", ("id", sig)) or top[3] is None or uses_blocking(top[2]):
                continue
            resets = run_block(top[2], {}, False)
            tree = top[3]
        if uses_blocking(tree):
            continue
        env = run_block(tree, {}, False)
        for name, e in env.items():
            if sig and name not in resets:
                continue
            ff[name] = (e, sig, resets.get(name))
    return comb, ff


def fix_sized(toks):

    """Purpose: Join a number and the sized-literal tail after it (3 'd5 -> 3'd5), and drop stray ones."""
    out = []
    for t in toks:
        if t.startswith("'") and out and re.fullmatch(r"\d+", out[-1]):
            out[-1] += t
        else:
            out.append(t)
    return out


def uses_blocking(tree):

    """Purpose: True when a statement tree holds a blocking assignment (an always_ff written so is not modelled)."""
    if tree[0] == "set":
        return tree[2] == "="
    if tree[0] == "seq":
        return any(uses_blocking(s) for s in tree[1])
    return uses_blocking(tree[2]) or (tree[3] is not None and uses_blocking(tree[3]))


def enum_states(text):

    """Purpose: The enum constants declared in a text ({name: value})."""
    out = {}
    for mm in re.finditer(r"\benum\b[^{]*\{(.*?)\}", text, re.S):
        nxt = 0
        for item in mm.group(1).split(","):
            item = item.strip()
            if not item:
                continue
            nm = re.match(r"([A-Za-z_]\w*)\s*(?:=\s*(.*))?$", item, re.S)
            if not nm:
                continue
            if nm.group(2):
                try:
                    tk = tokens(nm.group(2))
                    nxt = tk[0][1]
                except (Unsupported, IndexError):
                    continue
            out[nm.group(1)] = nxt
            nxt += 1
    return out


def checker_scope_values(vcd_path, dut_scope, ports):

    """
    Purpose: From the testbench VCD: the bound checker's scope (the child of
             the DUT's scope that has the checker's ports) and the package
             scopes - every variable's width, and the first value of each
             (the parameters and localparams the build used).
    """
    import vcd as V
    f = V.Vcd(vcd_path)
    scopes = f.scopes()
    want = set(ports)
    chk = None
    for sc, vs in sorted(scopes.items()):
        if sc.startswith(dut_scope + ".") and sc.count(".") == dut_scope.count(".") + 1 and \
                want <= {v.name for v in vs}:
            chk = sc
            break
    if chk is None:
        return None, {}, {}
    pkgs = [sc for sc in scopes if sc.endswith("_pkg")]
    codes = {}
    for sc in [chk] + pkgs:
        for v in scopes[sc]:
            codes.setdefault(v.code, []).append((sc, v))
    first = {}
    for _, chg in f.changes():
        for code, val in chg:
            if code in codes and code not in first:
                first[code] = val
        break
    widths, values = {}, {}
    for code, lst in codes.items():
        for sc, v in lst:
            val = V.to_int(first.get(code), v.width)
            if sc == chk:
                widths[v.name] = v.width
                if val is not None:
                    values.setdefault(v.name, val)
            elif val is not None:
                values.setdefault(v.name, val)
    return chk, widths, values


def load(module, checker_path, vcd_path, dut_scope, rst, extra_consts=None, text=None):

    """
    Purpose: A Model of the module's checker for the testbench build, or
             None when the checker or its VCD scope cannot be read. extra_consts
             adds the DUT's own constants (its localparam state names) where
             the checker does not define the name. text, when given, is the
             checker's source to read in place of the file (an older version).
             The model keeps what derive() needs to rebuild it for another
             build (src).
    """
    import mine as MI   # the checker readers live there
    if not checker_path:
        return None
    raw = text if text is not None else (MI.REPO / checker_path).read_text(errors="replace")
    text = strip_comments(raw)
    head = re.search(rf"\bmodule\s+{re.escape(module)}_sva\b(.*?)\)\s*;", text, re.S)
    ports = MI.port_names(head.group(1)) if head else []
    chk, widths, values = checker_scope_values(vcd_path, dut_scope, ports)
    if chk is None:
        return None
    declared = set(re.findall(r"\b(?:parameter|localparam)\b[^;=]*?\b([A-Za-z_]\w*)\s*=", text))
    pkg_text = ""
    for p in sorted((MI.REPO / "rtl-systemverilog").glob("**/*_pkg.sv")):
        pkg_text += strip_comments(p.read_text(errors="replace"))
    pkg_names = set(re.findall(r"\b(?:parameter|localparam)\b[^;=]*?\b([A-Za-z_]\w*)\s*=", pkg_text))
    consts = {}
    for k, v in (extra_consts or {}).items():
        consts[k] = v
    consts.update({k: v for k, v in enum_states(pkg_text).items()})
    consts.update({k: v for k, v in enum_states(text).items()})
    for k, v in values.items():
        if k in declared or (k in pkg_names and k not in widths):
            consts[k] = v
    sig_widths = {k: w for k, w in widths.items() if k not in declared}
    signed = {mm.group(1) for mm in re.finditer(r"^\s*int\s+([A-Za-z_]\w*)\s*;", text, re.M)}
    comb, ff = read_blocks(text, rst)
    raw_asserts, skipped = {}, {}
    for lab, body in checker_bodies_text(text).items():
        try:
            raw_asserts[lab] = split_property(body)
        except (Unsupported, IndexError) as ex:
            skipped[lab] = str(ex)
    model = finish(Model(consts, sig_widths, {}, {}, {}, rst, signed), raw_asserts, comb, ff, skipped)
    model.src = {"text": text, "ports": ports, "raw_asserts": raw_asserts, "comb": comb, "ff": ff,
                 "skipped": dict(skipped), "declared": declared}
    return model


def finish(model, raw_asserts, comb, ff, skipped):

    """
    Purpose: Fill a model with the assertions and helper definitions that
             evaluate in it - a trial evaluation of each, so every width,
             constant and construct is known before it is used as a
             hypothesis. What fails is left out: an assertion is listed in
             skipped, a helper stays a free signal.
    """
    skipped = dict(skipped)
    model.comb = {k: v for k, v in comb.items() if k in model.widths}
    model.ff = {k: v for k, v in ff.items() if k in model.widths and (v[1] is None or v[1] in model.widths)}
    for _, sig, _ in model.ff.values():
        if sig:
            model.widths["pulse:" + sig] = 1
    for kind, tbl in (("comb", model.comb), ("ff", model.ff)):
        for k in sorted(tbl):
            try:
                refs(model, tbl[k] if kind == "comb" else tbl[k][0], 0, set())
                define(Prover(model, 100000), model, kind, k, 0)
            except (Unsupported, KeyError, IndexError, Budget):
                del tbl[k]
    asserts = {}
    for lab, (dis, p) in sorted(raw_asserts.items()):
        try:
            an = set()
            refs(model, p, 0, an)
            if dis is not None:
                refs(model, dis, 0, an)
            trial = Prover(model, 100000)
            trial.prop(dis, p, 0)
            asserts[lab] = (dis, p, {n for n, _ in an})
            model.weight[lab] = len(trial.b.var)
        except (Unsupported, IndexError, KeyError, Budget) as ex:
            skipped[lab] = str(ex) or type(ex).__name__
    model.asserts, model.skipped = asserts, skipped
    invariants(model)
    return model


def const_values(model, e, out):

    """Purpose: Since: add to out the value of every largest constant part of an expression (a bound, a step)."""
    if not isinstance(e, tuple) or e[0] == "inside":
        return
    try:
        if e[0] != "num" or e[2] != -1:
            out.add(model.const(e))
            return
    except (Unsupported, KeyError, IndexError, TypeError):
        pass
    for x in e[1:]:
        if isinstance(x, tuple):
            const_values(model, x, out)
        elif isinstance(x, list):
            for y in x:
                const_values(model, y, out)


def invariants(model):

    """
    Purpose: Since: an upper bound of each model register of the checker
             (an always_ff vector with an asynchronous reset to a constant,
             or one that a low reset port clears in its next value) proved
             by induction: the reset value is within it, and from
             any value within it the register's next value - every input
             and every other register free, a reset or a pulse giving the
             reset value - is within it again. The bounds tried are the
             constants of its next-value expression at or above its reset
             value, the tightest that holds kept. Such a bound holds on
             every clock after the first reset (model.inv), so a proof may
             assume it where it leaves the register free (the deepest clock
             it unrolls). One-step induction only: a bound that needs a
             second register's bound is not found, which can only fail a
             proof.
    """
    out = {}
    for name in sorted(model.ff):
        e, sig, rv = model.ff[name]
        w = model.widths.get(name, 0)
        if w < 2 or name in model.signed or (sig is None and not model.rst) or (sig is not None and rv is None):
            continue
        r0 = 0
        if sig is not None:
            try:
                r0 = model.const(rv)
            except (Unsupported, KeyError, IndexError):
                continue
        ks = set()
        const_values(model, e, ks)
        for k in sorted(x for x in ks if isinstance(x, int) and 0 <= r0 <= x < (1 << w) - 1)[:8]:
            inv = ("bin", "<=", ("id", name), ("num", k, w, False))
            try:
                P = Prover(model, 100000)
                P.lim = 1
                f = P.b.AND(P.truth(inv, 1), P.b.NOT(P.truth(inv, 0)))
                # - a register with no asynchronous reset: the base is the clock after the reset port read low
                base = 0 if sig is not None else P.b.AND(P.b.NOT(P.var(model.rst, 1, 0)), P.b.NOT(P.truth(inv, 0)))
            except (Unsupported, Budget, KeyError, IndexError):
                continue
            if f == 0 and base == 0:
                out[name] = [inv]
                break
    model.inv = out


def cval(e, consts):

    """Purpose: A constant expression's value: arithmetic, comparison, ?:, $clog2 and casts over known constants."""
    k = e[0]
    if k == "num":
        return e[1]
    if k == "id":
        if e[1] in consts:
            return consts[e[1]]
        raise Unsupported(f"not a constant: {e[1]}")
    if k == "un":
        v = cval(e[2], consts)
        return {"-": -v, "+": v, "!": int(not v), "~": ~v}.get(e[1], None) if e[1] in "-+!~" else _bad(e[1])
    if k == "bin":
        a, b = cval(e[2], consts), cval(e[3], consts)
        ops = {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a // b if b else _bad("/0"),
               "%": lambda: a % b if b else _bad("%0"), "<<": lambda: a << b, ">>": lambda: a >> b,
               "<": lambda: int(a < b), "<=": lambda: int(a <= b), ">": lambda: int(a > b),
               ">=": lambda: int(a >= b), "==": lambda: int(a == b), "!=": lambda: int(a != b),
               "&&": lambda: int(bool(a) and bool(b)), "||": lambda: int(bool(a) or bool(b)),
               "&": lambda: a & b, "|": lambda: a | b, "^": lambda: a ^ b}
        if e[1] not in ops:
            _bad(e[1])
        return ops[e[1]]()
    if k == "?":
        return cval(e[2], consts) if cval(e[1], consts) else cval(e[3], consts)
    # since: a part-select of a constant (MIN_ON_COUNTS[ON_TIME_W-1:0], soft_start's checker)
    if k == "sel":
        v, hi, lo = cval(e[1], consts), cval(e[2], consts), cval(e[3], consts)
        if lo < 0 or hi < lo:
            _bad("select")
        return (v >> lo) & ((1 << (hi - lo + 1)) - 1)
    if k == "call" and e[1] == "$clog2":
        v = cval(e[2][0], consts)
        return max(0, (v - 1).bit_length())
    if k == "cast":
        v = cval(e[2], consts)
        if e[1] in ("int", "integer", "signed", "unsigned"):
            return v
        w = cval(e[1] if isinstance(e[1], tuple) else ("num", e[1], None, True), consts)
        return v & ((1 << w) - 1)
    _bad(k)


def _bad(what):

    """Purpose: Raise Unsupported for a constant expression this reader does not evaluate."""
    raise Unsupported(f"constant {what}")


def declarations(text):

    """
    Purpose: The checker's parameter and localparam declarations in order:
             (name, packed range text or None, value expression text). The
             value runs to the first comma, semicolon or unmatched closing
             parenthesis at its own depth.
    """
    out = []
    for mm in re.finditer(r"\b(?:parameter|localparam)\b\s*(?:int\s+|integer\s+|logic\s*|bit\s*)?(?:signed\s*)?"
                          r"(\[[^\]]*\])?\s*([A-Za-z_]\w*)\s*=", text):
        j, d = mm.end(), 0
        while j < len(text):
            ch = text[j]
            if ch in "([{":
                d += 1
            elif ch in ")]}":
                if d == 0:
                    break
                d -= 1
            elif ch in ",;" and d == 0:
                break
            j += 1
        out.append((mm.group(2), mm.group(1), text[mm.end():j].strip()))
    return out


def range_width(rng, consts):

    """Purpose: The width of a packed range [hi:lo] given as text."""
    hi, lo = rng.strip()[1:-1].split(":", 1)
    return cval(parse(hi), consts) - cval(parse(lo), consts) + 1


def derive(tb, view, params, dut_widths):

    """
    Purpose: The testbench model rebuilt for another build: the checker's
             parameters the bind passes take that build's values (params,
             the DUT's), every declaration that reads a changed name is
             evaluated again, the ports take the widths of the DUT signals
             they are bound to (dut_widths) and the checker's own signals
             the widths their declarations give. None when anything cannot
             be evaluated - a proof then needs this build and fails.
    """
    src = tb.src
    consts = dict(tb.consts)
    changed = set()
    for dut_p, chk_p in view["params"].items():
        if dut_p in params and consts.get(chk_p) != params[dut_p]:
            consts[chk_p] = params[dut_p]
            changed.add(chk_p)
    bound = set(view["params"].values())
    try:
        for name, rng, expr in declarations(src["text"]):
            if name in bound:
                continue
            uses = {w for w in re.findall(r"[A-Za-z_]\w*", expr)}
            if uses & changed:
                v = cval(parse(expr), consts)
                if rng:
                    v &= (1 << range_width(rng, consts)) - 1
                if consts.get(name) != v:
                    consts[name] = v
                    changed.add(name)
        widths = dict(tb.widths)
        # a port bound by name (.dut_x(x)) before the same name through .*
        inv = {c: d for d, c in view["signals"].items() if c != d}
        for d_, c in view["signals"].items():
            inv.setdefault(c, d_)
        for name in list(widths):
            if name.startswith("pulse:"):
                del widths[name]
                continue
            if name in src["ports"]:
                dn = inv.get(name, name)
                if dn not in dut_widths:
                    return None
                widths[name] = dut_widths[dn]
                continue
            dm = re.search(r"\b(?:logic|bit|wire|reg)\s*(?:signed\s*)?(\[[^\]]*\])?\s*" + re.escape(name) +
                           r"\s*[;,=]", src["text"])
            if dm is None:
                if name in tb.signed:
                    continue
                return None
            if dm.group(1) and set(re.findall(r"[A-Za-z_]\w*", dm.group(1))) & changed:
                widths[name] = range_width(dm.group(1), consts)
    except (Unsupported, ValueError):
        return None
    m = Model(consts, widths, {}, {}, {}, tb.rst, tb.signed)
    return finish(m, src["raw_asserts"], src["comb"], src["ff"], src["skipped"])


def load_builds(module, view, manifest, rst, text=None):

    """
    Purpose: One model per build the traces were made with: the testbench
             build's from its VCD (the bound checker's scope), every other
             build's derived from it. Returns [(build label, model or None)];
             empty when there is no testbench trace or checker to read.
    """
    import mine as MI
    tbs = [t for t in manifest["traces"] if t["kind"] == "testbench"]
    if not tbs or not view.get("checker"):
        return []
    tb_rec = tbs[0]
    tb = load(module, view["checker"], MI.REPO / tb_rec["vcd"], tb_rec["scope"], rst, text=text)
    if tb is None:
        return []
    ports = set(tb.src["ports"])
    key = lambda r: json.dumps([r.get("parameters") or {},  # noqa: E731
                                sorted((v["name"], v["width"]) for v in r["variables"]
                                       if view["signals"].get(v["name"]) in ports)], sort_keys=True)
    out, seen = [("testbench", tb)], {key(tb_rec)}
    recs = [tb_rec]
    for r in manifest["traces"]:
        k = key(r)
        if k in seen:
            continue
        seen.add(k)
        out.append((r["name"], derive(tb, view, r.get("parameters") or {},
                                      {v["name"]: v["width"] for v in r["variables"]})))
        recs.append(r)
    # since: the DUT's own asynchronous reset values, each build's from its own parameters (dut_reset_facts())
    dut_rst, resets = dut_resets(view, manifest)
    for (_, model), r in zip(out, recs):
        if model is not None:
            dut_reset_facts(model, view, dut_rst, resets, r.get("parameters") or {})
    return out


def dut_reset_values(text):

    """
    Purpose: Since: the DUT's registers with an asynchronous reset and
             their reset values, from its RTL (comments blanked): every
             always_ff whose event list has one negedge signal s and whose
             body opens with if (!s) (or ~s) gives each name its reset
             branch assigns (nonblocking, a constant expression) - the else
             branch is not read. Then every assign or always_comb output
             that reads only such registers (reset by the same signal) and
             constants takes the value they give together. Returns {signal:
             (s, value expression)}.
    """
    tok = re.compile(r"<=|==|!=|>=|&&|\|\||\d+'[sS]?[bBdDhH][0-9a-fA-F_]+|'[sS]?[bBdDhH][0-9a-fA-F_]+|'[01]\b|"
                     r"\w+(?:::\w+)?|\S")
    out = {}
    for mm in re.finditer(r"\balways_ff\b\s*@\s*\(([^)]*)\)", text):
        edges = re.findall(r"\b(posedge|negedge)\s+([A-Za-z_]\w*)", mm.group(1))
        if len(edges) != 2 or edges[1][0] != "negedge":
            continue
        sig = edges[1][1]
        toks = fix_sized(tok.findall(re.sub(r"(\d+)\s*'", r"\1'", text[mm.end():mm.end() + 20000])))
        i = 0
        if toks and toks[0] == "begin":
            i = 1
            if len(toks) > 2 and toks[1] == ":":
                i = 3
        if toks[i:i + 5] not in (["if", "(", "!", sig, ")"], ["if", "(", "~", sig, ")"]):
            continue
        try:
            tree, _ = statements(toks, i + 5)
        except (Unsupported, IndexError):
            continue
        if uses_blocking(tree):
            continue
        for name, e in run_block(tree, {}, False).items():
            if e[0] != "?":
                out[name] = (sig, e)
    comb, _ = read_blocks(text, None)
    for _ in range(3):
        for name, e in sorted(comb.items()):
            if name in out:
                continue
            ids = set()
            ids_of(e, ids)
            regs = {n for n in ids if n in out}
            if not regs or len({out[n][0] for n in regs}) != 1 or re.search(r"\$", repr(e)):
                continue
            rest = ids - regs
            if any(re.fullmatch(r"[a-z]\w*", n) and not n.isupper() for n in rest):
                continue
            out[name] = (out[sorted(regs)[0]][0], subst(e, {n: out[n][1] for n in regs}))
    return out


def ids_of(e, out):

    """Purpose: Since: add to out every name an expression reads."""
    if not isinstance(e, tuple):
        return
    if e[0] == "id":
        out.add(e[1])
        return
    for x in e[1:]:
        if isinstance(x, tuple):
            ids_of(x, out)
        elif isinstance(x, list):
            for y in x:
                ids_of(y, out)


def dut_resets(view, manifest):

    """
    Purpose: Since: the DUT's reset port and its asynchronous reset values
             ({DUT signal: value expression}), read from the module's RTL
             (its contract names the file); (None, {}) when it cannot be read.
    """
    import mine as MI
    try:
        contract = json.loads((MI.REPO / manifest["contract"]).read_text())
        text = strip_comments((MI.REPO / contract["file"]).read_text(errors="replace"))
    except (OSError, KeyError, ValueError, TypeError):
        return None, {}
    rst = (manifest.get("reset") or {}).get("port")
    if not rst or (manifest.get("reset") or {}).get("active", 0) != 0:
        return None, {}
    return rst, {n: e for n, (s, e) in dut_reset_values(text).items() if s == rst}


def dut_reset_facts(model, view, dut_rst, resets, params):

    """
    Purpose: Since: model.facts - each checker port bound to a DUT signal of
             resets takes that signal's reset value in this build (params,
             the DUT's parameters and localparams); a value that does not
             evaluate gives no fact. Only when the DUT's reset port is the
             checker's own reset.
    """
    model.facts = {}
    if not dut_rst or not model.rst or view["signals"].get(dut_rst, dut_rst) != model.rst:
        return
    for n, e in sorted(resets.items()):
        c = view["signals"].get(n)
        if c is None or c not in model.widths or c in model.comb or c in model.ff or c == model.rst:
            continue
        try:
            model.facts[c] = cval(e, params) & ((1 << model.widths[c]) - 1)
        except (Unsupported, KeyError, IndexError, TypeError):
            continue
    if model.facts:
        model.widths.setdefault("pulse:" + model.rst, 1)


def out_of_reset_guard(builds):

    """
    Purpose: Since: the checker's out-of-reset guard, as text: a helper
             register reset asynchronously by the checker's reset (a 1-bit
             one, or a count read as != 0) that reads true on exactly the
             clocks whose reset reads high at both edges with no pulse
             between them - proved so in every build. A rule restated one
             clock or more back through a register the DUT resets
             asynchronously holds only where this guard does. None when the
             checker has none.
    """
    if not builds or any(m is None for _, m in builds) or not builds[0][1].rst:
        return None
    tb = builds[0][1]

    def is_guard(m, g):

        """Purpose: True when g is the out-of-reset condition in model m."""
        try:
            P = Prover(m, 100000)
            P.lim = 1
            want = P.b.AND(P.b.AND(P.var(m.rst, 0, 0), P.var(m.rst, 1, 0)), P.b.NOT(P.var("pulse:" + m.rst, 0, 0)))
            return P.b.XOR(P.truth(parse(g), 0), want) == 0
        except (Unsupported, Budget, KeyError, IndexError):
            return False

    for name in sorted(tb.ff, key=lambda n: ("reset" not in n, n)):
        if tb.ff[name][1] != tb.rst:
            continue
        g = name if tb.widths[name] == 1 else f"({name} != 0)"
        if all(is_guard(m, g) for _, m in builds):
            return g
    return None


def checker_bodies_text(text):

    """Purpose: The assertion bodies of a checker's text (comments blanked) by label, a named property followed."""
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


def split_property(body):

    """Purpose: A property body as (disable condition or None, property expression); the clocking event dropped."""
    b = body.strip()
    mm = re.match(r"@\s*\(", b)
    if mm:
        d, j = 0, mm.end() - 1
        for j in range(mm.end() - 1, len(b)):
            d += {"(": 1, ")": -1}.get(b[j], 0)
            if d == 0:
                break
        b = b[j + 1:].strip()
    dis = None
    mm = re.match(r"disable\s+iff\s*\(", b)
    if mm:
        d, j = 0, mm.end() - 1
        for j in range(mm.end() - 1, len(b)):
            d += {"(": 1, ")": -1}.get(b[j], 0)
            if d == 0:
                break
        dis = parse(b[mm.end():j])
        b = b[j + 1:].strip()
    if "##" in b or "[*" in b or "throughout" in b or re.search(r"\b(until|within|s_eventually|eventually)\b", b):
        raise Unsupported("a sequence operator")
    return dis, parse(b)


def check(model, sva, has_reset, how=None):

    """
    Purpose: Whether a drafted candidate (its property body, under
             disable iff (!rst_n) when the module has a reset) is implied.
             Returns (True, minimal labels) or (False, reason).
             Since: when the plain proof fails and the model reads a pulse
             no edge sampled (an asynchronous helper or the DUT's reset
             values), the proof again with no such pulse; how, a list when
             given, gets "no_pulse" appended when only that proof held.
    """
    try:
        p = parse(sva)
    except Unsupported as ex:
        return False, f"candidate: {ex}"
    dis = ("un", "!", ("id", model.rst)) if (has_reset and model.rst) else None
    ok, used = implied(model, dis, p)
    if not ok:
        if how is None or not any(n.startswith("pulse:") for n in model.widths) or \
                used in ("reaches too far back",) or str(used).startswith("candidate:"):
            return False, used
        ok2, used2 = implied(model, dis, p, no_pulse=True)
        if not ok2:
            return False, used
        how.append("no_pulse")
        return True, minimal(model, dis, p, used2, no_pulse=True)
    return True, minimal(model, dis, p, used)


def check_builds(builds, sva, has_reset, how=None):

    """
    Purpose: Whether a drafted candidate is implied in every build the
             traces were made with (a build whose model could not be made
             fails it), by at least one assertion in one of them - a rule
             true by the widths alone, with no assertion, is no assertion's
             check. Returns (True, labels) or (False, reason).
             Since: how, a list when given, gets "no_pulse" when a build's
             proof held only on the edges no unsampled reset pulse precedes
             (check()); a rule proved with no assertion is "true by the
             widths alone" only when it is so without the DUT's reset values
             too - one those values give is no assertion's check and stays.
    """
    if not builds:
        return False, "no checker model"
    labels, modes = [], []
    for name, model in builds:
        if model is None:
            return False, f"no model of the checker for the {name} build"
        ok, why = check(model, sva, has_reset, modes if how is not None else None)
        if not ok:
            return False, f"{name} build: {why}"
        labels += [x for x in why if x not in labels]
    if not labels:
        if modes:
            return False, "true with no assertion only where no unsampled reset pulse precedes the edge"
        for name, model in builds:
            try:
                p = parse(sva)
            except Unsupported:
                return False, "true by the widths alone"
            dis = ("un", "!", ("id", model.rst)) if (has_reset and model.rst) else None
            if model.facts and not implied(model, dis, p, facts=False)[0]:
                return False, "given by the DUT's reset values alone, which no assertion checks"
        return False, "true by the widths alone"
    if how is not None and modes:
        how.append("no_pulse")
    return True, labels


# ------------------------------------------------- a property on sampled traces

class Sampled():

    """
    Purpose: Since: a drafted property evaluated on sampled values, not
             proved: at each clock of a trace, whether its attempt fired
             (the antecedent held, every clock it reads counted) and whether
             it held - for the differential, which tests a rule mined over
             one kind of trace directly on the other kind's. get(name, i)
             gives a signal's value at clock i (None when not counted);
             widths and consts as in a Model.
    """

    def __init__(self, widths, consts, get):

        """Purpose: Hold the trace view."""
        self.m = Model(consts, widths, {}, {}, {}, None)
        self.get = get

    def val(self, e, i, w=None, signed=None):

        """Purpose: The value of expression e at clock i as an int of the context width (None when unknown)."""
        m = self.m
        sw, ss = m.selfw(e)
        if w is None:
            w, signed = sw, ss
        mask = (1 << w) - 1

        def fit(v, vw, vs):

            """Purpose: A value of width vw (signed vs) in the context width."""
            if v is None:
                return None
            v &= (1 << vw) - 1
            if vs and signed and vw and (v >> (vw - 1)) & 1:
                v -= 1 << vw
            return v & mask

        k = e[0]
        if k == "num":
            return mask if e[2] == -1 and e[1] else (0 if e[2] == -1 else fit(e[1], sw, ss))
        if k == "id":
            if e[1] in m.widths:
                return fit(self.get(e[1], i), sw, ss) if i >= 0 else None
            return fit(m.consts[e[1]], 32, True)
        if k == "un":
            if e[1] in ("!", "&", "|", "^", "~&", "~|"):
                v = self.val(e[2], i)
                if v is None:
                    return None
                vw = m.selfw(e[2])[0]
                r = {"!": int(v == 0), "&": int(v == (1 << vw) - 1), "|": int(v != 0), "^": bin(v).count("1") & 1,
                     "~&": int(v != (1 << vw) - 1), "~|": int(v == 0)}[e[1]]
                return fit(r, 1, False)
            v = self.val(e[2], i, w, signed)
            if v is None:
                return None
            return {"~": ~v & mask, "-": -v & mask, "+": v}[e[1]]
        if k == "bin":
            op = e[1]
            if op in ("&&", "||", "->"):
                a, b = self.val(e[2], i), self.val(e[3], i)
                if a is None or b is None:
                    return None
                r = (a and b) if op == "&&" else (a or b) if op == "||" else ((not a) or b)
                return fit(int(bool(r)), 1, False)
            if op in ("==", "!=", "===", "!==", "<", "<=", ">", ">="):
                (wa, sa), (wb, sb) = m.selfw(e[2]), m.selfw(e[3])
                cw, cs = max(wa, wb), sa and sb
                a, b = self.val(e[2], i, cw, cs), self.val(e[3], i, cw, cs)
                if a is None or b is None:
                    return None
                if cs:
                    a = a - (1 << cw) if (a >> (cw - 1)) & 1 else a
                    b = b - (1 << cw) if (b >> (cw - 1)) & 1 else b
                r = {"==": a == b, "===": a == b, "!=": a != b, "!==": a != b, "<": a < b, "<=": a <= b,
                     ">": a > b, ">=": a >= b}[op]
                return fit(int(r), 1, False)
            if op in ("<<", ">>"):
                a = self.val(e[2], i, w, signed)
                n = m.const(e[3])
                return None if a is None else ((a << n) & mask if op == "<<" else a >> n)
            a, b = self.val(e[2], i, w, signed), self.val(e[3], i, w, signed)
            if a is None or b is None:
                return None
            if op in ("+", "-", "*", "&", "|", "^"):
                return {"+": a + b, "-": a - b, "*": a * b, "&": a & b, "|": a | b, "^": a ^ b}[op] & mask
            if op in ("~^", "^~"):
                return ~(a ^ b) & mask
            raise Unsupported(op)
        if k == "?":
            c = self.val(e[1], i)
            if c is None:
                return None
            return self.val(e[2] if c else e[3], i, w, signed)
        if k == "call":
            f, args = e[1], e[2]
            if f == "$past":
                n = m.const(args[1]) if len(args) > 1 else 1
                return self.val(args[0], i - n, w, signed) if i - n >= 0 else None
            if f in ("$rose", "$fell", "$stable", "$changed"):
                if i < 1:
                    return None
                a, b = self.val(args[0], i), self.val(args[0], i - 1)
                if a is None or b is None:
                    return None
                r = {"$rose": (a & 1) and not (b & 1), "$fell": (b & 1) and not (a & 1), "$stable": a == b,
                     "$changed": a != b}[f]
                return fit(int(bool(r)), 1, False)
            if f in ("$onehot", "$onehot0", "$countones"):
                v = self.val(args[0], i)
                if v is None:
                    return None
                n = bin(v).count("1")
                if f == "$countones":
                    return fit(n, 32, True)
                return fit(int(n == 1 or (f == "$onehot0" and n == 0)), 1, False)
            raise Unsupported(f)
        if k == "cat":
            v = 0
            for p in e[1]:
                pv = self.val(p, i)
                if pv is None:
                    return None
                v = (v << m.selfw(p)[0]) | pv
            return fit(v, sw, False)
        if k == "sel":
            v = self.val(e[1], i)
            if v is None:
                return None
            hi, lo = m.const(e[2]), m.const(e[3])
            return fit((v >> lo) & ((1 << (hi - lo + 1)) - 1), hi - lo + 1, False)
        if k == "cast":
            cw, cs = m.selfw(e)
            v = self.val(e[2], i, cw if e[1] not in ("signed", "unsigned") else None, cs)
            return fit(v, cw, cs)
        if k == "inside":
            ws = [m.selfw(e[1])] + [m.selfw(x) for x in e[2]]
            cw, cs = max(x[0] for x in ws), all(x[1] for x in ws)
            a = self.val(e[1], i, cw, cs)
            if a is None:
                return None
            vals = [self.val(x, i, cw, cs) for x in e[2]]
            return fit(int(a in vals), 1, False)
        raise Unsupported(k)

    def attempt(self, p, i):

        """
        Purpose: A property's attempt whose last clock is i: (fired, held) -
                 fired when every antecedent along it held, held when its
                 consequent did too; (False, True) when a value it reads is
                 not counted or an antecedent failed.
        """
        span = depth_of(p)
        d, q = i - span, p
        while q[0] == "imp":
            a = self.val(q[1], d)
            if not a:
                return False, True
            d += 1 if q[2] == "|=>" else 0
            q = q[3]
        c = self.val(q, d)
        if c is None:
            return False, True
        return True, bool(c)


# ------------------------------------------------------------------ self-check

# SELF_CHECK: (assertions {label: body}, candidate, implied?) - the prover must give each the answer shown; the
#             last two read an out_of_reset register with an asynchronous reset, which a pulse between two edges
#             may clear, so a $past(rst_n) guard does not stand for it
SELF_CHECK = (
    # (assertions {label: body}, candidate, implied?)
    ({"a1": "a |-> b"}, "a && c |-> b", True),
    ({"a1": "a |-> b"}, "c |-> b", False),
    ({"a1": "a |=> b"}, "$past(rst_n) && a |=> b", True),
    ({"a1": "$past(rst_n) && a |=> b"}, "a |=> b", False),
    ({"a1": "a |-> !b"}, "!(a && b)", True),
    ({"a1": "x <= 3'd5"}, "x != 3'd7", True),
    ({"a1": "x <= 3'd5"}, "x != 3'd5", False),
    ({"a1": "$past(rst_n) |-> (x == $past(x) + 3'd1)"}, "$past(rst_n) && (x == 3'd2) |=> (x == 3'd3)", True),
    ({"a1": "a |-> b", "a2": "b |-> c"}, "a |-> c", True),
    ({"a1": "q == $past(a)"}, "$past(rst_n) |-> (q == $past(a))", True),
    ({"a1": "$rose(a) |-> b"}, "$past(rst_n) && a && !$past(a) |-> b", True),
    ({"a1": "oor && a |=> b"}, "$past(rst_n) && a |=> b", False),
    ({"a1": "oor && a |=> b"}, "oor && a |=> b", True),
)


# SELF_CHECK_SINCE: (assertions, candidate, expected, DUT reset values, extra model registers) - since: the DUT's
#                   reset values, the edge after an unsampled pulse proved apart ("no_pulse"), a model register's
#                   bound by induction, and a rule the reset values alone give (not checked). expected is True,
#                   False or "no_pulse" (implied only where no unsampled reset pulse precedes the edge)
SELF_CHECK_SINCE = (
    # a count the checker follows only out of reset: across an unsampled pulse the DUT's reset lands 0, the clear case
    ({"a1": "oor |-> (x == $past(x) + 3'd1)"}, "$past(rst_n) |-> ((x == $past(x) + 3'd1) || (x == 3'd0))", True,
     {"x": 0}, {}),
    ({"a1": "oor |-> (x == $past(x) + 3'd1)"}, "$past(rst_n) |-> ((x == $past(x) + 3'd1) || (x == 3'd0))", "no_pulse",
     {}, {}),
    # the first edge after a reset release: q still holds its reset value, which no assertion speaks of
    ({"a1": "$past(rst_n) |-> (q == $past(a))"}, "q |-> $past(a)", True, {"q": 0}, {}),
    ({"a1": "$past(rst_n) |-> (q == $past(a))"}, "q |-> $past(a)", False, {}, {}),
    # a hold the pulse breaks: implied only on the edges no unsampled pulse precedes
    ({"a1": "oor && a |=> b"}, "$past(rst_n) && a |=> b", "no_pulse", {}, {}),
    ({"a1": "oor && a |=> b"}, "$past(rst_n) && a |=> b", "no_pulse", {"b": 0}, {}),
    # a model count that never passes 5 (induction from its reset value); one that wraps proves nothing
    ({"a1": "x == cnt"}, "x <= 3'd5", True, {},
     {"cnt": (("?", ("bin", "!=", ("id", "cnt"), ("num", 5, 3, False)),
               ("bin", "+", ("id", "cnt"), ("num", 1, 3, False)), ("id", "cnt")), "rst_n", ("num", 0, 3, False))}),
    ({"a1": "x == cnt"}, "x <= 3'd5", False, {},
     {"cnt": (("bin", "+", ("id", "cnt"), ("num", 1, 3, False)), "rst_n", ("num", 0, 3, False))}),
    # what the reset values alone give is no assertion's check
    ({"a1": "a |-> b"}, "!$past(rst_n) |-> (x == 3'd0)", False, {"x": 0}, {}),
)

# SELF_CHECK_RTL: (RTL text, {signal: (reset signal, reset value)}) - since: the DUT's reset values read from its RTL
SELF_CHECK_RTL = (
    ("always_ff @(posedge clk or negedge rst_n) begin\n if (!rst_n) begin\n c <= '0;\n d <= 1'b1;\n end\n"
     " else begin\n c <= c + W'(1);\n end\nend\nassign o = c == 0;\nassign p = c + in_x;\n",
     {"c": ("rst_n", ("num", 0, -1, False)), "d": ("rst_n", ("num", 1, 1, False)),
      "o": ("rst_n", ("bin", "==", ("num", 0, -1, False), ("num", 0, None, True)))}),
    ("always_ff @(posedge clk) begin\n if (!rst_n) c <= 0;\n else c <= c + 1;\nend\n", {}),
)

# SELF_CHECK_CASE: (always_comb text, name, expression it must give) - since: a case statement read as its ifs
SELF_CHECK_CASE = (
    ("always_comb begin\n n = s;\n unique case (s)\n A: n = B;\n B, C: begin if (x) n = A; end\n"
     " default: n = A;\n endcase\nend\n", "n",
     ("?", ("bin", "==", ("id", "s"), ("id", "A")), ("id", "B"),
      ("?", ("bin", "||", ("bin", "==", ("id", "s"), ("id", "B")), ("bin", "==", ("id", "s"), ("id", "C"))),
       ("?", ("id", "x"), ("id", "A"), ("id", "s")), ("id", "A")))),
)


def self_check():

    """Purpose: The prover on small fixed examples; returns a list of failures."""
    bad = []
    for asserts, cand, want in SELF_CHECK:
        m = Model({}, {"a": 1, "b": 1, "c": 1, "q": 1, "rst_n": 1, "x": 3, "oor": 1, "pulse:rst_n": 1}, {},
                  {"oor": (("num", 1, 1, False), "rst_n", ("num", 0, 1, False))}, {}, "rst_n")
        for lab, body in asserts.items():
            dis, p = ("un", "!", ("id", "rst_n")), parse(body)
            an = set()
            refs(m, p, 0, an)
            m.asserts[lab] = (dis, p, {n for n, _ in an})
        got, why = check(m, cand, True)
        if got != want:
            bad.append(f"implied: {cand!r} against {asserts} gave {got} ({why}), expected {want}")
    for asserts, cand, want, facts, extra in SELF_CHECK_SINCE:
        ff = {"oor": (("num", 1, 1, False), "rst_n", ("num", 0, 1, False))}
        ff.update(extra)
        m = Model({}, {"a": 1, "b": 1, "c": 1, "q": 1, "rst_n": 1, "x": 3, "oor": 1, "cnt": 3, "pulse:rst_n": 1}, {},
                  ff, {}, "rst_n")
        m.facts = dict(facts)
        invariants(m)
        for lab, body in asserts.items():
            dis, p = ("un", "!", ("id", "rst_n")), parse(body)
            an = set()
            refs(m, p, 0, an)
            m.asserts[lab] = (dis, p, {n for n, _ in an})
        how = []
        ok, why = check_builds([("testbench", m)], cand, True, how)
        got = ("no_pulse" if how else True) if ok else False
        if got != want:
            bad.append(f"implied since: {cand!r} against {asserts} (reset values {facts}) gave {got} ({why}), "
                       f"expected {want}")
    if cval(parse("P[W-1:0]"), {"P": 12, "W": 3}) != 4:
        bad.append("implied since: a part-select of a constant is not 12[2:0] = 4")
    for text, name, want in SELF_CHECK_CASE:
        got = read_blocks(text, None)[0].get(name)
        if got != want:
            bad.append(f"implied since: the case statement gave {got}, expected {want}")
    for text, want in SELF_CHECK_RTL:
        got = dut_reset_values(text)
        if got != want:
            bad.append(f"implied since: DUT reset values {got}, expected {want}")
    return bad


def main():

    """Purpose: Prove each candidate of a module's candidates.json against its checker and print the result."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--module")
    ap.add_argument("--self-check", action="store_true")
    a = ap.parse_args()
    if a.self_check:
        bad = self_check()
        print("\n".join(bad) or "implied self-check: ok")
        return 1 if bad else 0
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import mine as MI
    res = json.loads((MI.OUT / a.module / "candidates.json").read_text())
    man = json.loads((MI.OUT / a.module / "traces.json").read_text())
    rst = res["reset"]["port"] if res.get("reset") else None
    view = MI.checker_view(a.module)
    builds = load_builds(a.module, view, man, view["signals"].get(rst, rst))
    for name, model in builds:
        if model is None:
            print(f"{name}: no model")
            continue
        print(f"{name}: assertions read {len(model.asserts)}, skipped {len(model.skipped)}: {model.skipped}")
        print(f"{name}: helpers comb {sorted(model.comb)} ff {sorted(model.ff)}")
        print(f"{name}: DUT reset values {model.facts}, invariants "
              f"{ {k: [repr(e) for e in v] for k, v in model.inv.items()} }")
    for c in res["candidates"] + res.get("likely_checked", []):
        if not c.get("sva"):
            continue
        how = []
        ok, why = check_builds(builds, c["sva"], rst is not None, how)
        print(c["id"], ("IMPLIED" + (" (but after an unsampled reset pulse)" if how else "")) if ok else "-", why,
              "|", c["sva"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
