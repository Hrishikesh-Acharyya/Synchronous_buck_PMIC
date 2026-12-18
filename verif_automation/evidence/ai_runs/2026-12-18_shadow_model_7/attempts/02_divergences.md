# Differential run of `fault_arbiter`

Seeds 1, 2, 3, 4 of 1, 2, 3, 4, 8000 clocks each after the opening reset. 62956 output values compared, 65088 left undefined by the model (None). Parameters as built: WINDOW_RUN=6 WINDOW_SS=10 BLANK_CLKS=3. Harness time 5.6 s.

| Class | Output | Clocks diverging | Episodes | Seeds | First (seed, clock) |
|---|---|---:|---:|---|---|
| `fault_count_run_out/value` | fault_count_run_out | 33 | 2 | 3 | 3, 3321 |
| `window_trip/model1_rtl0` | window_trip | 11 | 1 | 3 | 3, 3271 |

## `fault_count_run_out/value`

The onset of each of the first 2 episodes, with the clocks before it.

Seed 3, clock 3321: model fault_count_run_out=4, RTL fault_count_run_out=3; inputs pwm_sync=1 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 3313 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3314 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3315 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3316 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3317 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3318 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3319 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3320 | pwm_sync=0 cp_sync=0 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=3 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |

Seed 3, clock 7571: model fault_count_run_out=6, RTL fault_count_run_out=5; inputs pwm_sync=1 cp_sync=0 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 7563 | pwm_sync=1 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 7564 | pwm_sync=1 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 7565 | pwm_sync=1 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 7566 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 7567 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 7568 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 7569 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 7570 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=0 trip_ss=11 rst_n=1 | window_trip=1 window_trip_SS=0 fault_count_run_out=4 fault_count_ss_out=0 | window_trip=1 window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |


## `window_trip/model1_rtl0`

The onset of each of the first 1 episodes, with the clocks before it.

Seed 3, clock 3271: model window_trip=1, RTL window_trip=0; inputs pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=3 trip_ss=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 3263 | pwm_sync=1 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3264 | pwm_sync=1 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3265 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3266 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3267 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3268 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3269 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |
| 3270 | pwm_sync=0 cp_sync=1 ss_active=0 run_active=1 trip_run=6 trip_ss=0 rst_n=1 | window_trip=0 window_trip_SS=0 fault_count_run_out=2 fault_count_ss_out=0 | window_trip=None window_trip_SS=0 fault_count_run_out=None fault_count_ss_out=None |

