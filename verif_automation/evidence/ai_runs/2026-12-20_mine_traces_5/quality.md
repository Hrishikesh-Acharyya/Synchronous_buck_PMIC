# Trace quality for `fault_arbiter`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 24149 | 24146 | 3 | 0 | WINDOW_RUN=16, WINDOW_SS=32, BLANK_CLKS=5, FCNT_RUN_W=5, FCNT_SS_W=6 |
| shadow | shadow | 1-4 | 8000 | 32010 | 31975 | 35 | 13 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r2 | shadow | 5-8 | 16000 | 64012 | 63952 | 60 | 23 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r3 | shadow | 9-12 | 32000 | 128012 | 127927 | 85 | 33 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 4 traces, 248183 clocks, 248000 counted, 69 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 308 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 248183 clocks, 308 features, in 62.8 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 295 | 295 | cp_delay[0] fall; cp_delay[1] fall; cp_delay[2] fall; cp_delay[3] fall |
| 1 | shadow | 1-4 | 8000 | 13 | 308 | trip_ss[3] fall; cp_delay max 7; fault_count_run_out max 6; fault_count_ss_out max 10 |
| 2 | shadow_r2 | 5-8 | 16000 | 0 | 308 | - |
| 3 | shadow_r3 | 9-12 | 32000 | 0 | 308 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---:|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 32364 | testbench 0.18152, shadow 0.1245, shadow_r2 0.12417, shadow_r3 0.12553 |
| `cp_sync` | input | 1 | 2 | 0 | 1 | 8442 | testbench 0.21391, shadow 0.01476, shadow_r2 0.01467, shadow_r3 0.01459 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 365 | testbench 0.00058, shadow 0.00175, shadow_r2 0.00156, shadow_r3 0.00152 |
| `run_active` | input | 1 | 2 | 0 | 1 | 472 | testbench 0.00083, shadow 0.002, shadow_r2 0.00211, shadow_r3 0.00198 |
| `trip_run` | input | 6 | 10 | 0 | 16 | 793 | testbench 0.00029, shadow 0.00325, shadow_r2 0.00366, shadow_r3 0.0035 |
| `trip_ss` | input | 6 | 14 | 0 | 32 | 866 | testbench 0.00033, shadow 0.00375, shadow_r2 0.00378, shadow_r3 0.00388 |
| `window_trip` | output | 1 | 2 | 0 | 1 | 680 | testbench 0.00141, shadow 0.00213, shadow_r2 0.0031, shadow_r3 0.00297 |
| `window_trip_SS` | output | 1 | 2 | 0 | 1 | 242 | testbench 0.00099, shadow 0.00131, shadow_r2 0.00069, shadow_r3 0.00103 |
| `fault_count_run_out` | output | 5 | 17 | 0 | 16 | 3883 | testbench 0.01839, shadow 0.0132, shadow_r2 0.01661, shadow_r3 0.01528 |
| `fault_count_ss_out` | output | 6 | 33 | 0 | 32 | 1568 | testbench 0.02539, shadow 0.00538, shadow_r2 0.00263, shadow_r3 0.00481 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 32405 | testbench 0.18152, shadow 0.12485, shadow_r2 0.12439, shadow_r3 0.12566 |
| `pwm_rise` | internal | 1 | 2 | 0 | 1 | 32399 | testbench 0.18156, shadow 0.12469, shadow_r2 0.12437, shadow_r3 0.12565 |
| `fault_shifter_SS` | internal | 32 | 1299 | 0 | 4294967295 | 2526 | testbench 0.04551, shadow 0.00869, shadow_r2 0.004, shadow_r3 0.00698 |
| `fault_shifter_RUN` | internal | 16 | 712 | 0 | 65535 | 5982 | testbench 0.04067, shadow 0.0193, shadow_r2 0.02341, shadow_r3 0.02256 |
| `cp_delay` | internal | 5 | 32 | 0 | 31 | 19048 | testbench 0.52067, shadow 0.02699, shadow_r2 0.02897, shadow_r3 0.02939 |
## What the traces cannot speak about

- `trip_run`: bits that never rose [5], never fell [3, 5].
- `trip_ss`: bits that never rose -, never fell [4].
- Reached only by the testbench (8): max cp_delay 31; max fault_count_run_out 16; max fault_count_ss_out 32; max fault_shifter_RUN 65535; max trip_run 16; max trip_ss 32; min trip_run 1; min trip_ss 1.
