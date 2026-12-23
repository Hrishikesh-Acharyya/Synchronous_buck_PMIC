# Trace quality for `pgood_gen`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 359 | 353 | 6 | 1 | PGOOD_DELAY_CYCLES=5, PGOOD_DELAY_W=3, TARGET=5 |
| shadow | shadow | 1-4 | 2000 | 8012 | 7991 | 21 | 7 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r2 | shadow | 5-8 | 4000 | 16010 | 15957 | 53 | 19 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r3 | shadow | 9-12 | 8000 | 32011 | 31942 | 69 | 25 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r4 | shadow | 13-16 | 16000 | 64014 | 63834 | 180 | 65 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r5 | shadow | 17-20 | 32000 | 128015 | 127688 | 327 | 130 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r6 | shadow | 21-24 | 32000 | 128010 | 127732 | 278 | 110 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r7 | shadow | 25-28 | 32000 | 128011 | 127648 | 363 | 146 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r8 | shadow | 29-32 | 32000 | 128012 | 127717 | 295 | 119 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 9 traces, 632454 clocks, 630862 counted, 622 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 234 distinct features reached.

## Saturation

Stopped: the round cap: 8 round(s), the last still adding features. 9 trace(s), 632454 clocks, 234 features, in 143.3 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 205 | 205 | cross qualify_counter 0 PGOOD 0; cross qualify_counter 0 pgood_comp 0; cross qualify_counter 0 pgood_comp 1; cross qualify_counter 0 pwm_fall 0 |
| 1 | shadow | 1-4 | 2000 | 25 | 230 | cross qualify_counter 1 pgood_comp 0; cross qualify_counter 1 run_active 0; cross qualify_counter 3 pgood_comp 0; cross qualify_counter 4 PGOOD 1 |
| 2 | shadow_r2 | 5-8 | 4000 | 0 | 230 | - |
| 3 | shadow_r3 | 9-12 | 8000 | 1 | 231 | cross qualify_counter 3 run_active 0 |
| 4 | shadow_r4 | 13-16 | 16000 | 1 | 232 | event run_active fall qualify_counter 3 |
| 5 | shadow_r5 | 17-20 | 32000 | 0 | 232 | - |
| 6 | shadow_r6 | 21-24 | 32000 | 1 | 233 | event run_active rise qualify_counter 4 |
| 7 | shadow_r7 | 25-28 | 32000 | 0 | 233 | - |
| 8 | shadow_r8 | 29-32 | 32000 | 1 | 234 | event run_active rise qualify_counter 1 |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 97352 | testbench 0.28045, shadow 0.15355, shadow_r2 0.15604, shadow_r3 0.15359, shadow_r4 0.15395, shadow_r5 0.15403, shadow_r6 0.1543, shadow_r7 0.15442, shadow_r8 0.15436 |
| `pgood_comp` | input | 1 | 2 | 0 | 1 | 15506 | testbench 0.03683, shadow 0.02365, shadow_r2 0.02425, shadow_r3 0.02514, shadow_r4 0.02453, shadow_r5 0.0244, shadow_r6 0.02435, shadow_r7 0.02512, shadow_r8 0.02441 |
| `run_active` | input | 1 | 2 | 0 | 1 | 1585 | testbench 0.01416, shadow 0.00163, shadow_r2 0.00263, shadow_r3 0.00238, shadow_r4 0.00248, shadow_r5 0.00236, shadow_r6 0.00247, shadow_r7 0.00275, shadow_r8 0.00254 |
| `PGOOD` | output | 1 | 2 | 0 | 1 | 2432 | testbench 0.03683, shadow 0.004, shadow_r2 0.00407, shadow_r3 0.00373, shadow_r4 0.00392, shadow_r5 0.00405, shadow_r6 0.00374, shadow_r7 0.00369, shadow_r8 0.00381 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 97585 | testbench 0.28045, shadow 0.15367, shadow_r2 0.15661, shadow_r3 0.15412, shadow_r4 0.15426, shadow_r5 0.15435, shadow_r6 0.1546, shadow_r7 0.1549, shadow_r8 0.15471 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 97311 | testbench 0.27762, shadow 0.15317, shadow_r2 0.15611, shadow_r3 0.15384, shadow_r4 0.15384, shadow_r5 0.15392, shadow_r6 0.15418, shadow_r7 0.15439, shadow_r8 0.15432 |
| `qualify_counter` | internal | 3 | 6 | 0 | 5 | 10254 | testbench 0.14164, shadow 0.01514, shadow_r2 0.01648, shadow_r3 0.01531, shadow_r4 0.01704, shadow_r5 0.01722, shadow_r6 0.01515, shadow_r7 0.01621, shadow_r8 0.01597 |

## State registers and small registers

### `qualify_counter` - a small register (a state or a count)

Reached (clocks in each): 0 485435, 1 30078, 2 23750, 3 18679, 4 72859, 5 61.
Steps seen: 0->1 (2714), 1->0 (604), 1->2 (2075), 2->0 (425), 2->3 (1628), 3->0 (321), 3->4 (1282), 4->0 (1192), 4->5 (7), 5->0 (6).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5.
Reached in the shadow traces: 0, 1, 2, 3, 4.

## What the traces cannot speak about

- `run_active` never rose while `qualify_counter` was 2, 3, 5 (it did at other values): a rule that needs it to is untested there.
- `qualify_counter`: values the testbench reached and the shadow stimulus never did: 5.
- Reached only by the testbench, in no trace of the other kind (4): max qualify_counter 5; step qualify_counter 4 5; step qualify_counter 5 0; value qualify_counter 5.
- Reached only by the shadow stimulus, in no trace of the other kind (3): step qualify_counter 1 0; step qualify_counter 3 0; step qualify_counter 4 0.
