# Trace quality for `hiccup_timer`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 100311 | 100302 | 9 | 2 | STRIKE_W=2, TIMER_W=6 |
| shadow | shadow | 1-4 | 4000 | 16015 | 15967 | 48 | 20 | STRIKE_W=2, TIMER_W=22 |
| shadow_r2 | shadow | 5-8 | 8000 | 32010 | 31893 | 117 | 42 | STRIKE_W=2, TIMER_W=22 |
| shadow_r3 | shadow | 9-12 | 16000 | 64013 | 63851 | 162 | 62 | STRIKE_W=2, TIMER_W=22 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 4 traces, 212349 clocks, 212013 counted, 126 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 70 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 212349 clocks, 70 features, in 36.9 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 58 | 58 | base_clks[1] fall; base_clks[3] fall; base_clks[4] fall; base_clks[5] fall |
| 1 | shadow | 1-4 | 4000 | 12 | 70 | base_clks[0] fall; base_clks[2] fall; cool_counter[6] fall; cool_counter[7] fall |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 70 | - |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 70 | - |

## Signals

The traces' builds give `cool_down_target`, `cool_counter` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `hiccup_active` | input | 1 | 2 | 0 | 1 | 1686 | testbench 0.00024, shadow 0.01491, shadow_r2 0.01376, shadow_r3 0.01543 |
| `strike_level` | input | 2 | 4 | 0 | 3 | 1228 | testbench 6e-05, shadow 0.00902, shadow_r2 0.01022, shadow_r3 0.01178 |
| `base_clks` | input | 20 | 25 | 1 | 63 | 707 | testbench 2e-05, shadow 0.00576, shadow_r2 0.00727, shadow_r3 0.00597 |
| `hiccup_done` | output | 1 | 2 | 0 | 1 | 1477 | testbench 0.00018, shadow 0.01284, shadow_r2 0.01185, shadow_r3 0.01372 |
| `cool_down_target` | internal | 6, 22 | 61 | 1 | 192 | 1929 | testbench 8e-05, shadow 0.01472, shadow_r2 0.01746, shadow_r3 0.01768 |
| `cool_counter` | internal | 6, 22 | 193 | 0 | 192 | 45066 | testbench 0.00245, shadow 0.44961, shadow_r2 0.41175, shadow_r3 0.38385 |
## What the traces cannot speak about

- `base_clks`: bits that never rose [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19], never fell [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19].
- `cool_down_target`: bits that never rose [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21], never fell [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21].
- `cool_counter`: bits that never rose [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21], never fell [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21].
- Reached only by the testbench, in no trace of the other kind (1): max cool_down_target 63.
