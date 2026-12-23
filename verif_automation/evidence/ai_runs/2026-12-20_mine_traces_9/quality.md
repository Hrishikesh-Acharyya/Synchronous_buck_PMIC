# Trace quality for `strike_counter`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 90442 | 90400 | 42 | 13 | CLEAN_RUN_W=4, STRIKE_W=2 |
| shadow | shadow | 1-4 | 3000 | 12010 | 11911 | 99 | 36 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r2 | shadow | 5-8 | 6000 | 24012 | 23869 | 143 | 56 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r3 | shadow | 9-12 | 12000 | 48012 | 47652 | 360 | 134 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r4 | shadow | 13-16 | 24000 | 96014 | 95305 | 709 | 286 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r5 | shadow | 17-20 | 32000 | 128013 | 127074 | 939 | 366 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r6 | shadow | 21-24 | 32000 | 128012 | 127148 | 864 | 351 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r7 | shadow | 25-28 | 32000 | 128012 | 127037 | 975 | 386 | CLEAN_RUN_W=19, STRIKE_W=2 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 8 traces, 654527 clocks, 650396 counted, 1628 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 2386 distinct features reached.

## Saturation

Stopped: the clock cap: 654527 clocks captured, max_clocks 600000. 8 trace(s), 654527 clocks, 2386 features, in 150.0 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 479 | 479 | cross clean_counter 0 hiccup_active 0; cross clean_counter 0 hiccup_active 1; cross clean_counter 0 hiccup_active_d 0; cross clean_counter 0 hiccup_active_d 1 |
| 1 | shadow | 1-4 | 3000 | 275 | 754 | cross clean_counter 0 window_trip 1; cross clean_counter 1 hiccup_active 1; cross clean_counter 1 hiccup_active_d 1; cross clean_counter 1 hiccup_entry 1 |
| 2 | shadow_r2 | 5-8 | 6000 | 67 | 821 | cross clean_counter 10 hiccup_active 1; cross clean_counter 10 hiccup_active_d 1; cross clean_counter 10 hiccup_entry 1; cross clean_counter 10 latch_assert 1 |
| 3 | shadow_r3 | 9-12 | 12000 | 1247 | 2068 | cross clean_counter 10 run_active 0; cross clean_counter 11 hiccup_active 1; cross clean_counter 11 hiccup_active_d 1; cross clean_counter 12 hiccup_active 1 |
| 4 | shadow_r4 | 13-16 | 24000 | 103 | 2171 | cross clean_counter 11 run_active 0; cross clean_counter 13 hiccup_entry 1; cross clean_counter 14 hiccup_active 1; cross clean_counter 14 hiccup_active_d 1 |
| 5 | shadow_r5 | 17-20 | 32000 | 48 | 2219 | cross clean_counter 10 window_trip 1; cross clean_counter 11 hiccup_entry 1; cross clean_counter 12 run_active 0; cross clean_counter 14 hiccup_entry 1 |
| 6 | shadow_r6 | 21-24 | 32000 | 151 | 2370 | cross clean_counter 12 hiccup_entry 1; cross clean_counter 15 window_trip 1; cross clean_counter 16 hiccup_entry 1; cross clean_counter 17 hiccup_entry 1 |
| 7 | shadow_r7 | 25-28 | 32000 | 16 | 2386 | cross clean_counter 13 window_trip 1; cross clean_counter 19 window_trip 1; cross clean_counter 21 window_trip 1; cross clean_counter 25 window_trip 1 |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 201743 | testbench 0.99683, shadow 0.19956, shadow_r2 0.19762, shadow_r3 0.20068, shadow_r4 0.19923, shadow_r5 0.19921, shadow_r6 0.19928, shadow_r7 0.19941 |
| `hiccup_active` | input | 1 | 2 | 0 | 1 | 6334 | testbench 0.00063, shadow 0.01016, shadow_r2 0.01043, shadow_r3 0.01095, shadow_r4 0.01119, shadow_r5 0.01137, shadow_r6 0.01157, shadow_r7 0.01104 |
| `run_active` | input | 1 | 2 | 0 | 1 | 2866 | testbench 0.00024, shadow 0.00445, shadow_r2 0.00461, shadow_r3 0.00518, shadow_r4 0.00541, shadow_r5 0.00521, shadow_r6 0.00488, shadow_r7 0.005 |
| `window_trip` | input | 1 | 2 | 0 | 1 | 2089 | testbench 4e-05, shadow 0.00378, shadow_r2 0.00327, shadow_r3 0.00342, shadow_r4 0.00374, shadow_r5 0.00342, shadow_r6 0.00382, shadow_r7 0.00412 |
| `max_strikes` | input | 2 | 3 | 1 | 3 | 396 | testbench 4e-05, shadow 0.00042, shadow_r2 0.00067, shadow_r3 0.00069, shadow_r4 0.00068, shadow_r5 0.00073, shadow_r6 0.00072, shadow_r7 0.00069 |
| `clean_run_target` | input | 4 | 8 | 1 | 8 | 963 | testbench 0.0, shadow 0.00201, shadow_r2 0.00155, shadow_r3 0.00174, shadow_r4 0.00161, shadow_r5 0.00159, shadow_r6 0.00186, shadow_r7 0.00179 |
| `strike_level` | output | 2 | 4 | 0 | 3 | 5176 | testbench 0.0004, shadow 0.00848, shadow_r2 0.00821, shadow_r3 0.00963, shadow_r4 0.00916, shadow_r5 0.00941, shadow_r6 0.00919, shadow_r7 0.00903 |
| `latch_assert` | output | 1 | 2 | 0 | 1 | 742 | testbench 6e-05, shadow 0.00185, shadow_r2 0.00138, shadow_r3 0.00124, shadow_r4 0.00132, shadow_r5 0.00139, shadow_r6 0.00135, shadow_r7 0.00117 |
| `hiccup_active_d` | internal | 1 | 2 | 0 | 1 | 6717 | testbench 0.00061, shadow 0.011, shadow_r2 0.01102, shadow_r3 0.01173, shadow_r4 0.01186, shadow_r5 0.01205, shadow_r6 0.01227, shadow_r7 0.01171 |
| `hiccup_entry` | internal | 1 | 2 | 0 | 1 | 6739 | testbench 0.00064, shadow 0.01108, shadow_r2 0.01098, shadow_r3 0.01175, shadow_r4 0.01193, shadow_r5 0.0121, shadow_r6 0.01228, shadow_r7 0.01173 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 202224 | testbench 0.99679, shadow 0.20074, shadow_r2 0.19842, shadow_r3 0.20138, shadow_r4 0.20008, shadow_r5 0.2001, shadow_r6 0.20015, shadow_r7 0.2003 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 201591 | testbench 0.99679, shadow 0.19914, shadow_r2 0.19762, shadow_r3 0.20033, shadow_r4 0.19886, shadow_r5 0.19898, shadow_r6 0.19916, shadow_r7 0.19904 |
| `clean_counter` | internal | 4 | 75 | 0 | 74 | 10395 | testbench 0.00071, shadow 0.01545, shadow_r2 0.01186, shadow_r3 0.02019, shadow_r4 0.01725, shadow_r5 0.01896, shadow_r6 0.01809, shadow_r7 0.02007 |

## State registers and small registers

### `strike_level` - a small register (a state or a count)

Reached (clocks in each): 0 406868, 1 153160, 2 62521, 3 27847.
Steps seen: 0->1 (2468), 1->0 (1330), 1->2 (670), 2->0 (202), 2->3 (292), 3->0 (214).
Reached in the testbench traces: 0, 1, 2, 3.
Reached in the shadow traces: 0, 1, 2, 3.

### `clean_counter` - a small register (a state or a count)

Reached (clocks in each): 0 358960, 1 47411, 2 39215, 3 24450, 4 21610, 5 106258, 6 10882, 7 18394, 8 13761, 9 977, 10 981, 11 831, 12 749, 13 646, 14 555, 15 463, 16 396, 17 342, 18 355, 19 301, 20 297, 21 225, 22 214, 23 177, 24 171, 25 157, 26 111, 27 89, 28 105, 29 92, 30 93, 31 93, 32 71, 33 58, 34 59, 35 62, 36 44, 37 31, 38 32, 39 23, 40 18, 41 17, 42 19, 43 23, 44 19, 45 29, 46 13, 47 25, 48 28, 49 11, 50 26, 51 20, 52 23, 53 23, 54 19, 55 17, 56 24, 57 17, 58 15, 59 16, 60 25, 61 18, 62 24, 63 19, 64 14, 65 18, 66 13, 67 16, 68 21, 69 21, 70 17, 71 17, 72 13, 73 5, 74 12.
Steps seen: 0->1 (2107), 1->0 (318), 1->2 (1647), 2->0 (299), 2->3 (1222), 3->0 (170), 3->4 (972), 4->0 (160), 4->5 (744), 5->0 (132), 5->6 (563), 6->0 (87), 6->7 (436), 7->0 (144), 7->8 (237), 8->0 (102), 8->9 (100), 9->0 (3), 9->10 (95), 10->0 (4), 10->11 (87), 11->0 (5), 11->12 (78), 12->0 (7), 12->13 (69), 13->0 (6), 13->14 (60), 14->0 (8), 14->15 (49), 15->0 (3), 15->16 (44), 16->0 (4), 16->17 (35), 17->0 (1), 17->18 (34), 18->0 (1), 18->19 (33), 19->0 (1), 19->20 (30), 20->0 (4), 20->21 (26), 21->0 (3), 21->22 (22), 22->0 (2), 22->23 (19), 23->0 (1), 23->24 (18), 24->0 (2), 24->25 (15), 25->0 (3), 25->26 (12), 26->0 (1), 26->27 (11), 27->28 (11), 28->0 (1), 28->29 (10), 29->30 (10), 30->31 (10), 31->0 (1), 31->32 (8), 32->33 (6), 33->34 (6), 34->35 (6), 35->36 (6), 36->0 (2), 36->37 (4), 37->0 (1), 37->38 (3), 38->39 (3), 39->0 (1), 39->40 (2), 40->41 (2), 41->42 (2), 42->43 (2), 43->44 (2), 44->45 (2), 45->46 (2), 46->47 (2), 47->48 (2), 48->49 (2), 49->50 (2), 50->51 (2), 51->52 (2), 52->53 (2), 53->54 (2), 54->55 (2), 55->56 (2), 56->57 (2), 57->58 (2), 58->59 (2), 59->60 (2), 60->61 (2), 61->62 (2), 62->63 (2), 63->64 (2), 64->65 (2), 65->66 (2), 66->67 (2), 67->68 (2), 68->69 (2), 69->70 (2), 70->71 (2), 71->72 (2), 72->0 (1), 72->73 (1), 73->74 (1), 74->0 (1).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5.
Reached in the shadow traces: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74.

## What the traces cannot speak about

- `hiccup_active` never rose while `clean_counter` was 18, 21, 23, 24, 27, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 39, 41, 42, 43, 46, 48, 49, 50, 51, 52, 53, 54, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74 (it did at other values): a rule that needs it to is untested there.
- `hiccup_active` never fell while `clean_counter` was 23, 24, 27, 29, 31, 32, 33, 34, 35, 37, 40, 44, 45, 48, 49, 50, 55 (it did at other values): a rule that needs it to is untested there.
- `run_active` never rose while `clean_counter` was 2, 3, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20, 21, 22, 24, 25, 26, 36, 39, 72 (it did at other values): a rule that needs it to is untested there.
- `run_active` never fell while `clean_counter` was 18, 23, 27, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 73, 74 (it did at other values): a rule that needs it to is untested there.
- `window_trip` never rose while `clean_counter` was 9, 16, 17, 20, 22, 26, 27, 29, 30, 32, 33, 34, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73 (it did at other values): a rule that needs it to is untested there.
- `window_trip` never fell while `clean_counter` was 2, 6, 8, 10, 12, 13, 14, 15, 18, 19, 21, 23, 24, 25, 28, 31, 36, 37, 74 (it did at other values): a rule that needs it to is untested there.
- Reached only by the testbench (3): max clean_counter 5; max clean_run_target 5; min clean_run_target 5.
