# Trace quality for `supervisor`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 13482 | 13479 | 3 | 0 | - |
| shadow | shadow | 1-4 | 4000 | 16012 | 15945 | 67 | 24 | - |
| shadow_r2 | shadow | 5-8 | 8000 | 32011 | 31906 | 105 | 39 | - |
| shadow_r3 | shadow | 9-12 | 16000 | 64015 | 63837 | 178 | 73 | - |
| shadow_r4 | shadow | 13-16 | 32000 | 128015 | 127708 | 307 | 116 | - |
| shadow_r5 | shadow | 17-20 | 32000 | 128012 | 127693 | 319 | 131 | - |

Total: 6 traces, 381547 clocks, 380568 counted, 383 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 966 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 5). 6 trace(s), 381547 clocks, 966 features, in 108.6 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 950 | 950 | cross next_state 0 OTP 0; cross next_state 0 OTP 1; cross next_state 0 SS_done 0; cross next_state 0 SS_done 1 |
| 1 | shadow | 1-4 | 4000 | 13 | 963 | event SS_done rise next_state 2; event SS_done rise state_out 3; event UVLO rise state_out 2; event UVLO rise state_out 3 |
| 2 | shadow_r2 | 5-8 | 8000 | 1 | 964 | event OTP rise state_out 2 |
| 3 | shadow_r3 | 9-12 | 16000 | 2 | 966 | event OTP rise state_out 3; event latch_assert rise state_out 2 |
| 4 | shadow_r4 | 13-16 | 32000 | 0 | 966 | - |
| 5 | shadow_r5 | 17-20 | 32000 | 0 | 966 | - |

## Signals

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `en_SW` | input | 1 | 2 | 0 | 1 | 8472 | testbench 0.53684, shadow 0.00339, shadow_r2 0.00398, shadow_r3 0.00315, shadow_r4 0.00345, shadow_r5 0.00324 |
| `spi_enable` | input | 1 | 2 | 0 | 1 | 5291 | testbench 0.30447, shadow 0.00314, shadow_r2 0.0032, shadow_r3 0.00302, shadow_r4 0.0035, shadow_r5 0.00309 |
| `OTP` | input | 1 | 2 | 0 | 1 | 4293 | testbench 0.30507, shadow 0.00025, shadow_r2 0.00056, shadow_r3 0.00039, shadow_r4 0.0006, shadow_r5 0.00045 |
| `UVLO` | input | 1 | 2 | 0 | 1 | 4242 | testbench 0.30447, shadow 0.00063, shadow_r2 0.00031, shadow_r3 0.00044, shadow_r4 0.0004, shadow_r5 0.00031 |
| `latch_state` | input | 1 | 2 | 0 | 1 | 4282 | testbench 0.30447, shadow 0.00082, shadow_r2 0.0006, shadow_r3 0.00034, shadow_r4 0.00044, shadow_r5 0.00053 |
| `latch_assert` | input | 1 | 2 | 0 | 1 | 4267 | testbench 0.30447, shadow 0.00056, shadow_r2 0.00044, shadow_r3 0.00052, shadow_r4 0.00038, shadow_r5 0.00046 |
| `SS_done` | input | 1 | 2 | 0 | 1 | 10104 | testbench 0.38208, shadow 0.0133, shadow_r2 0.0136, shadow_r3 0.01321, shadow_r4 0.01331, shadow_r5 0.01382 |
| `window_trip_SS` | input | 1 | 2 | 0 | 1 | 7877 | testbench 0.38163, shadow 0.00746, shadow_r2 0.00705, shadow_r3 0.00721, shadow_r4 0.00748, shadow_r5 0.00763 |
| `window_trip` | input | 1 | 2 | 0 | 1 | 6796 | testbench 0.30433, shadow 0.00753, shadow_r2 0.00733, shadow_r3 0.00689, shadow_r4 0.00744, shadow_r5 0.00744 |
| `hiccup_done` | input | 1 | 2 | 0 | 1 | 9006 | testbench 0.30418, shadow 0.01417, shadow_r2 0.01376, shadow_r3 0.01383, shadow_r4 0.01303, shadow_r5 0.01327 |
| `en` | output | 1 | 2 | 0 | 1 | 22777 | testbench 0.30967, shadow 0.0513, shadow_r2 0.05043, shadow_r3 0.05434, shadow_r4 0.04724, shadow_r5 0.05227 |
| `ss_active` | output | 1 | 2 | 0 | 1 | 25017 | testbench 0.46398, shadow 0.05205, shadow_r2 0.05118, shadow_r3 0.05458, shadow_r4 0.04759, shadow_r5 0.05277 |
| `run_active` | output | 1 | 2 | 0 | 1 | 6523 | testbench 0.15417, shadow 0.00652, shadow_r2 0.00959, shadow_r3 0.0117, shadow_r4 0.01169, shadow_r5 0.01406 |
| `hiccup_active` | output | 1 | 2 | 0 | 1 | 19344 | testbench 0.1558, shadow 0.04685, shadow_r2 0.04664, shadow_r3 0.05047, shadow_r4 0.04339, shadow_r5 0.04891 |
| `state_out` | output | 2 | 4 | 0 | 3 | 29629 | testbench 0.6183, shadow 0.05613, shadow_r2 0.0567, shadow_r3 0.06119, shadow_r4 0.05423, shadow_r5 0.06077 |
| `g_en` | internal | 1 | 2 | 0 | 1 | 8661 | testbench 0.4987, shadow 0.00577, shadow_r2 0.00564, shadow_r3 0.00482, shadow_r4 0.00539, shadow_r5 0.00525 |
| `next_state` | internal | 2 | 4 | 0 | 3 | 29447 | testbench 0.61822, shadow 0.05525, shadow_r2 0.05598, shadow_r3 0.06072, shadow_r4 0.05386, shadow_r5 0.06025 |
| `en_from_state` | internal | 1 | 2 | 0 | 1 | 24952 | testbench 0.46398, shadow 0.0518, shadow_r2 0.05074, shadow_r3 0.05447, shadow_r4 0.04748, shadow_r5 0.05257 |

## State registers and small registers

### `state_out` - declared with the enum type `state_t`

Reached (clocks in each): pmic_types_pkg::S_OFF 182034, pmic_types_pkg::S_SS 63083, pmic_types_pkg::S_RUN 69738, pmic_types_pkg::S_HICCUP 65713.
Steps seen: pmic_types_pkg::S_OFF->pmic_types_pkg::S_SS (4290), pmic_types_pkg::S_SS->pmic_types_pkg::S_OFF (1350), pmic_types_pkg::S_SS->pmic_types_pkg::S_RUN (3294), pmic_types_pkg::S_SS->pmic_types_pkg::S_HICCUP (7835), pmic_types_pkg::S_RUN->pmic_types_pkg::S_OFF (1351), pmic_types_pkg::S_RUN->pmic_types_pkg::S_HICCUP (1878), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_OFF (1383), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_SS (8248).
Reached in the testbench traces: pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_RUN, pmic_types_pkg::S_HICCUP.
Reached in the shadow traces: pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_RUN, pmic_types_pkg::S_HICCUP.

### `next_state` - declared with the enum type `state_t`

Reached (clocks in each): pmic_types_pkg::S_OFF 181830, pmic_types_pkg::S_SS 63144, pmic_types_pkg::S_RUN 69803, pmic_types_pkg::S_HICCUP 65791.
Steps seen: pmic_types_pkg::S_OFF->pmic_types_pkg::S_SS (4085), pmic_types_pkg::S_SS->pmic_types_pkg::S_OFF (1350), pmic_types_pkg::S_SS->pmic_types_pkg::S_RUN (3296), pmic_types_pkg::S_SS->pmic_types_pkg::S_HICCUP (7841), pmic_types_pkg::S_RUN->pmic_types_pkg::S_OFF (1351), pmic_types_pkg::S_RUN->pmic_types_pkg::S_SS (1), pmic_types_pkg::S_RUN->pmic_types_pkg::S_HICCUP (1880), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_OFF (1386), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_SS (8257).
Reached in the testbench traces: pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_RUN, pmic_types_pkg::S_HICCUP.
Reached in the shadow traces: pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_RUN, pmic_types_pkg::S_HICCUP.

## Pulses no clock edge sampled

An input or the reset that moved and came back between two rising edges: every sample, and so every mined rule, misses it, and the design may still have acted on it (an asynchronous reset does). The miner marks an anomaly's break that follows one within its window.

| Trace | Signal | To | VCD time | Before clock |
|---|---|---:|---|---:|
| testbench | `rst_n` | 0 | 3295000-3300100 | 165 |

## What the traces cannot speak about

- Reached only by the testbench, in no trace of the other kind (1): step next_state 2 1.
