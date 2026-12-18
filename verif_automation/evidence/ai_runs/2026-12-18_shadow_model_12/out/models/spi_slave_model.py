#
# Filename:         spi_slave_model.py
#
# File Description: Shadow model of spi_slave, written from the module's
#                   contract alone (its header, parameter and port
#                   descriptions), the harness API and the stimulus profile -
#                   without the RTL, its checker or its testbench.
#
#                   The model is the contract's machine: one-clk delayed
#                   copies of SCK and CS for edge detection, the frame states
#                   IDLE / CMD / WRITE / TURN / READ / DEAD, bit and byte
#                   counts, a CRC-8 (poly 0x07, init 0, MSB first) over every
#                   bit taken since CS fell, the held write byte, the MISO
#                   shifter, the SCK idle counter and the one-clk
#                   sck_timeout. Where the contract leaves a choice open the
#                   model keeps every reading as a separate candidate state
#                   and returns an output only where all candidates agree,
#                   None elsewhere:
#                     - the delayed copies' values after a reset (not stated),
#                       so a frame whose CS fall happened in reset may or may
#                       not be seen;
#                     - which fall is "the 7th SCK fall of the turnaround
#                       byte": the fall after its 7th rise, or the 7th fall
#                       counted from entry to S_TURN (the one after its 6th
#                       rise);
#                     - what a CS rise does in S_IDLE (a frame whose start
#                       was not seen), and an SCK edge detected on the same
#                       clk as a CS edge.
#
# Global variables: IDLE, CMD, WRITE, TURN, READ, DEAD - the frame states

IDLE, CMD, WRITE, TURN, READ, DEAD = range(6)

# FIELDS: one candidate's state, in a fixed order so it can be deduplicated
FIELDS = ("tf", "sck_d", "cs_n_d", "state", "bitcnt", "bytecnt", "crc", "rx", "rw", "held",
          "addr", "addr_inc", "wdata", "wr_en", "sdio_out", "sdio_oe", "shifter",
          "ok", "abort", "judge_unknown", "cnt", "tmo")


def crc_bit(crc, bit):

    """Purpose: One MSB-first step of CRC-8, polynomial 0x07 (C14, C15)."""
    if ((crc >> 7) & 1) ^ bit:
        return ((crc << 1) ^ 0x07) & 0xFF
    return (crc << 1) & 0xFF


class ShadowModel():

    """
    Purpose: Predict spi_slave's outputs clock by clock from its contract,
             keeping a set of candidate states for the readings the
             contract leaves open.
    """

    def __init__(self, params):

        """Purpose: Keep the idle timeout N (SCK_IDLE_TIMEOUT_CLKS, C50)."""
        n = params.get("SCK_IDLE_TIMEOUT_CLKS")
        self.n = int(n) if n is not None else None
        self.cands = []
        self.in_reset = True

    # ---------------------------------------------------------------
    def _reset_state(self, tf, sck_d, cs_n_d):

        """
        Purpose: A candidate as reset leaves it: addr and wdata 0x00 (C26),
                 sdio_oe 0 (C30), no pulses, sdio_out unknown (its reset
                 value is never stated), the frame state IDLE.
        """
        return {"tf": tf,            # which fall loads rd_first's byte (C27): 7 = after the 7th rise, 6 = after the 6th
                "sck_d": sck_d,      # delayed copy of sck (C19)
                "cs_n_d": cs_n_d,    # delayed copy of cs_n (C19)
                "state": IDLE,       # frame state (C7, C30, C36, C37, C40)
                "bitcnt": 0,         # bits in the current byte (C33, C36)
                "bytecnt": 0,        # whole bytes since CS fell, saturating at 15 (C33)
                "crc": 0,            # CRC-8 remainder over every bit since CS fell (C15)
                "rx": 0,             # receive shift register (C21)
                "rw": 0,             # command bit 7, cleared at CS fall (C22, C32)
                "held": None,        # the completed write byte awaiting release (C23)
                "addr": 0,           # addr output (C11, C22, C24, C29, C56)
                "addr_inc": 0,       # addr + 1 due on the clk after wr_en (C24)
                "wdata": 0,          # wdata output (C24, C26)
                "wr_en": 0,          # wr_en pulse (C24)
                "sdio_out": None,    # MISO data (C27, C28, C31)
                "sdio_oe": 0,        # MISO enable (C30)
                "shifter": None,     # MISO shifter (C28)
                "ok": 0,             # integrity_ok pulse (C32, C33)
                "abort": 0,          # txn_abort pulse (C32, C34)
                "judge_unknown": 0,  # a CS rise in IDLE: whether it is judged is not stated
                "cnt": 0,            # SCK idle counter (C38)
                "tmo": 0}            # sck_timeout, one clk (C39, C41-C49)

    def reset(self):

        """Purpose: The state at power-up: unknown until the reset has been seen."""
        self.cands = []
        self.in_reset = True

    # ---------------------------------------------------------------
    def _sck_edge(self, c, rise, mosi, rdata):

        """
        Purpose: What a detected SCK edge does in the candidate's current
                 state (C21-C29): a rise takes a MOSI bit, completes bytes
                 and acts on them; a fall loads or shifts MISO. Nothing in
                 IDLE or DEAD.
        """
        st = c["state"]
        if st in (IDLE, DEAD):
            return
        if rise:
            c["rx"] = ((c["rx"] << 1) | mosi) & 0xFF
            c["crc"] = crc_bit(c["crc"], mosi)
            c["bitcnt"] += 1
            if c["bitcnt"] < 8:
                return
            c["bitcnt"] = 0
            c["bytecnt"] = min(c["bytecnt"] + 1, 15)
            byte = c["rx"]
            if st == CMD:                       # C22
                c["rw"] = byte >> 7
                c["addr"] = byte & 0x7F
                c["state"] = TURN if c["rw"] else WRITE
            elif st == WRITE:                   # C23, C24
                if c["held"] is not None:
                    c["wr_en"] = 1
                    c["wdata"] = c["held"]
                    c["addr_inc"] = 1
                c["held"] = byte
            elif st == TURN:                    # C30: entry to S_READ
                c["state"] = READ
                c["sdio_oe"] = 1
            elif st == READ:                    # C29: rd_byte_done, addr steps
                c["addr"] = (c["addr"] + 1) & 0x7F
        else:
            if st == TURN and c["bitcnt"] == c["tf"]:      # C27: rd_first's fall
                c["shifter"] = rdata
                c["sdio_out"] = (rdata >> 7) & 1
            elif st == READ:                                # C28
                if c["bitcnt"] == 0:
                    c["shifter"] = rdata
                    c["sdio_out"] = (rdata >> 7) & 1
                elif c["shifter"] is not None:
                    c["sdio_out"] = (c["shifter"] >> (7 - c["bitcnt"])) & 1
                else:
                    c["sdio_out"] = None

    def _cs_fall(self, c):

        """Purpose: CS falling starts a new frame from any state (C37)."""
        c.update(state=CMD, bitcnt=0, bytecnt=0, crc=0, rx=0, rw=0, held=None)

    def _cs_rise(self, c, timed_out):

        """
        Purpose: End of frame (C32-C36): a write, or a command that never
                 completed, is judged; the state returns to IDLE and sdio_oe
                 falls. In IDLE (start not seen) whether it is judged is
                 open.
        """
        if c["state"] == IDLE:
            c["judge_unknown"] = 1
        elif c["rw"] == 0:
            good = (c["state"] != DEAD and not timed_out and c["bitcnt"] == 0
                    and c["bytecnt"] >= 3 and c["crc"] == 0)
            c["ok"] = 1 if good else 0
            c["abort"] = 0 if good else 1
        c["state"] = IDLE
        c["sdio_oe"] = 0
        c["held"] = None

    # ---------------------------------------------------------------
    def _advance(self, c, sck, cs_n, mosi, rdata):

        """
        Purpose: One clk edge for one candidate; returns the list of
                 successor candidates (more than one where the contract
                 leaves the order of coincident edges open).
        """
        c = dict(c)
        c["wr_en"] = c["ok"] = c["abort"] = c["judge_unknown"] = 0
        if c["addr_inc"]:                              # C24: addr + 1 the clk after wr_en
            c["addr"] = (c["addr"] + 1) & 0x7F
            c["addr_inc"] = 0
        sck_edge = sck != c["sck_d"]
        rise = sck_edge and sck == 1
        cs_fall = c["cs_n_d"] == 1 and cs_n == 0
        cs_rise = c["cs_n_d"] == 0 and cs_n == 1
        tmo_old = c["tmo"]
        # C38, C39, C41-C44: sck_timeout is set when the
        # counter read at this edge equals N and no SCK edge is detected here
        n = self.n
        c["tmo"] = 1 if (n is not None and c["cnt"] == n and not sck_edge) else 0
        c["cnt"] = 0 if (cs_n == 1 or sck_edge) else c["cnt"] + 1
        c["sck_d"] = sck
        c["cs_n_d"] = cs_n

        if cs_fall:
            outs = []
            a = dict(c)                    # the SCK edge belongs to nothing
            self._cs_fall(a)
            outs.append(a)
            if sck_edge:                   # or it is the new frame's first edge
                b = dict(c)
                self._cs_fall(b)
                self._sck_edge(b, rise, mosi, rdata)
                outs.append(b)
            return outs
        if cs_rise:
            # CS rising detected with sck_timeout high beats the timeout (C49)
            outs = []
            a = dict(c)
            self._cs_rise(a, False)
            outs.append(a)
            if sck_edge:                   # the edge acts first, in the old state
                b = dict(c)
                self._sck_edge(b, rise, mosi, rdata)
                self._cs_rise(b, False)
                outs.append(b)
            return outs
        if sck_edge:                       # C46-C47: decided from the OLD state
            self._sck_edge(c, rise, mosi, rdata)
        if tmo_old and c["state"] != IDLE:              # C39, C40, C45-C47: enter S_DEAD
            c["state"] = DEAD
            c["sdio_oe"] = 0
        return [c]

    # ---------------------------------------------------------------
    def step(self, inputs):

        """Purpose: Advance every candidate one clk and return the outputs all of them agree on."""
        rst = inputs["rst_n"] == 0
        sck, cs_n, mosi, rdata = inputs["sck"], inputs["cs_n"], inputs["sdio_in"], inputs["rdata"]
        if rst:
            self.in_reset = True
            # the delayed copies' values in and after reset are not stated
            self.cands = [self._reset_state(tf, a, b) for tf in (6, 7) for a in (0, 1) for b in (0, 1)]
            return {"sdio_out": None, "sdio_oe": 0, "addr": 0, "wr_en": 0, "wdata": 0,
                    "rd_first": None, "rd_byte_done": None, "integrity_ok": 0, "txn_abort": 0}
        if not self.cands:
            self.cands = [self._reset_state(tf, a, b) for tf in (6, 7) for a in (0, 1) for b in (0, 1)]
        self.in_reset = False
        nxt, seen = [], set()
        for c in self.cands:
            for d in self._advance(c, sck, cs_n, mosi, rdata):
                key = tuple(d[f] for f in FIELDS)
                if key not in seen:
                    seen.add(key)
                    nxt.append(d)
        self.cands = nxt
        out = {}
        for port, field in (("sdio_out", "sdio_out"), ("sdio_oe", "sdio_oe"), ("addr", "addr"),
                            ("wr_en", "wr_en"), ("wdata", "wdata"),
                            ("integrity_ok", "ok"), ("txn_abort", "abort")):
            vals = set()
            for c in nxt:
                v = c[field]
                if field in ("ok", "abort") and c["judge_unknown"]:
                    v = None
                vals.add(v)
            out[port] = vals.pop() if len(vals) == 1 else None
        # C20: rd_first and rd_byte_done are high only in the clk cycle that
        # ends at the detecting edge; just after every edge, where the
        # harness reads them, they are low
        out["rd_first"] = 0
        out["rd_byte_done"] = 0
        return out
