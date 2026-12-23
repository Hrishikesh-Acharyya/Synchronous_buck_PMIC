# Trace quality for `pwm_mask`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 294 | 285 | 9 | 2 | ON_TIME_W=7 |
| shadow | shadow | 1-4 | 4000 | 16014 | 15962 | 52 | 22 | ON_TIME_W=7 |
| shadow_r2 | shadow | 5-8 | 8000 | 32013 | 31926 | 87 | 37 | ON_TIME_W=7 |
| shadow_r3 | shadow | 9-12 | 16000 | 64017 | 63856 | 161 | 59 | ON_TIME_W=7 |

Total: 4 traces, 112338 clocks, 112029 counted, 120 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 59 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 112338 clocks, 59 features, in 35.5 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 52 | 52 | max_on_counts[1] fall; max_on_counts[2] fall; max_on_counts[3] fall; max_on_counts[5] fall |
| 1 | shadow | 1-4 | 4000 | 7 | 59 | max_on_counts[0] fall; max_on_counts[4] fall; max_on_counts max 30; run_counter max 30 |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 59 | - |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 59 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 9374 | testbench 0.07719, shadow 0.08213, shadow_r2 0.08401, shadow_r3 0.08392 |
| `max_on_counts` | input | 7 | 31 | 1 | 96 | 329 | testbench 0.01754, shadow 0.00338, shadow_r2 0.00269, shadow_r3 0.00288 |
| `pwm_out` | output | 1 | 2 | 0 | 1 | 9542 | testbench 0.08772, shadow 0.08414, shadow_r2 0.08576, shadow_r3 0.08513 |
| `run_counter` | internal | 7 | 97 | 0 | 96 | 42256 | testbench 0.59649, shadow 0.36925, shadow_r2 0.37897, shadow_r3 0.3773 |
| `pulse_allowed` | internal | 1 | 2 | 0 | 1 | 4178 | testbench 0.05965, shadow 0.03916, shadow_r2 0.03806, shadow_r3 0.03635 |
## What the traces cannot speak about

- Reached only by the testbench, in no trace of the other kind (2): max max_on_counts 96; max run_counter 96.
- Reached only by the shadow stimulus, in no trace of the other kind (2): max max_on_counts 30; min max_on_counts 1.
