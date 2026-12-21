# Trace quality for `soft_start`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 765 | 734 | 31 | 9 | MIN_ON_COUNTS=2, ON_TIME_W=3, MIN_ON_CNT=2 |
| testbench_dut_pkg | testbench | 1 | - | 765 | 734 | 31 | 9 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow | shadow | 1-4 | 4000 | 16015 | 15966 | 49 | 18 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r2 | shadow | 5-8 | 8000 | 32007 | 31904 | 103 | 36 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r3 | shadow | 9-12 | 16000 | 64011 | 63839 | 172 | 71 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r4 | shadow | 13-16 | 32000 | 128014 | 127704 | 310 | 116 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r5 | shadow | 17-20 | 32000 | 128013 | 127650 | 363 | 143 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r6 | shadow | 21-24 | 32000 | 128010 | 127706 | 304 | 116 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |
| shadow_r7 | shadow | 25-28 | 32000 | 128011 | 127727 | 284 | 118 | MIN_ON_COUNTS=12, ON_TIME_W=7, MIN_ON_CNT=12 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 9 traces, 625611 clocks, 623964 counted, 636 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 1642 distinct features reached.

## Saturation

Stopped: the clock cap: 625611 clocks captured, max_clocks 600000. 9 trace(s), 625611 clocks, 1642 features, in 168.0 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 255 | 255 | cross max_on_counts 2 SS_done 0; cross max_on_counts 2 SS_done 1; cross max_on_counts 2 pwm_fall 0; cross max_on_counts 2 pwm_fall 1 |
| 0 | testbench_dut_pkg | 1 | - | 1265 | 1520 | cross max_on_counts 12 SS_done 0; cross max_on_counts 12 pwm_fall 0; cross max_on_counts 12 pwm_fall 1; cross max_on_counts 12 pwm_sync 0 |
| 1 | shadow | 1-4 | 4000 | 67 | 1587 | cross max_on_counts 12 SS_done 1; cross max_on_counts 12 run_active 1; cross max_on_counts 13 SS_done 1; cross max_on_counts 13 run_active 1 |
| 2 | shadow_r2 | 5-8 | 8000 | 24 | 1611 | cross max_on_counts 20 SS_done 1; cross max_on_counts 20 run_active 1; cross max_on_counts 22 SS_done 1; cross max_on_counts 22 run_active 1 |
| 3 | shadow_r3 | 9-12 | 16000 | 15 | 1626 | cross max_on_counts 14 SS_done 1; cross max_on_counts 14 run_active 1; cross max_on_counts 18 SS_done 1; cross max_on_counts 18 run_active 1 |
| 4 | shadow_r4 | 13-16 | 32000 | 5 | 1631 | event SS_done fall max_on_counts 24; event run_active fall max_on_counts 24; max_on_counts 17->13; max_on_counts 21->16 |
| 5 | shadow_r5 | 17-20 | 32000 | 5 | 1636 | max_on_counts 16->13; max_on_counts 18->14; max_on_counts 19->15; max_on_counts 21->13 |
| 6 | shadow_r6 | 21-24 | 32000 | 5 | 1641 | max_on_counts 17->14; max_on_counts 18->15; max_on_counts 19->17; max_on_counts 20->17 |
| 7 | shadow_r7 | 25-28 | 32000 | 1 | 1642 | max_on_counts 17->16 |

## Signals

The traces' builds give `max_on_limit`, `max_on_counts` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 124772 | testbench 0.35967, testbench_dut_pkg 0.35967, shadow 0.19798, shadow_r2 0.19994, shadow_r3 0.20035, shadow_r4 0.1997, shadow_r5 0.19893, shadow_r6 0.20001, shadow_r7 0.19946 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 1858 | testbench 0.0436, testbench_dut_pkg 0.0436, shadow 0.00326, shadow_r2 0.00304, shadow_r3 0.00307, shadow_r4 0.00275, shadow_r5 0.003, shadow_r6 0.00288, shadow_r7 0.00272 |
| `run_active` | input | 1 | 2 | 0 | 1 | 1172 | testbench 0.00545, testbench_dut_pkg 0.00545, shadow 0.00207, shadow_r2 0.00188, shadow_r3 0.00193, shadow_r4 0.00179, shadow_r5 0.00184, shadow_r6 0.00191, shadow_r7 0.00188 |
| `cycles_per_step` | input | 7 | 4 | 1 | 4 | 2399 | testbench 0.01362, testbench_dut_pkg 0.01362, shadow 0.00532, shadow_r2 0.00445, shadow_r3 0.0039, shadow_r4 0.00384, shadow_r5 0.00403, shadow_r6 0.00339, shadow_r7 0.00365 |
| `max_on_limit` | input | 3, 7 | 20 | 2 | 83 | 562 | testbench 0.01635, testbench_dut_pkg 0.0, shadow 0.00106, shadow_r2 0.00085, shadow_r3 0.00092, shadow_r4 0.00074, shadow_r5 0.00092, shadow_r6 0.00092, shadow_r7 0.00093 |
| `max_on_counts` | output | 3, 7 | 78 | 2 | 83 | 5300 | testbench 0.05722, testbench_dut_pkg 0.15531, shadow 0.00764, shadow_r2 0.00915, shadow_r3 0.00783, shadow_r4 0.00886, shadow_r5 0.00914, shadow_r6 0.00789, shadow_r7 0.00724 |
| `SS_done` | output | 1 | 2 | 0 | 1 | 1181 | testbench 0.01771, testbench_dut_pkg 0.00272, shadow 0.00207, shadow_r2 0.00188, shadow_r3 0.00196, shadow_r4 0.00179, shadow_r5 0.00184, shadow_r6 0.00191, shadow_r7 0.00188 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 124972 | testbench 0.35831, testbench_dut_pkg 0.35831, shadow 0.19842, shadow_r2 0.20041, shadow_r3 0.20074, shadow_r4 0.20006, shadow_r5 0.19933, shadow_r6 0.20027, shadow_r7 0.19965 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 124719 | testbench 0.35695, testbench_dut_pkg 0.35695, shadow 0.19811, shadow_r2 0.19985, shadow_r3 0.20022, shadow_r4 0.19967, shadow_r5 0.19887, shadow_r6 0.19989, shadow_r7 0.19935 |
| `cycle_counter` | internal | 7 | 4 | 0 | 3 | 10594 | testbench 0.03815, testbench_dut_pkg 0.03815, shadow 0.0171, shadow_r2 0.0179, shadow_r3 0.01469, shadow_r4 0.01973, shadow_r5 0.01825, shadow_r6 0.01564, shadow_r7 0.01495 |

## State registers and small registers

### `max_on_counts` - a small register (a state or a count)

Reached (clocks in each): 2 267, 3 74, 4 39, 5 48, 6 14, 7 292, 12 167254, 13 74293, 14 39362, 15 40616, 16 41954, 17 38790, 18 37563, 19 27564, 20 37211, 21 20124, 22 19355, 23 34932, 24 43967, 25 4, 26 4, 27 4, 28 4, 29 4, 30 4, 31 4, 32 4, 33 4, 34 4, 35 4, 36 4, 37 4, 38 4, 39 4, 40 4, 41 4, 42 4, 43 4, 44 4, 45 4, 46 4, 47 4, 48 4, 49 4, 50 4, 51 4, 52 4, 53 4, 54 4, 55 4, 56 4, 57 4, 58 4, 59 4, 60 4, 61 4, 62 4, 63 4, 64 4, 65 4, 66 4, 67 4, 68 4, 69 4, 70 4, 71 4, 72 4, 73 4, 74 4, 75 4, 76 4, 77 4, 78 4, 79 4, 80 4, 81 4, 82 4, 83 13.
Steps seen: 2->3 (11), 3->2 (3), 3->4 (9), 4->2 (2), 4->5 (6), 5->2 (1), 5->6 (4), 6->2 (1), 6->3 (1), 6->7 (2), 7->2 (2), 12->13 (801), 13->12 (49), 13->14 (687), 14->12 (23), 14->13 (3), 14->15 (616), 15->12 (23), 15->16 (543), 16->12 (26), 16->13 (3), 16->17 (483), 17->12 (37), 17->13 (1), 17->14 (2), 17->16 (1), 17->18 (410), 18->12 (30), 18->14 (1), 18->15 (1), 18->19 (345), 19->12 (28), 19->15 (1), 19->17 (1), 19->20 (297), 20->12 (32), 20->17 (1), 20->21 (231), 21->12 (12), 21->13 (1), 21->16 (2), 21->17 (2), 21->22 (187), 22->12 (16), 22->15 (1), 22->23 (147), 23->12 (29), 23->19 (1), 23->24 (81), 24->12 (43), 24->25 (1), 25->26 (1), 26->27 (1), 27->28 (1), 28->29 (1), 29->30 (1), 30->31 (1), 31->32 (1), 32->33 (1), 33->34 (1), 34->35 (1), 35->36 (1), 36->37 (1), 37->38 (1), 38->39 (1), 39->40 (1), 40->41 (1), 41->42 (1), 42->43 (1), 43->44 (1), 44->45 (1), 45->46 (1), 46->47 (1), 47->48 (1), 48->49 (1), 49->50 (1), 50->51 (1), 51->52 (1), 52->53 (1), 53->54 (1), 54->55 (1), 55->56 (1), 56->57 (1), 57->58 (1), 58->59 (1), 59->60 (1), 60->61 (1), 61->62 (1), 62->63 (1), 63->64 (1), 64->65 (1), 65->66 (1), 66->67 (1), 67->68 (1), 68->69 (1), 69->70 (1), 70->71 (1), 71->72 (1), 72->73 (1), 73->74 (1), 74->75 (1), 75->76 (1), 76->77 (1), 77->78 (1), 78->79 (1), 79->80 (1), 80->81 (1), 81->82 (1), 82->83 (1), 83->12 (1).
Reached in the testbench traces: 2, 3, 4, 5, 6, 7, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83.
Reached in the shadow traces: 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24.

## What the traces cannot speak about

- `cycles_per_step`: bits that never rose [3, 4, 5, 6], never fell [3, 4, 5, 6].
- `max_on_limit`: bits that never rose [5, 6], never fell [5, 6].
- `cycle_counter`: bits that never rose [2, 3, 4, 5, 6], never fell [2, 3, 4, 5, 6].
- `ss_active` never rose while `max_on_counts` was 3, 4, 5, 6, 7, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 83 (it did at other values): a rule that needs it to is untested there.
- `ss_active` never fell while `max_on_counts` was 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82 (it did at other values): a rule that needs it to is untested there.
- `run_active` never rose while `max_on_counts` was 2, 3, 4, 6, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82 (it did at other values): a rule that needs it to is untested there.
- `max_on_counts`: values the testbench reached and the shadow stimulus never did: 2, 25, 26, 27, 28, 29, 3, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 4, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 5, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 6, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 7, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83.
- Reached only by the testbench, in no trace of the other kind (149): max max_on_counts 7; max max_on_counts 83; max max_on_limit 7; max max_on_limit 83; min max_on_counts 2; min max_on_limit 2; min max_on_limit 83; step max_on_counts 2 3; step max_on_counts 24 25; step max_on_counts 25 26; step max_on_counts 26 27; step max_on_counts 27 28; ....
- Reached only by the shadow stimulus, in no trace of the other kind (26): max cycle_counter 3; max cycles_per_step 4; max max_on_limit 24; min max_on_limit 12; step max_on_counts 14 13; step max_on_counts 16 13; step max_on_counts 17 12; step max_on_counts 17 13; step max_on_counts 17 14; step max_on_counts 17 16; step max_on_counts 18 12; step max_on_counts 18 14; ....
