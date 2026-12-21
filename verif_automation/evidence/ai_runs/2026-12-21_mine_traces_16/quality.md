# Trace quality for `fault_LED`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 446 | 434 | 12 | 3 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow | shadow | 1-4 | 4000 | 16012 | 15937 | 75 | 23 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow_r2 | shadow | 5-8 | 8000 | 32011 | 31898 | 113 | 44 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow_r3 | shadow | 9-12 | 16000 | 64009 | 63866 | 143 | 58 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |

Total: 4 traces, 112478 clocks, 112135 counted, 128 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 655 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 112478 clocks, 655 features, in 38.2 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 643 | 643 | cross blink_counter 0 Green_LED 0; cross blink_counter 0 Green_LED 1; cross blink_counter 0 Red_LED1 0; cross blink_counter 0 Red_LED1 1 |
| 1 | shadow | 1-4 | 4000 | 12 | 655 | event Red_LED1 rise blink_counter 2; event latch_assert fall blink_counter 1; event latch_assert fall blink_counter 3; event latch_assert rise blink_counter 1 |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 655 | - |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 655 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `otp_state` | input | 1 | 2 | 0 | 1 | 467 | testbench 0.08756, shadow 0.00402, shadow_r2 0.00417, shadow_r3 0.00363 |
| `uvlo_state` | input | 1 | 2 | 0 | 1 | 424 | testbench 0.07373, shadow 0.00383, shadow_r2 0.00389, shadow_r3 0.00324 |
| `latch_state` | input | 1 | 2 | 0 | 1 | 418 | testbench 0.02765, shadow 0.00402, shadow_r2 0.00426, shadow_r3 0.00323 |
| `latch_assert` | input | 1 | 2 | 0 | 1 | 391 | testbench 0.02765, shadow 0.00402, shadow_r2 0.00301, shadow_r3 0.00343 |
| `strike_level` | input | 2 | 4 | 0 | 3 | 754 | testbench 0.03917, shadow 0.00602, shadow_r2 0.00655, shadow_r3 0.00676 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 1286 | testbench 0.02765, shadow 0.01192, shadow_r2 0.01207, shadow_r3 0.01094 |
| `run_active` | input | 1 | 2 | 0 | 1 | 378 | testbench 0.04608, shadow 0.00307, shadow_r2 0.0032, shadow_r3 0.00324 |
| `pgood` | input | 1 | 2 | 0 | 1 | 1694 | testbench 0.04608, shadow 0.01387, shadow_r2 0.01514, shadow_r3 0.01519 |
| `Green_LED` | output | 1 | 2 | 0 | 1 | 1289 | testbench 0.10599, shadow 0.01155, shadow_r2 0.01157, shadow_r3 0.0108 |
| `pgood_LED` | output | 1 | 2 | 0 | 1 | 1749 | testbench 0.053, shadow 0.01456, shadow_r2 0.01577, shadow_r3 0.01552 |
| `Red_LED1` | output | 1 | 2 | 0 | 1 | 11892 | testbench 0.12673, shadow 0.0881, shadow_r2 0.10659, shadow_r3 0.11012 |
| `Red_LED2` | output | 1 | 2 | 0 | 1 | 485 | testbench 0.08986, shadow 0.00402, shadow_r2 0.00445, shadow_r3 0.00376 |
| `Red_LED3` | output | 1 | 2 | 0 | 1 | 444 | testbench 0.07604, shadow 0.00433, shadow_r2 0.00401, shadow_r3 0.00335 |
| `blink_counter` | internal | 3 | 4 | 0 | 3 | 112003 | testbench 0.99078, shadow 0.99849, shadow_r2 0.99859, shadow_r3 0.99908 |
| `blink` | internal | 1 | 2 | 0 | 1 | 27960 | testbench 0.24424, shadow 0.24923, shadow_r2 0.24914, shadow_r3 0.24951 |
| `currently_faulted` | internal | 1 | 2 | 0 | 1 | 1247 | testbench 0.10599, shadow 0.01173, shadow_r2 0.01147, shadow_r3 0.01015 |

## State registers and small registers

### `blink_counter` - a small register (a state or a count)

Reached (clocks in each): 0 28092, 1 28045, 2 28017, 3 27981.
Steps seen: 0->1 (28045), 1->2 (28017), 2->3 (27981), 3->0 (27960).
Reached in the testbench traces: 0, 1, 2, 3.
Reached in the shadow traces: 0, 1, 2, 3.

## What the traces cannot speak about

- `blink_counter`: bits that never rose [2], never fell [2].
