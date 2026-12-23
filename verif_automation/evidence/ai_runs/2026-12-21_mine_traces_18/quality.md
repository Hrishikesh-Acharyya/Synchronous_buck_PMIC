# Trace quality for `reset_sync`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when it is sampled and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 48 | 48 | 0 | 0 | - |
| shadow | shadow | 1-4 | 4000 | 15999 | 15999 | 0 | 0 | - |
| shadow_r2 | shadow | 5-8 | 8000 | 31999 | 31999 | 0 | 0 | - |

Total: 3 traces, 48046 clocks, 48046 counted, 0 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 21 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 2). 3 trace(s), 48046 clocks, 21 features, in 16.3 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 21 | 21 | meta_ff[0] fall; rst_n_enter[0] fall; rst_n_exit[0] fall; rst_n_enter=0 with meta_ff=0 |
| 1 | shadow | 1-4 | 4000 | 0 | 21 | - |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 21 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `rst_n_enter` | input | 1 | 2 | 0 | 1 | 1475 | testbench 0.22917, shadow 0.02775, shadow_r2 0.03188 |
| `rst_n_exit` | output | 1 | 2 | 0 | 1 | 1423 | testbench 0.22917, shadow 0.02694, shadow_r2 0.03066 |
| `meta_ff` | internal | 1 | 2 | 0 | 1 | 1449 | testbench 0.22917, shadow 0.02725, shadow_r2 0.03131 |
## Pulses no clock edge sampled

An input or the reset that moved and came back between two rising edges: every sample, and so every mined rule, misses it, and the design may still have acted on it (an asynchronous reset does). The miner marks an anomaly's break that follows one within its window.

| Trace | Signal | To | VCD time | Before clock |
|---|---|---:|---|---:|
| testbench | `rst_n_enter` | 1 | 53000-54000 | 3 |
| testbench | `rst_n_enter` | 1 | 733000-734000 | 37 |
| testbench | `rst_n_enter` | 0 | 875000-875100 | 44 |

## What the traces cannot speak about

- Nothing found: every signal changed and every declared state was reached.
