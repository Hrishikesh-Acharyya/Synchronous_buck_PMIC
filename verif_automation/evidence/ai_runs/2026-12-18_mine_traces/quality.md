# Trace quality for `pgood_gen`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 359 | 353 | 6 | 1 | PGOOD_DELAY_CYCLES=5, PGOOD_DELAY_W=3, TARGET=5 |
| shadow | shadow | 1-4 | 2000 | 8012 | 7986 | 26 | 9 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r2 | shadow | 5-8 | 4000 | 16010 | 15946 | 64 | 22 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r3 | shadow | 9-12 | 8000 | 32011 | 31947 | 64 | 28 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r4 | shadow | 13-16 | 16000 | 64014 | 63853 | 161 | 62 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 5 traces, 120406 clocks, 120085 counted, 122 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 228 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 4). 5 trace(s), 120406 clocks, 228 features, in 39.0 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 205 | 205 | cross qualify_counter 0 PGOOD 0; cross qualify_counter 0 pgood_comp 0; cross qualify_counter 0 pgood_comp 1; cross qualify_counter 0 pwm_fall 0 |
| 1 | shadow | 1-4 | 2000 | 21 | 226 | cross qualify_counter 1 pgood_comp 0; cross qualify_counter 1 run_active 0; cross qualify_counter 3 pgood_comp 0; cross qualify_counter 4 PGOOD 1 |
| 2 | shadow_r2 | 5-8 | 4000 | 2 | 228 | cross qualify_counter 3 run_active 0; event run_active fall qualify_counter 3 |
| 3 | shadow_r3 | 9-12 | 8000 | 0 | 228 | - |
| 4 | shadow_r4 | 13-16 | 16000 | 0 | 228 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 18346 | testbench 0.28045, shadow 0.15227, shadow_r2 0.15208, shadow_r3 0.15203, shadow_r4 0.15268 |
| `pgood_comp` | input | 1 | 2 | 0 | 1 | 596 | testbench 0.03683, shadow 0.00589, shadow_r2 0.00426, shadow_r3 0.00448, shadow_r4 0.00509 |
| `run_active` | input | 1 | 2 | 0 | 1 | 305 | testbench 0.01416, shadow 0.00313, shadow_r2 0.00226, shadow_r3 0.00254, shadow_r4 0.00247 |
| `PGOOD` | output | 1 | 2 | 0 | 1 | 284 | testbench 0.03683, shadow 0.00301, shadow_r2 0.00288, shadow_r3 0.00169, shadow_r4 0.0023 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 18390 | testbench 0.28045, shadow 0.15302, shadow_r2 0.15277, shadow_r3 0.15235, shadow_r4 0.15295 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 18339 | testbench 0.27762, shadow 0.15252, shadow_r2 0.15201, shadow_r3 0.15194, shadow_r4 0.15262 |
| `qualify_counter` | internal | 3 | 6 | 0 | 5 | 964 | testbench 0.14164, shadow 0.00977, shadow_r2 0.00972, shadow_r3 0.00604, shadow_r4 0.00764 |

## State registers and small registers

### `qualify_counter` - a small register (a state or a count)

Reached (clocks in each): 0 94822, 1 2759, 2 2238, 3 2003, 4 18202, 5 61.
Steps seen: 0->1 (232), 1->0 (31), 1->2 (197), 2->0 (28), 2->3 (167), 3->0 (14), 3->4 (151), 4->0 (131), 4->5 (7), 5->0 (6).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5.
Reached in the shadow traces: 0, 1, 2, 3, 4.

## What the traces cannot speak about

- `pgood_comp` never rose while `qualify_counter` was 1, 2, 3, 4 (it did at other values): a rule that needs it to is untested there.
- `run_active` never rose while `qualify_counter` was 1, 2, 3, 4, 5 (it did at other values): a rule that needs it to is untested there.
- `qualify_counter`: values the testbench reached and the shadow stimulus never did: 5.
- Reached only by the testbench (4): max qualify_counter 5; step qualify_counter 4 5; step qualify_counter 5 0; value qualify_counter 5.
