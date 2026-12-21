# Trace quality for `pwm_stats`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 345 | 339 | 6 | 1 | CNT_W=6 |
| shadow | shadow | 1-4 | 4000 | 16010 | 15965 | 45 | 18 | CNT_W=5 |
| shadow_r2 | shadow | 5-8 | 8000 | 32012 | 31948 | 64 | 30 | CNT_W=5 |
| shadow_r3 | shadow | 9-12 | 16000 | 64016 | 63848 | 168 | 61 | CNT_W=5 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 4 traces, 112383 clocks, 112100 counted, 110 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 78 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 112383 clocks, 78 features, in 33.2 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 72 | 72 | duty_count[0] fall; duty_count[1] fall; duty_count[2] fall; duty_count[3] fall |
| 1 | shadow | 1-4 | 4000 | 6 | 78 | duty_count[4] fall; prev_period[1] fall; prev_period[3] fall; duty_count max 31 |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 78 | - |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 78 | - |

## Signals

The traces' builds give `duty_count`, `prev_period`, `period_counter` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 8670 | testbench 0.0885, shadow 0.07679, shadow_r2 0.07709, shadow_r3 0.07754 |
| `duty_count` | output | 5, 6 | 33 | 0 | 63 | 4137 | testbench 0.02065, shadow 0.03683, shadow_r2 0.03703, shadow_r3 0.03695 |
| `prev_period` | output | 5, 6 | 33 | 0 | 63 | 3703 | testbench 0.0177, shadow 0.03282, shadow_r2 0.03299, shadow_r3 0.03319 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 8667 | testbench 0.0885, shadow 0.07704, shadow_r2 0.07709, shadow_r3 0.07743 |
| `pwm_rise` | internal | 1 | 2 | 0 | 1 | 8734 | testbench 0.09145, shadow 0.07736, shadow_r2 0.07756, shadow_r3 0.07815 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 8731 | testbench 0.09145, shadow 0.07761, shadow_r2 0.07756, shadow_r3 0.07804 |
| `period_counter` | internal | 5, 6 | 64 | 0 | 63 | 99613 | testbench 0.94985, shadow 0.89527, shadow_r2 0.88619, shadow_r3 0.88783 |
## What the traces cannot speak about

- `duty_count`: bits that never rose -, never fell [5].
- `prev_period`: bits that never rose -, never fell [5].
- Reached only by the testbench, in no trace of the other kind (3): max duty_count 63; max period_counter 63; max prev_period 63.
- Reached only by the shadow stimulus, in no trace of the other kind (2): max duty_count 31; max prev_period 31.
