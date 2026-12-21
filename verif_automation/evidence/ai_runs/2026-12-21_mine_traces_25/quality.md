# Trace quality for `fault_cause`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 504 | 498 | 6 | 1 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow | shadow | 1-4 | 4000 | 16014 | 15807 | 207 | 77 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r2 | shadow | 5-8 | 8000 | 32012 | 31655 | 357 | 142 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r3 | shadow | 9-12 | 16000 | 64010 | 63168 | 842 | 334 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r4 | shadow | 13-16 | 32000 | 128014 | 126449 | 1565 | 629 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r5 | shadow | 17-20 | 32000 | 128011 | 126427 | 1584 | 628 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r6 | shadow | 21-24 | 32000 | 128010 | 126477 | 1533 | 636 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |
| shadow_r7 | shadow | 25-28 | 32000 | 128013 | 126439 | 1574 | 632 | BIT_OVP=4, BIT_LATCH=3, BIT_OTP=2, BIT_UVLO=1, BIT_OC=0 |

Total: 8 traces, 624588 clocks, 616920 counted, 3079 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 414 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 7). 8 trace(s), 624588 clocks, 414 features, in 209.7 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 359 | 359 | convertor_running[0] fall; episode_start[0] fall; fault_reg[0] fall; fault_reg[1] fall |
| 1 | shadow | 1-4 | 4000 | 47 | 406 | fault_time[13] fall; fault_time[14] fall; fault_time[15] fall; fault_time[16] fall |
| 2 | shadow_r2 | 5-8 | 8000 | 1 | 407 | fault_reg max 16 |
| 3 | shadow_r3 | 9-12 | 16000 | 2 | 409 | uvlo_state=1 with window_trip_SS=1; window_trip_SS=1 with fault_reg_read_done=1 |
| 4 | shadow_r4 | 13-16 | 32000 | 2 | 411 | fault_reg max 20; latch_assert=1 with window_trip_SS=1 |
| 5 | shadow_r5 | 17-20 | 32000 | 3 | 414 | fault_reg max 18; latch_state=1 with window_trip_SS=1; window_trip_SS=1 with ovp=1 |
| 6 | shadow_r6 | 21-24 | 32000 | 0 | 414 | - |
| 7 | shadow_r7 | 25-28 | 32000 | 0 | 414 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `otp_state` | input | 1 | 2 | 0 | 1 | 3577 | testbench 0.11647, shadow 0.00531, shadow_r2 0.00543, shadow_r3 0.00581, shadow_r4 0.006, shadow_r5 0.0058, shadow_r6 0.00522, shadow_r7 0.00588 |
| `uvlo_state` | input | 1 | 2 | 0 | 1 | 3281 | testbench 0.10442, shadow 0.00512, shadow_r2 0.00588, shadow_r3 0.00478, shadow_r4 0.00517, shadow_r5 0.00517, shadow_r6 0.00532, shadow_r7 0.00538 |
| `latch_state` | input | 1 | 2 | 0 | 1 | 334 | testbench 0.15261, shadow 0.00057, shadow_r2 0.00047, shadow_r3 0.00036, shadow_r4 0.00039, shadow_r5 0.00047, shadow_r6 0.00045, shadow_r7 0.00036 |
| `latch_assert` | input | 1 | 2 | 0 | 1 | 340 | testbench 0.07631, shadow 0.00057, shadow_r2 0.00047, shadow_r3 0.00055, shadow_r4 0.0005, shadow_r5 0.00051, shadow_r6 0.00049, shadow_r7 0.00042 |
| `window_trip` | input | 1 | 2 | 0 | 1 | 2113 | testbench 0.08835, shadow 0.00361, shadow_r2 0.0031, shadow_r3 0.00325, shadow_r4 0.0031, shadow_r5 0.00353, shadow_r6 0.00335, shadow_r7 0.00354 |
| `window_trip_SS` | input | 1 | 2 | 0 | 1 | 4142 | testbench 0.00402, shadow 0.00493, shadow_r2 0.00524, shadow_r3 0.00679, shadow_r4 0.00723, shadow_r5 0.00703, shadow_r6 0.00675, shadow_r7 0.00641 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 12254 | testbench 0.01606, shadow 0.01879, shadow_r2 0.0181, shadow_r3 0.02036, shadow_r4 0.0203, shadow_r5 0.01965, shadow_r6 0.01996, shadow_r7 0.01988 |
| `run_active` | input | 1 | 2 | 0 | 1 | 4267 | testbench 0.04618, shadow 0.00772, shadow_r2 0.00673, shadow_r3 0.00714, shadow_r4 0.0066, shadow_r5 0.00644, shadow_r6 0.0071, shadow_r7 0.00721 |
| `fault_reg_read_done` | input | 1 | 2 | 0 | 1 | 29680 | testbench 0.25703, shadow 0.04264, shadow_r2 0.04732, shadow_r3 0.04621, shadow_r4 0.04902, shadow_r5 0.0485, shadow_r6 0.04727, shadow_r7 0.04866 |
| `timestamp_ms` | input | 24 | >=4096 | 0 | 16777215 | 302401 | testbench 0.17671, shadow 0.49858, shadow_r2 0.48836, shadow_r3 0.49104, shadow_r4 0.49038, shadow_r5 0.48847, shadow_r6 0.48963, shadow_r7 0.49244 |
| `fault_time` | output | 24 | 3158 | 0 | 16777215 | 7196 | testbench 0.21888, shadow 0.01107, shadow_r2 0.01106, shadow_r3 0.01129, shadow_r4 0.01174, shadow_r5 0.01151, shadow_r6 0.01116, shadow_r7 0.01186 |
| `fault_reg` | output | 5 | 19 | 0 | 24 | 7959 | testbench 0.27108, shadow 0.01265, shadow_r2 0.01223, shadow_r3 0.01285, shadow_r4 0.01291, shadow_r5 0.01251, shadow_r6 0.01241, shadow_r7 0.01299 |
| `convertor_running` | internal | 1 | 2 | 0 | 1 | 11849 | testbench 0.03815, shadow 0.01828, shadow_r2 0.01744, shadow_r3 0.01961, shadow_r4 0.01968, shadow_r5 0.01905, shadow_r6 0.01924, shadow_r7 0.01915 |
| `ovp` | internal | 1 | 2 | 0 | 1 | 290 | testbench 0.08032, shadow 0.00057, shadow_r2 0.00044, shadow_r3 0.0003, shadow_r4 0.00042, shadow_r5 0.00044, shadow_r6 0.00043, shadow_r7 0.00035 |
| `episode_start` | internal | 1 | 2 | 0 | 1 | 8596 | testbench 0.24096, shadow 0.0136, shadow_r2 0.01311, shadow_r3 0.01382, shadow_r4 0.01416, shadow_r5 0.01373, shadow_r6 0.01347, shadow_r7 0.01379 |
## What the traces cannot speak about

- Reached only by the testbench, in no trace of the other kind (1): max fault_reg 24.
