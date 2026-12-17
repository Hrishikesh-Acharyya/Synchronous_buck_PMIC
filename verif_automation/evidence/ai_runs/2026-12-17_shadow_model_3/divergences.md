# Differential run of `strike_counter`

Seeds 1, 2, 3, 4 of 1, 2, 3, 4, 3000 clocks each after the opening reset. 14706 output values compared, 9316 left undefined by the model (None). Parameters as built: CLEAN_RUN_W=19 STRIKE_W=2. Harness time 1.6 s.

| Class | Output | Clocks diverging | Episodes | Seeds | First (seed, clock) |
|---|---|---:|---:|---|---|
| `latch_assert/model0_rtl1` | latch_assert | 1064 | 12 | 1, 2, 4 | 1, 598 |
| `strike_level/value` | strike_level | 97 | 6 | 1, 3, 4 | 1, 589 |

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

Seed 1, clock 660: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 652 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 653 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 654 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 655 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 656 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 657 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 658 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 659 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |

Seed 1, clock 943: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 935 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=None latch_assert=None |
| 936 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=1 latch_assert=1 | strike_level=None latch_assert=None |
| 937 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 938 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 939 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 940 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 941 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 942 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |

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

Seed 2, clock 463: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 455 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 456 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 457 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 458 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 459 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 460 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 461 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 462 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=3 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |

Seed 2, clock 869: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 861 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 862 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 863 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 864 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 865 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 866 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 867 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 868 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |

Seed 2, clock 934: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 926 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 927 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 928 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 929 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 930 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 931 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 932 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 933 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |

Seed 2, clock 1164: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1156 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1157 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1158 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1159 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1160 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1161 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1162 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1163 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=1 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |

Seed 2, clock 1717: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1709 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1710 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1711 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1712 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1713 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1714 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1715 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 1716 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=7 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |

Seed 2, clock 2936: model latch_assert=0, RTL latch_assert=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2928 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 2929 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 2930 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 2931 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 2932 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 2933 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 2934 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |
| 2935 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=1 clean_run_target=2 rst_n=1 | strike_level=0 latch_assert=1 | strike_level=None latch_assert=None |


## `strike_level/value`

The onset of each of the first 6 episodes, with the clocks before it.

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

Seed 3, clock 1921: model strike_level=0, RTL strike_level=1; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1913 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |
| 1914 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |
| 1915 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |
| 1916 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |
| 1917 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |
| 1918 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |
| 1919 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |
| 1920 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=None latch_assert=None |

Seed 3, clock 2219: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2211 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 2212 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 2213 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 2214 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 2215 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 2216 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 2217 | pwm_sync=1 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 2218 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |

Seed 4, clock 197: model strike_level=1, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 189 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 190 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 191 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 192 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 193 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 194 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 195 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |
| 196 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=1 latch_assert=0 | strike_level=1 latch_assert=0 |

Seed 4, clock 726: model strike_level=2, RTL strike_level=0; inputs pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 718 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |
| 719 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |
| 720 | pwm_sync=0 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |
| 721 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |
| 722 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |
| 723 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |
| 724 | pwm_sync=1 hiccup_active=0 run_active=0 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |
| 725 | pwm_sync=0 hiccup_active=0 run_active=1 window_trip=0 max_strikes=2 clean_run_target=1 rst_n=1 | strike_level=2 latch_assert=1 | strike_level=2 latch_assert=1 |

