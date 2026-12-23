# Trace quality for `soft_start`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 765 | 734 | 31 | 9 | MIN_ON_COUNTS=2, ON_TIME_W=3, MIN_ON_CNT=2 |
| shadow | shadow | 1-4 | 4000 | 16012 | 15952 | 60 | 23 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r2 | shadow | 5-8 | 8000 | 32011 | 31902 | 109 | 43 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r3 | shadow | 9-12 | 16000 | 64014 | 63837 | 177 | 69 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r4 | shadow | 13-16 | 32000 | 128013 | 127685 | 328 | 130 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r5 | shadow | 17-20 | 32000 | 128013 | 127681 | 332 | 136 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r6 | shadow | 21-24 | 32000 | 128015 | 127674 | 341 | 138 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r7 | shadow | 25-28 | 32000 | 128014 | 127722 | 292 | 112 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 8 traces, 624857 clocks, 623187 counted, 660 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 687 distinct features reached.

## Saturation

Stopped: the clock cap: 624857 clocks captured, max_clocks 600000. 8 trace(s), 624857 clocks, 687 features, in 161.6 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 255 | 255 | cross max_on_counts 2 SS_done 0; cross max_on_counts 2 SS_done 1; cross max_on_counts 2 pwm_fall 0; cross max_on_counts 2 pwm_fall 1 |
| 1 | shadow | 1-4 | 4000 | 273 | 528 | cross max_on_counts 12 SS_done 0; cross max_on_counts 12 pwm_fall 0; cross max_on_counts 12 pwm_fall 1; cross max_on_counts 12 pwm_sync 0 |
| 2 | shadow_r2 | 5-8 | 8000 | 78 | 606 | cross max_on_counts 13 SS_done 1; cross max_on_counts 13 ss_active 0; cross max_on_counts 15 SS_done 1; cross max_on_counts 15 ss_active 0 |
| 3 | shadow_r3 | 9-12 | 16000 | 31 | 637 | cross max_on_counts 23 SS_done 0; cross max_on_counts 24 run_active 1; event SS_done fall max_on_counts 16; event SS_done fall max_on_counts 19 |
| 4 | shadow_r4 | 13-16 | 32000 | 22 | 659 | event SS_done rise max_on_counts 20; event run_active rise max_on_counts 20; event run_active rise max_on_counts 24; event ss_active rise max_on_counts 13 |
| 5 | shadow_r5 | 17-20 | 32000 | 12 | 671 | event ss_active rise max_on_counts 16; event ss_active rise max_on_counts 22; cycle_counter max 75; max_on_counts 15->13 |
| 6 | shadow_r6 | 21-24 | 32000 | 11 | 682 | event ss_active rise max_on_counts 20; event ss_active rise max_on_counts 21; cycle_counter max 100; max_on_counts 19->18 |
| 7 | shadow_r7 | 25-28 | 32000 | 5 | 687 | cycle_counter max 105; max_on_counts 19->17; max_on_counts 22->17; max_on_counts 24->19 |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 124796 | testbench 0.35967, shadow 0.19985, shadow_r2 0.19945, shadow_r3 0.2012, shadow_r4 0.19938, shadow_r5 0.19967, shadow_r6 0.20108, shadow_r7 0.19975 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 1277 | testbench 0.0436, shadow 0.00182, shadow_r2 0.00163, shadow_r3 0.00221, shadow_r4 0.0019, shadow_r5 0.00204, shadow_r6 0.00204, shadow_r7 0.00203 |
| `run_active` | input | 1 | 2 | 0 | 1 | 1117 | testbench 0.00545, shadow 0.00138, shadow_r2 0.00179, shadow_r3 0.00183, shadow_r4 0.00189, shadow_r5 0.00185, shadow_r6 0.00174, shadow_r7 0.00171 |
| `cycles_per_step` | input | 7 | 4 | 1 | 4 | 475 | testbench 0.01362, shadow 0.00063, shadow_r2 0.00103, shadow_r3 0.00072, shadow_r4 0.00071, shadow_r5 0.00084, shadow_r6 0.00075, shadow_r7 0.00064 |
| `max_on_limit` | input | 3 | 18 | 2 | 24 | 563 | testbench 0.01635, shadow 0.00063, shadow_r2 0.00103, shadow_r3 0.00083, shadow_r4 0.00081, shadow_r5 0.00096, shadow_r6 0.0009, shadow_r7 0.00089 |
| `max_on_counts` | output | 3 | 19 | 2 | 24 | 5457 | testbench 0.05722, shadow 0.00696, shadow_r2 0.00849, shadow_r3 0.00802, shadow_r4 0.00901, shadow_r5 0.00876, shadow_r6 0.00934, shadow_r7 0.00828 |
| `SS_done` | output | 1 | 2 | 0 | 1 | 944 | testbench 0.01771, shadow 0.00132, shadow_r2 0.00144, shadow_r3 0.00158, shadow_r4 0.00142, shadow_r5 0.00172, shadow_r6 0.00143, shadow_r7 0.00142 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 125024 | testbench 0.35831, shadow 0.20048, shadow_r2 0.19999, shadow_r3 0.20154, shadow_r4 0.19973, shadow_r5 0.20005, shadow_r6 0.20144, shadow_r7 0.20008 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 124773 | testbench 0.35695, shadow 0.19997, shadow_r2 0.19952, shadow_r3 0.20122, shadow_r4 0.19933, shadow_r5 0.19959, shadow_r6 0.20104, shadow_r7 0.19972 |
| `cycle_counter` | internal | 7 | 128 | 0 | 127 | 26446 | testbench 0.03815, shadow 0.03937, shadow_r2 0.03461, shadow_r3 0.03847, shadow_r4 0.04427, shadow_r5 0.04229, shadow_r6 0.04338, shadow_r7 0.04414 |

## State registers and small registers

### `max_on_counts` - a small register (a state or a count)

Reached (clocks in each): 2 267, 3 74, 4 39, 5 48, 6 14, 7 292, 12 273401, 13 58801, 14 41183, 15 39283, 16 31032, 17 32473, 18 30526, 19 24506, 20 20066, 21 14208, 22 21286, 23 16852, 24 18836.
Steps seen: 2->3 (11), 3->2 (3), 3->4 (9), 4->2 (2), 4->5 (6), 5->2 (1), 5->6 (4), 6->2 (1), 6->3 (1), 6->7 (2), 7->2 (2), 12->13 (829), 13->12 (81), 13->14 (719), 14->12 (70), 14->13 (4), 14->15 (633), 15->12 (43), 15->13 (4), 15->14 (2), 15->16 (550), 16->12 (37), 16->13 (4), 16->14 (4), 16->15 (2), 16->17 (484), 17->12 (42), 17->14 (2), 17->15 (4), 17->16 (4), 17->18 (406), 18->12 (38), 18->13 (4), 18->14 (1), 18->17 (4), 18->19 (334), 19->12 (28), 19->13 (2), 19->16 (2), 19->17 (1), 19->18 (2), 19->20 (286), 20->12 (31), 20->13 (3), 20->14 (2), 20->16 (2), 20->19 (3), 20->21 (227), 21->12 (23), 21->13 (2), 21->14 (5), 21->16 (1), 21->19 (1), 21->20 (1), 21->22 (182), 22->12 (30), 22->13 (2), 22->14 (1), 22->15 (1), 22->16 (2), 22->17 (1), 22->19 (2), 22->20 (2), 22->21 (2), 22->23 (122), 23->12 (28), 23->13 (3), 23->14 (3), 23->15 (1), 23->17 (2), 23->18 (3), 23->19 (2), 23->20 (2), 23->22 (2), 23->24 (54), 24->12 (26), 24->13 (3), 24->14 (5), 24->19 (1), 24->20 (1), 24->22 (3), 24->23 (2).
Reached in the testbench traces: 2, 3, 4, 5, 6, 7.
Reached in the shadow traces: 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24.

## What the traces cannot speak about

- `cycles_per_step`: bits that never rose [3, 4, 5, 6], never fell [3, 4, 5, 6].
- `ss_active` never rose while `max_on_counts` was 3, 4, 5, 6, 7 (it did at other values): a rule that needs it to is untested there.
- `run_active` never rose while `max_on_counts` was 2, 3, 4, 6 (it did at other values): a rule that needs it to is untested there.
- `max_on_counts`: values the testbench reached and the shadow stimulus never did: 2, 3, 4, 5, 6, 7.
- Reached only by the testbench (29): max cycle_counter 2; max cycles_per_step 3; max max_on_counts 7; max max_on_limit 7; min max_on_counts 2; min max_on_limit 2; step max_on_counts 2 3; step max_on_counts 3 2; step max_on_counts 3 4; step max_on_counts 4 2; step max_on_counts 4 5; step max_on_counts 5 2; ....
