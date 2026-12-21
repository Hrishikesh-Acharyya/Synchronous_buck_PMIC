# Trace quality for `fault_arbiter`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 24149 | 24146 | 3 | 0 | WINDOW_RUN=16, WINDOW_SS=32, BLANK_CLKS=5, FCNT_RUN_W=5, FCNT_SS_W=6 |
| shadow | shadow | 1-4 | 8000 | 32015 | 31970 | 45 | 15 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r2 | shadow | 5-8 | 16000 | 64007 | 63936 | 71 | 26 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |
| shadow_r3 | shadow | 9-12 | 32000 | 128016 | 127891 | 125 | 43 | WINDOW_RUN=6, WINDOW_SS=10, BLANK_CLKS=3, FCNT_RUN_W=3, FCNT_SS_W=4 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 4 traces, 248187 clocks, 247943 counted, 84 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 330 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 248187 clocks, 330 features, in 62.6 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 295 | 295 | cp_delay[0] fall; cp_delay[1] fall; cp_delay[2] fall; cp_delay[3] fall |
| 1 | shadow | 1-4 | 8000 | 35 | 330 | trip_ss[3] fall; cp_delay max 7; fault_count_run_out max 6; fault_count_ss_out max 10 |
| 2 | shadow_r2 | 5-8 | 16000 | 0 | 330 | - |
| 3 | shadow_r3 | 9-12 | 32000 | 0 | 330 | - |

## Signals

The traces' builds give `fault_count_run_out`, `fault_count_ss_out`, `fault_shifter_SS`, `fault_shifter_RUN`, `cp_delay` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `pwm_sync` | input | 1 | 2 | 0 | 1 | 32316 | testbench 0.18152, shadow 0.12581, shadow_r2 0.12594, shadow_r3 0.124 |
| `cp_sync` | input | 1 | 2 | 0 | 1 | 8185 | testbench 0.21391, shadow 0.01339, shadow_r2 0.0138, shadow_r3 0.01337 |
| `ss_active` | input | 1 | 2 | 0 | 1 | 1285 | testbench 0.00058, shadow 0.00572, shadow_r2 0.00585, shadow_r3 0.00558 |
| `run_active` | input | 1 | 2 | 0 | 1 | 520 | testbench 0.00083, shadow 0.00222, shadow_r2 0.00214, shadow_r3 0.00228 |
| `trip_run` | input | 6 | 8 | 1 | 16 | 817 | testbench 0.00029, shadow 0.00357, shadow_r2 0.00353, shadow_r3 0.00368 |
| `trip_ss` | input | 6 | 12 | 1 | 32 | 828 | testbench 0.00033, shadow 0.0035, shadow_r2 0.00374, shadow_r3 0.00367 |
| `window_trip` | output | 1 | 2 | 0 | 1 | 504 | testbench 0.00141, shadow 0.00213, shadow_r2 0.00203, shadow_r3 0.00213 |
| `window_trip_SS` | output | 1 | 2 | 0 | 1 | 685 | testbench 0.00099, shadow 0.00294, shadow_r2 0.00327, shadow_r3 0.0028 |
| `fault_count_run_out` | output | 3, 5 | 17 | 0 | 16 | 1866 | testbench 0.01839, shadow 0.00554, shadow_r2 0.00643, shadow_r3 0.00652 |
| `fault_count_ss_out` | output | 4, 6 | 33 | 0 | 32 | 2831 | testbench 0.02539, shadow 0.01029, shadow_r2 0.00902, shadow_r3 0.01026 |
| `pwm_sync_d` | internal | 1 | 2 | 0 | 1 | 32358 | testbench 0.18152, shadow 0.12602, shadow_r2 0.1262, shadow_r3 0.12414 |
| `pwm_rise` | internal | 1 | 2 | 0 | 1 | 32351 | testbench 0.18156, shadow 0.12596, shadow_r2 0.12611, shadow_r3 0.12414 |
| `fault_shifter_SS` | internal | 10, 32 | 1261 | 0 | 4294967295 | 4672 | testbench 0.04551, shadow 0.01736, shadow_r2 0.01556, shadow_r3 0.01582 |
| `fault_shifter_RUN` | internal | 6, 16 | 710 | 0 | 65535 | 3030 | testbench 0.04067, shadow 0.00788, shadow_r2 0.00953, shadow_r3 0.00928 |
| `cp_delay` | internal | 3, 5 | 32 | 0 | 31 | 19289 | testbench 0.52067, shadow 0.03031, shadow_r2 0.0307, shadow_r3 0.0296 |
## What the traces cannot speak about

- `trip_run`: bits that never rose [5], never fell [3, 5].
- `trip_ss`: bits that never rose -, never fell [4].
- Reached only by the testbench, in no trace of the other kind (6): max cp_delay 31; max fault_count_run_out 16; max fault_count_ss_out 32; max fault_shifter_RUN 65535; max trip_run 16; max trip_ss 32.
- Reached only by the shadow stimulus, in no trace of the other kind (2): max trip_run 6; max trip_ss 10.
