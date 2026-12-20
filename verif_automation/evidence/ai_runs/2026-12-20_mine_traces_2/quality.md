# Trace quality for `fault_LED`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 446 | 434 | 12 | 3 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow | shadow | 1-4 | 4000 | 16013 | 15947 | 66 | 22 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow_r2 | shadow | 5-8 | 8000 | 32012 | 31909 | 103 | 37 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |
| shadow_r3 | shadow | 9-12 | 16000 | 64017 | 63840 | 177 | 69 | LED_BLINK_HALF_CLKS=4, BLINK_W=3 |

Total: 4 traces, 112488 clocks, 112130 counted, 131 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 656 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 112488 clocks, 656 features, in 40.3 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 643 | 643 | cross blink_counter 0 Green_LED 0; cross blink_counter 0 Green_LED 1; cross blink_counter 0 Red_LED1 0; cross blink_counter 0 Red_LED1 1 |
| 1 | shadow | 1-4 | 4000 | 13 | 656 | event Red_LED1 rise blink_counter 2; event latch_assert fall blink_counter 1; event latch_assert fall blink_counter 3; event latch_assert rise blink_counter 1 |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 656 | - |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 656 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `otp_state` | input | 1 | 2 | 0 | 1 | 438 | testbench 0.08756, shadow 0.00458, shadow_r2 0.00317, shadow_r3 0.00354 |
| `uvlo_state` | input | 1 | 2 | 0 | 1 | 440 | testbench 0.07373, shadow 0.00383, shadow_r2 0.0032, shadow_r3 0.00384 |
| `latch_state` | input | 1 | 2 | 0 | 1 | 438 | testbench 0.02765, shadow 0.00389, shadow_r2 0.00407, shadow_r3 0.00367 |
| `latch_assert` | input | 1 | 2 | 0 | 1 | 429 | testbench 0.02765, shadow 0.00414, shadow_r2 0.00364, shadow_r3 0.00368 |
| `strike_level` | input | 2 | 4 | 0 | 3 | 788 | testbench 0.03917, shadow 0.00702, shadow_r2 0.00652, shadow_r3 0.00706 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 817 | testbench 0.02765, shadow 0.00746, shadow_r2 0.00727, shadow_r3 0.00711 |
| `run_active` | input | 1 | 2 | 0 | 1 | 1091 | testbench 0.04608, shadow 0.00928, shadow_r2 0.00987, shadow_r3 0.00952 |
| `pgood` | input | 1 | 2 | 0 | 1 | 1680 | testbench 0.04608, shadow 0.01461, shadow_r2 0.01526, shadow_r3 0.01472 |
| `Green_LED` | output | 1 | 2 | 0 | 1 | 1664 | testbench 0.10599, shadow 0.01518, shadow_r2 0.01338, shadow_r3 0.01487 |
| `pgood_LED` | output | 1 | 2 | 0 | 1 | 1749 | testbench 0.053, shadow 0.01549, shadow_r2 0.01589, shadow_r3 0.01523 |
| `Red_LED1` | output | 1 | 2 | 0 | 1 | 12262 | testbench 0.12673, shadow 0.10177, shadow_r2 0.10076, shadow_r3 0.11543 |
| `Red_LED2` | output | 1 | 2 | 0 | 1 | 454 | testbench 0.08986, shadow 0.00477, shadow_r2 0.00329, shadow_r3 0.00367 |
| `Red_LED3` | output | 1 | 2 | 0 | 1 | 459 | testbench 0.07604, shadow 0.0042, shadow_r2 0.00338, shadow_r3 0.00393 |
| `blink_counter` | internal | 3 | 4 | 0 | 3 | 111995 | testbench 0.99078, shadow 0.99856, shadow_r2 0.99881, shadow_r3 0.9989 |
| `blink` | internal | 1 | 2 | 0 | 1 | 27950 | testbench 0.24424, shadow 0.24914, shadow_r2 0.24933, shadow_r3 0.2493 |
| `currently_faulted` | internal | 1 | 2 | 0 | 1 | 1235 | testbench 0.10599, shadow 0.01179, shadow_r2 0.01069, shadow_r3 0.01034 |

## State registers and small registers

### `blink_counter` - a small register (a state or a count)

Reached (clocks in each): 0 28085, 1 28050, 2 28012, 3 27983.
Steps seen: 0->1 (28050), 1->2 (28012), 2->3 (27983), 3->0 (27950).
Reached in the testbench traces: 0, 1, 2, 3.
Reached in the shadow traces: 0, 1, 2, 3.

## What the traces cannot speak about

- `blink_counter`: bits that never rose [2], never fell [2].
