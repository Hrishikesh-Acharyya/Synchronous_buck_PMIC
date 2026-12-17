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
