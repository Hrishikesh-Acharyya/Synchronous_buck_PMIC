# Trace quality for `fault_cause`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 504 | 498 | 6 | 1 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow | shadow | 1-4 | 4000 | 16016 | 15963 | 53 | 18 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r2 | shadow | 5-8 | 8000 | 32014 | 31931 | 83 | 29 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r3 | shadow | 9-12 | 16000 | 64010 | 63834 | 176 | 71 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r4 | shadow | 13-16 | 32000 | 128014 | 127690 | 324 | 135 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |

Total: 5 traces, 240558 clocks, 239916 counted, 254 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 417 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 4). 5 trace(s), 240558 clocks, 417 features, in 76.0 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 359 | 359 | convertor_running[0] fall; episode_start[0] fall; fault_reg[0] fall; fault_reg[1] fall |
| 1 | shadow | 1-4 | 4000 | 57 | 416 | fault_time[13] fall; fault_time[14] fall; fault_time[15] fall; fault_time[16] fall |
| 2 | shadow_r2 | 5-8 | 8000 | 1 | 417 | fault_reg max 30 |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 417 | - |
| 4 | shadow_r4 | 13-16 | 32000 | 0 | 417 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `otp_state` | input | 1 | 2 | 0 | 1 | 1309 | testbench 0.11647, shadow 0.00445, shadow_r2 0.00589, shadow_r3 0.00487, shadow_r4 0.00533 |
| `uvlo_state` | input | 1 | 2 | 0 | 1 | 1370 | testbench 0.10442, shadow 0.00564, shadow_r2 0.00601, shadow_r3 0.00523, shadow_r4 0.0055 |
| `latch_state` | input | 1 | 2 | 0 | 1 | 1389 | testbench 0.15261, shadow 0.00526, shadow_r2 0.00492, shadow_r3 0.00548, shadow_r4 0.00565 |
| `latch_assert` | input | 1 | 2 | 0 | 1 | 1344 | testbench 0.07631, shadow 0.00652, shadow_r2 0.00592, shadow_r3 0.00529, shadow_r4 0.00529 |
| `window_trip` | input | 1 | 2 | 0 | 1 | 1276 | testbench 0.08835, shadow 0.00326, shadow_r2 0.00523, shadow_r3 0.00551, shadow_r4 0.00518 |
| `window_trip_SS` | input | 1 | 2 | 0 | 1 | 1277 | testbench 0.00402, shadow 0.0047, shadow_r2 0.00601, shadow_r3 0.00506, shadow_r4 0.00536 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 3244 | testbench 0.01606, shadow 0.0129, shadow_r2 0.01278, shadow_r3 0.01396, shadow_r4 0.01356 |
| `run_active` | input | 1 | 2 | 0 | 1 | 3215 | testbench 0.04618, shadow 0.01316, shadow_r2 0.01347, shadow_r3 0.0135, shadow_r4 0.01324 |
| `fault_reg_read_done` | input | 1 | 2 | 0 | 1 | 11900 | testbench 0.25703, shadow 0.04855, shadow_r2 0.04801, shadow_r3 0.04905, shadow_r4 0.0496 |
| `timestamp_ms` | input | 24 | >=4096 | 0 | 16777215 | 117925 | testbench 0.17671, shadow 0.49377, shadow_r2 0.49388, shadow_r3 0.48858, shadow_r4 0.49336 |
| `fault_time` | output | 24 | 2289 | 0 | 16777215 | 5622 | testbench 0.21888, shadow 0.02168, shadow_r2 0.02455, shadow_r3 0.02292, shadow_r4 0.02287 |
| `fault_reg` | output | 5 | 32 | 0 | 31 | 6996 | testbench 0.27108, shadow 0.02631, shadow_r2 0.03088, shadow_r3 0.02831, shadow_r4 0.02857 |
| `convertor_running` | internal | 1 | 2 | 0 | 1 | 4316 | testbench 0.03815, shadow 0.01666, shadow_r2 0.01663, shadow_r3 0.01875, shadow_r4 0.01804 |
| `ovp` | internal | 1 | 2 | 0 | 1 | 1336 | testbench 0.08032, shadow 0.00551, shadow_r2 0.0051, shadow_r3 0.00539, shadow_r4 0.00549 |
| `episode_start` | internal | 1 | 2 | 0 | 1 | 6015 | testbench 0.24096, shadow 0.0228, shadow_r2 0.02634, shadow_r3 0.02436, shadow_r4 0.02455 |
## What the traces cannot speak about

- Reached only by the testbench (1): max fault_reg 24.
