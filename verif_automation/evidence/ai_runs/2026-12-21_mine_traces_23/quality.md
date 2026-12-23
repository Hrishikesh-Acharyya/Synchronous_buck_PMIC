# Trace quality for `input_debounce`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 132 | 123 | 9 | 2 | ASSERT_CLKS=5, RELEASE_CLKS=3, RESET_VALUE=1, CNT_MAX=5, CNT_W=3 |
| testbench_u_dut_sym | testbench | 1 | - | 132 | 123 | 9 | 2 | ASSERT_CLKS=8, RELEASE_CLKS=8, RESET_VALUE=0, CNT_MAX=8, CNT_W=4 |
| shadow | shadow | 1-4 | 3000 | 12010 | 11890 | 120 | 46 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r2 | shadow | 5-8 | 6000 | 24015 | 23814 | 201 | 81 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r3 | shadow | 9-12 | 12000 | 48017 | 47654 | 363 | 144 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 5 traces, 84306 clocks, 83604 counted, 275 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 138 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 5 trace(s), 84306 clocks, 138 features, in 30.4 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 76 | 76 | cross disagree_counter 0 flag_in 0; cross disagree_counter 0 flag_in 1; cross disagree_counter 0 flag_out 0; cross disagree_counter 0 flag_out 1 |
| 0 | testbench_u_dut_sym | 1 | - | 38 | 114 | cross disagree_counter 3 flag_in 0; cross disagree_counter 3 flag_out 1; cross disagree_counter 4 flag_out 1; cross disagree_counter 5 flag_in 0 |
| 1 | shadow | 1-4 | 3000 | 24 | 138 | cross target_clks 4 flag_in 0; cross target_clks 4 flag_out 0; cross target_clks 4 flag_out 1; event flag_in fall disagree_counter 1 |
| 2 | shadow_r2 | 5-8 | 6000 | 0 | 138 | - |
| 3 | shadow_r3 | 9-12 | 12000 | 0 | 138 | - |

## Signals

The traces' builds give `disagree_counter`, `target_clks` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `flag_in` | input | 1 | 2 | 0 | 1 | 6204 | testbench 0.09756, testbench_u_dut_sym 0.09756, shadow 0.07502, shadow_r2 0.07596, shadow_r3 0.07301 |
| `flag_out` | output | 1 | 2 | 0 | 1 | 3205 | testbench 0.0813, testbench_u_dut_sym 0.04065, shadow 0.0365, shadow_r2 0.03981, shadow_r3 0.03794 |
| `disagree_counter` | internal | 3, 4 | 8 | 0 | 7 | 25473 | testbench 0.37398, testbench_u_dut_sym 0.47154, shadow 0.29798, shadow_r2 0.31402, shadow_r3 0.30109 |
| `target_clks` | internal | 3, 4 | 4 | 3 | 8 | 6192 | testbench 0.09756, testbench_u_dut_sym 0.0, shadow 0.07502, shadow_r2 0.07596, shadow_r3 0.07301 |

## State registers and small registers

### `disagree_counter` - a small register (a state or a count)

Reached (clocks in each): 0 62862, 1 4797, 2 4420, 3 4044, 4 2082, 5 1929, 6 1812, 7 1658.
Steps seen: 0->1 (4797), 1->0 (361), 1->2 (4420), 2->0 (361), 2->3 (4044), 3->0 (1952), 3->4 (2082), 4->0 (148), 4->5 (1929), 5->0 (114), 5->6 (1812), 6->0 (147), 6->7 (1658), 7->0 (1648).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5, 6, 7.
Reached in the shadow traces: 0, 1, 2, 3, 4, 5, 6, 7.

### `target_clks` - a small register (a state or a count)

Reached (clocks in each): 3 60, 4 41086, 5 63, 8 42395.
Steps seen: 3->5 (6), 4->8 (3089), 5->3 (6), 8->4 (3091).
Reached in the testbench traces: 3, 5, 8.
Reached in the shadow traces: 4, 8.

## What the traces cannot speak about

- `disagree_counter`: bits that never rose [3], never fell [3].
- `target_clks`: bits that never rose [0], never fell [0].
- `target_clks`: values the testbench reached and the shadow stimulus never did: 3, 5.
- Reached only by the testbench, in no trace of the other kind (6): max target_clks 5; min target_clks 3; step target_clks 3 5; step target_clks 5 3; value target_clks 3; value target_clks 5.
- Reached only by the shadow stimulus, in no trace of the other kind (6): min target_clks 4; step disagree_counter 1 0; step disagree_counter 6 0; step target_clks 4 8; step target_clks 8 4; value target_clks 4.
