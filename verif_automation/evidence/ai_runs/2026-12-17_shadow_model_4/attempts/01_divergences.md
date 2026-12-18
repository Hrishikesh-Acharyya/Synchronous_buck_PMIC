# Differential run of `soft_start`

Seeds 1, 2, 3, 4 of 1, 2, 3, 4, 4000 clocks each after the opening reset. 14393 output values compared, 17633 left undefined by the model (None). Parameters as built: MIN_ON_COUNTS=12 ON_TIME_W=7. Harness time 2.1 s.

| Class | Output | Clocks diverging | Episodes | Seeds | First (seed, clock) |
|---|---|---:|---:|---|---|
| `SS_done/model0_rtl1` | SS_done | 87 | 10 | 2, 3, 4 | 2, 3446 |
| `SS_done/model1_rtl0` | SS_done | 439 | 1 | 2 | 2, 2765 |
| `max_on_counts/value` | max_on_counts | 1178 | 57 | 1, 2, 3, 4 | 1, 2400 |

## `SS_done/model0_rtl1`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 2, clock 3446: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 3438 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |
| 3439 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |
| 3440 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |
| 3441 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |
| 3442 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |
| 3443 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |
| 3444 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |
| 3445 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=22 SS_done=0 | max_on_counts=21 SS_done=0 |

Seed 3, clock 665: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 657 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 658 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 659 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 660 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 661 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 662 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 663 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 664 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |

Seed 3, clock 1086: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1078 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1079 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1080 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1081 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1082 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1083 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1084 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1085 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |

Seed 3, clock 1591: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1583 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1584 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1585 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1586 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1587 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1588 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1589 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1590 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |

Seed 3, clock 3042: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 3034 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 3035 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 3036 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 3037 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 3038 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 3039 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 3040 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 3041 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |

Seed 4, clock 205: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 197 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 198 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 199 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 200 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 201 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 202 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 203 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 204 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=14 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |

Seed 4, clock 1399: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1391 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1392 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1393 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1394 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1395 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1396 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1397 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1398 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |

Seed 4, clock 1902: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1894 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1895 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1896 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1897 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1898 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1899 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1900 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 1901 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |

Seed 4, clock 2798: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2790 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 2791 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 2792 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 2793 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 2794 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 2795 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 2796 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |
| 2797 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=16 SS_done=0 |

Seed 4, clock 3936: model SS_done=0, RTL SS_done=1; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 3928 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |
| 3929 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |
| 3930 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |
| 3931 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |
| 3932 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |
| 3933 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |
| 3934 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |
| 3935 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=17 rst_n=1 | max_on_counts=16 SS_done=0 | max_on_counts=15 SS_done=0 |


## `SS_done/model1_rtl0`

The onset of each of the first 1 episodes, with the clocks before it.

Seed 2, clock 2765: model SS_done=1, RTL SS_done=0; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2757 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=21 SS_done=0 |
| 2758 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=21 SS_done=0 |
| 2759 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=21 SS_done=0 |
| 2760 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=22 SS_done=0 |
| 2761 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=22 SS_done=0 |
| 2762 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=22 SS_done=0 |
| 2763 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=22 SS_done=0 |
| 2764 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=1 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=22 SS_done=0 |


## `max_on_counts/value`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 1, clock 2400: model max_on_counts=12, RTL max_on_counts=13; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2392 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 2393 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 2394 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 2395 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 2396 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 2397 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 2398 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 2399 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |

Seed 1, clock 2438: model max_on_counts=13, RTL max_on_counts=14; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2430 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 2431 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 2432 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 2433 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 2434 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 2435 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 2436 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 2437 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |

Seed 1, clock 2469: model max_on_counts=14, RTL max_on_counts=15; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2461 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 2462 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 2463 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 2464 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 2465 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 2466 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 2467 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 2468 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |

Seed 1, clock 2497: model max_on_counts=15, RTL max_on_counts=16; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2489 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |
| 2490 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |
| 2491 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |
| 2492 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |
| 2493 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |
| 2494 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |
| 2495 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |
| 2496 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=3 max_on_limit=22 rst_n=1 | max_on_counts=15 SS_done=0 | max_on_counts=15 SS_done=0 |

Seed 2, clock 891: model max_on_counts=12, RTL max_on_counts=13; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 883 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 884 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 885 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 886 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 887 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 888 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 889 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 890 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |

Seed 2, clock 913: model max_on_counts=13, RTL max_on_counts=14; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 905 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 906 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 907 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 908 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 909 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 910 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 911 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 912 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |

Seed 2, clock 932: model max_on_counts=14, RTL max_on_counts=15; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 924 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 925 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 926 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 927 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 928 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 929 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 930 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 931 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=2 max_on_limit=24 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |

Seed 2, clock 1724: model max_on_counts=12, RTL max_on_counts=13; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1716 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 1717 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 1718 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 1719 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 1720 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 1721 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 1722 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |
| 1723 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=12 SS_done=0 | max_on_counts=12 SS_done=0 |

Seed 2, clock 1758: model max_on_counts=13, RTL max_on_counts=14; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1750 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 1751 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 1752 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 1753 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 1754 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 1755 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 1756 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |
| 1757 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=13 SS_done=0 | max_on_counts=13 SS_done=0 |

Seed 2, clock 1805: model max_on_counts=14, RTL max_on_counts=15; inputs pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1797 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 1798 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 1799 | pwm_sync=0 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 1800 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 1801 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 1802 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 1803 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |
| 1804 | pwm_sync=1 ss_active=1 run_active=0 cycles_per_step=4 max_on_limit=23 rst_n=1 | max_on_counts=14 SS_done=0 | max_on_counts=14 SS_done=0 |

