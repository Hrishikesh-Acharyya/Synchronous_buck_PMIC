#
# Filename:         spi_slave_model.py
#
# File Description: Shadow model of spi_slave, written from the module's
#                   extracted contract alone (its description, parameters,
#                   the package's constants and its ports), without the RTL,
#                   its checker or its testbench.
#
#                   The contract gives the frame layout (write: [cmd]
#                   [data ...] [CRC]; read: [cmd] [turnaround] [data ...]),
#                   Mode 0 with MSB first, and the meaning of each output,
#                   but not the command byte's layout (which bit says read
#                   or write, which bits are the address), the CRC, or the
#                   clocks between an SCK or CS edge and the outputs it
#                   moves. So the model predicts only what holds for every
#                   frame whatever its command, and returns None elsewhere:
#                   - sdio_oe, wr_en and rd_byte_done are 0 once CS has been
#                     high for IDLE_MARGIN clocks (no frame, so no S_READ,
#                     no data byte, no read byte);
#                   - in a frame begun from idle, sdio_oe is 0 before the
#                     16th rising SCK edge (the slave never sends during the
#                     command or the turnaround byte) and wr_en is 0 before
#                     the 16th (no pulse for the command byte, and no data
#                     byte is complete before it);
#                   - rd_byte_done is 0 except within LATENCY clocks after
#                     the 24th, 32nd, ... rising SCK edge (the eighth edge of
#                     a read data byte);
#                   - with CS low and SCK silent for the idle timeout plus
#                     LATENCY clocks, sdio_oe is 0 (the timeout ends a read);
#                     after the next SCK edge the frame is unknown.
#                   sdio_out, addr, wdata, rd_first, integrity_ok and
#                   txn_abort are always None, and every output is None in
#                   reset and until CS is seen idle.
#
# Global variables: IDLE_MARGIN, LATENCY - see below

# IDLE_MARGIN: clocks CS must have been high before the slave is taken to be
#              idle (covers the unstated latency of the CS edge)
IDLE_MARGIN = 8
# LATENCY: clocks allowed between an SCK edge, or the timeout, and the
#          output it moves (never stated)
LATENCY = 3


class ShadowModel():

    """Purpose: Clock-by-clock prediction of spi_slave's outputs from its contract."""

    def __init__(self, params):

        """Purpose: Keep the idle timeout parameter and clear the state."""
        # SCK_IDLE_TIMEOUT_CLKS clause: silence that ends a transaction
        self.timeout = params.get("SCK_IDLE_TIMEOUT_CLKS")
        self.reset()

    def reset(self):

        """Purpose: The state at power-up: nothing known about the bus."""
        self.prev_sck = None      # sck at the previous edge, for rise detection
        self.cs_high = 0          # clocks CS has been high (idle clause)
        self.in_frame = False     # a frame begun from idle is being tracked
        self.known = False        # frame state known (begun from idle, no timeout restart)
        self.rises = 0            # rising SCK edges in this frame (frame layout clause)
        self.since_byte = None    # clocks since a rise ending a read data byte
        self.silent = 0           # clocks since the last SCK edge with CS low (timeout clause)
        self.timed_out = False    # the idle timeout has passed in this frame

    def step(self, inputs):

        """Purpose: Advance one clock with the sampled inputs and return every output."""
        out = {k: None for k in ("sdio_out", "sdio_oe", "addr", "wr_en", "wdata",
                                 "rd_first", "rd_byte_done", "integrity_ok", "txn_abort")}
        sck, cs_n = inputs["sck"], inputs["cs_n"]
        if inputs["rst_n"] == 0:
            self.reset()
            return out
        edge = self.prev_sck is not None and sck != self.prev_sck
        rise = edge and sck == 1
        self.prev_sck = sck
        if cs_n == 1:
            self.cs_high += 1
            self.in_frame = False
            if self.cs_high > IDLE_MARGIN:
                out["sdio_oe"] = 0
                out["wr_en"] = 0
                out["rd_byte_done"] = 0
            return out
        # CS low
        if not self.in_frame:
            self.in_frame = True
            self.known = self.cs_high > IDLE_MARGIN
            self.rises = 0
            self.since_byte = None
            self.silent = 0
            self.timed_out = False
        self.cs_high = 0
        if edge:
            if self.timed_out or (self.timeout is not None and self.silent >= self.timeout - 1):
                # an edge after (or at) the timeout: what the slave does next is never stated
                self.known = False
            self.silent = 0
        else:
            self.silent += 1
        if self.timeout is not None and self.silent >= self.timeout + LATENCY:
            self.timed_out = True
            out["sdio_oe"] = 0
        if rise:
            self.rises += 1
            if self.rises >= 24 and self.rises % 8 == 0:
                self.since_byte = 0
        elif self.since_byte is not None:
            self.since_byte += 1
        if not self.known:
            return out
        if self.rises < 16:
            out["sdio_oe"] = 0
            out["wr_en"] = 0
        if self.since_byte is None or self.since_byte > LATENCY:
            out["rd_byte_done"] = 0
        return out
