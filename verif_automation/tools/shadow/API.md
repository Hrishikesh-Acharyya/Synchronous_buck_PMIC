# The shadow-model API

A shadow model is one Python file holding one class, `ShadowModel`. The
differential harness (`shadow_harness.py`) imports it, builds one instance
per seed, and steps it once per clock beside the real module.

```python
class ShadowModel():

    def __init__(self, params):
        # params: {parameter name: int} - every parameter of the contract,
        # with the value the module was built with (see interface.json);
        # None for one the harness could not read

    def reset(self):
        # called once, before the first step of every seed: the state at
        # power-up, before any clock

    def step(self, inputs):
        # inputs: {input port name: int} - every input but the clock, the
        #         reset included, as the module sampled them at this rising
        #         edge
        # returns {output port name: int or None} - every output, exactly
        #         the module's outputs, each as the module shows it just
        #         after this edge; None where the contract leaves it undefined
```

## Timing

The harness drives every input on the falling edge of the clock, so each
value is stable across the following rising edge. On each rising edge `k`:

1. the module samples the inputs `I_k` and updates its registers;
2. the harness reads every output just after the edge, while `I_k` is still
   applied, giving `O_k`;
3. the harness calls `step(I_k)` and compares its answer with `O_k`.

So a registered output that changes at edge `k` is returned by step `k`, and
an output that follows an input combinationally is computed from `I_k`. The
model is never told the time; it counts clocks itself, one per `step()`.

## Reset

The reset is an ordinary input in `inputs` (`interface.json` names it and
whether it is active low or high). The harness holds it asserted for a few
clocks at the start of every seed, and may assert it again for a few clocks
in mid-run (the profile's `rate`). The model sees it on every step and must
handle it as the contract says. An output whose value in reset the contract
never states is returned as `None` during reset.

## Inputs driven as SPI frames

A profile may drive three 1-bit inputs together with the `spi_frames` kind
(see `README.md`): CS, SCK and MOSI then carry whole Mode 0 frames - a
command byte, then data and a CRC-8 that is right unless the profile
corrupts it, or a turnaround and read data - separated by gaps with CS high,
with a small, profile-set share of frames carrying a deliberate protocol
error (CS rising mid-byte, a stalled SCK phase, an extra or a missing bit).
The model still gets them one clock at a time in `inputs`, exactly as the
module samples them; it is told nothing about frames and must find them
itself, as the module does.

## Inputs driven by a state machine

A profile may drive a module's supervisor-state lines with the `states`
kind (see `README.md`): the lines then follow one state machine with the
supervisor's legal moves, never two high together, and some moves wait for
an input or an output of the module, as the supervisor would. Other inputs
may change only in some states, or be held low outside them. As with SPI
frames, the model is told nothing of this machine; it gets the inputs one
clock at a time and must take them as the contract describes them.

## Values

Every value is an unsigned integer: a 1-bit port is 0 or 1, a vector its
bits as an unsigned number. An output the module drives as unknown (`x`)
never equals a number, so it diverges unless the model returns `None`.

## What the model may use

Plain computation only: the imports `math`, `itertools`, `collections`,
`dataclasses`, `enum`, `typing`, `functools`, `operator`; no file or network
I/O, no process, no `eval`/`exec`, no dunder names or attributes but
`__init__`, no path into the repository (`model_check.py` lists every rule).
The model may keep any state it likes in its instance.

## What a divergence is

On every clock, every output the model does not return as `None` is
compared. A difference is a divergence. Divergences are grouped into
classes: for a 1-bit output one class per pair of values
(`PGOOD/model0_rtl1`), for a vector one class per output (`count/value`). An
episode is a run of consecutive diverging clocks in one class; the report
(`divergences.md`) gives each class's clocks and episodes and the onset of
its first episodes, each with the clocks before it.
