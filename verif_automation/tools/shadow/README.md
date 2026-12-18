# tools/shadow

The differential harness: it runs a **shadow model** - an independent Python
model of one module, written from the module's contract - beside the real
RTL, with seeded constrained-random stimulus, and reports every clock on
which they disagree. No AI is involved here; the AI task that writes the
model is `ai/tasks/shadow_model/` (`make shadow`), and it calls this harness
between the agent's turns.

| File | What it is |
|---|---|
| `API.md` | the model API and the harness's timing - what a model must implement; the agent is given it |
| `shadow_harness.py` | the cocotb test: probes the unit, resets it, drives it, steps the model, compares every output on every clock |
| `stimulus.py` | the clock, the reset and the per-input generators, from the contract's ports and the unit's profile |
| `model_check.py` | the checks a model passes before it is run: plain computation only, and it imports, builds and steps in an isolated interpreter |
| `run_shadow.py` | builds and runs the harness through `sim/scripts/run_cocotb.sh`, and writes the divergences report |
| `Makefile` | the cocotb build: the RTL alone, with the unit as the top level |
| `profiles/<unit>.json` | the designer's stimulus profile for a unit |

## How the stimulus is made

From the contract (`make contract`) the harness takes the unit's ports; the
widths and the parameter values come from the unit as Verilator built it.
The clock is the one input named `clk`, `*_clk` or `clk_*`; the reset is
`rst_n` (active low) or `rst` (active high) - a profile can name others.
Every seed starts with the reset held for a few clocks, may reset again in
mid-run, and drives every other input on the falling edge, so values are
stable across each rising edge. By default an input holds its value and
changes it with probability 0.1 per clock, drawing a corner value (0, 1,
max-1, max) a quarter of the time and a uniform one otherwise.

The default is legal for most inputs but rarely interesting: a qualifying
count of thousands of cycles is never reached, and a PWM toggling at random
is not a PWM. That is what a profile is for. `profiles/pgood_gen.json` is the
example:

```json
{
 "parameters": {"PGOOD_DELAY_CYCLES": 4},
 "seeds": 4,
 "cycles": 2000,
 "reset": {"cycles": [2, 5], "rate": 0.001, "length": [1, 4]},
 "inputs": {
  "pwm_sync": {"kind": "pwm", "period": [6, 20], "high": [0.2, 0.8]},
  "pgood_comp": {"kind": "hold", "change": 0.01},
  "run_active": {"kind": "hold", "change": 0.005}
 }
}
```

- `parameters` - Verilator `-G` overrides; the model is given the values the
  unit was really built with.
- `seeds`, `cycles`, `first_seed` - the run's default size (`SEEDS=` and
  `CYCLES=` override it from `make`).
- `reset` - `port`, `active`, the opening reset's length range `cycles`,
  the chance per clock of a mid-run reset `rate` and its `length`.
- `inputs` - one generator per input: `hold` (`change`, and `range`,
  `values` or `corners` for the new value), `random` (a new value every
  clock), `const` (`value`), or `pwm` (a 1-bit square wave, each period
  drawn from `period` with a high share from `high`).
- `inputs` may also hold an `spi_frames` group: one entry that drives three
  1-bit ports together with whole SPI frames - see below.

### Whole SPI frames: the `spi_frames` kind

The per-input kinds toggle SCK, CS and MOSI independently, so almost no
frame they make has a valid CRC. An `spi_frames` entry drives the three
lines as one group, frame after frame, as the protocol in
`build/contract/spi_slave.md` lays them out: a command byte (bit 7 R/W, bits
6:0 the start address), then for a write the data bytes and a CRC-8 (poly
0x07, init 0, MSB first, no reflection or final XOR) over command and data,
or for a read the turnaround byte and the data bytes clocked out. Every byte
goes MSB first in Mode 0: MOSI changes as SCK falls, SCK rises with it
stable, CS falls and rises with SCK low. The entry sits under one of the
ports it drives (by convention the SCK port); the other two get no entry of
their own. Example, for `spi_slave`:

```json
"inputs": {
 "sck": {"kind": "spi_frames",
         "ports": {"sck": "sck", "cs_n": "cs_n", "mosi": "sdio_in"},
         "read": 0.4, "length": [0, 4], "bad_crc": 0.15,
         "address": [0, 127], "data": [0, 255],
         "half_period": [1, 6], "gap": [2, 40], "lead": [1, 4],
         "errors": {"rate": 0.1, "stall": [21, 40],
                    "weights": {"cs_mid_byte": 1, "stall": 2, "extra_bit": 1, "missing_bit": 1}}},
 "rdata": {"kind": "hold", "change": 0.02}
}
```

| Field | Default | Meaning |
|---|---|---|
| `ports` | required | the port for each role: `sck`, `cs_n`, `mosi`, each a 1-bit input, not the reset |
| `read` | 0.5 | chance a frame is a read |
| `length` | [1, 4] | data bytes per frame: written before the CRC, or clocked after the turnaround; 0 makes a write of command and CRC only, which the length rule refuses |
| `bad_crc` | 0.1 | chance a write's CRC byte is XORed with a random nonzero mask |
| `address` | [0, 127] | start address range |
| `data` | [0, 255] | write data byte range (read-time MOSI is random; the slave ignores it) |
| `half_period` | [2, 6] | SCK low and high time in clocks, drawn once per frame |
| `gap` | [4, 40] | clocks with CS high before each frame (MOSI idles at a random level) |
| `lead` | [1, 4] | clocks with CS low and SCK low before the first bit's own low half period |
| `errors.rate` | 0.05 | chance a frame carries one deliberate protocol error |
| `errors.weights` | 1 each | relative weight of each error: `cs_mid_byte` (CS rises 1 to 7 bits into a byte, the rest of the frame dropped), `stall` (one SCK phase held for `errors.stall` clocks), `extra_bit` (one random bit inserted), `missing_bit` (one bit removed); weight 0 turns one off |
| `errors.stall` | [64, 128] | clocks of a stalled SCK phase |

A field left out takes its default; `errors` is merged field by field. A
range is `[lo, hi]`, both ends included. For the stall to reach the idle
timeout it has to be longer than `SCK_IDLE_TIMEOUT_CLKS + 1` clocks; a
stalled phase of exactly that many clocks is the boundary where the next
edge still arrives in time, so a range straddling it covers both sides.

The group draws from its own random stream, seeded from the seed and the
entry's port name, and takes nothing from the seed's main stream: every
other input, the reset included, gets exactly the values it would get
without the group, and a profile with no `spi_frames` entry gives the same
stimulus as before the kind existed. The group runs through mid-run resets
as a host would, so a reset can cut a frame. `python3 stimulus.py` checks
the CRC and the frame schedule.

The profile is stimulus, not design: the agent is shown it, so its model can
expect the inputs it will get. Keep it legal for the contract - a stimulus
the contract forbids makes divergences that are neither a model error nor a
design bug.

## What a run gives

In the output folder: `interface.json` (the unit as built), and after a
model run `shadow_summary.json` (seeds and clocks run, values compared,
classes), `divergences.json` and `divergences.md` (each class, its clocks,
its episodes and the onset of its first episodes with the clocks before).
The build goes to `<out>/sim`.

```
python3 tools/shadow/run_shadow.py --unit pgood_gen --out build/shadow_try --probe
python3 tools/shadow/run_shadow.py --unit pgood_gen --out build/shadow_try --model my_model.py [--seeds 8 --cycles 5000]
```

A build and a run of `pgood_gen`, 4 seeds x 2000 clocks, takes about 5
seconds.

## What it does not do

It compares the ports only, on clock edges; what happens between edges is
the checkers' job. It drives one clock. It does not decide whether a
divergence is the model's fault or the design's: that is the shadow-model
task's gate, and in the end the designer's.
