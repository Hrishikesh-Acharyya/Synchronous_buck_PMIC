#
# Filename:         reg_file_model.py
#
# File Description: Shadow model of reg_file, written from the module's
#                   extracted contract alone (its description with the
#                   register map and the access timing, its parameters, its
#                   ports and the package's constants), without the RTL, its
#                   checker or its testbench.
#
#                   The model holds the contract's registers: SCRATCH and its
#                   staged copy, the staged threshold bytes and their dirty
#                   bits, the pending CONTROL value, the two keys and their
#                   arm timer, spi_enable, wd_restored, wd_mark,
#                   write_rejected, bus_err_count, timestamp_snap and the
#                   eight threshold registers. rdata is computed from addr
#                   and the registers as they stand after each edge.
#
#                   Where the contract leaves a choice open, the model keeps
#                   every reading at once as a set of candidate states, and
#                   returns an output only where all candidates agree. The
#                   open choices are:
#                   - a write (wr_en) at the same clk edge as integrity_OK or
#                     txn_abort: staged and then committed or cleared, lost,
#                     or staged after the clear for the next frame;
#                   - the arm timer's last clock ("2^ARM_TIMEOUT_W clks after
#                     it started": one clock either side is kept), and its
#                     order against a key write or a commit at that edge;
#                   - integrity_OK and txn_abort at the same edge (commit or
#                     not);
#                   - CONTROL bit 2 (en_pending) while a disable is pending:
#                     the contract calls en_pending both the pending flag and
#                     the pending value, so that bit, and the byte, is None
#                     then;
#                   - timestamp_snap until the first rd_first after a reset.
#
# Global variables: OUTPUTS, CAP, THR, FIELDS, S_OFF - see below

# OUTPUTS: every output port of the unit
OUTPUTS = ("rdata", "spi_enable", "trip_run", "trip_ss", "max_strikes", "max_on_limit",
           "hiccup_base", "cycles_per_step", "clean_run_target", "fault_reg_read_done")
# CAP: most candidate states kept; past it every output is None until the
#      next reset
CAP = 512
# THR: the threshold addresses 0x50-0x5A, staged with a dirty bit each
THR = tuple(range(0x50, 0x5B))
# S_OFF: pmic_types_pkg::state_t encoding of S_OFF
S_OFF = 0
# FIELDS: the fields of one candidate state
#   scratch, s_tmp, s_pend       SCRATCH, its staged byte and scratch_pending
#   tmp, dirty                   staged threshold bytes and dirty bits (tuples
#                                over THR)
#   pend                         pending CONTROL write: 0 none, 1 enable, 2 disable
#   dis, unl, arm_c, arm_d       disable_armed, unlock_armed, arm timer clocks
#                                counted and its last-clock offset
#   spi, wdr, mark, rej, berr    spi_enable, wd_restored, wd_mark,
#                                write_rejected, bus_err_count
#   snap                         timestamp_snap (None until loaded)
#   trip_run ... clean           the threshold registers
FIELDS = ("scratch", "s_tmp", "s_pend", "tmp", "dirty", "pend", "dis", "unl", "arm_c", "arm_d",
          "spi", "wdr", "mark", "rej", "berr", "snap",
          "trip_run", "trip_ss", "max_strikes", "max_on", "hiccup", "cyc", "clean")


def clamp(v, lo, hi):

    """Purpose: Saturate v into lo..hi (clamps saturate, never reject)."""
    return lo if v < lo else hi if v > hi else v


class ShadowModel():

    """Purpose: Clock-by-clock prediction of reg_file's outputs from its contract, as a set of candidate states."""

    def __init__(self, params):

        """Purpose: Keep the parameters (identifier bytes, key bytes, arm timer width) and clear the state."""
        # PMIC_ID / VERSION_ID: read at 0x00 / 0x01
        self.pmic_id = params.get("PMIC_ID")
        self.version = params.get("VERSION_ID")
        # DISABLE_KEY_ID / WRITE_ACCESS_KEY_ID: the key bytes
        self.dkey = params.get("DISABLE_KEY_ID")
        self.wkey = params.get("WRITE_ACCESS_KEY_ID")
        # ARM_TIMEOUT_W: keys disarm 2^ARM_TIMEOUT_W clks after the timer started
        w = params.get("ARM_TIMEOUT_W")
        self.arm_len = None if w is None else 1 << w
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: unknown until the reset is seen."""
        self.cands = None

    def reset_state(self):

        """Purpose: The register values a reset leaves (register map Reset column)."""
        return {"scratch": 0, "s_tmp": 0, "s_pend": 0, "tmp": (0,) * len(THR), "dirty": (0,) * len(THR),
                "pend": 0, "dis": 0, "unl": 0, "arm_c": None, "arm_d": 0,
                "spi": 1, "wdr": 0, "mark": None, "rej": 0, "berr": 0, "snap": None,
                "trip_run": 12, "trip_ss": 28, "max_strikes": 3, "max_on": 83,
                "hiccup": 250000, "cyc": 16, "clean": 450000}

    def write(self, n, addr, wdata):

        """Purpose: Write step 1 at a clk edge with wr_en = 1: stage or act by address."""
        if addr == 0x03:
            n["s_tmp"] = wdata
            n["s_pend"] = 1
        elif addr in THR:
            i = addr - 0x50
            t = list(n["tmp"])
            d = list(n["dirty"])
            t[i] = wdata
            d[i] = 1
            n["tmp"] = tuple(t)
            n["dirty"] = tuple(d)
        elif addr == 0x40:
            n["dis"] = 1 if wdata == self.dkey else 0
        elif addr == 0x4F:
            n["unl"] = 1 if wdata == self.wkey else 0
        elif addr == 0x41:
            if wdata & 1:
                n["pend"] = 1
                n["dis"] = 0
            elif n["dis"]:
                n["pend"] = 2
                n["dis"] = 0

    def clear(self, n):

        """Purpose: At integrity_OK or txn_abort: dirty bits, scratch_pending, en_pending and both keys cleared."""
        n["dirty"] = (0,) * len(THR)
        n["tmp"] = (0,) * len(THR)
        n["s_pend"] = 0
        n["s_tmp"] = 0
        n["pend"] = 0
        n["dis"] = 0
        n["unl"] = 0

    def commit(self, n, sup, res):

        """
        Purpose: Write step 2 at integrity_OK: SCRATCH, the pending CONTROL
                 value (into res) and the threshold set, which is rejected
                 whole without the write key, with a group written partly,
                 or with an S_OFF-only value changed outside S_OFF.
        """
        if n["s_pend"]:
            n["scratch"] = n["s_tmp"]
        if n["pend"]:
            res["pend"] = n["pend"]
        d, t = n["dirty"], n["tmp"]
        if any(d):
            def raw(a):
                return t[a - 0x50]

            def dirty(a):
                return d[a - 0x50]
            hic = [dirty(a) for a in (0x54, 0x55, 0x56)]
            cln = [dirty(a) for a in (0x58, 0x59, 0x5A)]
            hic_raw = raw(0x54) | (raw(0x55) << 8) | (raw(0x56) << 16)
            cln_raw = raw(0x58) | (raw(0x59) << 8) | (raw(0x5A) << 16)
            reject = not n["unl"]
            reject = reject or (any(hic) and not all(hic)) or (any(cln) and not all(cln))
            if sup != S_OFF:
                reject = reject or (dirty(0x57) and raw(0x57) != n["cyc"])
                reject = reject or (all(hic) and hic_raw != n["hiccup"])
                reject = reject or (all(cln) and cln_raw != n["clean"])
            if reject:
                n["rej"] = 1
            else:
                n["rej"] = 0
                if dirty(0x50):
                    n["trip_run"] = clamp(raw(0x50), 1, 16)
                if dirty(0x51):
                    n["trip_ss"] = clamp(raw(0x51), 1, 32)
                if dirty(0x52):
                    n["max_strikes"] = clamp(raw(0x52), 1, 3)
                if dirty(0x53):
                    n["max_on"] = clamp(raw(0x53), 12, 83)
                if all(hic):
                    n["hiccup"] = clamp(hic_raw, 50000, 1000000)
                if dirty(0x57):
                    n["cyc"] = clamp(raw(0x57), 1, 64)
                if all(cln):
                    n["clean"] = clamp(cln_raw, 45000, 524287)

    def edge(self, s, inp, order, do_commit, lost):

        """
        Purpose: One candidate through one clk edge under one reading: order
                 is the order of the write ('W'), the arm timer's expiry ('X')
                 and the commit / clear ('C') when they meet at this edge;
                 do_commit says whether integrity_OK commits when txn_abort
                 is also high; lost drops a write that meets a commit or
                 clear. Returns the list of states it can reach.
        """
        n = dict(s)
        res = {"pend": 0}
        pre_spi = s["spi"]
        armed_pre = s["dis"] or s["unl"]
        for ev in order:
            if ev == "W" and not lost:
                self.write(n, inp["addr"], inp["wdata"])
            elif ev == "X":
                n["dis"] = 0
                n["unl"] = 0
            elif ev == "C":
                if inp["integrity_OK"] and do_commit:
                    self.commit(n, inp["sup_state"], res)
                self.clear(n)
        if inp["txn_abort"]:
            n["berr"] = min(n["berr"] + 1, 0xFFFF)
        # spi_enable: the pending value at integrity_OK, then the watchdog,
        # then en_switch_rise
        if res["pend"] == 1:
            n["spi"] = 1
        elif res["pend"] == 2:
            n["spi"] = 0
            n["wdr"] = 0
        if pre_spi == 0 and s["mark"] is not None and ((inp["timestamp_ms"] - s["mark"]) & 0xFFFFFF) >= 5000:
            n["spi"] = 1
            n["wdr"] = 1
        if inp["en_switch_rise"]:
            n["spi"] = 1
        # wd_mark follows timestamp_ms while spi_enable = 1 and at each integrity_OK
        if pre_spi == 1 or inp["integrity_OK"]:
            n["mark"] = inp["timestamp_ms"]
        # timestamp_snap at a clk edge with rd_first = 1
        if inp["rd_first"]:
            n["snap"] = inp["timestamp_ms"]
        # arm timer: counts while either key is armed, restarts from none armed
        out = []
        if not (n["dis"] or n["unl"]):
            n["arm_c"] = None
            n["arm_d"] = 0
            out.append(n)
        elif n["arm_c"] is None or not armed_pre or "Xr" in order:
            for d in (-1, 0, 1):
                out.append(dict(n, arm_c=0, arm_d=d))
        else:
            out.append(n)
        return out

    def successors(self, s, inp):

        """Purpose: Every state a candidate can reach at this edge, one per reading the contract allows."""
        w = bool(inp["wr_en"])
        c = bool(inp["integrity_OK"] or inp["txn_abort"])
        x = False
        s2 = dict(s)
        if s["arm_c"] is not None and self.arm_len is not None and (s["dis"] or s["unl"]):
            s2["arm_c"] = s["arm_c"] + 1
            x = s2["arm_c"] >= self.arm_len + s["arm_d"]
        evs = [e for e, on in (("W", w), ("X", x), ("C", c)) if on]
        orders = {(e,) for e in evs} if len(evs) <= 1 else set()
        if len(evs) == 2:
            orders = {tuple(evs), tuple(reversed(evs))}
        elif len(evs) == 3:
            orders = {(a, b, cc) for a in evs for b in evs for cc in evs if len({a, b, cc}) == 3}
        if not orders:
            orders = {()}
        commits = (True, False) if (inp["integrity_OK"] and inp["txn_abort"]) else (True,)
        losts = (False, True) if (w and c) else (False,)
        res = []
        for o in orders:
            # a key write after the expiry restarts the timer
            oo = o + ("Xr",) if ("X" in o and "W" in o and o.index("W") > o.index("X")) else o
            for cm in commits:
                for lo in losts:
                    res.extend(self.edge(s2, inp, oo, cm, lo))
        return res

    def read(self, s, inp):

        """Purpose: rdata: the byte at addr, combinational, from the registers after this edge (register map)."""
        a = inp["addr"]
        ts = inp["timestamp_ms"]
        if a == 0x00:
            return self.pmic_id
        if a == 0x01:
            return self.version
        if a == 0x02:
            return 0x3D
        if a == 0x03:
            return s["scratch"]
        if a == 0x10:
            return ((s["rej"] << 7) | (s["dis"] << 6) | (s["spi"] << 5) | (inp["en_switch"] << 4)
                    | (inp["latch_state"] << 3) | (inp["pgood"] << 2) | (inp["sup_state"] & 3))
        if a == 0x11:
            return (inp["cp_state"] << 2) | (inp["otp_state"] << 1) | inp["uvlo_state"]
        if a == 0x12:
            return inp["strike_level"]
        if a == 0x13:
            return inp["duty_count"]
        if a == 0x14:
            return inp["prev_period"]
        if a == 0x15:
            return inp["fault_count_run"]
        if a == 0x16:
            return inp["fault_count_ss"]
        if 0x18 <= a <= 0x1A:
            v = ts if inp["rd_first"] else s["snap"]
            return None if v is None else (v >> (8 * (a - 0x18))) & 0xFF
        if a == 0x1B:
            return s["berr"] & 0xFF
        if a == 0x1C:
            return (s["berr"] >> 8) & 0xFF
        if a == 0x1D:
            return inp["fault_reg"]
        if 0x1E <= a <= 0x20:
            return (inp["fault_time"] >> (8 * (a - 0x1E))) & 0xFF
        if a == 0x40:
            return s["dis"]
        if a == 0x41:
            if s["pend"] == 2:
                return None
            return (s["wdr"] << 3) | ((1 if s["pend"] == 1 else 0) << 2) | (s["dis"] << 1) | s["spi"]
        if a == 0x4F:
            return s["unl"]
        regs = {0x50: s["trip_run"], 0x51: s["trip_ss"], 0x52: s["max_strikes"], 0x53: s["max_on"],
                0x57: s["cyc"]}
        if a in regs:
            return regs[a]
        if 0x54 <= a <= 0x56:
            return (s["hiccup"] >> (8 * (a - 0x54))) & 0xFF
        if 0x58 <= a <= 0x5A:
            return (s["clean"] >> (8 * (a - 0x58))) & 0xFF
        return 0

    def outputs(self, s, inp):

        """Purpose: Every output of one candidate after this edge."""
        return {"rdata": self.read(s, inp), "spi_enable": s["spi"], "trip_run": s["trip_run"],
                "trip_ss": s["trip_ss"], "max_strikes": s["max_strikes"], "max_on_limit": s["max_on"],
                "hiccup_base": s["hiccup"], "cycles_per_step": s["cyc"], "clean_run_target": s["clean"],
                "fault_reg_read_done": 1 if (inp["rd_byte_done"] and inp["addr"] == 0x20) else 0}

    def step(self, inputs):

        """Purpose: Advance one clock with the sampled inputs and return every output, None where the readings differ."""
        out = {k: None for k in OUTPUTS}
        if inputs["rst_n"] == 0:
            self.cands = [self.reset_state()]
        elif self.cands is not None:
            nxt = {}
            for s in self.cands:
                for n in self.successors(s, inputs):
                    nxt[tuple(n[f] for f in FIELDS)] = n
            self.cands = list(nxt.values())
            if len(self.cands) > CAP:
                self.cands = None
        if self.cands is None:
            return out
        outs = [self.outputs(s, inputs) for s in self.cands]
        for k in OUTPUTS:
            vals = {o[k] for o in outs}
            if len(vals) == 1:
                out[k] = vals.pop()
        return out
