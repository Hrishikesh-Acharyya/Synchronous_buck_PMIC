#
# Filename:         spi_slave_model.py
#
# File Description: Shadow model of spi_slave, written from the module's
#                   extracted contract alone (its description with the frame
#                   detail and timing notes, its parameter and its ports),
#                   without the RTL, its checker or its testbench.
#
#                   The model is the contract's own machine: sck_d / cs_n_d
#                   delayed copies for edge detection, the command, write,
#                   turnaround, read and dead states, the bit and byte
#                   counts, the CRC-8 (polynomial 0x07, init 0, MSB first)
#                   run over every bit from CS falling, the held write byte
#                   released by the next byte, the MISO shifter and the SCK
#                   idle counter.
#
#                   Where the contract leaves a choice open, the model keeps
#                   every reading at once: it holds a set of candidate
#                   states, steps each of them under every reading, and
#                   returns an output only where all candidates agree, None
#                   where they differ. The open choices are:
#                   - the delayed copies' values after a reset (never stated);
#                   - an SCK edge detected at the same clk edge as a CS edge
#                     (counted in the frame or not);
#                   - the clk edge on which the idle timeout enters S_DEAD
#                     ("about N + 1 clks after the last SCK edge": the edge
#                     that sees the count equal N, or the one after it), and
#                     a timeout at the same edge as an SCK or CS edge;
#                   - a frame whose CS fall was not seen (CS low at the end
#                     of a reset), which is unknown until CS rises.
#                   rd_first and rd_byte_done are combinational and "high
#                   only in the clk cycle that ends at" the detecting edge,
#                   so just after every edge, where the harness reads them,
#                   they are 0.
#
# Global variables: OUTPUTS, CAP, FIELDS - see below

# OUTPUTS: every output port of the unit
OUTPUTS = ("sdio_out", "sdio_oe", "addr", "wr_en", "wdata",
           "rd_first", "rd_byte_done", "integrity_ok", "txn_abort")
# CAP: most candidate states kept; past it every output is None until the
#      set shrinks again (never reached in practice)
CAP = 512

# FIELDS: the fields of one candidate state, in a fixed order
#   sck_d, cs_n_d  delayed copies (edge detection clause)
#   st             IDLE, CMD, WR, TURN, READ, DEAD or UNK (frame not seen)
#   bitcnt, bytecnt, crc, sh  bits of the byte, whole bytes (saturating at
#                  15), CRC remainder, byte being shifted in
#   rw             cmd[7] (None when unknown)
#   held           data byte held until the next byte completes
#   addr, wdata    reg_file-side registers (None when unknown)
#   inc            addr increments at the next clk (the clk after wr_en)
#   oe, sout, shf  sdio_oe, sdio_out and the MISO shifter
#   cnt, pend      idle counter, and a timeout fired at the last edge that
#                  enters S_DEAD at this one
FIELDS = ("sck_d", "cs_n_d", "st", "bitcnt", "bytecnt", "crc", "sh", "rw", "held",
          "addr", "wdata", "inc", "oe", "sout", "shf", "cnt", "pend")


def crc_bit(crc, bit):

    """Purpose: One MSB-first step of CRC-8, polynomial 0x07, no reflection (CRC clause)."""
    fb = ((crc >> 7) & 1) ^ bit
    crc = (crc << 1) & 0xFF
    return crc ^ 0x07 if fb else crc


class ShadowModel():

    """Purpose: Clock-by-clock prediction of spi_slave's outputs from its contract, as a set of candidate states."""

    def __init__(self, params):

        """Purpose: Keep the idle timeout parameter and clear the state."""
        # SCK_IDLE_TIMEOUT_CLKS: the idle count that fires sck_timeout
        self.n = params.get("SCK_IDLE_TIMEOUT_CLKS")
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: every register unknown until the reset is seen."""
        self.cands = None       # candidate states; None until a reset has been seen
        self.in_reset = False   # the last step sampled the reset asserted

    def reset_state(self):

        """Purpose: The state a reset leaves: idle, counts and CRC cleared, addr and wdata 0x00 (reset clause)."""
        return {"sck_d": None, "cs_n_d": None, "st": "IDLE", "bitcnt": 0, "bytecnt": 0,
                "crc": 0, "sh": 0, "rw": 0, "held": None, "addr": 0, "wdata": 0, "inc": 0,
                "oe": 0, "sout": None, "shf": None, "cnt": 0, "pend": 0}

    def edge(self, s, inp, use_sck, tmode, pend_next):

        """
        Purpose: One candidate stepped through one clk edge under one reading:
                 use_sck - an SCK edge at the same edge as a CS edge is taken;
                 tmode - the timeout at this edge is 'none', taken 'first'
                 (before the SCK edge), taken 'after' the SCK edge, or
                 'lost' (enters S_DEAD and the CS rise is not judged);
                 pend_next - the timeout seen now enters S_DEAD at the next
                 edge. Returns (new state, outputs).
        """
        sck, cs_n, mosi, rdata = inp["sck"], inp["cs_n"], inp["sdio_in"], inp["rdata"]
        rise = s["sck_d"] == 0 and sck == 1
        fall = s["sck_d"] == 1 and sck == 0
        csr = s["cs_n_d"] == 0 and cs_n == 1
        csf = s["cs_n_d"] == 1 and cs_n == 0
        n = dict(s)
        out = {"wr_en": 0, "integrity_ok": 0, "txn_abort": 0}
        # addr increments on the clk after each wr_en
        if s["inc"]:
            n["addr"] = None if n["addr"] is None else (n["addr"] + 1) & 0x7F
            n["inc"] = 0
        # SCK idle timeout: enters S_DEAD unless idle; S_DEAD drops sdio_oe
        if tmode in ("first", "lost"):
            self.dead(n)
        # CS falling starts a new frame from any state
        if csf:
            n.update(st="CMD", bitcnt=0, bytecnt=0, crc=0, sh=0, rw=0, held=None)
        take = (rise or fall) and (use_sck or not (csr or csf)) and (cs_n == 0 or csr)
        if take and n["st"] == "UNK":
            out["wr_en"] = None
        elif take and n["st"] in ("CMD", "WR", "TURN", "READ"):
            if rise:
                # MOSI sampled at a detected SCK rise; CRC over every bit
                n["crc"] = crc_bit(n["crc"], mosi)
                n["sh"] = ((n["sh"] << 1) | mosi) & 0xFF
                n["bitcnt"] += 1
                if n["bitcnt"] == 8:
                    byte = n["sh"]
                    n["bitcnt"] = 0
                    n["bytecnt"] = min(n["bytecnt"] + 1, 15)
                    if n["st"] == "CMD":
                        n["addr"] = byte & 0x7F
                        n["rw"] = byte >> 7
                        n["st"] = "TURN" if n["rw"] else "WR"
                    elif n["st"] == "WR":
                        if n["held"] is not None:
                            out["wr_en"] = 1
                            n["wdata"] = n["held"]
                            n["inc"] = 1
                        n["held"] = byte
                    elif n["st"] == "TURN":
                        n["st"] = "READ"
                        n["oe"] = 1
                    else:
                        n["addr"] = None if n["addr"] is None else (n["addr"] + 1) & 0x7F
            else:
                if n["st"] == "TURN" and n["bitcnt"] == 7:
                    n["shf"] = rdata
                    n["sout"] = (rdata >> 7) & 1
                elif n["st"] == "READ":
                    if n["bitcnt"] == 0:
                        n["shf"] = rdata
                        n["sout"] = (rdata >> 7) & 1
                    else:
                        n["sout"] = None if n["shf"] is None else (n["shf"] >> (7 - n["bitcnt"])) & 1
        # the timeout taking effect after an SCK edge seen at the same clk
        if tmode == "after":
            self.dead(n)
        # End of frame at the edge that detects CS rising
        if csr:
            if tmode == "lost":
                n["st"] = "DEAD" if n["st"] != "IDLE" else "IDLE"
            else:
                if n["st"] == "UNK" or n["rw"] is None:
                    out["integrity_ok"] = None
                    out["txn_abort"] = None
                elif n["rw"] == 0:
                    ok = (n["st"] != "DEAD" and n["bitcnt"] == 0 and n["bytecnt"] >= 3 and n["crc"] == 0)
                    out["integrity_ok"] = 1 if ok else 0
                    out["txn_abort"] = 0 if ok else 1
                n["st"] = "IDLE"
            n["oe"] = 0
        # CS low with no frame start seen: the frame is unknown until CS rises
        if cs_n == 0 and n["st"] == "IDLE":
            n.update(st="UNK", addr=None, wdata=None, sout=None, shf=None, oe=None, rw=None)
            out["wr_en"] = None
        if n["st"] == "UNK":
            out["wr_en"] = None
            n["addr"] = None
            n["wdata"] = None
            n["sout"] = None
            n["shf"] = None
        # idle_counter: 0 while CS high and on every detected SCK edge, else +1
        if cs_n == 1 or rise or fall:
            n["cnt"] = 0
        else:
            n["cnt"] = min(n["cnt"] + 1, self.n + 1)
        n["pend"] = 1 if pend_next else 0
        n["sck_d"] = sck
        n["cs_n_d"] = cs_n
        return n, out

    def dead(self, n):

        """Purpose: Enter S_DEAD unless idle: S_DEAD drops sdio_oe and ignores SCK until CS rises (timeout clause)."""
        if n["st"] not in ("IDLE", "DEAD"):
            if n["st"] == "UNK":
                n["rw"] = None
            n["st"] = "DEAD"
            n["oe"] = 0

    def successors(self, s, inp):

        """Purpose: Every (state, outputs) a candidate can reach at this edge, one per reading the contract allows."""
        sck, cs_n = inp["sck"], inp["cs_n"]
        res = []
        for sd in ((0, 1) if s["sck_d"] is None else (s["sck_d"],)):
            for cd in ((0, 1) if s["cs_n_d"] is None else (s["cs_n_d"],)):
                b = dict(s, sck_d=sd, cs_n_d=cd)
                sck_edge = sck != sd
                cs_edge = cs_n != cd
                csr = cd == 0 and cs_n == 1
                use = (True, False) if (sck_edge and cs_edge) else (True,)
                # the timeout: the count equal to N fires it now or at the next edge
                plans = []
                fired = self.n is not None and b["cnt"] == self.n
                if b["pend"] or fired:
                    # the next clk enters S_DEAD unless idle; what an SCK
                    # or CS edge detected at that same clk does is never
                    # stated: the timeout wins, the edge wins, or both act
                    # (the edge in the old state, then S_DEAD), and a CS
                    # rise there may also go unjudged
                    now = ("first",)
                    if sck_edge or cs_edge:
                        now += ("none",)
                    if sck_edge:
                        now += ("after",)
                    if csr:
                        now += ("lost",)
                    for t in now:
                        plans.append((t, False))
                    if fired and not b["pend"]:
                        plans.append(("none", True))
                else:
                    plans.append(("none", False))
                for u in use:
                    for t, p in plans:
                        res.append(self.edge(b, inp, u, t, p))
        return res

    def step(self, inputs):

        """Purpose: Advance one clock with the sampled inputs and return every output, None where the readings differ."""
        out = {k: None for k in OUTPUTS}
        if inputs["rst_n"] == 0:
            # reset: addr and wdata 0x00, sdio_oe 0; the rest never stated
            self.cands = [self.reset_state()]
            self.in_reset = True
            out.update(addr=0, wdata=0, sdio_oe=0)
            return out
        if self.cands is None:
            return out
        self.in_reset = False
        nxt = {}
        outs = []
        for s in self.cands:
            for n, o in self.successors(s, inputs):
                key = tuple(n[f] for f in FIELDS)
                nxt[key] = n
                o = dict(o, addr=n["addr"], wdata=n["wdata"], sdio_oe=n["oe"],
                         sdio_out=n["sout"], rd_first=0, rd_byte_done=0)
                outs.append(o)
        self.cands = list(nxt.values())
        if len(self.cands) > CAP:
            self.cands = None
            return out
        for k in OUTPUTS:
            vals = {o[k] for o in outs}
            if len(vals) == 1:
                out[k] = vals.pop()
        return out
