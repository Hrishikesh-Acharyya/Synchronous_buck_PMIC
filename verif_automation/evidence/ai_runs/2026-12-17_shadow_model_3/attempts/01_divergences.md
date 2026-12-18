# Differential run of `strike_counter`

Seeds 1, 2, 3, 4 of 1, 2, 3, 4, 3000 clocks each after the opening reset. 22020 output values compared, 2002 left undefined by the model (None). Parameters as built: CLEAN_RUN_W=19 STRIKE_W=2. Harness time 1.9 s.

| Class | Output | Clocks diverging | Episodes | Seeds | First (seed, clock) |
|---|---|---:|---:|---|---|
| `latch_assert/model0_rtl1` | latch_assert | 1548 | 14 | 1, 2, 4 | 1, 598 |
| `latch_assert/model1_rtl0` | latch_assert | 20 | 1 | 3 | 3, 254 |
| `strike_level/value` | strike_level | 943 | 28 | 1, 2, 3, 4 | 1, 589 |

## `latch_assert/model0_rtl1`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 1, clock 598: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 590 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |
| 591 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |
| 592 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |
| 593 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |
| 594 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |
| 595 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |
| 596 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |
| 597 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=3 latch_assert=1 |

Seed 1, clock 648: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 640 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 641 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 642 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 643 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 644 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 645 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 646 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 647 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 1, clock 943: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 935 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=2 latch_assert=1 |
| 936 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=2 latch_assert=1 |
| 937 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=2 latch_assert=1 |
| 938 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=2 latch_assert=1 |
| 939 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=2 latch_assert=1 |
| 940 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=2 latch_assert=1 |
| 941 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=2 latch_assert=1 |
| 942 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=2 latch_assert=1 |

Seed 1, clock 2983: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2975 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2976 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2977 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2978 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2979 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2980 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2981 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2982 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 455: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 447 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 448 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 449 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 450 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 451 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 452 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 453 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 454 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 674: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 666 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 667 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 668 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 669 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 670 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 671 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 672 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 673 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 869: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 861 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 862 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 863 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 864 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 865 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 866 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 867 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 868 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 934: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 926 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 927 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 928 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 929 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 930 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 931 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 932 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 933 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 1139: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1131 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1132 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1133 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1134 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1135 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1136 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1137 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1138 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 1681: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1673 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1674 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1675 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1676 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1677 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1678 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1679 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1680 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |


## `latch_assert/model1_rtl0`

The onset of each of the first 1 episodes, with the clocks before it.

Seed 3, clock 254: model latch_assert=1, RTL latch_assert=0; inputs pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 246 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |
| 247 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |
| 248 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |
| 249 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |
| 250 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |
| 251 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |
| 252 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |
| 253 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=1 latch_assert=0 |


## `strike_level/value`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 1, clock 589: model strike_level=3, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 581 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |
| 582 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |
| 583 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |
| 584 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |
| 585 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |
| 586 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |
| 587 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |
| 588 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=3 latch_assert=1 | strike_level=3 latch_assert=1 |

Seed 1, clock 616: model strike_level=1, RTL strike_level=0; inputs pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 608 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 609 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 610 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 611 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 612 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 613 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 614 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 615 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 1, clock 764: model strike_level=1, RTL strike_level=0; inputs pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 756 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 757 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 758 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 759 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 760 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 761 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 762 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=0 latch_assert=0 |
| 763 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 1, clock 2972: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2964 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2965 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2966 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2967 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2968 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2969 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2970 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 2971 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 442: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 434 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 435 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 436 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 437 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 438 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 439 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 440 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 441 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 649: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 641 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 642 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 643 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 644 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 645 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 646 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 647 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 648 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 854: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 846 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=1 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 847 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 848 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 849 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 850 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 851 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 852 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 853 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 914: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 906 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=0 latch_assert=0 |
| 907 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=0 latch_assert=0 |
| 908 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=0 latch_assert=0 |
| 909 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=0 latch_assert=0 |
| 910 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=0 latch_assert=0 |
| 911 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=0 latch_assert=0 |
| 912 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=0 | strike_level=0 latch_assert=0 |
| 913 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 1119: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1111 | pwm_sync=0 hiccup_active=1 run_active=0 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1112 | pwm_sync=1 hiccup_active=1 run_active=0 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1113 | pwm_sync=1 hiccup_active=1 run_active=0 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1114 | pwm_sync=1 hiccup_active=1 run_active=0 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1115 | pwm_sync=1 hiccup_active=1 run_active=0 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1116 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1117 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1118 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

Seed 2, clock 1132: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1124 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1125 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=0 | strike_level=0 latch_assert=0 | strike_level=None latch_assert=None |
| 1126 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1127 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1128 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1129 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1130 | pwm_sync=1 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |
| 1131 | pwm_sync=0 hiccup_active=1 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=1 latch_assert=1 |

