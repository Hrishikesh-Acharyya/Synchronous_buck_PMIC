# Trace quality for `hiccup_timer`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 100311 | 100302 | 9 | 2 | STRIKE_W=2, TIMER_W=6 |
| shadow | shadow | 1-4 | 3000 | 12015 | 11977 | 38 | 14 | STRIKE_W=2, TIMER_W=22 |
| shadow_r2 | shadow | 5-8 | 6000 | 24010 | 23935 | 75 | 27 | STRIKE_W=2, TIMER_W=22 |
| shadow_r3 | shadow | 9-12 | 12000 | 48014 | 47902 | 112 | 44 | STRIKE_W=2, TIMER_W=22 |
| shadow_r4 | shadow | 13-16 | 24000 | 96010 | 95795 | 215 | 84 | STRIKE_W=2, TIMER_W=22 |
| shadow_r5 | shadow | 17-20 | 32000 | 128015 | 127707 | 308 | 129 | STRIKE_W=2, TIMER_W=22 |
| shadow_r6 | shadow | 21-24 | 32000 | 128014 | 127697 | 317 | 132 | STRIKE_W=2, TIMER_W=22 |
| shadow_r7 | shadow | 25-28 | 32000 | 128016 | 127693 | 323 | 127 | STRIKE_W=2, TIMER_W=22 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 8 traces, 664405 clocks, 663008 counted, 559 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 73 distinct features reached.

## Saturation

Stopped: the clock cap: 664405 clocks captured, max_clocks 600000. 8 trace(s), 664405 clocks, 73 features, in 130.3 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 58 | 58 | base_clks[1] fall; base_clks[3] fall; base_clks[4] fall; base_clks[5] fall |
| 1 | shadow | 1-4 | 3000 | 7 | 65 | base_clks[0] fall; base_clks[2] fall; cool_counter max 224; cool_down_target max 96 |
| 2 | shadow_r2 | 5-8 | 6000 | 2 | 67 | cool_counter max 639; cool_down_target max 152 |
| 3 | shadow_r3 | 9-12 | 12000 | 2 | 69 | cool_counter max 856; cool_down_target max 192 |
| 4 | shadow_r4 | 13-16 | 24000 | 1 | 70 | cool_counter max 1192 |
| 5 | shadow_r5 | 17-20 | 32000 | 1 | 71 | cool_counter max 1258 |
| 6 | shadow_r6 | 21-24 | 32000 | 1 | 72 | cool_counter max 1596 |
| 7 | shadow_r7 | 25-28 | 32000 | 1 | 73 | cool_counter max 796 |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `hiccup_active` | input | 1 | 2 | 0 | 1 | 2805 | testbench 0.00024, shadow 0.00559, shadow_r2 0.00514, shadow_r3 0.00455, shadow_r4 0.00498, shadow_r5 0.00482, shadow_r6 0.00504, shadow_r7 0.00499 |
| `strike_level` | input | 2 | 4 | 0 | 3 | 878 | testbench 6e-05, shadow 0.00134, shadow_r2 0.0015, shadow_r3 0.00173, shadow_r4 0.00158, shadow_r5 0.00143, shadow_r6 0.00146, shadow_r7 0.00169 |
| `base_clks` | input | 20 | 25 | 1 | 63 | 1059 | testbench 2e-05, shadow 0.002, shadow_r2 0.00205, shadow_r3 0.00175, shadow_r4 0.00184, shadow_r5 0.00197, shadow_r6 0.00181, shadow_r7 0.00189 |
| `hiccup_done` | output | 1 | 2 | 0 | 1 | 2290 | testbench 0.00018, shadow 0.00526, shadow_r2 0.0048, shadow_r3 0.00395, shadow_r4 0.00402, shadow_r5 0.00385, shadow_r6 0.00388, shadow_r7 0.00417 |
| `cool_down_target` | internal | 6 | 61 | 1 | 192 | 1935 | testbench 8e-05, shadow 0.00334, shadow_r2 0.00355, shadow_r3 0.00349, shadow_r4 0.00341, shadow_r5 0.0034, shadow_r6 0.00327, shadow_r7 0.00358 |
| `cool_counter` | internal | 6 | 1597 | 0 | 1596 | 127168 | testbench 0.00245, shadow 0.14695, shadow_r2 0.20836, shadow_r3 0.18684, shadow_r4 0.24477, shadow_r5 0.23476, shadow_r6 0.22558, shadow_r7 0.22704 |
## What the traces cannot speak about

- `base_clks`: bits that never rose [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19], never fell [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19].
- Reached only by the testbench (3): max cool_counter 63; max cool_down_target 63; min cool_down_target 5.
