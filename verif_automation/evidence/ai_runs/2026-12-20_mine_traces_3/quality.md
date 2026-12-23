# Trace quality for `input_sync`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 29 | 22 | 7 | 2 | RESET_VALUE=1 |
| shadow | shadow | 1-4 | 4000 | 16010 | 15799 | 211 | 80 | RESET_VALUE=1 |
| shadow_r2 | shadow | 5-8 | 8000 | 32015 | 31602 | 413 | 163 | RESET_VALUE=1 |

Total: 3 traces, 48054 clocks, 47423 counted, 245 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 24 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 2). 3 trace(s), 48054 clocks, 24 features, in 17.9 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 24 | 24 | async_in[0] fall; meta_ff[0] fall; sync_out[0] fall; async_in=0 with meta_ff=0 |
| 1 | shadow | 1-4 | 4000 | 0 | 24 | - |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 24 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `async_in` | input | 1 | 2 | 0 | 1 | 4721 | testbench 0.13636, shadow 0.10323, shadow_r2 0.09768 |
| `sync_out` | output | 1 | 2 | 0 | 1 | 4792 | testbench 0.22727, shadow 0.10425, shadow_r2 0.09936 |
| `meta_ff` | internal | 1 | 2 | 0 | 1 | 4817 | testbench 0.22727, shadow 0.10463, shadow_r2 0.09996 |
## What the traces cannot speak about

- Nothing found: every signal changed and every declared state was reached.
