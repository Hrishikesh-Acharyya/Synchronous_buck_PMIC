# Trace quality for `strike_counter`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 90442 | 90400 | 42 | 13 | CLEAN_RUN_W=4, STRIKE_W=2 |
| shadow | shadow | 1-4 | 4000 | 16017 | 15806 | 211 | 74 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r2 | shadow | 5-8 | 8000 | 32011 | 31673 | 338 | 131 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r3 | shadow | 9-12 | 16000 | 64013 | 63362 | 651 | 255 | CLEAN_RUN_W=19, STRIKE_W=2 |
| shadow_r4 | shadow | 13-16 | 32000 | 128012 | 126742 | 1270 | 502 | CLEAN_RUN_W=19, STRIKE_W=2 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 5 traces, 330495 clocks, 327983 counted, 975 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 616 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 4). 5 trace(s), 330495 clocks, 616 features, in 66.3 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 479 | 479 | cross clean_counter 0 hiccup_active 0; cross clean_counter 0 hiccup_active 1; cross clean_counter 0 hiccup_active_d 0; cross clean_counter 0 hiccup_active_d 1 |
| 1 | shadow | 1-4 | 4000 | 131 | 610 | cross clean_counter 0 window_trip 1; cross clean_counter 1 run_active 0; cross clean_counter 1 window_trip 1; cross clean_counter 2 window_trip 1 |
| 2 | shadow_r2 | 5-8 | 8000 | 6 | 616 | cross clean_counter 6 run_active 0; cross clean_counter 7 run_active 0; cross strike_level 2 window_trip 1; event run_active fall strike_level 2 |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 616 | - |
| 4 | shadow_r4 | 13-16 | 32000 | 0 | 616 | - |

## Signals

The traces' builds give `clean_run_target`, `clean_counter` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 137358 | testbench 0.99683, shadow 0.19689, shadow_r2 0.20115, shadow_r3 0.19804, shadow_r4 0.19894 |
| `hiccup_active` | input | 1 | 2 | 0 | 1 | 1807 | testbench 0.00063, shadow 0.0081, shadow_r2 0.00701, shadow_r3 0.00682, shadow_r4 0.00764 |
| `run_active` | input | 1 | 2 | 0 | 1 | 1563 | testbench 0.00024, shadow 0.00753, shadow_r2 0.00635, shadow_r3 0.00595, shadow_r4 0.00666 |
| `window_trip` | input | 1 | 2 | 0 | 1 | 1248 | testbench 4e-05, shadow 0.00607, shadow_r2 0.00496, shadow_r3 0.00477, shadow_r4 0.00544 |
| `max_strikes` | input | 2 | 3 | 1 | 3 | 115 | testbench 4e-05, shadow 0.00076, shadow_r2 0.00038, shadow_r3 0.00058, shadow_r4 0.00039 |
| `clean_run_target` | input | 4, 19 | 8 | 1 | 8 | 2337 | testbench 0.0, shadow 0.00822, shadow_r2 0.01064, shadow_r3 0.01158, shadow_r4 0.00896 |
| `strike_level` | output | 2 | 4 | 0 | 3 | 1342 | testbench 0.0004, shadow 0.00576, shadow_r2 0.00511, shadow_r3 0.00508, shadow_r4 0.00577 |
| `latch_assert` | output | 1 | 2 | 0 | 1 | 164 | testbench 6e-05, shadow 0.00063, shadow_r2 0.00073, shadow_r3 0.0008, shadow_r4 0.00059 |
| `hiccup_active_d` | internal | 1 | 2 | 0 | 1 | 1895 | testbench 0.00061, shadow 0.00841, shadow_r2 0.00739, shadow_r3 0.00721, shadow_r4 0.00802 |
| `hiccup_entry` | internal | 1 | 2 | 0 | 1 | 1906 | testbench 0.00064, shadow 0.00848, shadow_r2 0.00742, shadow_r3 0.00721, shadow_r4 0.00806 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 137670 | testbench 0.99679, shadow 0.19815, shadow_r2 0.20266, shadow_r3 0.19935, shadow_r4 0.20023 |
| `pwm_fall` | internal | 1 | 2 | 0 | 1 | 137281 | testbench 0.99679, shadow 0.19606, shadow_r2 0.20099, shadow_r3 0.19766, shadow_r4 0.19869 |
| `clean_counter` | internal | 4, 19 | 9 | 0 | 8 | 5257 | testbench 0.00071, shadow 0.02391, shadow_r2 0.02011, shadow_r3 0.01813, shadow_r4 0.0239 |

## State registers and small registers

### `strike_level` - a small register (a state or a count)

Reached (clocks in each): 0 223811, 1 69077, 2 24640, 3 10455.
Steps seen: 0->1 (766), 1->0 (291), 1->2 (186), 2->0 (48), 2->3 (48), 3->0 (3).
Reached in the testbench traces: 0, 1, 2, 3.
Reached in the shadow traces: 0, 1, 2, 3.

### `clean_counter` - a small register (a state or a count)

Reached (clocks in each): 0 112321, 1 28079, 2 29564, 3 14135, 4 11782, 5 99934, 6 12473, 7 9771, 8 9924.
Steps seen: 0->1 (1262), 1->0 (160), 1->2 (984), 2->0 (176), 2->3 (687), 3->0 (74), 3->4 (556), 4->0 (72), 4->5 (429), 5->0 (65), 5->6 (317), 6->0 (71), 6->7 (193), 7->0 (56), 7->8 (96), 8->0 (59).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5.
Reached in the shadow traces: 0, 1, 2, 3, 4, 5, 6, 7, 8.

## What the traces cannot speak about

- `clean_run_target`: bits that never rose [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18], never fell [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18].
- `clean_counter`: bits that never rose [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18], never fell [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18].
- `run_active` never fell while `strike_level` was 3 (it did at other values): a rule that needs it to is untested there.
- `window_trip` never rose while `strike_level` was 3 (it did at other values): a rule that needs it to is untested there.
- `hiccup_active` never fell while `clean_counter` was 5 (it did at other values): a rule that needs it to is untested there.
- `run_active` never rose while `clean_counter` was 1, 2, 3, 4, 5, 6, 7, 8 (it did at other values): a rule that needs it to is untested there.
- Reached only by the testbench, in no trace of the other kind (1): step strike_level 3 0.
- Reached only by the shadow stimulus, in no trace of the other kind (11): step clean_counter 1 0; step clean_counter 4 0; step clean_counter 5 6; step clean_counter 6 0; step clean_counter 6 7; step clean_counter 7 0; step clean_counter 7 8; step clean_counter 8 0; value clean_counter 6; value clean_counter 7; value clean_counter 8.
