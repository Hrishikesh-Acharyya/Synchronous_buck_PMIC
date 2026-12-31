#
# Filename:         pmic_top_model.py
#
# File Description: Shadow model of pmic_top, the top level of the CPLD
#                   supervisor, written from its contract alone (the file
#                   header, the parameter and the port descriptions), the
#                   package constants of pmic_types_pkg and the harness API,
#                   without the RTL, the checkers or the testbenches.
#
#                   The contract gives the behaviour at the pins in
#                   milliseconds and switching cycles but not every clock of
#                   latency between a pin and an output (synchroniser depth,
#                   debounce compare, supervisor and output registers), nor
#                   a few choices it leaves open (where in a cycle CP_trig is
#                   sampled, whether the rolling window restarts on S_RUN
#                   entry, how soft start's first step and its hand-over to
#                   S_RUN fall, whether a hard fault cuts a cool-down short).
#                   So the model runs candidate worlds side by side, an EARLY
#                   one with the shortest latencies and the readings that act
#                   soonest and a LATE one with the longest and the readings
#                   that act last, once with the switching cycle ended by the
#                   Osc_in rise and once by its fall (the contract does not
#                   say where in a cycle CP_trig is sampled), and predicts an
#                   output only where every world, and every candidate
#                   reading of that output, agrees; elsewhere it returns
#                   None. A difference from the RTL where all agree is then a
#                   real disagreement with the contract, not a guess about
#                   latency.
#
#                   Request 2: "three clocks later" and "two clocks after"
#                   count the edge that first samples the pin as the first
#                   clock (the harness changes a pin half a clock before that
#                   edge), so PWM_out follows Osc_in sampled two edges back
#                   and PGOOD falls on the edge after the one that samples
#                   PGOOD_comp low; the late world's pin-to-logic latency is
#                   9 clocks, not 6; the switching-cycle edge is kept open.
#
#                   Fixed by the contract and used in both worlds: outputs 0
#                   while rst_n_pin is low; PWM_out is Osc_in three clocks
#                   later cut to the ceiling plus one clock; PGOOD and
#                   switch_supply fall two clocks after PGOOD_comp (both
#                   counted as in the request-2 note above); MISO is 0
#                   outside read data; the package's timing constants.
#
# Global variables: CLK_PER_MS, SW_PER_MS, DEB_ASSERT, DEB_RELEASE, SW_DEB,
#                   MIN_ON, MAX_ON, CYC_PER_STEP, WIN_RUN, TRIP_RUN, WIN_SS,
#                   TRIP_SS, MAX_STRIKES, HICCUP_BASE, PGOOD_CYC, CLEAN_CYC,
#                   S_OFF, S_SS, S_RUN, S_HIC, S_LATCH, OUTS, EARLY, LATE, WORLDS,
#                   MISO_TAIL, LED_SETTLE - see below

# CLK_PER_MS: ms_to_clks(1) at CLK_HZ = 50 MHz
CLK_PER_MS = 50000
# SW_PER_MS: ms_to_sw_cycles(1) at CONVERTOR_HZ = 450 kHz (PGOOD_DELAY_CYCLES = 450 * 9)
SW_PER_MS = 450
# DEB_ASSERT / DEB_RELEASE: DEBOUNCE_ASSERT_CLKS (1 ms) and DEBOUNCE_RELEASE_CLKS (200 us), for OTP, UVLO, latch_stat
DEB_ASSERT = 1 * CLK_PER_MS
DEB_RELEASE = CLK_PER_MS // 5
# SW_DEB: the enable switch qualifies on and off over 20 ms ("low for 20 ms", "about 20 ms after reset")
SW_DEB = 20 * CLK_PER_MS
# MIN_ON / MAX_ON: the soft-start floor and the S_RUN ceiling, "from 12 to 83 clocks"
MIN_ON = 12
MAX_ON = 83
# CYC_PER_STEP: "one clock every 16 switching cycles"
CYC_PER_STEP = 16
# WIN_RUN / TRIP_RUN / WIN_SS / TRIP_SS: "12 faulted cycles of the last 16 in S_RUN, or 28 of 32 in soft start"
WIN_RUN = 16
TRIP_RUN = 12
WIN_SS = 32
TRIP_SS = 28
# MAX_STRIKES: "The third strike raises latch_out instead"
MAX_STRIKES = 3
# HICCUP_BASE: HICCUP_BASE_DEFAULT_CLKS (5 ms), doubled per strike: 10 ms after the first, 20 ms after the second
HICCUP_BASE = 5 * CLK_PER_MS
# PGOOD_CYC: PGOOD_DELAY_CYCLES, 9 ms in switching cycles
PGOOD_CYC = 9 * SW_PER_MS
# CLEAN_CYC: CLEAN_RUN_CYCLES, one second of fault-free S_RUN in switching cycles
CLEAN_CYC = 1000 * SW_PER_MS
# S_*: the supervisor's states as the model keeps them
S_OFF, S_SS, S_RUN, S_HIC, S_LATCH = 0, 1, 2, 3, 4
# OUTS: every output of the unit
OUTS = ("MISO", "PWM_out", "En", "PGOOD", "latch_out", "switch_supply", "Green_LED", "pgood_LED",
        "Red_LED1", "Red_LED2", "Red_LED3")
# EARLY / LATE: the two candidate worlds. shift: clocks from a pin to the
#   control logic (synchroniser and registers in front of the supervisor);
#   hold: clocks after rst_n_pin rises before the logic leaves reset; extra:
#   added to every debounce and cool-down count; first_step: switching
#   cycles to soft start's first step; run_hold: cycles at the full ceiling
#   before S_RUN; cp_any: a cycle is faulted if CP_trig was high on any clock
#   of it (else only at its end); clear_on_run: the window restarts on S_RUN
#   entry; pg_extra: cycles added to the power-good qualification; abort:
#   a hard fault or the switch ends a cool-down at once (else it runs out);
#   rise: a switching cycle ends on the Osc_in rise (else on its fall), for
#   the CP_trig sample, the soft-start steps and the power-good count
EARLY = {"shift": 2, "hold": 1, "extra": 0, "first_step": CYC_PER_STEP, "run_hold": 0, "cp_any": True,
         "clear_on_run": False, "pg_extra": 0, "abort": True}
LATE = {"shift": 9, "hold": 3, "extra": 1, "first_step": CYC_PER_STEP + 1, "run_hold": CYC_PER_STEP,
        "cp_any": False, "clear_on_run": True, "pg_extra": 1, "abort": False}
# WORLDS: each latency extreme with each end of the switching cycle (C21)
WORLDS = [dict(EARLY, rise=True), dict(LATE, rise=True), dict(EARLY, rise=False), dict(LATE, rise=False)]
# MISO_TAIL: clocks after CS_n rises at the pin during which a read's data may still be on MISO
MISO_TAIL = 40
# LED_SETTLE: clocks after rst_n_pin rises during which the indicator outputs are not predicted
LED_SETTLE = 8


def crc8(data):

    """Purpose: CRC-8, poly 0x07, init 0, MSB first, no reflection or final XOR, over a list of bytes."""
    c = 0
    for b in data:
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c


class Debounce():

    """Purpose: One input_debounce: the output follows the input once it has held the other level long enough."""

    def __init__(self, start, n_assert, n_release):

        """Purpose: The output at its reset level, with its two qualifying counts (clause C5, C14)."""
        self.start = start
        self.n_assert = n_assert
        self.n_release = n_release
        # out: the debounced level; cnt: clocks the input has differed from it
        self.out = start
        self.cnt = 0

    def clear(self):

        """Purpose: Back to the reset level: faults read as faulted, the switch as off (C14)."""
        self.out = self.start
        self.cnt = 0

    def step(self, v):

        """Purpose: One clock: count clocks of the other level, flip after the qualifying count, restart on a match."""
        if v == self.out:
            self.cnt = 0
            return self.out
        self.cnt += 1
        if self.cnt >= (self.n_assert if v else self.n_release):
            self.out = v
            self.cnt = 0
        return self.out


class World():

    """Purpose: One candidate world: the supervisor, soft start, window, cool-down, strikes and power good."""

    def __init__(self, cfg):

        """Purpose: The world's latencies and readings (EARLY or LATE), then its reset state."""
        self.cfg = cfg
        x = cfg["extra"]
        # deb: OTP, UVLO, latch_stat (faulted at reset) and the switch (off at reset) - C5, C14, C19
        self.deb = [Debounce(1, DEB_ASSERT + x, DEB_RELEASE + x) for _ in range(3)]
        self.deb.append(Debounce(0, SW_DEB + x, SW_DEB + x))
        self.clear()

    def clear(self):

        """Purpose: The reset state: everything rst_n_pin clears (C12, C13, C14)."""
        for d in self.deb:
            d.clear()
        # state: the supervisor's state (C15, C19, C22, C23)
        self.state = S_OFF
        # strikes: hiccup strikes outstanding, cleared only by reset or clean S_RUN (C22, C24)
        self.strikes = 0
        # latch: latch_out, raised by the third strike, cleared only by reset (C23)
        self.latch = 0
        # ceil: soft start's on-time ceiling (C15); falls: cycles since the last step; top: cycles at the full ceiling
        self.ceil = MIN_ON
        self.falls = 0
        self.top = 0
        # win: the faulted flag of each switching cycle seen in soft start and S_RUN, newest last (C21, C22)
        self.win = []
        # cyc_fault: CP_trig seen high in the cycle now running (C21)
        self.cyc_fault = 0
        # timer: cool-down clocks left in S_HICCUP (C22)
        self.timer = 0
        # pgq: cycles of good PGOOD_comp in S_RUN, and the qualified flag (C25)
        self.pgq = 0
        self.pgood = 0
        # clean: fault-free S_RUN cycles toward clearing the strikes (C24)
        self.clean = 0
        # prev_osc: the control logic's last Osc_in sample, for the cycle boundary (falls)
        self.prev_osc = 0
        # prev_state / prev_pgood: the state and the qualified flag on the clock before, for PGOOD read one clock late
        self.prev_state = S_OFF
        self.prev_pgood = 0
        # age: clocks since rst_n_pin rose
        self.age = 0

    def start_ss(self):

        """Purpose: Enter soft start: ceiling at the floor, step count and window restarted (C15, C20, C22)."""
        self.state = S_SS
        self.ceil = MIN_ON
        self.falls = 0
        self.top = 0
        self.win = []
        self.cyc_fault = 0

    def strike(self):

        """Purpose: A window trip: one more strike, then a cool-down, or on the third the latch (C22, C23)."""
        self.strikes += 1
        self.pgq = 0
        self.pgood = 0
        if self.strikes >= MAX_STRIKES:
            self.state = S_LATCH
            self.latch = 1
        else:
            self.state = S_HIC
            self.timer = (HICCUP_BASE << self.strikes) + self.cfg["extra"]

    def step(self, h):

        """
        Purpose: One clock of the control logic on the pins as they were
                 cfg["shift"] clocks ago (h: the model's pin history, newest
                 last). Leaves the world's state for this clock.
        """
        self.prev_state = self.state
        self.prev_pgood = self.pgood
        self.age += 1
        if self.age <= self.cfg["hold"] or len(h) <= self.cfg["shift"]:
            return
        p = h[-1 - self.cfg["shift"]]
        osc, cp, otp, uvlo, lat, pg, sw = p
        f_otp = self.deb[0].step(otp)
        f_uvlo = self.deb[1].step(uvlo)
        f_lat = self.deb[2].step(lat)
        f_sw = self.deb[3].step(sw)
        # ok: the switch on, the host enable set (the package default: the host never writes), no hard fault (C15)
        ok = f_sw and not (f_otp or f_uvlo or f_lat)
        # fall: the end of a switching cycle - the Osc_in rise or fall, as the world reads C21
        fall = (self.prev_osc == 0 and osc == 1) if self.cfg["rise"] else (self.prev_osc == 1 and osc == 0)
        self.prev_osc = osc
        st = self.state
        if st == S_LATCH:
            return
        if st == S_OFF:
            if ok:
                self.start_ss()
            return
        if st == S_HIC:
            if not ok and self.cfg["abort"]:
                self.state = S_OFF
                return
            self.timer -= 1
            if self.timer <= 0:
                if ok:
                    self.start_ss()
                else:
                    self.state = S_OFF
            return
        # soft start or S_RUN
        if not ok:
            self.state = S_OFF
            self.pgq = 0
            self.pgood = 0
            return
        if cp:
            self.cyc_fault = 1
        if fall:
            faulted = self.cyc_fault if self.cfg["cp_any"] else cp
            self.cyc_fault = 0
            self.win.append(faulted)
            if len(self.win) > WIN_SS:
                del self.win[0]
            if st == S_RUN:
                if sum(self.win[-WIN_RUN:]) >= TRIP_RUN:
                    self.strike()
                    return
                self.clean = 0 if faulted else self.clean + 1
                if self.clean >= CLEAN_CYC:
                    self.strikes = 0
                    self.clean = 0
            else:
                if sum(self.win) >= TRIP_SS:
                    self.strike()
                    return
        if st == S_SS:
            if fall:
                if self.ceil < MAX_ON:
                    self.falls += 1
                    need = self.cfg["first_step"] if self.ceil == MIN_ON else CYC_PER_STEP
                    if self.falls >= need:
                        self.ceil += 1
                        self.falls = 0
                else:
                    self.top += 1
            if self.ceil >= MAX_ON and self.top >= self.cfg["run_hold"]:
                self.state = S_RUN
                self.pgq = 0
                self.clean = 0
                if self.cfg["clear_on_run"]:
                    self.win = []
                    self.cyc_fault = 0
            return
        # S_RUN: power good qualifies on cycles of good PGOOD_comp (C25)
        if not pg:
            self.pgq = 0
            self.pgood = 0
        elif fall:
            self.pgq += 1
            if self.pgq >= PGOOD_CYC + self.cfg["pg_extra"]:
                self.pgood = 1

    def ceiling(self):

        """Purpose: The on-time ceiling this clock as (lo, hi): exact in soft start and S_RUN, open otherwise (C16, C18)."""
        if self.state == S_SS:
            return self.ceil, self.ceil
        if self.state == S_RUN:
            return MAX_ON, MAX_ON
        return MIN_ON, MAX_ON


class ShadowModel():

    """
    Purpose: pmic_top at its pins: two candidate worlds of the control path,
             the PWM mask on Osc_in three clocks late, MISO from the SPI
             frames seen at the pins; an output is predicted where every
             candidate agrees, else None.
    """

    def __init__(self, params):

        """Purpose: Keep TELEMETRY_EN (C8, C9); the state is made by reset()."""
        t = params.get("TELEMETRY_EN")
        # telemetry: the host blocks are built (MISO driven by the SPI slave), C8
        self.telemetry = 1 if t is None else int(t)
        self.worlds = [World(c) for c in WORLDS]
        self.reset()

    def reset(self):

        """Purpose: Power-up: no pin history, worlds in reset, PWM and SPI tracking unknown until seen."""
        # hist: the control pins of every clock, newest last (Osc_in, CP_trig, OTP, UVLO, latch_stat, PGOOD_comp, switch)
        self.hist = []
        # osc_d: Osc_in on the last two clocks, for "three clocks later" counted from the sampling edge (C16)
        self.osc_d = [0, 0]
        # pos: clocks the delayed Osc_in has been high (the pulse position), and the pulse's ceiling range per world
        self.pos = 0
        self.plo = [MIN_ON] * len(WORLDS)
        self.phi = [MAX_ON] * len(WORLDS)
        # pwm_ok: the mask is known to be on a pulse that began after reset (C12, C16)
        self.pwm_ok = False
        # pg_d: PGOOD_comp one clock back, for "fall two clocks after PGOOD_comp does" counted from the sampling edge (C26)
        self.pg_d = 1
        # since: clocks since rst_n_pin rose (0 while it is low)
        self.since = 0
        # SPI at the pins: MISO's read window (C8, port MISO) and a valid write (C19)
        self.prev_cs = 1
        self.prev_sck = 0
        self.bits = 0
        self.nbits = 0
        self.bytes = []
        self.read = False
        self.miso_free_at = 0
        self.cut = True
        # host: a valid write frame was seen, so the control values may have moved (C11, C19)
        self.host = False
        self.clock = 0
        for w in self.worlds:
            w.clear()

    def spi(self, cs, sck, mosi):

        """Purpose: Follow the frames at the pins: the R/W bit, the bytes, and a valid write at CS_n rising (C19)."""
        if cs == 0 and self.prev_cs == 1:
            self.bits = self.nbits = 0
            self.bytes = []
            self.read = False
        if cs == 0 and sck == 1 and self.prev_sck == 0 and not self.cut:
            self.bits = ((self.bits << 1) | mosi) & 0xFF
            self.nbits += 1
            if self.nbits == 1:
                self.read = mosi == 1
            if self.nbits % 8 == 0:
                self.bytes.append(self.bits)
        if cs == 1 and self.prev_cs == 0:
            if self.read or self.cut:
                self.miso_free_at = self.clock + MISO_TAIL
            elif self.nbits % 8 == 0 and len(self.bytes) >= 3 and crc8(self.bytes[:-1]) == self.bytes[-1]:
                self.host = True
            self.cut = False
            self.read = False
        if cs == 1 and self.prev_cs == 1:
            self.cut = False
        self.prev_cs, self.prev_sck = cs, sck

    def miso(self, cs):

        """Purpose: MISO: 0 outside read data; None in a read frame, a frame cut by reset, and the clocks after one."""
        if not self.telemetry:
            return 0
        if self.clock < self.miso_free_at:
            return None
        if cs == 0 and (self.read or self.cut):
            return None
        return 0

    def step(self, inputs):

        """Purpose: One rising edge: every output as the unit shows it just after the edge (API.md, Timing)."""
        self.clock += 1
        rst = inputs["rst_n_pin"]
        osc = inputs["Osc_in"]
        pg = inputs["PGOOD_comp"]
        cs, sck, mosi = inputs["CS_n"], inputs["SCK"], inputs["MOSI"]
        pin = (osc, inputs["CP_trig"], inputs["OTP_trig"], inputs["UVLO_trig"], inputs["latch_stat"], pg,
               inputs["en_from_switch"])
        self.hist.append(pin)
        if len(self.hist) > 12:
            del self.hist[0]
        d3 = self.osc_d[0]
        self.osc_d = [self.osc_d[1], osc]
        pg2 = self.pg_d
        self.pg_d = pg
        if rst == 0:
            # C12: rst_n_pin low clears every output at once; C13: the latch with it
            for w in self.worlds:
                w.clear()
            self.since = 0
            self.pwm_ok = False
            self.host = False
            if self.prev_cs == 0 or cs == 0:
                self.cut = True
            self.prev_cs, self.prev_sck = cs, sck
            self.pos = 0
            return {o: 0 for o in OUTS}
        self.since += 1
        self.spi(cs, sck, mosi)
        for w in self.worlds:
            w.step(self.hist)
        out = {"MISO": self.miso(cs)}
        # PWM_out (C16, C17, C18): Osc_in three clocks later (two edges after the one that samples it), cut to the ceiling plus one clock
        self.pos = self.pos + 1 if d3 else 0
        if d3 == 0 and self.since > 6:
            self.pwm_ok = True
        pwm = []
        for i, w in enumerate(self.worlds):
            lo, hi = w.ceiling()
            if self.pos == 1:
                self.plo[i], self.phi[i] = lo, hi
            else:
                self.plo[i], self.phi[i] = min(self.plo[i], lo), max(self.phi[i], hi)
            if d3 == 0:
                pwm.append(0)
            elif self.pos <= self.plo[i] + 1:
                pwm.append(1)
            elif self.pos > self.phi[i] + 1:
                pwm.append(0)
            else:
                pwm.append(None)
        out["PWM_out"] = agree(pwm) if self.pwm_ok else None
        cand = {o: [] for o in OUTS if o not in ("MISO", "PWM_out")}
        for w in self.worlds:
            latched = w.state == S_LATCH
            run_now = w.state == S_RUN
            run_prev = w.prev_state == S_RUN
            on = w.state in (S_SS, S_RUN)
            p = self.hist[-1 - w.cfg["shift"]] if len(self.hist) > w.cfg["shift"] else (0,) * 7
            # C15, C19, C22: En high in soft start and S_RUN; open after the latch (C23 leaves the supervisor's state there open)
            cand["En"].append(None if latched else int(on))
            cand["latch_out"].append(w.latch)
            # C25, C26: PGOOD and switch_supply, qualified in S_RUN, low two clocks after PGOOD_comp (pg2: one edge back), low once S_RUN is left
            if latched:
                pgv = [None]
            elif pg2 == 0:
                pgv = [0]
            else:
                pgv = [int(w.pgood and run_now), int(w.prev_pgood and run_prev)]
            cand["PGOOD"] += pgv
            cand["switch_supply"] += pgv
            # C27: Green_LED in soft start and S_RUN with no fault live - live read as nothing, or as a raw fault input high
            if latched:
                cand["Green_LED"].append(None)
            else:
                live = p[1] or p[2] or p[3] or p[4]
                cand["Green_LED"] += [int(on), int(on and not live)]
            # port pgood_LED: the rail in regulation - read as PGOOD, or as PGOOD_comp itself
            cand["pgood_LED"] += pgv + [p[5]]
            # C28: Red_LED1 solid on the latch; its blink phase while strikes are outstanding is not stated
            if w.latch:
                cand["Red_LED1"].append(1)
            elif w.strikes:
                cand["Red_LED1"].append(None)
            else:
                cand["Red_LED1"] += [0, w.deb[2].out]
            # ports Red_LED2 / Red_LED3: over-temperature and undervoltage - the debounced flag or the input itself
            cand["Red_LED2"] += [w.deb[0].out, p[2]]
            cand["Red_LED3"] += [w.deb[1].out, p[3]]
        for o, c in cand.items():
            out[o] = agree(c)
        if self.since <= LED_SETTLE:
            for o in ("Red_LED1", "Red_LED2", "Red_LED3", "pgood_LED", "Green_LED"):
                out[o] = None
        if self.host:
            for o in OUTS:
                if o != "MISO":
                    out[o] = None
        return out


def agree(vals):

    """Purpose: The one value every candidate gives, or None where any is open or two differ."""
    v = vals[0]
    for x in vals:
        if x is None or x != v:
            return None
    return v
