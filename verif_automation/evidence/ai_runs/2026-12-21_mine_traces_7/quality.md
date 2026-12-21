# Trace quality for `soft_start`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 765 | 734 | 31 | 9 | MIN_ON_COUNTS=2, ON_TIME_W=3, MIN_ON_CNT=2 |
| shadow | shadow | 1-4 | 4000 | 16015 | 15966 | 49 | 18 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r2 | shadow | 5-8 | 8000 | 32007 | 31904 | 103 | 36 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r3 | shadow | 9-12 | 16000 | 64011 | 63839 | 172 | 71 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r4 | shadow | 13-16 | 32000 | 128014 | 127704 | 310 | 116 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r5 | shadow | 17-20 | 32000 | 128013 | 127650 | 363 | 143 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r6 | shadow | 21-24 | 32000 | 128010 | 127706 | 304 | 116 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r7 | shadow | 25-28 | 32000 | 128011 | 127727 | 284 | 118 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 8 traces, 624846 clocks, 623230 counted, 627 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 622 distinct features reached.

## Saturation

Stopped: the clock cap: 624846 clocks captured, max_clocks 600000. 8 trace(s), 624846 clocks, 622 features, in 160.9 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 255 | 255 | cross max_on_counts 2 SS_done 0; cross max_on_counts 2 SS_done 1; cross max_on_counts 2 pwm_fall 0; cross max_on_counts 2 pwm_fall 1 |
| 1 | shadow | 1-4 | 4000 | 287 | 542 | cross max_on_counts 12 SS_done 0; cross max_on_counts 12 SS_done 1; cross max_on_counts 12 pwm_fall 0; cross max_on_counts 12 pwm_fall 1 |
| 2 | shadow_r2 | 5-8 | 8000 | 49 | 591 | cross max_on_counts 14 ss_active 0; cross max_on_counts 20 SS_done 1; cross max_on_counts 20 run_active 1; cross max_on_counts 20 ss_active 0 |
| 3 | shadow_r3 | 9-12 | 16000 | 15 | 606 | cross max_on_counts 14 SS_done 1; cross max_on_counts 14 run_active 1; cross max_on_counts 18 SS_done 1; cross max_on_counts 18 run_active 1 |
| 4 | shadow_r4 | 13-16 | 32000 | 5 | 611 | event SS_done fall max_on_counts 24; event run_active fall max_on_counts 24; max_on_counts 17->13; max_on_counts 21->16 |
| 5 | shadow_r5 | 17-20 | 32000 | 5 | 616 | max_on_counts 16->13; max_on_counts 18->14; max_on_counts 19->15; max_on_counts 21->13 |
| 6 | shadow_r6 | 21-24 | 32000 | 5 | 621 | max_on_counts 17->14; max_on_counts 18->15; max_on_counts 19->17; max_on_counts 20->17 |
| 7 | shadow_r7 | 25-28 | 32000 | 1 | 622 | max_on_counts 17->16 |

## Signals

The traces' builds give `max_on_limit`, `max_on_counts` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 124508 | testbench 0.35967, shadow 0.19798, shadow_r2 0.19994, shadow_r3 0.20035, shadow_r4 0.1997, shadow_r5 0.19893, shadow_r6 0.20001, shadow_r7 0.19946 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 1826 | testbench 0.0436, shadow 0.00326, shadow_r2 0.00304, shadow_r3 0.00307, shadow_r4 0.00275, shadow_r5 0.003, shadow_r6 0.00288, shadow_r7 0.00272 |
| `run_active` | input | 1 | 2 | 0 | 1 | 1168 | testbench 0.00545, shadow 0.00207, shadow_r2 0.00188, shadow_r3 0.00193, shadow_r4 0.00179, shadow_r5 0.00184, shadow_r6 0.00191, shadow_r7 0.00188 |
| `cycles_per_step` | input | 7 | 4 | 1 | 4 | 2389 | testbench 0.01362, shadow 0.00532, shadow_r2 0.00445, shadow_r3 0.0039, shadow_r4 0.00384, shadow_r5 0.00403, shadow_r6 0.00339, shadow_r7 0.00365 |
| `max_on_limit` | input | 3, 7 | 19 | 2 | 24 | 562 | testbench 0.01635, shadow 0.00106, shadow_r2 0.00085, shadow_r3 0.00092, shadow_r4 0.00074, shadow_r5 0.00092, shadow_r6 0.00092, shadow_r7 0.00093 |
| `max_on_counts` | output | 3, 7 | 19 | 2 | 24 | 5186 | testbench 0.05722, shadow 0.00764, shadow_r2 0.00915, shadow_r3 0.00783, shadow_r4 0.00886, shadow_r5 0.00914, shadow_r6 0.00789, shadow_r7 0.00724 |
| `SS_done` | output | 1 | 2 | 0 | 1 | 1179 | testbench 0.01771, shadow 0.00207, shadow_r2 0.00188, shadow_r3 0.00196, shadow_r4 0.00179, shadow_r5 0.00184, shadow_r6 0.00191, shadow_r7 0.00188 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 124709 | testbench 0.35831, shadow 0.19842, shadow_r2 0.20041, shadow_r3 0.20074, shadow_r4 0.20006, shadow_r5 0.19933, shadow_r6 0.20027, shadow_r7 0.19965 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 124457 | testbench 0.35695, shadow 0.19811, shadow_r2 0.19985, shadow_r3 0.20022, shadow_r4 0.19967, shadow_r5 0.19887, shadow_r6 0.19989, shadow_r7 0.19935 |
| `cycle_counter` | internal | 7 | 4 | 0 | 3 | 10566 | testbench 0.03815, shadow 0.0171, shadow_r2 0.0179, shadow_r3 0.01469, shadow_r4 0.01973, shadow_r5 0.01825, shadow_r6 0.01564, shadow_r7 0.01495 |

## State registers and small registers

### `max_on_counts` - a small register (a state or a count)

Reached (clocks in each): 2 267, 3 74, 4 39, 5 48, 6 14, 7 292, 12 166987, 13 74238, 14 39323, 15 40568, 16 41936, 17 38778, 18 37551, 19 27552, 20 37201, 21 20120, 22 19351, 23 34928, 24 43963.
Steps seen: 2->3 (11), 3->2 (3), 3->4 (9), 4->2 (2), 4->5 (6), 5->2 (1), 5->6 (4), 6->2 (1), 6->3 (1), 6->7 (2), 7->2 (2), 12->13 (790), 13->12 (47), 13->14 (678), 14->12 (21), 14->13 (3), 14->15 (610), 15->12 (22), 15->16 (539), 16->12 (25), 16->13 (3), 16->17 (480), 17->12 (37), 17->13 (1), 17->14 (2), 17->16 (1), 17->18 (407), 18->12 (30), 18->14 (1), 18->15 (1), 18->19 (342), 19->12 (28), 19->15 (1), 19->17 (1), 19->20 (294), 20->12 (30), 20->17 (1), 20->21 (230), 21->12 (12), 21->13 (1), 21->16 (2), 21->17 (2), 21->22 (186), 22->12 (16), 22->15 (1), 22->23 (146), 23->12 (29), 23->19 (1), 23->24 (80), 24->12 (43).
Reached in the testbench traces: 2, 3, 4, 5, 6, 7.
Reached in the shadow traces: 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24.

## What the traces cannot speak about

- `cycles_per_step`: bits that never rose [3, 4, 5, 6], never fell [3, 4, 5, 6].
- `max_on_limit`: bits that never rose [5, 6], never fell [5, 6].
- `max_on_counts`: bits that never rose [5, 6], never fell [5, 6].
- `cycle_counter`: bits that never rose [2, 3, 4, 5, 6], never fell [2, 3, 4, 5, 6].
- `ss_active` never rose while `max_on_counts` was 3, 4, 5, 6, 7, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24 (it did at other values): a rule that needs it to is untested there.
- `run_active` never rose while `max_on_counts` was 2, 3, 4, 6 (it did at other values): a rule that needs it to is untested there.
- `max_on_counts`: values the testbench reached and the shadow stimulus never did: 2, 3, 4, 5, 6, 7.
- Reached only by the testbench, in no trace of the other kind (27): max max_on_counts 7; max max_on_limit 7; min max_on_counts 2; min max_on_limit 2; step max_on_counts 2 3; step max_on_counts 3 2; step max_on_counts 3 4; step max_on_counts 4 2; step max_on_counts 4 5; step max_on_counts 5 2; step max_on_counts 5 6; step max_on_counts 6 2; ....
- Reached only by the shadow stimulus, in no trace of the other kind (59): max cycle_counter 3; max cycles_per_step 4; max max_on_counts 23; max max_on_counts 24; max max_on_limit 24; min max_on_counts 12; min max_on_limit 12; step max_on_counts 12 13; step max_on_counts 13 12; step max_on_counts 13 14; step max_on_counts 14 12; step max_on_counts 14 13; ....
